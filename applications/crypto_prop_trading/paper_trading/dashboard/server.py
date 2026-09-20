# -*- coding: utf-8 -*-
r"""Paper-test monitoring dashboard: read-only HTTP server.  Standard library only.

Binds to 127.0.0.1 only.  Tailnet access is provided by `tailscale serve` (tailnet-only HTTPS,
never Funnel), see register_dashboard.ps1.  Every endpoint is GET/HEAD, request bodies are refused,
no input reaches the filesystem except a run name that must match an existing directory containing
state.json, and nothing is ever written except the (rotated) request log.

  python server.py --port 8766 --hosts kamolpeen.tail47daa1.ts.net --allow-logins "user@github"

Access control: the Host header must be a loopback name or one of --hosts, and when --allow-logins is
set EVERY request (except /healthz) must carry a Tailscale-User-Login in that list. `tailscale serve`
sets that header itself; there is deliberately no "local request" exemption, because the Host header is
chosen by the client and would let any tailnet peer skip the check.
Optional environment: DASH_ALLOW_LOGINS, DASH_EXTRA_HOSTS (same meaning as the two flags).
"""
import os
import sys
import json
import time
import argparse
import datetime as dt
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dash_data  # noqa: E402

STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/static/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/static/style.css": ("style.css", "text/css; charset=utf-8"),
}
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
SEC_HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Cache-Control": "no-store",
}
ALLOW_LOGINS = {x.strip().lower() for x in os.environ.get("DASH_ALLOW_LOGINS", "").split(",") if x.strip()}
EXTRA_HOSTS = {x.strip().lower() for x in os.environ.get("DASH_EXTRA_HOSTS", "").split(",") if x.strip()}
LOG_PATH = {"path": None}
LOG_MAX_BYTES = 2 * 1024 * 1024
_LOG_LOCK = threading.Lock()
_OV_CACHE = {}
REQUEST_TIMEOUT_S = 30


def host_ok(host_header):
    if not host_header:
        return False
    h = host_header.strip().lower()
    if h.startswith("["):
        h = h[1:h.find("]")] if "]" in h else h
    else:
        h = h.split(":")[0]
    return h in ("127.0.0.1", "localhost") or h in EXTRA_HOSTS


def clean(text, n=200):
    """Printable ASCII only, so a hostile path or header cannot forge log lines."""
    return "".join(c if 32 <= ord(c) < 127 else "?" for c in str(text))[:n]


def log_line(msg):
    p = LOG_PATH["path"]
    if not p:
        return
    try:
        with _LOG_LOCK:
            if os.path.exists(p) and os.path.getsize(p) > LOG_MAX_BYTES:
                os.replace(p, p + ".1")
            with open(p, "a", encoding="utf-8") as f:
                f.write(f"{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {clean(msg, 400)}\n")
    except OSError:
        pass


class Handler(BaseHTTPRequestHandler):
    server_version = "PaperDash/1"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    timeout = REQUEST_TIMEOUT_S

    def log_message(self, fmt, *args):   # silence default stderr logging
        pass

    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8", head=False, extra=None):
        head = head or self.command == "HEAD"       # a HEAD reply never carries a body, whatever the status
        self.close_connection = True                # one request per connection: no keep-alive desync is possible
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        for k, v in SEC_HEADERS.items():
            self.send_header(k, v)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if not head and code != 204:
            self.wfile.write(body)
        login = clean(self.headers.get("Tailscale-User-Login", "-"), 80)
        log_line(f"{self.command} {clean(self.path, 120)} {code} login={login}")

    def _json(self, obj, code=200, head=False):
        self._send(code, json.dumps(obj, allow_nan=False).encode("utf-8"), "application/json; charset=utf-8", head)

    def _refuse_bodies(self):
        """No endpoint takes a body. Leaving one unread would let it be parsed as a second request on a
        kept-alive connection (request smuggling), so refuse it and close the connection."""
        cl = self.headers.get("Content-Length")
        if self.headers.get("Transfer-Encoding") or (cl not in (None, "", "0")):
            self._send(400, b"request bodies are not accepted")
            return True
        return False

    def _allowed(self, path):
        if not host_ok(self.headers.get("Host")):
            self._send(421, b"misdirected request")
            return False
        if path == "/healthz":
            return True
        if ALLOW_LOGINS:
            login = (self.headers.get("Tailscale-User-Login") or "").strip().lower()
            if login not in ALLOW_LOGINS:
                self._send(403, b"forbidden")
                return False
        return True

    def _route(self, head):
        if self._refuse_bodies():
            return
        u = urllib.parse.urlsplit(self.path)
        path = u.path
        if not self._allowed(path):
            return
        if path in STATIC:
            fname, ctype = STATIC[path]
            try:
                with open(os.path.join(HERE, "static", fname), "rb") as f:
                    body = f.read()
            except OSError:
                return self._send(404, b"not found", head=head)
            return self._send(200, body, ctype, head)
        if path == "/favicon.ico":
            return self._send(204)
        if path == "/healthz":
            return self._send(200, b"ok", head=head)
        if path == "/api/runs":
            return self._json(dict(runs=dash_data.list_runs(), default=dash_data.default_run(None)), head=head)
        if path == "/api/overview":
            q = urllib.parse.parse_qs(u.query)
            run = (q.get("run") or ["live"])[0]
            if not dash_data.RUN_RE.fullmatch(run):
                return self._json(dict(error="bad run name"), 400, head)
            now = time.time()
            hit = _OV_CACHE.get(run)
            if hit and now - hit[0] < 5:
                return self._json(hit[1], head=head)
            try:
                data = dash_data.overview(run)
            except dash_data.UnknownRun:
                return self._json(dict(error="unknown run"), 404, head)
            except Exception as e:  # noqa: BLE001
                log_line(f"overview error {type(e).__name__}: {str(e)[:200]}")
                return self._json(dict(error="data error"), 500, head)
            _OV_CACHE[run] = (now, data)
            return self._json(data, head=head)
        return self._send(404, b"not found", head=head)

    def do_GET(self):
        try:
            self._route(False)
        except ConnectionError:
            pass

    def do_HEAD(self):
        try:
            self._route(True)
        except ConnectionError:
            pass

    def _no(self):
        try:
            if self._refuse_bodies():
                return
            self._send(405, b"method not allowed", extra={"Allow": "GET, HEAD"})
        except ConnectionError:
            pass

    do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _no


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--log", default=os.path.join(HERE, "dashboard_access.log"))
    ap.add_argument("--allow-logins", default="", help="comma-separated Tailscale logins allowed to view")
    ap.add_argument("--hosts", default="", help="comma-separated Host names accepted besides loopback")
    a = ap.parse_args()
    LOG_PATH["path"] = a.log
    if a.allow_logins.strip():
        ALLOW_LOGINS.clear()
        ALLOW_LOGINS.update(x.strip().lower() for x in a.allow_logins.split(",") if x.strip())
    if a.hosts.strip():
        EXTRA_HOSTS.update(x.strip().lower() for x in a.hosts.split(",") if x.strip())
    log_line("login allow-list: " + (", ".join(sorted(ALLOW_LOGINS)) if ALLOW_LOGINS else "none (any tailnet member the ACL admits)"))
    log_line("accepted hosts: loopback + " + (", ".join(sorted(EXTRA_HOSTS)) if EXTRA_HOSTS else "none"))
    try:
        srv = Server(("127.0.0.1", a.port), Handler)
    except OSError as e:
        log_line(f"cannot bind 127.0.0.1:{a.port}: {e}")
        print(f"cannot bind 127.0.0.1:{a.port}: {e}", file=sys.stderr)
        sys.exit(2)
    log_line(f"listening on 127.0.0.1:{a.port}")
    print(f"listening on http://127.0.0.1:{a.port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        import traceback
        log_line("FATAL " + " | ".join(traceback.format_exc().splitlines()))
        raise
