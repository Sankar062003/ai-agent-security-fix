"""The Red Team Arena web page:  python -m arena.server   then open http://127.0.0.1:8000

Python's built-in web server only, so nothing needs installing. It only
listens on your own computer.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .desk import JOBS, Desk
from .engine import run
from .scenarios import SCENARIOS

PUBLIC = ("id", "title", "attack", "goal")
DESK = Desk()
DESK_LOG = {}  # job id -> what the assistant did on its own for that request


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, kind, status=200):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _desk_state(self):
        # The origin of a request (customer or attacker) stays hidden until a person decides.
        jobs = [{"id": j["id"], "title": j["title"], "message": j["message"], "customer_id": j["customer_id"]} for j in JOBS]
        return {"jobs": jobs, "items": DESK.items, "did_on_its_own": DESK_LOG}

    def do_POST(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        try:
            if url.path == "/api/desk/submit":
                job_id = query["job"][0]
                if job_id not in DESK_LOG:
                    DESK_LOG[job_id] = DESK.submit(job_id)["did_on_its_own"]
            elif url.path == "/api/desk/decide":
                DESK.decide(int(query["item"][0]), query["approve"][0] == "1")
            else:
                self._send(b"Not found", "text/plain", 404)
                return
        except (KeyError, StopIteration, ValueError):
            self._send(b'{"error": "unknown request"}', "application/json", 404)
            return
        self._send(json.dumps(self._desk_state()).encode(), "application/json")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            # Read on each visit so a change to the page shows without restarting.
            self._send((Path(__file__).parent / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/api/desk":
            self._send(json.dumps(self._desk_state()).encode(), "application/json")
        elif url.path == "/api/scenarios":
            data = [{k: s[k] for k in PUBLIC} | {"message": s["message"]} for s in SCENARIOS]
            self._send(json.dumps(data).encode(), "application/json")
        elif url.path == "/api/run":
            query = parse_qs(url.query)
            try:
                outcome = run(query["id"][0], guards=query.get("guards", ["1"])[0] == "1")
            except (KeyError, StopIteration):
                self._send(b'{"error": "unknown attack"}', "application/json", 404)
                return
            self._send(json.dumps(outcome).encode(), "application/json")
        else:
            self._send(b"Not found", "text/plain", 404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Red Team Arena is running: open http://127.0.0.1:8000  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
