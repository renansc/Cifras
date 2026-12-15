
import http.client
import json
import pathlib
import socket
import sys
import threading
import time
from collections import deque
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "app"))
from rtp_midi import EXCHANGE, RTP, SIGNATURE, SYNC, RTPSender, midi_message
import servico_sinalizacao_lan as bridge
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


class InvitePageTests(unittest.TestCase):
    def test_invite_is_served_in_html_without_redirect(self):
        key = "convite-de-teste-para-a-ponte"
        with bridge.ThreadingHTTPServer(("127.0.0.1", 0), bridge.Handler) as server:
            port = server.server_address[1]
            with patch.multiple(bridge, rtp_target=("127.0.0.1", 5004), rtp_key=key,
                                ADVERTISE_IP="127.0.0.1", PORT=port):
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                connection = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
                try:
                    connection.request("GET", "/controlador/" + key)
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.getheader("Referrer-Policy"), "no-referrer")
                    self.assertEqual(response.getheader("Cache-Control"), "no-store")
                    self.assertIsNone(response.getheader("Location"))
                    expected = f'<meta name="cifras-rtp-invite" content="wss://127.0.0.1:{port}/rtp/{key}">'
                    self.assertIn(expected.encode(), response.read())
                    connection.request("GET", "/controlador/convite-incorreto")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 403)
                    self.assertNotIn(key.encode(), response.read())
                finally:
                    connection.close()
                    server.shutdown()
                    worker.join(timeout=3)


class DirectPairingTests(unittest.TestCase):
    def test_only_pair_on_lan_from_cifras(self):
        public = "https://renansc.github.io"
        host = "192.168.200.10:8765"
        for enabled, origin, peer, requested_host, allowed in [
            (True, public, "192.168.200.20", host, True),
            (True, "https://"+host, "192.168.200.20", host, True),
            (False, public, "192.168.200.20", host, False),
            (True, "https://outro.test", "192.168.200.20", host, False),
            (True, public, "8.8.8.8", host, False),
            (True, public, "192.168.200.20", "outro.test", False),
        ]:
            with self.subTest(enabled=enabled, origin=origin, peer=peer, host=requested_host):
                handler = object.__new__(bridge.Handler)
                handler.headers = {"Origin": origin, "Host": requested_host}
                handler.client_address = (peer, 12345)
                handler.connection = object()
                with patch.multiple(bridge, rtp_target=("127.0.0.1", 5004), PORT=8765,
                                    ADVERTISE_IP="192.168.200.10", rtp_lan_pairing=enabled), \
                     patch.object(handler, "upgrade_websocket", return_value=True), \
                     patch.object(bridge.rtp_slot, "claim", return_value=False) as claim, \
                     patch.object(bridge, "ws_send"):
                    handler.handle_rtp("parear")
                    self.assertEqual(claim.called, allowed)


class HTTPSControllerTests(unittest.TestCase):
    def test_short_link_pairs_and_sends_notes_over_https(self):
        events = []

        class Sender:
            def __init__(self, *_args, **_kwargs):
                pass

            def connect(self):
                return "Renan-Note"

            def send(self, data):
                events.append(data)

            def close(self):
                events.append("close")

        key = "chave-forte-da-ponte-de-teste"
        with bridge.ThreadingHTTPServer(("127.0.0.1", 0), bridge.Handler) as server:
            port = server.server_address[1]
            with patch.multiple(
                bridge, rtp_target=("127.0.0.1", 5004), rtp_key=key, rtp_pair_code="432107",
                rtp_pair_deadline=time.monotonic()+60, rtp_pair_attempts=deque(),
                ADVERTISE_IP="127.0.0.1", PORT=port, RTPSender=Sender,
                rtp_slot=RTPControllerSlot(),
            ):
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                try:
                    origin = f"https://127.0.0.1:{port}"

                    def request(method, path, body=None, headers=None):
                        with_client = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
                        try:
                            with_client.request(method, path, body, headers or {})
                            response = with_client.getresponse()
                            return response.status, dict(response.getheaders()), response.read()
                        finally:
                            with_client.close()

                    base = {"Origin": origin}
                    status, _headers, body = request("GET", "/rtp/conexao")
                    self.assertEqual(status, 200)
                    self.assertIn(b'name="pin"', body)
                    self.assertNotIn(key.encode(), body)
                    status, headers, body = request("GET", "/rtp/conexao?conectar=1")
                    self.assertEqual(status, 200)
                    self.assertIn(b'/rtp/conexao?conectar=1&local=1', body)
                    self.assertEqual(headers["X-Frame-Options"], "DENY")
                    self.assertNotIn(key.encode(), body)
                    status, _headers, body = request("GET", "/rtp/conexao?conectar=1&local=1")
                    self.assertEqual(status, 200)
                    self.assertIn(b'name="pin"', body)
                    self.assertNotIn(key.encode(), body)
                    self.assertEqual(request("POST", "/rtp-http/connect", headers=base)[0], 403)
                    self.assertEqual(request("POST", "/rtp/conexao", "pin=000000", base)[0], 403)
                    status, headers, _body = request("POST", "/rtp/conexao", "pin=432107", base)
                    self.assertEqual(status, 303)
                    self.assertEqual(headers["Location"], "/rtp/conexao")
                    self.assertIn("HttpOnly", headers["Set-Cookie"])
                    authorized = base | {"Cookie": headers["Set-Cookie"].split(";", 1)[0]}
                    status, _headers, body = request("GET", "/rtp/conexao", headers=authorized)
                    self.assertEqual(status, 200)
                    self.assertIn(b'cifras-rtp-invite', body)
                    self.assertFalse(b'<meta name="cifras-rtp-autoconnect"' in body)
                    status, headers, body = request("GET", "/rtp/conexao?conectar=1&local=1", headers=authorized)
                    self.assertEqual(status, 200)
                    self.assertTrue(b'<meta name="cifras-rtp-autoconnect" content="1">' in body)
                    self.assertIn("Max-Age=2592000", headers["Set-Cookie"])
                    self.assertEqual(request("POST", "/rtp-http/connect", headers=authorized | {"Origin": "https://outro.test"})[0], 403)
                    status, _headers, body = request("POST", "/rtp-http/connect", headers=authorized)
                    self.assertEqual(status, 200)
                    ready = json.loads(body)
                    self.assertEqual(ready["name"], "Renan-Note")
                    endpoint = f"/rtp-http/{ready['id']}"
                    notes = [[0x90, 60, 100], [0x80, 60, 0]]
                    self.assertEqual(request("POST", endpoint+"/midi", json.dumps(notes), authorized)[0], 200)
                    self.assertEqual(request("POST", endpoint+"/close", headers=authorized)[0], 200)
                    self.assertEqual(events, notes+["close"])
                    self.assertEqual(request("POST", endpoint+"/midi", "[]", authorized)[0], 409)
                    with patch.object(bridge, "rtp_lan_pairing", True):
                        status, headers, body = request("GET", "/rtp/conexao?conectar=1")
                        self.assertEqual(status, 200)
                        self.assertTrue(b'<meta name="cifras-rtp-autoconnect" content="1">' in body)
                        self.assertIn("cifras_rtp=", headers["Set-Cookie"])
                        status, _headers, body = request("GET", "/rtp/conexao", headers={"Host": "externo.test"})
                        self.assertEqual(status, 200)
                        self.assertTrue(b'name="pin"' in body)
                        self.assertFalse(key.encode() in body)

                finally:
                    server.shutdown()
                    worker.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
