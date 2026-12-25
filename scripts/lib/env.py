"""Settings from environment variables, the two Toolshop versions and the target guard (C-47).

Credentials come only from environment variables typed on the command line or set by CI (TS_EMAIL, TS_PASSWORD);
no file of the project holds one. Every HTTP call of the scripts and of the property tests checks its origin against
qa-targets.json first; Schemathesis itself runs inside the compose network (http://web), never through a host port."""
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]

# One compose project per version (scripts/stack.py): name, host port of nginx (127.0.0.1 only), base URL inside the
# compose network used by Schemathesis and the NC-2 proxy.
VERSIONS = {
    "with-bugs": {"project": "fuzz-with-bugs", "port": 8091},
    "sprint5": {"project": "fuzz-sprint5", "port": 8092},
}
INNER_URL = "http://web"
EMAIL, PASSWORD = "TS_EMAIL", "TS_PASSWORD"
CONTEXT = "QA_DOCKER_CONTEXT"
LOOPBACK = {"127.0.0.1", "localhost", "::1"}


class TargetError(Exception):
    """Origin outside qa-targets.json, or a malformed list."""


class EnvError(Exception):
    """A required environment variable is missing."""


def utf8_console():
    """Vietnamese messages on a console whose encoding is not UTF-8 (Windows code pages): write UTF-8 instead of failing."""
    for s in (sys.stdout, sys.stderr):
        if (getattr(s, "encoding", "") or "").lower().replace("-", "") != "utf8" and hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def origin(version):
    """Host origin of a version: http://127.0.0.1:<port>."""
    return f"http://127.0.0.1:{VERSIONS[version]['port']}"


def project(version):
    return os.environ.get(f"QA_PROJECT_{version.upper().replace('-', '_')}") or VERSIONS[version]["project"]


def docker(*args):
    """docker CLI with an explicit context (QA_DOCKER_CONTEXT, default "default"): never another engine by accident."""
    return ["docker", "--context", os.environ.get(CONTEXT) or "default", *args]


def credentials(env=None):
    env = os.environ if env is None else env
    missing = [k for k in (EMAIL, PASSWORD) if not env.get(k)]
    if missing:
        raise EnvError(f"thiếu biến môi trường {', '.join(missing)} (tài khoản đăng nhập Toolshop; gõ ở dòng lệnh, "
                       "không ghi vào file)")
    return env[EMAIL], env[PASSWORD]


def _key(url):
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        return None
    host = u.hostname.lower()
    port = u.port or (443 if u.scheme == "https" else 80)
    return f"{u.scheme}://{'loopback' if host in LOOPBACK else host}:{port}"


def load_targets(root=ROOT):
    """Origins of qa-targets.json; every one must be a loopback address (the whole stack runs locally)."""
    p = Path(root) / "qa-targets.json"
    if not p.is_file():
        raise TargetError("không có qa-targets.json: danh sách đích được phép (C-47)")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        raise TargetError(f"qa-targets.json hỏng: {e}") from e
    targets = data.get("targets")
    if not isinstance(targets, list) or not targets:
        raise TargetError("qa-targets.json: khoá targets phải là danh sách không rỗng")
    out = []
    for i, t in enumerate(targets):
        o = t.get("origin") if isinstance(t, dict) else None
        if not isinstance(o, str) or _key(o) is None:
            raise TargetError(f'qa-targets.json: targets[{i}] cần dạng {{"origin": "http://127.0.0.1:<cổng>"}}')
        if urlsplit(o).hostname.lower() not in LOOPBACK:
            raise TargetError(f"qa-targets.json: đích {o} không phải 127.0.0.1: bộ của topic chỉ chạy cục bộ (C-47)")
        out.append(o)
    return out


def allowed(url, root=ROOT):
    key = _key(url)
    return key is not None and any(_key(o) == key for o in load_targets(root))


def assert_target(url, root=ROOT):
    if not allowed(url, root):
        raise TargetError(f"{url} không có trong qa-targets.json (C-47)")
    return url
