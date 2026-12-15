#!/usr/bin/env python3
"""Sinalização WebRTC e ponte RTP-MIDI opcionais para a rede local."""
import argparse, base64, hashlib, hmac, ipaddress, json, os, secrets, socket, ssl, struct, subprocess, threading, time
from collections import deque
from datetime import datetime, timezone
from html import escape
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from rtp_midi import RTPSender, midi_message

ROOT = Path(__file__).resolve().parent
CERT_DIR = ROOT / "certs"
CERT = CERT_DIR / "cifras-lan.crt"
KEY = CERT_DIR / "cifras-lan.key"
CERT_IP = CERT_DIR / "cifras-lan.ip"
HOST, PORT = "0.0.0.0", int(os.environ.get("CIFRAS_LAN_PORT", "8766"))
# Cada token representa uma sessão independente; nunca parear por ordem global.
sessions = {}
lock = threading.RLock()
ADVERTISE_IP = ""
EVENT_LOG = Path(os.environ.get("CIFRAS_LAN_LOG", ROOT / "runtime" / "sinalizacao-lan.jsonl"))
event_lock = threading.Lock()
rtp_target = None
rtp_lan_pairing = False
rtp_key = ""
rtp_pair_code = ""
rtp_pair_deadline = 0
rtp_pair_attempts = deque()
rtp_pair_lock = threading.Lock()

def log_event(message, *, event=None, **fields):
    print(f"[CIFRAS LAN] {message}", flush=True)
    if event:
        record = {"ts": datetime.now(timezone.utc).isoformat(), "event": event, **fields}
        try:
            EVENT_LOG.parent.mkdir(parents=True, exist_ok=True)
            with event_lock, EVENT_LOG.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
                stream.flush()
        except OSError as exc:
            print(f"[CIFRAS LAN] Falha ao gravar log persistente: {exc}", flush=True)

def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()

def ensure_certificate(ip):
    CERT_DIR.mkdir(exist_ok=True)
    if CERT.exists() and KEY.exists() and CERT_IP.exists() and CERT_IP.read_text().strip() == ip:
        return
    if not shutil_which("openssl"):
        raise RuntimeError("OpenSSL não encontrado. Instale o pacote openssl.")
    san = f"subjectAltName=IP:{ip},DNS:localhost,IP:127.0.0.1"
    subprocess.run([
        "openssl", "req", "-x509", "-newkey", "rsa:2048", "-sha256",
        "-nodes", "-keyout", str(KEY), "-out", str(CERT), "-days", "825",
        "-subj", "/CN=Cifras LAN local", "-addext", san
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    CERT_IP.write_text(ip + "\n", encoding="utf-8")

def shutil_which(name):
    from shutil import which
    return which(name)

def recv_exact(reader, count):
    data = b""
    while len(data) < count:
        part = reader.read(count - len(data))
        if not part:
            raise ConnectionError("WebSocket encerrado")
        data += part
    return data

def ws_send(sock, payload, opcode=1):
    data = payload if isinstance(payload, bytes) else payload.encode("utf-8")
    head = bytearray([0x80 | opcode])
    n = len(data)
    if n < 126: head.append(n)
    elif n < 65536: head.extend([126]); head.extend(struct.pack("!H", n))
    else: head.extend([127]); head.extend(struct.pack("!Q", n))
    sock.sendall(head + data)

class RTPControllerSlot:
    """Entrega a sessão ao novo controlador após soltar as notas do anterior."""

    def __init__(self):
        self.changed = threading.Condition()
        self.current = None

    def claim(self, connection):
        with self.changed:
            previous = self.current
            if previous is None:
                self.current = connection
                return True
        try:
            previous.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        with self.changed:
            if not self.changed.wait_for(lambda: self.current is not previous, timeout=4):
                return False
            if self.current is not None:
                return False
            self.current = connection
            return True

    def release(self, connection):
        with self.changed:
            if self.current is connection:
                self.current = None
                self.changed.notify_all()


rtp_slot = RTPControllerSlot()


class HTTPSController:
    idle_timeout = 24

    def __init__(self, client):
        self.id = secrets.token_urlsafe(18)
        self.client = client
        self.lock = threading.Lock()
        self.closed = False
        self.last_request = time.monotonic()
        self.timer = None
        self.sent_midi = False
        self.sender = RTPSender(*rtp_target, on_disconnect=self.shutdown)

    def connect(self):
        name = self.sender.connect()
        with self.lock:
            if self.closed:
                raise ConnectionError("Outro controlador assumiu a sessão RTP.")
            self.last_request = time.monotonic()
            self.schedule_expiration(self.idle_timeout)
        return name

    def schedule_expiration(self, interval):
        self.timer = threading.Timer(interval, self.expire)
        self.timer.daemon = True
        self.timer.start()

    def expire(self):
        with self.lock:
            if self.closed:
                return
            remaining = self.idle_timeout - (time.monotonic() - self.last_request)
            if remaining > 0:
                self.schedule_expiration(remaining)
                return
        self.shutdown()

    def send(self, messages):
        for message in messages:
            midi_message(message)
        with self.lock:
            if self.closed:
                raise ConnectionError("Sessão HTTPS encerrada. Conecte novamente.")
            self.last_request = time.monotonic()
            for message in messages:
                self.sender.send(message)
            if messages and not self.sent_midi:
                self.sent_midi = True
                print(f"[CIFRAS RTP] Primeiro evento MIDI de {self.client} encaminhado por HTTPS.", flush=True)

    def shutdown(self, _how=None):
        with self.lock:
            if self.closed:
                return
            self.closed = True
            if self.timer:
                self.timer.cancel()
            try:
                self.sender.close()
            finally:
                rtp_slot.release(self)


def read_rtp_frame(reader):
    first, second = recv_exact(reader, 2)
    size = second & 0x7f
    if not (first & 0x80 and second & 0x80) or size > 125:
        raise ValueError("Quadro WebSocket inválido para a ponte RTP.")
    mask = recv_exact(reader, 4)
    data = recv_exact(reader, size)
    return first & 0x0f, bytes(value ^ mask[index % 4] for index, value in enumerate(data))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *_): pass

    def upgrade_websocket(self):
        key = self.headers.get("Sec-WebSocket-Key")
        if not key or self.headers.get("Upgrade", "").lower() != "websocket":
            self.send_error(400, "WebSocket obrigatório")
            return False
        accept = base64.b64encode(hashlib.sha1((key+"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        self.send_response(101, "Switching Protocols")
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", accept)
        self.end_headers()
        return True

    def handle_rtp(self, token):
        self.close_connection = True
        if not rtp_target:
            self.send_error(404, "Ponte RTP desativada.")
            return
        if not self.upgrade_websocket():
            return
        sock = self.connection
        peer = self.client_address[0]
        client = "Android" if "Android" in self.headers.get("User-Agent", "") else "navegador"
        if token == "parear":
            origin = self.headers.get("Origin")
            if not self.can_pair_on_lan() or origin not in (
                "https://renansc.github.io", f"https://{ADVERTISE_IP}:{PORT}",
            ):
                ws_send(sock, json.dumps({
                    "type": "error",
                    "message": "Pareamento direto indisponível. Cole o convite completo da ponte no campo de endereço.",
                }))
                return
        elif not hmac.compare_digest(token.encode(), rtp_key.encode()):
            print(f"[CIFRAS RTP] Convite inválido recebido de {peer}.", flush=True)
            ws_send(sock, json.dumps({
                "type": "error",
                "message": "A ponte respondeu, mas o convite expirou ou está incorreto. Abra o link atual do controlador.",
            }))
            return
        print(f"[CIFRAS RTP] Controlador {client} de {peer} chegou à ponte. Negociando RTP.", flush=True)
        if not rtp_slot.claim(sock):
            ws_send(sock, json.dumps({
                "type": "error",
                "message": "A ponte ainda está liberando o controlador anterior. Toque em Conectar RTP novamente.",
            }))
            return
        sender = None

        def end_browser_session():
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

        try:
            sender = RTPSender(*rtp_target, on_disconnect=end_browser_session)
            name = sender.connect()
            ws_send(sock, json.dumps({"type": "ready", "name": name}))
            print(f"[CIFRAS RTP] Conectado à sessão {name} em {rtp_target[0]}:{rtp_target[1]}.", flush=True)
            delivered = False
            while True:
                opcode, data = read_rtp_frame(self.rfile)
                if opcode == 8:
                    ws_send(sock, data, opcode=8)
                    break
                if opcode == 9:
                    ws_send(sock, data, opcode=10)
                elif opcode == 2:
                    sender.send(list(data))
                    if not delivered:
                        print(f"[CIFRAS RTP] Primeiro evento MIDI de {client} encaminhado à sessão {name}.", flush=True)
                        delivered = True
                elif opcode != 10:
                    raise ValueError("A ponte aceita mensagens MIDI em quadros binários.")
        except (OSError, ValueError) as exc:
            try:
                ws_send(sock, json.dumps({"type": "error", "message": str(exc)}))
            except OSError:
                pass
        finally:
            try:
                if sender:
                    sender.close()
            finally:
                print(f"[CIFRAS RTP] Controlador {client} desconectado.", flush=True)
                rtp_slot.release(sock)

    def rtp_json(self, status, value):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def rtp_cookie_key(self):
        try:
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
        except CookieError:
            return ""
        return cookie["cifras_rtp"].value if "cifras_rtp" in cookie else ""

    def can_pair_on_lan(self):
        if not rtp_lan_pairing or self.headers.get("Host") != f"{ADVERTISE_IP}:{PORT}":
            return False
        try:
            address = ipaddress.IPv4Address(self.client_address[0])
        except ipaddress.AddressValueError:
            return False
        return address.is_private and not (address.is_multicast or address.is_unspecified)

    def paired_rtp_request(self):
        if self.headers.get("Origin") != f"https://{ADVERTISE_IP}:{PORT}":
            return False
        key = self.headers.get("X-Cifras-RTP-Key", "") or self.rtp_cookie_key()
        return bool(key) and hmac.compare_digest(key.encode(), rtp_key.encode())

    def show_rtp_pairing(self, status=200, message="", auto_connect=False):
        action = "/rtp/conexao?conectar=1&amp;local=1" if auto_connect else "/rtp/conexao"
        body = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Conectar Cifras por RTP</title><style>
body{{margin:24px auto;padding:0 18px;max-width:28rem;font:1rem system-ui;background:#101914;color:#f3f7f3}}
input,button{{font:inherit;padding:12px;border-radius:8px;border:1px solid #789480}}
input{{display:block;width:8em;margin:8px 0 14px}}
button{{background:#aee76a;color:#172415;font-weight:bold}}
</style></head><body><main><h1>Controlador RTP</h1>
<p>Use o código de seis dígitos exibido no notebook pela ponte do Cifras.</p>
<form method="post" action="{action}">
<label for="pin">Código de conexão</label>
<input id="pin" name="pin" type="text" inputmode="numeric" pattern="[0-9]{{6}}" maxlength="6" autocomplete="off" required>
<button type="submit">Abrir controlador</button></form>
<p role="status">{escape(message)}</p></main></body></html>""".encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def pair_rtp(self, auto_connect=False):
        if self.headers.get("Origin") != f"https://{ADVERTISE_IP}:{PORT}":
            self.close_connection = True
            self.show_rtp_pairing(403, "Abra a página de conexão diretamente neste navegador.", auto_connect)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 1 <= size <= 128:
                raise ValueError
            pin = parse_qs(recv_exact(self.rfile, size).decode()).get("pin", [""])[0]
        except (ValueError, OSError):
            self.close_connection = True
            self.show_rtp_pairing(400, "Informe os seis dígitos do código da ponte.", auto_connect)
            return
        with rtp_pair_lock:
            now = time.monotonic()
            while rtp_pair_attempts and now - rtp_pair_attempts[0] >= 60:
                rtp_pair_attempts.popleft()
            if now >= rtp_pair_deadline:
                status, message = 403, "O código expirou. Use o convite completo exibido pela ponte."
            elif len(rtp_pair_attempts) >= 8:
                status, message = 429, "Aguarde um minuto para tentar novamente."
            elif not hmac.compare_digest(pin.encode(), rtp_pair_code.encode()):
                rtp_pair_attempts.append(now)
                status, message = 403, "Código incorreto. Confira o número exibido no notebook."
            else:
                status, message = 200, ""
        if status != 200:
            self.show_rtp_pairing(status, message, auto_connect)
            return
        self.send_response(303)
        self.send_header("Location", "/rtp/conexao?conectar=1&local=1" if auto_connect else "/rtp/conexao")
        self.send_header("Cache-Control", "no-store")
        self.set_rtp_cookie()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def set_rtp_cookie(self):
        self.send_header("Set-Cookie", f"cifras_rtp={rtp_key}; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=2592000")

    def open_paired_controller(self, auto_connect=False):
        bridge = f"wss://{ADVERTISE_IP}:{PORT}/rtp/{rtp_key}"
        client = "Android" if "Android" in self.headers.get("User-Agent", "") else "navegador"
        print(f"[CIFRAS RTP] Página com convite aberta por {client} de {self.client_address[0]}.", flush=True)
        self.serve_controller(invite=bridge, auto_connect=auto_connect)

    def do_POST(self):
        request_url = urlsplit(self.path)
        if rtp_target and request_url.path == "/rtp/conexao":
            self.pair_rtp(auto_connect=parse_qs(request_url.query).get("conectar") == ["1"])
            return
        path = request_url.path.split("/")
        if not rtp_target or len(path) not in (3, 4) or path[1] != "rtp-http":
            self.close_connection = True
            self.send_error(404)
            return
        if not self.paired_rtp_request():
            self.close_connection = True
            self.rtp_json(403, {"message": "Abra o link completo do controlador no mesmo navegador para carregar o convite."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 2048:
                raise ValueError("Tamanho de mensagem fora do limite da ponte.")
            raw = recv_exact(self.rfile, size)
            if path[2:] == ["connect"]:
                if raw:
                    raise ValueError("Convite HTTPS com dados inesperados.")
                self.connect_rtp_https()
                return
            if len(path) != 4 or path[3] not in ("midi", "close"):
                raise ValueError("Ação HTTPS desconhecida.")
            with rtp_slot.changed:
                controller = rtp_slot.current
            if not isinstance(controller, HTTPSController) or not hmac.compare_digest(path[2].encode(), controller.id.encode()):
                self.rtp_json(409, {"message": "Sessão HTTPS encerrada. Toque em Conectar RTP novamente."})
                return
            if path[3] == "close":
                controller.shutdown()
            else:
                messages = json.loads(raw) if raw else []
                if not isinstance(messages, list) or len(messages) > 32:
                    raise ValueError("Lote de notas MIDI inválido.")
                controller.send(messages)
            self.rtp_json(200, {"type": "ok"})
        except ValueError as exc:
            self.close_connection = True
            self.rtp_json(400, {"message": str(exc)})
        except OSError as exc:
            self.close_connection = True
            self.rtp_json(503, {"message": str(exc)})

    def connect_rtp_https(self):
        client = "Android" if "Android" in self.headers.get("User-Agent", "") else "navegador"
        print(f"[CIFRAS RTP] Controlador {client} chegou por HTTPS. Negociando RTP.", flush=True)
        controller = HTTPSController(client)
        try:
            if not rtp_slot.claim(controller):
                raise ConnectionError("A ponte está liberando o controlador anterior. Toque em Conectar RTP novamente.")
            name = controller.connect()
            self.rtp_json(200, {"type": "ready", "name": name, "id": controller.id})
            print(f"[CIFRAS RTP] Conectado à sessão {name} por HTTPS.", flush=True)
        except OSError:
            controller.shutdown()
            raise

    def open_local_rtp_page(self):
        target = "/rtp/conexao?conectar=1&local=1"
        body = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Abrindo a ponte RTP</title><meta name="viewport" content="width=device-width, initial-scale=1">
</head><body><p>Abrindo a ponte RTP…</p>
<a href="/rtp/conexao?conectar=1&amp;local=1">Abrir controlador</a>
<script>location.replace("{target}")</script></body></html>""".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_controller(self, invite=None, auto_connect=False):
        try:
            body = (ROOT.parent / "cifras.html").read_bytes()
        except OSError:
            self.send_error(404, "Gere cifras.html antes de abrir o controlador.")
            return
        if invite:
            paired = f'<base href="/"><meta name="cifras-rtp-invite" content="{escape(invite, quote=True)}">'.encode()
            if auto_connect:
                paired += b'<meta name="cifras-rtp-autoconnect" content="1">'
            if b"<head>" not in body:
                self.send_error(500, "Gere uma versão atual do Cifras para abrir o convite.")
                return
            body = body.replace(b"<head>", b"<head>" + paired, 1)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        if invite:
            self.set_rtp_cookie()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        request_url = urlsplit(self.path)
        if rtp_target and request_url.path == "/rtp/conexao":
            query = parse_qs(request_url.query)
            auto_connect = query.get("conectar") == ["1"]
            if hmac.compare_digest(self.rtp_cookie_key().encode(), rtp_key.encode()) or self.can_pair_on_lan():
                self.open_paired_controller(auto_connect=auto_connect)
            elif auto_connect and query.get("local") != ["1"]:
                self.open_local_rtp_page()
            else:
                self.show_rtp_pairing(auto_connect=auto_connect)
            return
        if rtp_target and request_url.path.startswith("/controlador/"):
            token = request_url.path.split("/", 2)[2]
            if not hmac.compare_digest(token.encode(), rtp_key.encode()):
                self.send_error(403, "Convite expirado. Abra o link atual do controlador.")
                return
            self.open_paired_controller(auto_connect=parse_qs(request_url.query).get("conectar") == ["1"])
            return
        if request_url.path.startswith("/rtp/"):
            self.handle_rtp(request_url.path.split("/", 2)[2])
            return
        if rtp_target and request_url.path == "/cifras.html":
            self.serve_controller()
            return
        if self.path == "/health":
            body = json.dumps({"service":"cifras-lan","status":"ok","ip":ADVERTISE_IP,"port":PORT}).encode()
            self.send_response(200); self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
            return
        if not self.path.startswith("/signal/"):
            body = ("NanotechSoft Cifras — sinalização WebRTC local\n"
                    "Serviço ativo. No Cifras, informe somente wss://%s:%d no campo do serviço local.\n"
                    "Este serviço encaminha somente a negociação; áudio/MIDI segue direto entre os aparelhos.") % (ADVERTISE_IP, PORT)
            body = body.encode()
            self.send_response(200); self.send_header("Content-Type","text/plain; charset=utf-8")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
            return
        request_url = urlsplit(self.path)
        token = request_url.path.split("/",2)[2]
        client_id = parse_qs(request_url.query).get("client", [""])[0][:100]
        if len(token) < 16 or len(token) > 100:
            self.send_error(400, "Token inválido"); return
        if not self.upgrade_websocket():
            return
        sock = self.connection
        with lock:
            session = sessions.setdefault(token, {"sockets": [], "client_ids": {}})
            session.setdefault("client_ids", {})
            # Descarta sockets já encerrados e evita um terceiro aparelho no mesmo convite.
            session["sockets"] = [item for item in session["sockets"] if item.fileno() >= 0]
            if client_id:
                replaced = [item for item in session["sockets"] if session["client_ids"].get(item) == client_id]
                for previous in replaced:
                    session["sockets"].remove(previous)
                    session["client_ids"].pop(previous, None)
                    try: previous.close()
                    except OSError: pass
            if len(session["sockets"]) >= 2:
                ws_send(sock, json.dumps({"type":"error","message":"A sessão já está conectada em dois aparelhos."}))
                sock.close()
                log_event(f"[sessão {token[:8]}] Conexão recusada: sessão cheia.", event="connect_rejected", session=token[:8])
                return
            if sock not in session["sockets"] and len(session["sockets"]) < 2:
                session["sockets"].append(sock)
                session["client_ids"][sock] = client_id
            current = list(session["sockets"])
            role = "A" if len(current) == 1 else "B"
            paired = current[0] if len(current) == 2 and current[1] is sock else (current[1] if len(current) == 2 else None)
        log_event(f"[sessão {token[:8]}] WebSocket conectado como aparelho {len(current)}/2 ({role}).",
                  event="connect", session=token[:8], role=role, connected=len(current))
        for peer in current:
            try: ws_send(peer, json.dumps({"type":"ready","count":len(current),"session":token[:8]}))
            except OSError as exc: log_event(f"[sessão {token[:8]}] Falha ao notificar aparelho: {exc}")
        try:
            while True:
                first, second = recv_exact(self.rfile,2)
                opcode, masked, length = first & 0x0f, second & 0x80, second & 0x7f
                if length == 126: length = struct.unpack("!H",recv_exact(self.rfile,2))[0]
                elif length == 127: length = struct.unpack("!Q",recv_exact(self.rfile,8))[0]
                mask = recv_exact(self.rfile,4) if masked else b""
                payload = recv_exact(self.rfile,length)
                if masked: payload = bytes(b ^ mask[i%4] for i,b in enumerate(payload))
                if opcode == 8: break
                if opcode == 9:
                    ws_send(sock,payload,10); continue
                if opcode not in (1,2): continue
                message_id = None
                with lock:
                    session = sessions.get(token, {"sockets": [], "client_ids": {}})
                    recipients = [peer for peer in session["sockets"] if peer is not sock and peer.fileno() >= 0]
                message_type = "binária"
                if opcode == 1:
                    try:
                        message = json.loads(payload.decode("utf-8"))
                        message_type = message.get("type", "mensagem")
                        message_id = message.get("id")
                    except Exception:
                        message_type = "mensagem não JSON"
                log_event(f"[sessão {token[:8]}] RX {message_type}: {len(payload)} bytes.",
                          event="rx", session=token[:8], message_type=message_type,
                          bytes=len(payload), recipients=len(recipients), message_id=message_id)
                delivered = 0
                for peer in recipients:
                    try:
                        ws_send(peer, payload, opcode)
                        delivered += 1
                        log_event(f"[sessão {token[:8]}] TX {message_type} entregue.",
                                  event="tx", session=token[:8], message_type=message_type,
                                  bytes=len(payload), delivered=True, message_id=message_id)
                    except OSError as exc:
                        log_event(f"[sessão {token[:8]}] ERRO encaminhando {message_type}: {exc}")
                        log_event(f"[sessão {token[:8]}] TX {message_type} falhou.",
                                  event="tx", session=token[:8], message_type=message_type,
                                  bytes=len(payload), delivered=False, error=str(exc), message_id=message_id)
                log_event(f"[sessão {token[:8]}] TX confirmado para {delivered}/{len(recipients)} aparelho(s).",
                          event="delivery", session=token[:8], message_type=message_type,
                          delivered=delivered, attempted=len(recipients), message_id=message_id)
                if opcode == 1:
                    ws_send(sock, json.dumps({"type":"relayed","message_type":message_type,"recipients":delivered,"bytes":len(payload),"session":token[:8]}))
                    log_event(f"[sessão {token[:8]}] ACK relayed enviado ao remetente ({delivered} destinatário(s)).",
                              event="ack", session=token[:8], message_type=message_type,
                              recipients=delivered, message_id=message_id)
        except (ConnectionError, OSError, ssl.SSLError) as exc:
            log_event(f"WebSocket encerrado: {exc}", event="socket_error", session=token[:8], error=str(exc))
        finally:
            with lock:
                session = sessions.get(token)
                if session:
                    session["sockets"] = [peer for peer in session["sockets"] if peer is not sock and peer.fileno() >= 0]
                    session.get("client_ids", {}).pop(sock, None)
                    remaining = len(session["sockets"])
                    if not session["sockets"]:
                        sessions.pop(token, None)
                else:
                    remaining = 0
            log_event(f"[sessão {token[:8]}] WebSocket desconectado; aparelhos restantes: {remaining}.",
                      event="disconnect", session=token[:8], remaining=remaining)
            try: sock.close()
            except OSError: pass

def main():
    global ADVERTISE_IP, PORT, rtp_target, rtp_key, rtp_pair_code, rtp_pair_deadline, rtp_lan_pairing
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtp-host", help="IPv4 da sessão rtpMIDI. Use 127.0.0.1 se ela rodar neste computador.")
    parser.add_argument("--rtp-port", type=int, default=5004, help="Porta de controle da sessão rtpMIDI.")
    parser.add_argument("--pareamento-lan", action="store_true", help="Autoriza dispositivos na rede local pelo link, sem código.")
    args = parser.parse_args()
    if args.pareamento_lan and not args.rtp_host:
        parser.error("--pareamento-lan requer uma sessão RTP de destino.")
    if args.rtp_host:
        try:
            target = ipaddress.IPv4Address(args.rtp_host)
        except ipaddress.AddressValueError:
            parser.error("Informe o IPv4 local da sessão RTP.")
        if not (target.is_loopback or target.is_private) or target.is_multicast or target.is_unspecified:
            parser.error("A ponte só aceita um destino RTP local.")
        if not 1 <= args.rtp_port <= 65534:
            parser.error("A porta de controle RTP deve estar entre 1 e 65534.")
        rtp_target = (str(target), args.rtp_port)
        if "CIFRAS_LAN_PORT" not in os.environ:
            PORT = 5004
        rtp_key = os.environ.get("CIFRAS_RTP_KEY") or secrets.token_urlsafe(24)
        rtp_pair_code = f"{secrets.randbelow(1_000_000):06d}"
        rtp_pair_deadline = time.monotonic() + 1800
        if len(rtp_key) < 24 or not rtp_key.isascii() or not all(c.isalnum() or c in "-_" for c in rtp_key):
            parser.error("CIFRAS_RTP_KEY deve usar pelo menos 24 letras, números, hífens ou sublinhados.")
    ip = os.environ.get("CIFRAS_LAN_ADVERTISE_IP", "").strip() or lan_ip()
    ADVERTISE_IP = ip
    if args.pareamento_lan:
        try:
            advertised = ipaddress.IPv4Address(ip)
        except ipaddress.AddressValueError:
            parser.error("--pareamento-lan requer um IPv4 local.")
        if not advertised.is_private or advertised.is_multicast or advertised.is_unspecified:
            parser.error("--pareamento-lan requer um IPv4 local.")
        rtp_lan_pairing = True
    if ip == "127.0.0.1":
        raise RuntimeError("Não foi possível identificar o IP da rede local. Conecte o computador ao Wi-Fi ou à LAN e tente novamente.")
    ensure_certificate(ip)
    server = ThreadingHTTPServer((HOST,PORT),Handler)
    server.daemon_threads = True
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(str(CERT),str(KEY))
    server.socket = ctx.wrap_socket(server.socket,server_side=True)
    print("\n=== CIFRAS — SINALIZAÇÃO LAN ===")
    print(f"Endereço local: https://{ip}:{PORT}/")
    print(f"URL de sinalização: wss://{ip}:{PORT}/signal/SEU_TOKEN")
    print("Primeiro acesso: abra o endereço HTTPS em cada aparelho e aceite/conclua a confiança do certificado local.")
    if rtp_target:
        print(f"Sessão RTP de destino: {rtp_target[0]}:{rtp_target[1]}")
        bridge = f"wss://{ip}:{PORT}/rtp/{rtp_key}"
        print(f"Endereço da ponte RTP para colar no Cifras: {bridge}")
        print(f"Link do controlador para o tablet: https://{ip}:{PORT}/controlador/{rtp_key}")
        print(f"Atalho para o tablet: https://{ip}:{PORT}/rtp/conexao")
        if rtp_lan_pairing:
            print("Pareamento por link ativado para a rede local.")
        else:
            print(f"Código de conexão válido por 30 minutos: {rtp_pair_code}")
    print("Mantenha este terminal aberto durante a conexão. Ctrl+C encerra o serviço.", flush=True)
    server.serve_forever()

if __name__ == "__main__":
    main()
