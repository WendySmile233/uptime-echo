"""Harmless always-on trial service.

No secrets, no outbound requests, no proxying. It only reports its own
uptime and request count so we can verify whether the host keeps the
container awake and how requests are counted.
"""

import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STARTED_AT = time.time()
COUNT_FILE = Path(os.environ.get("COUNT_FILE", "data/count.json"))
_request_count = 0


def load_count() -> int:
    try:
        return int(json.loads(COUNT_FILE.read_text())["count"])
    except Exception:
        return 0


def save_count(value: int) -> None:
    try:
        COUNT_FILE.parent.mkdir(parents=True, exist_ok=True)
        COUNT_FILE.write_text(json.dumps({"count": value}))
    except Exception:
        pass


_request_count = load_count()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        global _request_count
        _request_count += 1
        save_count(_request_count)
        if self.path in ("/healthz", "/health"):
            body = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
        elif self.path == "/":
            payload = {
                "service": "uptime-echo",
                "started_at_unix": int(STARTED_AT),
                "uptime_seconds": int(time.time() - STARTED_AT),
                "requests_seen_by_this_process": _request_count,
            }
            body = (json.dumps(payload, indent=2) + "\n").encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
        else:
            body = b"not found\n"
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args) -> None:  # keep logs minimal
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
