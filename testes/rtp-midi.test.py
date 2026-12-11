
import pathlib
import socket
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "app"))
from rtp_midi import EXCHANGE, RTP, SIGNATURE, SYNC, RTPSender, midi_message
from servico_sinalizacao_lan import RTPControllerSlot


class RTPTests(unittest.TestCase):
    def test_accepts_complete_channel_commands(self):
        self.assertEqual(midi_message([0x90, 60, 100]), b"\x90\x3c\x64")
        self.assertEqual(midi_message([0xc0, 1]), b"\xc0\x01")
        for malformed in ([0x90, 60], [0x90, 60, 128], [0xf0, 1, 2], [0x90, True, 1]):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                midi_message(malformed)

    def test_rtp_session_emits_notes_and_releases_on_disconnect(self):
        for _ in range(16):
            control = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            data = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                control.bind(("127.0.0.1", 0))
                port = control.getsockname()[1]
                data.bind(("127.0.0.1", port + 1))
                break
            except (OSError, OverflowError):
                control.close()
                data.close()
        else:
            self.fail("Não foi possível reservar as portas do teste.")
        peer_id = 1842
        received = []
        failures = []

        def peer():
            try:
                for endpoint in (control, data):
                    endpoint.settimeout(5)
                    packet, address = endpoint.recvfrom(512)
                    signature, command, version, token, _ = EXCHANGE.unpack_from(packet)
                    self.assertEqual((signature, command, version), (SIGNATURE, b"IN", 2))
                    endpoint.sendto(EXCHANGE.pack(SIGNATURE, b"OK", 2, token, peer_id) + b"REAPER teste\0", address)
                packet, address = data.recvfrom(512)
                *_, first, _, _ = SYNC.unpack(packet)
                data.sendto(SYNC.pack(SIGNATURE, b"CK", peer_id, 1, first, first+1, 0), address)
                self.assertEqual(SYNC.unpack(data.recv(512))[3], 2)
                while True:
                    packet = data.recv(512)
                    if packet.startswith(SIGNATURE + b"BY"):
                        return
                    received.append((RTP.unpack_from(packet), packet[RTP.size:]))
            except Exception as error:
                failures.append(error)

        with control, data:
            worker = threading.Thread(target=peer, daemon=True)
            worker.start()
            sender = RTPSender("127.0.0.1", port, lambda: None)
            try:
                self.assertEqual(sender.connect(), "REAPER teste")
                sender.send([0x92, 60, 100])
                sender.send([0xb2, 64, 127])
            finally:
                sender.close()
            worker.join(timeout=5)
        self.assertFalse(worker.is_alive())
        self.assertEqual(failures, [])
        self.assertEqual([payload for _, payload in received], [
            bytes([0xa0, 4, 0, 0x92, 60, 100]),
            bytes([0xa0, 4, 0, 0xb2, 64, 127]),
            bytes([0xa0, 4, 0, 0x82, 60, 0]),
            bytes([0xa0, 4, 0, 0xb2, 64, 0]),
        ])
        sequences = [header[2] for header, _ in received]
        self.assertEqual(sequences, [(sequences[0]+i) & 0xffff for i in range(4)])
        self.assertTrue(all(header[:2] == (0x80, 0x61) for header, _ in received))


class ControllerSlotTests(unittest.TestCase):
    def test_new_controller_waits_for_previous_notes_to_release(self):
        slot = RTPControllerSlot()
        order = []
        next_controller, next_peer = socket.socketpair()
        with next_controller, next_peer:
            previous, previous_peer = socket.socketpair()
            with previous, previous_peer:
                self.assertTrue(slot.claim(previous))
                previous_peer.settimeout(2)

                def finish_previous():
                    if previous_peer.recv(1) == b"":
                        order.append("note-off")
                        slot.release(previous)

                worker = threading.Thread(target=finish_previous, daemon=True)
                worker.start()
                self.assertTrue(slot.claim(next_controller))
                order.append("tablet")
                worker.join(timeout=2)
                slot.release(previous)
                self.assertIs(slot.current, next_controller)
                slot.release(next_controller)
                self.assertIsNone(slot.current)
        self.assertEqual(order, ["note-off", "tablet"])


if __name__ == "__main__":
    unittest.main()
