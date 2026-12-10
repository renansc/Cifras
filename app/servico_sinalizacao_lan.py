#!/usr/bin/env python3
"""Sinalização WebRTC local para NanotechSoft-Cifras. Somente LAN; sem relay de mídia."""
import base64, hashlib, json, os, socket, ssl, struct, subprocess, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CERT_DIR = ROOT / "certs"
CERT = CERT_DIR / "cifras-lan.crt"
KEY = CERT_DIR / "cifras-lan.key"
CERT_IP = CERT_DIR / "cifras-lan.ip"
HOST, PORT = "0.0.0.0", int(os.environ.get("CIFRAS_LAN_PORT", "8766"))
peer_map = {}
waiting_socket = None
lock = threading.RLock()
ADVERTISE_IP = ""

def log_event(message):
    print(f"[CIFRAS LAN] {message}", flush=True)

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

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *_): pass

    def do_GET(self):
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
        token = self.path.split("/",2)[2].split("?",1)[0]
        if len(token) < 16 or len(token) > 100:
            self.send_error(400, "Token inválido"); return
        key = self.headers.get("Sec-WebSocket-Key")
        if not key or self.headers.get("Upgrade","").lower() != "websocket":
            self.send_error(400, "WebSocket obrigatório"); return
        accept = base64.b64encode(hashlib.sha1((key+"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        self.send_response(101, "Switching Protocols")
        self.send_header("Upgrade","websocket"); self.send_header("Connection","Upgrade")
        self.send_header("Sec-WebSocket-Accept",accept); self.end_headers()
        sock = self.connection
        global waiting_socket
        with lock:
            if waiting_socket is None:
                waiting_socket = sock
                peer_map[sock] = None
                current = [sock]
            else:
                first = waiting_socket
                waiting_socket = None
                peer_map[first] = sock
                peer_map[sock] = first
                current = [first, sock]
        log_event(f"WebSocket conectado; par sequencial: {len(current)}/2.")
        for peer in current:
            try: ws_send(peer, json.dumps({"type":"ready","count":len(current)}))
            except OSError as exc: log_event(f"Falha ao notificar aparelho conectado: {exc}")
        try:
            while True:
                first, second = recv_exact(self.rfile,2)
                opcode, masked, length = second & 0x0f, second & 0x80, second & 0x7f
                if length == 126: length = struct.unpack("!H",recv_exact(self.rfile,2))[0]
                elif length == 127: length = struct.unpack("!Q",recv_exact(self.rfile,8))[0]
                mask = recv_exact(self.rfile,4) if masked else b""
                payload = recv_exact(self.rfile,length)
                if masked: payload = bytes(b ^ mask[i%4] for i,b in enumerate(payload))
                if opcode == 8: break
                if opcode == 9:
                    ws_send(sock,payload,10); continue
                if opcode not in (1,2): continue
                with lock:
                    paired = peer_map.get(sock)
                    recipients = [paired] if paired is not None else []
                for peer in recipients:
                    try: ws_send(peer,payload,opcode)
                    except OSError as exc: log_event(f"Falha ao encaminhar mensagem: {exc}")
                if opcode == 1:
                    try:
                        message = json.loads(payload.decode("utf-8"))
                        message_type = message.get("type", "mensagem")
                    except Exception:
                        message_type = "mensagem não JSON"
                    log_event(f"Mensagem recebida ({message_type}); encaminhada para {len(recipients)} outro(s) aparelho(s).")
                    ws_send(sock, json.dumps({"type":"relayed","message_type":message_type,"recipients":len(recipients)}))
        except (ConnectionError, OSError, ssl.SSLError) as exc:
            log_event(f"WebSocket encerrado: {exc}")
        finally:
            global waiting_socket
            with lock:
                paired = peer_map.pop(sock, None)
                if waiting_socket is sock:
                    waiting_socket = None
                if paired is not None:
                    peer_map.pop(paired, None)
                    if paired.fileno() >= 0:
                        peer_map[paired] = None
                        waiting_socket = paired
                        remaining = 1
                    else:
                        remaining = 0
                else:
                    remaining = 0
            log_event(f"WebSocket desconectado; aparelhos restantes no par: {remaining}.")
            try: sock.close()
            except OSError: pass

def main():
    global ADVERTISE_IP
    ip = os.environ.get("CIFRAS_LAN_ADVERTISE_IP", "").strip() or lan_ip()
    ADVERTISE_IP = ip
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
    print("Mantenha este terminal aberto durante a conexão. Ctrl+C encerra o serviço.")
    server.serve_forever()

if __name__ == "__main__":
    main()
