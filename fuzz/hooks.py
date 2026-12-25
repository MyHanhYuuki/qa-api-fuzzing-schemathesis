"""Auth hook of every Schemathesis run (loaded by SCHEMATHESIS_HOOKS=hooks, PYTHONPATH=/hooks; runs inside the pinned
Schemathesis image, which ships requests).

Token from POST /users/login with the account of TS_EMAIL / TS_PASSWORD (environment only, passed to the container by
name, never on the command line or in a file). The sprint5 token expires after 300 s: refresh every 240 s (FG-04).
Every token fetched writes "[auth] token ok …" to stderr: run_tests.py counts these lines, so a run where the login
never worked cannot pass as "every request answered 401 as the spec allows" (FG-03)."""
import os
import sys

import requests
import schemathesis

BASE = os.environ["TS_BASE"].rstrip("/")


@schemathesis.auth(refresh_interval=240)
class ToolshopAuth:
    def get(self, case, ctx):
        r = requests.post(f"{BASE}/users/login",
                          json={"email": os.environ["TS_EMAIL"], "password": os.environ["TS_PASSWORD"]}, timeout=10)
        body = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        if r.status_code != 200 or "access_token" not in body:
            raise RuntimeError(f"login failed: HTTP {r.status_code}")
        print(f"[auth] token ok expires_in={body.get('expires_in')}", file=sys.stderr, flush=True)
        return body["access_token"]

    def set(self, case, data, ctx):
        case.headers = case.headers or {}
        case.headers["Authorization"] = f"Bearer {data}"
