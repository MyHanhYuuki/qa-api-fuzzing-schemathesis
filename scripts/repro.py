#!/usr/bin/env python3
"""Reproduces one Schemathesis case: python scripts/repro.py <feature> <BUG-nn | case id> [--times=N]   (N >= 2, default 2)

`st replay` reads a crash file kept inside the container, lost with `docker run --rm`; this script reads the cassette
instead: schemathesis-report/<feature>/<version>/vcr-failures.yaml (official run, redacted) or the cassette of the
newest draft under test-results/fuzz-draft/<feature>/. Case ids are random per run: a BUG-nn is looked up in triage.md
(row whose Liên kết names it gives the signature and Bản), then in the JUnit report of each run for that run's case id;
a case id is looked up directly in the cassettes of both versions.
It prints a curl command aimed at 127.0.0.1 (the host of the cassette is http://web, inside the compose network) with
the token as $TS_TOKEN, then sends the request N times through the target guard and compares the status code with the
recorded one. The token comes from TS_TOKEN, or a login with TS_EMAIL / TS_PASSWORD when the case was authenticated;
it is never printed. For a BUG-nn the output goes to qa-runs/<feature>/evidence/bugs/<BUG-nn>/repro-output.txt.
Exit 0 reproduced N/N; 1 not reproduced every time (or a request failed); 2 wrong input."""
import json
import os
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import env  # noqa: E402
import report  # noqa: E402

ROOT = env.ROOT
SKIP_HEADERS = {"user-agent", "accept-encoding", "connection", "content-length", "x-schemathesis-testcaseid"}


def find_case(text, case_id):
    """{method, uri, headers, body, status, auth} of one interaction of a VCR cassette, or None."""
    for block in re.split(r"(?m)^- id: ", text or "")[1:]:
        if not block.startswith(f"'{case_id}'"):
            continue
        req, _, resp = block.partition("\n  response:\n")
        req = req.split("\n  request:\n", 1)[-1]
        uri = re.search(r"^    uri: '([^']*)'", req, re.M)
        method = re.search(r"^    method: '(\w+)'", req, re.M)
        if not uri or not method:
            return None
        headers = {n: v for n, v in re.findall(r'^      "([A-Za-z0-9-]+)":\n      - "((?:[^"\\]|\\.)*)"', req, re.M)}
        body = re.search(r"^    body:\n      encoding: '[^']*'\n      string: (\".*\")$", req, re.M)
        status = re.search(r"code: '(\d+)'", resp)
        return {"id": case_id, "method": method.group(1), "uri": uri.group(1),
                "headers": {k: v for k, v in headers.items() if k.lower() not in SKIP_HEADERS and k.lower() != "authorization"},
                "auth": any(k.lower() == "authorization" for k in headers),
                "body": json.loads(body.group(1)) if body else None,
                "status": int(status.group(1)) if status else None}
    return None


def url_of(case, origin):
    return re.sub(r"^https?://[^/]+", origin.rstrip("/"), case["uri"])


def curl(case, origin):
    parts = ["curl", "-sS", "-X", case["method"]]
    for k, v in case["headers"].items():
        parts += ["-H", f"{k}: {v}"]
    q = " ".join(shlex.quote(p) for p in parts)
    if case["auth"]:
        q += ' -H "Authorization: Bearer $TS_TOKEN"'
    if case["body"] is not None:
        q += " --data-raw " + shlex.quote(case["body"])
    return q + " " + shlex.quote(url_of(case, origin))


def runs_of(root, feature, version):
    """(junit text, cassette path) of the published official run, then of the drafts, newest first."""
    out = []
    official = Path(root) / "schemathesis-report" / feature / version
    if (official / "vcr-failures.yaml").is_file():
        out.append((official / "junit.xml", official / "vcr-failures.yaml"))
    for d in sorted((Path(root) / "test-results" / "fuzz-draft" / feature).glob(f"run-*/{version}/st"), reverse=True):
        j, v = sorted(d.glob("junit-*.xml")), sorted(d.glob("vcr-*.yaml"))
        if j and v:
            out.append((j[0], v[0]))
    return [(j.read_text(encoding="utf-8") if j.is_file() else None, v) for j, v in out]


def locate(root, feature, key):
    """(version, case) for a BUG-nn or a case id. Case ids are random per run, so a BUG-nn goes through its signature:
    the triage row that links it gives (code, operation), and the JUnit report of each run gives that run's case id."""
    versions = list(env.VERSIONS)
    sig = None
    if re.fullmatch(r"BUG-\d{2,3}", key):
        rows, _ = report.parse_triage(Path(root) / "qa-runs" / feature / "triage.md")
        row = next((r for r in rows if re.search(rf"\b{key}\b", r["link"])), None)
        if row is None:
            return None, None
        sig = (row["code"], row["op"])
        if "sprint5" in row["version"] and "with-bugs" not in row["version"]:
            versions = ["sprint5"]
    for v in versions:
        for junit, vcr in runs_of(root, feature, v):
            ids = report.case_ids(junit).get(sig, []) if sig else [key]
            text = vcr.read_text(encoding="utf-8")
            for cid in ids:
                case = find_case(text, cid)
                if case:
                    return v, case
    return None, None


def token(case):
    if not case["auth"]:
        return None
    if os.environ.get("TS_TOKEN"):
        return os.environ["TS_TOKEN"]
    return None


def main(argv=None, root=ROOT):
    import httpx

    argv = sys.argv[1:] if argv is None else argv
    pos = [a for a in argv if not a.startswith("--")]
    flags = [a for a in argv if a.startswith("--")]
    times = 2
    try:
        for f in flags:
            if not f.startswith("--times="):
                raise ValueError(f)
            times = int(f.split("=", 1)[1])
    except ValueError:
        times = 0
    if len(pos) != 2 or times < 2 or not (Path(root) / "qa-runs" / pos[0]).is_dir():
        print("Dùng: python scripts/repro.py <feature> <BUG-nn | id ca> [--times=N]")
        return 2
    feature, key = pos
    version, case = locate(root, feature, key)
    if case is None:
        print(f"Không thấy {key} trong triage.md / cassette của {feature}")
        return 2
    origin = env.origin(version)
    try:
        env.assert_target(origin, root)
    except env.TargetError as e:
        print(f"❌ {e}")
        return 2
    tok = token(case)
    if case["auth"] and tok is None:
        try:
            email, password = env.credentials()
            r = httpx.post(f"{origin}/users/login", json={"email": email, "password": password}, timeout=15)
            tok = r.json().get("access_token")
        except (env.EnvError, httpx.HTTPError, ValueError) as e:
            print(f"❌ ca cần đăng nhập: đặt TS_TOKEN hay TS_EMAIL / TS_PASSWORD ({e})")
            return 2
    lines = [f"# {key}: ca {case['id']} ({version}), {case['method']} → HTTP {case['status']} lúc ghi",
             curl(case, origin)]
    ok = 0
    for i in range(1, times + 1):
        headers = dict(case["headers"]) | ({"Authorization": f"Bearer {tok}"} if tok else {})
        try:
            r = httpx.request(case["method"], url_of(case, origin), headers=headers,
                              content=case["body"].encode() if case["body"] is not None else None, timeout=30)
        except httpx.HTTPError as e:
            lines.append(f"lần {i}/{times}: lỗi gửi ({type(e).__name__})")
            continue
        same = r.status_code == case["status"]
        ok += same
        lines.append(f"lần {i}/{times}: HTTP {r.status_code} ({'giống' if same else 'khác'} lúc ghi), "
                     f"{len(r.content)} byte: {report.redact_text(r.text[:300])[0]!r}")
    lines.append(f"tái hiện {ok}/{times}")
    out = "\n".join(lines) + "\n"
    if tok:
        out = out.replace(tok, "***")
    print(out, end="")
    if re.fullmatch(r"BUG-\d{2,3}", key):
        dest = Path(root) / "qa-runs" / feature / "evidence" / "bugs" / key / "repro-output.txt"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(out, encoding="utf-8", newline="\n")
    return 0 if ok == times else 1


if __name__ == "__main__":
    env.utf8_console()
    sys.exit(main())
