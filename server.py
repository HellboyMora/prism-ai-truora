"""Servidor local de PRISM. No sirve el código fuente, los datos ni las claves."""
import argparse
import base64
import hmac
import json
import mimetypes
import os
import webbrowser
import secrets
import re
import time
from collections import deque
from http.cookies import SimpleCookie
from threading import Lock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from execution.prism_flow import Store, analyze, decide, route, simulate, validate_comment
from execution.prism_engine import dataset

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
REVIEWS = deque()
ATTEMPTS = deque()
SIGNING = secrets.token_bytes(32)


def ticket(expiry):
    return expiry + "." + hmac.digest(SIGNING, expiry.encode(), "sha256").hex()


def admitted(value):
    expiry = value.partition(".")[0]
    return bool(re.fullmatch("[0-9]{10}", expiry) and int(expiry)>time.time()
                and hmac.compare_digest(ticket(expiry).encode(), value.encode()))
LIMIT_LOCK = Lock()


def reserve_review(session):
    """Límite de la instancia local, sin persistir cookies ni textos."""
    now = time.monotonic()
    with LIMIT_LOCK:
        while REVIEWS and REVIEWS[0][0] <= now - 86400:
            REVIEWS.popleft()
        if len(REVIEWS) >= 20 or sum(who == session for _, who in REVIEWS) >= 5:
            return False
        REVIEWS.append((now, session))
        return True


def load_config():
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text("utf-8-sig").splitlines():
            k, sep, v = line.partition("=")
            if sep and k.strip().isidentifier():
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


class Handler(BaseHTTPRequestHandler):
    def live_resolution(self, resolve, external):
        # Un solo POST. Cada línea es un hito del flujo o el resultado final.
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-transform")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Connection", "close")
        if self.new_cookie:
            secure = "; Secure" if os.getenv("PRISM_DEMO_PASSWORD") else ""
            self.send_header("Set-Cookie", f"prism_session={self.sid}; HttpOnly; SameSite=Strict; Path=/; Max-Age=604800{secure}")
        self.end_headers()
        self.close_connection = True
        def emit(**event):
            self.wfile.write((json.dumps(event) + "\n").encode())
            self.wfile.flush()
        try:
            result = resolve(self.sid, external=external, progress=lambda stage: emit(stage=stage))
            emit(result=result)
        except (BrokenPipeError, ConnectionResetError):
            return
        except (ValueError, RuntimeError) as exc:
            emit(error=str(exc))
        except Exception:
            emit(error="Se interrumpió el análisis. Comprueba las propuestas guardadas antes de repetirlo.")

    def reply(self, status, data, content="application/json; charset=utf-8"):
        body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Type", content)
        self.send_header("Cache-Control", "no-store")
        if getattr(self, "new_cookie", False):
            secure = "; Secure" if os.getenv("PRISM_DEMO_PASSWORD") else ""
            self.send_header("Set-Cookie", f"prism_session={self.sid}; HttpOnly; SameSite=Strict; Path=/; Max-Age=604800{secure}")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.serve(False)

    def do_POST(self):
        self.serve(True)

    def serve(self, post):
        path = urlsplit(self.path).path
        try:
            password = os.getenv("PRISM_DEMO_PASSWORD")
            access = SimpleCookie(self.headers.get("Cookie", "")).get("prism_access")
            if password and path == "/api/login" and post:
                length=int(self.headers.get("Content-Length",0))
                if not 0<length<=1024 or self.headers.get_content_type()!="application/json":
                    return self.reply(400, {})
                code=json.loads(self.rfile.read(length))
                if not isinstance(code,str):
                    return self.reply(400,{})
                with LIMIT_LOCK:
                    now=time.monotonic()
                    while ATTEMPTS and ATTEMPTS[0]<now-60:
                        ATTEMPTS.popleft()
                    if len(ATTEMPTS)>=10:
                        return self.reply(429,{"error":"Espera un minuto y vuelve a intentar."})
                    if not hmac.compare_digest(code.encode(),password.encode()):
                        ATTEMPTS.append(now)
                        return self.reply(401,{"error":"Código incorrecto. Revisa el mensaje de invitación."})
                self.send_response(204)
                existing=SimpleCookie(self.headers.get("Cookie","")).get("prism_session")
                session_id=existing.value if existing and re.fullmatch("[0-9a-f]{48}",existing.value) else secrets.token_hex(24)
                self.send_header("Set-Cookie",f"prism_session={session_id}; Secure; HttpOnly; SameSite=Strict; Path=/; Max-Age=604800")
                self.send_header("Set-Cookie","prism_access="+ticket(str(int(time.time())+14400))+"; Secure; HttpOnly; SameSite=Strict; Path=/; Max-Age=14400")
                self.send_header("Cache-Control","no-store")
                self.end_headers()
                return
            if password and (post or path.startswith("/api/")) and not (post and path == "/api/internal/analyze") and not (access and admitted(access.value)):
                expected = b"Basic " + base64.b64encode(("prism:" + password).encode())
                if not hmac.compare_digest(self.headers.get("Authorization","").encode(), expected):
                    self.send_response(401)
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    return
            cookie = SimpleCookie(self.headers.get("Cookie", "")).get("prism_session")
            self.new_cookie = not cookie or not re.fullmatch("[a-f0-9]{48}", cookie.value)
            self.sid = secrets.token_hex(24) if self.new_cookie else cookie.value
            if not path.startswith("/api/") and not post:
                filename = (DIST / ("index.html" if path == "/" else path.lstrip("/"))).resolve()
                if filename.is_relative_to(DIST) and filename.is_file():
                    mime = mimetypes.guess_type(filename.name)[0] or "application/octet-stream"
                    if filename.suffix == ".js":
                        mime = "text/javascript"
                    return self.reply(200, filename.read_bytes(), mime)
            elif not post and path == "/api/sample":
                return self.reply(200, {**dataset(), "store": Store().mode,
                    "flow": "n8n" if os.getenv("PRISM_N8N_URL") else "Python",
                    "external": bool(os.getenv("GEMINI_API_KEY") and os.getenv("PRISM_GEMINI_MODEL"))})
            elif not post and path == "/api/history":
                from execution.prism_flow import proposals
                history = proposals(Store(),self.sid)
                for row in history:
                    row["inputs"].pop("session", None)
                return self.reply(200, history)
            elif post:
                if self.headers.get_content_type() != "application/json":
                    return self.reply(415, {"error": "Se requiere JSON."})
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= (65536 if path=="/api/comments" else 8192):
                    return self.reply(413, {"error": "Tamaño de solicitud no válido."})
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    raise ValueError("El cuerpo debe ser un objeto.")
                if path == "/api/internal/analyze":
                    secret = os.getenv("PRISM_N8N_TOKEN", "")
                    token = self.headers.get("X-Prism-Token", "")
                    if not secret or not hmac.compare_digest(secret.encode(), token.encode()):
                        return self.reply(403, {"error": "Credencial inválida."})
                    return self.reply(200, analyze(body))
                if path == "/api/comments":
                    from execution.prism_comments import classify_csv
                    return self.reply(200, classify_csv(body.get("csv")))
                if path == "/api/resolve":
                    from execution.prism_flow import resolve_case
                    use_gemini = bool(os.getenv("GEMINI_API_KEY")) and reserve_review(self.sid)
                    if body.get("stream") is True:
                        return self.live_resolution(resolve_case, use_gemini)
                    return self.reply(200,resolve_case(self.sid,external=use_gemini))
                if path == "/api/follow":
                    from execution.prism_flow import follow
                    return self.reply(200,follow(body,self.sid))
                if path == "/api/recommend":
                    from execution.prism_flow import recommendation, ceiling
                    simulate(body)
                    ceiling(body)
                    if not reserve_review(self.sid):
                        return self.reply(429,{"error":"Cuota de IA agotada. Puedes decidir con la simulación."})
                    return self.reply(200,recommendation(body))
                if path == "/api/decision":
                    return self.reply(200, decide(body, session=self.sid))
                if path == "/api/analyze" and body.get("guided") is not True:
                    validate_comment(body)
                    if body.get("compareGemini") is True and not reserve_review(self.sid):
                        return self.reply(429, {"error": "Límite de consultas a Gemini alcanzado. Desmarca la segunda opinión para continuar en modo local."})
                action = {"/api/analyze": route, "/api/simulate": simulate}.get(path)
                if action:
                    return self.reply(200, action(body))
            self.reply(404, {"error": "Ruta no encontrada."})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (json.JSONDecodeError, UnicodeError):
            self.reply(400, {"error": "JSON inválido."})
        except ValueError as exc:
            self.reply(400, {"error": str(exc)})
        except RuntimeError as exc:
            self.reply(503, {"error": str(exc)})
        except Exception:
            self.reply(500, {"error": "Error al procesar el caso. Revisa el servidor."})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hosted", action="store_true")
    parser.add_argument("--port", type=int, default=8743)
    parser.add_argument("--open", action="store_true", help="Abre la aplicación en el navegador.")
    parser.add_argument("--offline", action="store_true", help="Fuerza SQLite, Python e IA local.")
    args = parser.parse_args()
    if args.hosted:
        if args.offline or len(os.getenv("PRISM_DEMO_PASSWORD","")) < 20 or not all(
                os.getenv(k) for k in ("SUPABASE_URL","SUPABASE_SECRET_KEY","PRISM_N8N_TOKEN",
                                      "PRISM_N8N_URL","GEMINI_API_KEY","PRISM_GEMINI_MODEL")):
            raise SystemExit("Faltan credenciales para la demo protegida.")
        args.port=int(os.environ.get("PORT", "8080"))
    elif args.offline:
        for name in ("SUPABASE_URL", "SUPABASE_SECRET_KEY", "PRISM_N8N_TOKEN", "PRISM_N8N_URL",
                     "GEMINI_API_KEY", "PRISM_GEMINI_MODEL"):
            os.environ.pop(name, None)
    else:
        load_config()
    if not (DIST / "index.html").exists():
        raise SystemExit("Falta la interfaz. Ejecuta iniciar.ps1 para compilar.")
    with ThreadingHTTPServer(("0.0.0.0" if args.hosted else "127.0.0.1", args.port), Handler) as server:
        print(f"PRISM AI en http://127.0.0.1:{args.port} · {Store().mode}", flush=True)
        if args.open:
            webbrowser.open(f"http://127.0.0.1:{args.port}")
        server.serve_forever()

