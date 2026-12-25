"""NC-2 mutation proxy: answers 500 for one operation, forwards every other request unchanged to the upstream.

Runs inside the pinned Schemathesis image (standard library + requests) in the compose network of the version, alias
nc2proxy, port 8080 of the container only: no port is published on the host (check_fuzz.py CF-6).
Environment: NC2_UPSTREAM (http://web), NC2_METHOD (GET), NC2_PATH_REGEX. The regex excludes the literal sibling paths
(^/brands/(?!search$)[^/]+$): ^/brands/[^/]+$ also caught /brands/search and the control was red in two places."""
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

UP = os.environ["NC2_UPSTREAM"].rstrip("/")
METHOD = os.environ.get("NC2_METHOD", "GET")
RX = re.compile(os.environ["NC2_PATH_REGEX"])
HOP = {"connection", "keep-alive", "transfer-encoding", "content-encoding", "content-length"}


class Handler(BaseHTTPRequestHandler):
    def _go(self):
        if self.command == METHOD and RX.search(self.path.split("?", 1)[0]):
            body = b'{"message":"NC-2 injected"}'
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        n = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(n) if n else None
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP | {"host"}}
        r = requests.request(self.command, UP + self.path, headers=headers, data=data, timeout=30, allow_redirects=False)
        self.send_response(r.status_code)
        for k, v in r.headers.items():
            if k.lower() not in HOP:
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(r.content)))
        self.end_headers()
        self.wfile.write(r.content)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_HEAD = do_TRACE = _go

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
