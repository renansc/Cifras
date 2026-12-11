"""Emissor MIDI 1.0 para uma sessão AppleMIDI configurada na rede local."""
import secrets
import socket
import struct
import threading
import time


SIGNATURE = b"\xff\xff"
EXCHANGE = struct.Struct("!2s2sIII")
SYNC = struct.Struct("!2s2sIB3xQQQ")
RTP = struct.Struct("!BBHII")


def timestamp():
    return time.monotonic_ns() // 100_000


def midi_message(data):
    """Converte uma mensagem de canal completa para o formato MIDI 1.0."""
    if not isinstance(data, list) or len(data) not in (2, 3):
        raise ValueError("Mensagem MIDI inválida.")
    if any(type(value) is not int or not 0 <= value <= 255 for value in data):
        raise ValueError("Bytes MIDI inválidos.")
    status = data[0]
    if not 0x80 <= status < 0xf0 or len(data) != (2 if status >> 4 in (12, 13) else 3):
        raise ValueError("Mensagem de canal MIDI inválida.")
    if any(value > 127 for value in data[1:]):
        raise ValueError("Dados MIDI fora da faixa de 0 a 127.")
    return bytes(data)


def make_socket_pair(host, port):
    for _ in range(24):
        control = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        data = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            control.bind(("", 0))
            data.bind(("", control.getsockname()[1] + 1))
        except (OSError, OverflowError):
            control.close()
            data.close()
            continue
        try:
            control.connect((host, port))
            data.connect((host, port + 1))
        except OSError:
            control.close()
            data.close()
            raise
        return control, data
    raise OSError("Não foi possível reservar duas portas UDP para a sessão RTP.")


class RTPSender:
    def __init__(self, host, port, on_disconnect):
        self.control, self.data = make_socket_pair(host, port)
        self.token = secrets.randbits(32)
        self.ssrc = secrets.randbits(32)
        self.sequence = secrets.randbits(16)
        self.on_disconnect = on_disconnect
        self.closed = threading.Event()
        self.joined = []
        self.notes = set()
        self.sustain = set()
        self.worker = None
        self.remote_ssrc = None

    def exchange(self, command):
        return EXCHANGE.pack(SIGNATURE, command, 2, self.token, self.ssrc)

    def invite(self, sock):
        request = self.exchange(b"IN") + b"Cifras\0"
        for _ in range(4):
            sock.send(request)
            deadline = time.monotonic() + 1
            while (remaining := deadline - time.monotonic()) > 0:
                sock.settimeout(remaining)
                try:
                    reply = sock.recv(512)
                except socket.timeout:
                    break
                if len(reply) < EXCHANGE.size:
                    continue
                signature, command, version, token, ssrc = EXCHANGE.unpack_from(reply)
                if (signature, version, token) != (SIGNATURE, 2, self.token):
                    continue
                if command == b"NO":
                    raise ConnectionError("A sessão RTP recusou o convite do Cifras.")
                if command == b"OK":
                    self.joined.append(sock)
                    name = reply[EXCHANGE.size:].split(b"\0", 1)[0].decode("utf-8", errors="replace")
                    return ssrc, name
        raise TimeoutError("Sem resposta da sessão RTP. Confira IP, porta e convites no rtpMIDI.")

    def connect(self):
        self.remote_ssrc, name = self.invite(self.control)
        if self.invite(self.data)[0] != self.remote_ssrc:
            raise ConnectionError("Os canais da sessão RTP responderam com identificadores diferentes.")
        self.data.settimeout(0.4)
        if not self.synchronize():
            raise ConnectionError("A sessão RTP não confirmou a sincronização.")
        self.worker = threading.Thread(target=self.keep_alive, daemon=True)
        self.worker.start()
        return name or "Sessão RTP"

    def synchronize(self):
        started = timestamp()
        self.data.send(SYNC.pack(SIGNATURE, b"CK", self.ssrc, 0, started, 0, 0))
        deadline = time.monotonic() + 1.6
        while not self.closed.is_set() and time.monotonic() < deadline:
            try:
                packet = self.data.recv(2048)
            except socket.timeout:
                continue
            if self.is_end(packet):
                break
            if len(packet) != SYNC.size or packet[:4] != SIGNATURE + b"CK":
                continue
            _, _, ssrc, count, first, second, _ = SYNC.unpack(packet)
            if ssrc == self.remote_ssrc and count == 1 and first == started:
                self.data.send(SYNC.pack(SIGNATURE, b"CK", self.ssrc, 2, first, second, timestamp()))
                return True
        return False

    def is_end(self, packet):
        return (
            len(packet) >= EXCHANGE.size
            and packet[:4] == SIGNATURE + b"BY"
            and EXCHANGE.unpack_from(packet)[-1] == self.remote_ssrc
        )

    def keep_alive(self):
        next_sync = time.monotonic() + 2
        try:
            while not self.closed.is_set():
                while True:
                    self.control.setblocking(False)
                    try:
                        packet = self.control.recv(512)
                    except BlockingIOError:
                        break
                    if self.is_end(packet):
                        return
                if time.monotonic() >= next_sync:
                    if not self.synchronize():
                        return
                    next_sync = time.monotonic() + 10
                try:
                    if self.is_end(self.data.recv(2048)):
                        return
                except socket.timeout:
                    pass
        except OSError:
            pass
        finally:
            if not self.closed.is_set():
                self.on_disconnect()

    def transmit(self, data):
        # O perfil AppleMIDI do rtpMIDI aceita o payload 0x61 sem o marcador RTP.
        # Enviamos comprimento de 12 bits e delta inicial zero em cada pacote.
        header = RTP.pack(0x80, 0x61, self.sequence, timestamp() & 0xffffffff, self.ssrc)
        commands = bytes([0xa0, len(data) + 1, 0]) + data
        self.data.send(header + commands)
        self.sequence = (self.sequence + 1) & 0xffff

    def send(self, data):
        message = midi_message(data)
        if self.closed.is_set():
            raise ConnectionError("Sessão RTP encerrada.")
        self.transmit(message)
        status = message[0] >> 4
        channel = message[0] & 15
        note = (channel, message[1])
        if status == 9 and message[2]:
            self.notes.add(note)
        elif status in (8, 9):
            self.notes.discard(note)
        elif status == 11:
            if message[1] == 64:
                if message[2] >= 64:
                    self.sustain.add(channel)
                else:
                    self.sustain.discard(channel)
            if message[1] in (120, 123):
                self.notes = {item for item in self.notes if item[0] != channel}

    def close(self):
        if self.closed.is_set():
            return
        self.closed.set()
        try:
            for channel, note in sorted(self.notes):
                self.transmit(bytes([0x80 | channel, note, 0]))
            for channel in self.sustain:
                self.transmit(bytes([0xb0 | channel, 64, 0]))
        except OSError:
            pass
        for sock in self.joined:
            try:
                sock.send(self.exchange(b"BY"))
            except OSError:
                pass
        self.control.close()
        self.data.close()
