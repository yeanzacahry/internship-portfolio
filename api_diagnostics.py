"""Minimal, provider-neutral chat API diagnostics. Credentials are never logged."""
import argparse
import json
import os
import socket
import time
from dataclasses import asdict, dataclass
from urllib import error, request, parse

@dataclass
class Probe:
    outcome: str
    status: int | None
    latency_ms: float
    detail: str

def probe(endpoint, model, prompt, token="", timeout=5.0):
    url = parse.urlsplit(endpoint)
    if url.scheme not in ("http", "https") or not url.hostname or url.username or url.password:
        raise ValueError("Supply an HTTP(S) endpoint without credentials in its URL.")
    if token and url.scheme != "https" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise ValueError("Refusing to send credentials over plaintext HTTP.")
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False}
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = request.Request(endpoint, data=json.dumps(payload).encode(), headers=headers, method="POST")
    start = time.monotonic()
    def result(outcome, status, detail):
        return Probe(outcome, status, round((time.monotonic() - start) * 1000, 2), detail)
    class NoRedirect(request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    try:
        with request.build_opener(NoRedirect).open(req, timeout=timeout) as resp:
            status = resp.status
            try:
                obj = json.loads(resp.read(1024 * 1024 + 1))
                content = obj["choices"][0]["message"]["content"]
                if not isinstance(content, str) or not content.strip():
                    raise ValueError()
            except (ValueError, KeyError, IndexError, TypeError, UnicodeDecodeError):
                return result("invalid_response", status, "Expected a nonempty chat-completion message.")
            return result("ok", status, "Valid chat-completion response.")
    except error.HTTPError as exc:
        label = {401:"authentication", 403:"permission", 429:"rate_limit"}.get(exc.code, "server_error" if exc.code >= 500 else "http_error")
        return result(label, exc.code, "HTTP response classified; response body discarded.")
    except (TimeoutError, socket.timeout):
        return result("timeout", None, "Request exceeded the configured timeout.")
    except error.URLError as exc:
        if isinstance(exc.reason, (TimeoutError, socket.timeout)):
            return result("timeout", None, "Request exceeded the configured timeout.")
        return result("network_error", None, "Connection could not be established.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--endpoint", required=True)
    p.add_argument("--model", default="demo-model")
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--prompt", default="Reply with OK.")
    ns=p.parse_args()
    if ns.timeout <= 0:
        p.error("--timeout must be positive")
    print(json.dumps(asdict(probe(ns.endpoint, ns.model, ns.prompt, os.getenv("LLM_API_KEY", ""), ns.timeout)), ensure_ascii=False, indent=2))


from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time
from contextlib import contextmanager

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", "0")))
        scenario = self.path.rsplit("/", 1)[-1]
        status = {"auth":401, "forbidden":403, "rate":429,"server":503}.get(scenario, 200)
        if scenario == "slow":
            time.sleep(0.35)
        payload = {"choices":[{"message":{"content":"OK"}}]} if scenario not in ("bad","auth","forbidden","rate","server") else {"error":"mock fixture"}
        body=json.dumps(payload).encode()
        try:
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

@contextmanager
def local_mock():
    srv=ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread=threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield "http://127.0.0.1:" + str(srv.server_address[1])
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join()

import json
from dataclasses import asdict

def demo():
    cases=("ok","auth","forbidden","rate","server","bad","slow")
    with local_mock() as base:
        results=[{"scenario":case, **asdict(probe(base+"/"+case,"demo-model","OK",timeout=0.1 if case=="slow" else 3))} for case in cases]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--demo"]:
        demo()
    else:
        main()
