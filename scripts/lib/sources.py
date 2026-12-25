"""Pinned sources of sut/sources.json: the OpenAPI spec of each Toolshop version (URL at a commit + SHA-256) and the
image digests of the two API versions and of Schemathesis.

Toolshop is "all rights reserved": the spec files are downloaded into sut/downloads/ at run time, never committed.
A download is written to a temporary name and renamed only when its SHA-256 matches; a 5xx or 429 answer or a network
error is tried again (ATTEMPTS in all, growing pause or Retry-After capped at RETRY_AFTER_MAX_S); another 4xx answer
and a wrong SHA-256 are never tried again. Messages print both SHA-256 values in full (64 characters)."""
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import env

ATTEMPTS = 3
RETRY_AFTER_MAX_S = 30


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read(root=env.ROOT):
    data = json.loads((Path(root) / "sut" / "sources.json").read_text(encoding="utf-8"))
    for i, f in enumerate(data.get("files") or []):
        sha = str(f.get("sha256", ""))
        if not f.get("path") or not f.get("url") or len(sha) != 64 or ".." in f["path"]:
            raise ValueError(f"sut/sources.json: files[{i}] cần path, url, sha256 (64 hex)")
    return data


def spec_entry(version, root=env.ROOT):
    for f in read(root).get("files") or []:
        if f.get("version") == version and f.get("kind", "spec") == "spec":
            return f
    raise ValueError(f"sut/sources.json không có đặc tả của bản {version}")


def spec_path(version, root=env.ROOT):
    return Path(root) / "sut" / "downloads" / spec_entry(version, root)["path"]


def image(name, root=env.ROOT):
    img = (read(root).get("images") or {}).get(name)
    if not img or "@sha256:" not in img:
        raise ValueError(f"sut/sources.json: images.{name} phải là repo@sha256:<digest>")
    return img


def urllib_opener(url):
    req = urllib.request.Request(url, headers={"User-Agent": "qa-fuzz-starter"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, b"", dict(e.headers or {})


def _download(url, opener, retry_delay):
    last = None
    for n in range(1, ATTEMPTS + 1):
        wait = retry_delay * n
        try:
            status, body, headers = opener(url)
        except OSError as e:
            last, transient = str(e), True
        else:
            if status == 200:
                return body
            last, transient = f"HTTP {status}", status >= 500 or status == 429
            after = {k.lower(): v for k, v in (headers or {}).items()}.get("retry-after")
            if transient and retry_delay and str(after or "").isdigit():
                wait = min(int(after), RETRY_AFTER_MAX_S)
        if not transient:
            raise OSError(last)
        if n < ATTEMPTS and wait:
            time.sleep(wait)
    raise OSError(f"{last}, đã thử {ATTEMPTS} lần")


def fetch(root=env.ROOT, check=False, opener=None, retry_delay=2):
    """(files, problems): every file of sut/sources.json present with the pinned SHA-256 after the call."""
    opener = opener or urllib_opener
    files, problems = [], []
    for f in read(root).get("files") or []:
        dest = Path(root) / "sut" / "downloads" / f["path"]
        have = sha256(dest.read_bytes()) if dest.is_file() else None
        if have == f["sha256"]:
            files.append((f["path"], "có sẵn"))
            continue
        if check:
            problems.append(f"{f['path']}: " + (f"SHA-256 {have} khác bản ghim {f['sha256']}" if have else "chưa tải")
                            + " (python scripts/fetch_sources.py)")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".part")
        try:
            body = _download(f["url"], opener, retry_delay)
        except OSError as e:
            problems.append(f"{f['path']}: không tải được ({e})")
            continue
        tmp.write_bytes(body)
        got = sha256(body)
        if got != f["sha256"]:
            tmp.unlink()
            problems.append(f"{f['path']}: SHA-256 tải về {got} khác bản ghim {f['sha256']} (đã xoá file tạm)")
            continue
        tmp.replace(dest)
        files.append((f["path"], "đã tải"))
    return files, problems


def spec_issues(version, *, docs_sha, file_sha, pinned):
    """The spec served by the running version (GET /docs), the downloaded file and the pin must be the same (FG-07)."""
    out = []
    if file_sha != pinned:
        out.append(f"{version}: đặc tả đã tải SHA-256 {file_sha} khác bản ghim {pinned}")
    if docs_sha != pinned:
        out.append(f"{version}: GET /docs SHA-256 {docs_sha} khác bản ghim {pinned}: đặc tả không khớp bản đang chạy")
    return out
