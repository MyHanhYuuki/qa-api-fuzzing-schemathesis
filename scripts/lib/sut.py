"""Docker side of the system under test: one compose project per Toolshop version, seeding, container checks, the spec
served by the running version, and the Schemathesis runs from the pinned image inside the compose network.

Every docker call names its context (env.docker). Database passwords are internal to the stack (MariaDB publishes no
port): taken from TS_DB_USER / TS_DB_PASSWORD / TS_DB_ROOT_PASSWORD when set, else generated for this `up` and never
written; `up` recreates the containers and their anonymous volumes, so a new password always meets a new database.
The API caches GET answers (Cache-Control max-age=120 and a server cache): seed() runs migrate:fresh --seed and then
cache:clear, else GET /brands keeps returning the ids of the previous seed (FG-11)."""
import hashlib
import json
import os
import re
import secrets
import subprocess
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import env
import sources

DB_VARS = ("TS_DB_USER", "TS_DB_PASSWORD", "TS_DB_ROOT_PASSWORD")
PROXY_PREFIX = "nc2proxy"


class SutError(Exception):
    """A docker step failed."""


def _run(cmd, env_vars=None, timeout=600, input_text=None):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, env=env_vars, input=input_text)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise SutError(f"{' '.join(cmd[:6])}…: {type(e).__name__} {e}") from e


def compose_env(version, root=env.ROOT, fresh_passwords=False):
    e = dict(os.environ)
    e["TS_API_IMAGE"] = sources.image(version, root)
    e["TS_API_PORT"] = str(env.VERSIONS[version]["port"])
    for k in DB_VARS:
        if not e.get(k):
            e[k] = ("qa" if k == "TS_DB_USER" else secrets.token_hex(16)) if fresh_passwords else "unused"
    return e


def compose(version, *args, root=env.ROOT, fresh_passwords=False, timeout=600):
    cmd = env.docker("compose", "-p", env.project(version), "-f", str(Path(root) / "docker-compose.yml"), *args)
    return _run(cmd, compose_env(version, root, fresh_passwords), timeout)


def up(version, root=env.ROOT):
    r = compose(version, "up", "-d", "--wait", "--force-recreate", "--renew-anon-volumes", root=root, fresh_passwords=True)
    if r.returncode != 0:
        raise SutError(f"compose up {version}: {(r.stderr or r.stdout).strip()[-600:]}")


def down(version, root=env.ROOT):
    r = compose(version, "down", "-v", "--remove-orphans", root=root)
    for name in leftover_proxies(version):
        _run(env.docker("rm", "-f", name), timeout=60)
    return r.returncode == 0


def artisan(version, *args, root=env.ROOT):
    r = compose(version, "exec", "-T", "laravel-api", "php", "artisan", *args, root=root, timeout=300)
    if r.returncode != 0:
        raise SutError(f"artisan {' '.join(args)} ({version}): {(r.stderr or r.stdout).strip()[-400:]}")


def seed(version, root=env.ROOT):
    """migrate:fresh --seed --force, then cache:clear; returns the UTC time after both (recorded as seeded_at)."""
    artisan(version, "migrate:fresh", "--seed", "--force", root=root)
    artisan(version, "cache:clear", root=root)
    return datetime.now(timezone.utc).isoformat()


def http_get(url, root=env.ROOT, timeout=20):
    env.assert_target(url, root)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "qa-fuzz-starter"}), timeout=timeout) as r:
        return r.status, r.read()


def docs_sha(version, root=env.ROOT):
    status, body = http_get(f"{env.origin(version)}/docs", root)
    if status != 200:
        raise SutError(f"GET /docs ({version}) HTTP {status}")
    return hashlib.sha256(body).hexdigest()


def pinned_compose_images(root=env.ROOT):
    """{service: repo@sha256:…} of docker-compose.yml (the API image comes from sut/sources.json)."""
    text = (Path(root) / "docker-compose.yml").read_text(encoding="utf-8")
    out, service = {}, None
    for line in text.split("\n"):
        m = re.match(r"^  ([\w-]+):\s*$", line)
        if m:
            service = m.group(1)
        m = re.match(r"^\s+image:\s*(\S+@sha256:[0-9a-f]{64})", line)
        if m and service:
            out[service] = m.group(1)
    return out


def containers(version, root=env.ROOT):
    r = compose(version, "ps", "--format", "json", root=root, timeout=60)
    if r.returncode != 0:
        raise SutError(f"compose ps {version}: {r.stderr.strip()[-300:]}")
    rows = []
    for line in r.stdout.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        data = json.loads(line)
        rows += data if isinstance(data, list) else [data]
    out = []
    for c in rows:
        ins = _run(env.docker("inspect", "--format", "{{.Image}}|{{json .HostConfig.PortBindings}}|{{if .State.Health}}{{.State.Health.Status}}{{end}}",
                              c["Name"]), timeout=60)
        if ins.returncode != 0:
            out.append({"service": c.get("Service"), "name": c["Name"], "error": ins.stderr.strip()[:200]})
            continue
        iid, ports, health = (ins.stdout.strip().split("|", 2) + ["", ""])[:3]
        dg = _run(env.docker("image", "inspect", "--format", "{{json .RepoDigests}}", iid), timeout=60)
        out.append({"service": c.get("Service"), "name": c["Name"], "image_id": iid, "health": health,
                    "repo_digests": json.loads(dg.stdout or "[]") if dg.returncode == 0 else [],
                    "ports": json.loads(ports or "null") or {}})
    return out


def container_issues(version, root=env.ROOT):
    """Containers of the version on the pinned digests, ports bound to 127.0.0.1 only (invalid-env)."""
    try:
        cs = containers(version, root)
        pinned = pinned_compose_images(root) | {"laravel-api": sources.image(version, root)}
    except (SutError, ValueError, OSError) as e:
        return [f"{version}: {e}"]
    issues = []
    services = {c.get("service") for c in cs}
    for s in sorted(set(pinned) - services):
        issues.append(f"{version}: dịch vụ {s} không chạy (python scripts/stack.py up)")
    for c in cs:
        if c.get("error"):
            issues.append(f"{version}: {c['name']}: {c['error']}")
            continue
        want = pinned.get(c["service"])
        if want and not any(d.split("@")[-1] == want.split("@")[-1] for d in c["repo_digests"]):
            issues.append(f"{version}: {c['service']} không chạy ảnh ghim {want} (có {c['repo_digests']})")
        for port, binds in (c["ports"] or {}).items():
            for b in binds or []:
                if (b.get("HostIp") or "") not in ("127.0.0.1",):
                    issues.append(f"{version}: {c['service']} mở {port} ở {b.get('HostIp') or '0.0.0.0'}:{b.get('HostPort')}, chỉ được 127.0.0.1")
    return issues


def network(version):
    return f"{env.project(version)}_default"


def _mount(path):
    return Path(path).resolve().as_posix()


def _work_mounts(root):
    """The project read-only at /work and test-results/ writable over it. One shallow bind mount instead of one per
    folder: Docker Desktop on Windows answers "I/O error" for a bind mount of a folder about 16 path components deep,
    while deeper paths inside a shallow mount work."""
    results = Path(root) / "test-results"
    results.mkdir(parents=True, exist_ok=True)
    return ["-v", f"{_mount(root)}:/work:ro", "-v", f"{_mount(results)}:/work/test-results"]


def _inside(path, root):
    """Path of a project file inside the container (/work/…); a file outside the project cannot be mounted."""
    try:
        rel = Path(path).resolve().relative_to(Path(root).resolve())
    except ValueError as e:
        raise SutError(f"{Path(path).as_posix()} nằm ngoài thư mục đồ án: không đưa được vào container") from e
    return "/work/" + rel.as_posix()


def run_schemathesis(version, spec_file, out_dir, args, *, url=env.INNER_URL, root=env.ROOT, timeout=1800):
    """`st run` from the pinned image in the compose network of the version; out_dir must be new and empty (FG-17).
    TS_EMAIL / TS_PASSWORD reach the auth hook by name (-e NAME), never on the command line.
    Returns (exit code, seconds); stdout.txt and stderr.txt are written into out_dir."""
    out = Path(out_dir)
    if out.exists() and any(out.iterdir()):
        raise SutError(f"{out.as_posix()} không rỗng: mỗi lần chạy một thư mục báo cáo mới (FG-17)")
    out.mkdir(parents=True, exist_ok=True)
    if not _inside(out, root).startswith("/work/test-results/"):
        raise SutError(f"{out.as_posix()}: thư mục báo cáo phải nằm dưới test-results/")
    cmd = env.docker("run", "--rm", "--network", network(version),
                     "-e", f"TS_BASE={url}", "-e", env.EMAIL, "-e", env.PASSWORD,
                     "-e", "SCHEMATHESIS_HOOKS=hooks", "-e", "PYTHONPATH=/work/fuzz", *_work_mounts(root),
                     sources.image("schemathesis", root), "run", _inside(spec_file, root), "--url", url, *args,
                     "--report", "json,junit,vcr,ndjson", "--report-dir", _inside(out, root), "--no-color")
    t0 = time.monotonic()
    r = _run(cmd, timeout=timeout)
    seconds = round(time.monotonic() - t0, 1)
    (out / "stdout.txt").write_text(r.stdout or "", encoding="utf-8", newline="\n")
    (out / "stderr.txt").write_text(r.stderr or "", encoding="utf-8", newline="\n")
    return r.returncode, seconds


def start_proxy(version, script, environment, root=env.ROOT):
    """NC-2 mutation proxy: the Schemathesis image runs the script in the compose network, alias nc2proxy, no host
    port. Returns the container name; stop_proxy() removes it (also called by stack.py down)."""
    name = f"{env.project(version)}-{PROXY_PREFIX}"
    _run(env.docker("rm", "-f", name), timeout=60)
    e = []
    for k, v in environment.items():
        e += ["-e", f"{k}={v}"]
    r = _run(env.docker("run", "-d", "--name", name, "--network", network(version), "--network-alias", PROXY_PREFIX,
                        *e, *_work_mounts(root), "--entrypoint", "python",
                        sources.image("schemathesis", root), _inside(script, root)), timeout=120)
    if r.returncode != 0:
        raise SutError(f"proxy NC-2: {r.stderr.strip()[-300:]}")
    time.sleep(2)
    return name


def stop_proxy(name):
    _run(env.docker("rm", "-f", name), timeout=60)


def leftover_proxies(version):
    r = _run(env.docker("ps", "-a", "--filter", f"name={env.project(version)}-{PROXY_PREFIX}", "--format", "{{.Names}}"),
             timeout=60)
    return [x for x in r.stdout.split() if x]
