"""Readers of the Schemathesis outputs of one run (json report, JUnit, VCR cassette, stderr of the auth hook), the
false-green rules FG-01 → FG-12, FG-17 on them, the triage table of a feature and the token redaction (FG-15).

Unit of a finding: a signature (ST code, "METHOD /path") from failures[].operations of the json report, the source of
every checker (fuzz-env-probe section 3.5). The json report of 4.36 lists no operation names for the selection
(LoadingFinished of the ndjson only counts them): the operations actually tested are the testcase names of the JUnit
report, compared as a set with the scope (FG-01, FG-02)."""
import base64
import json
import math
import re
import shlex
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import scope as scope_mod

OPERATION = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE|QUERY|HEAD|OPTIONS|TRACE) (/[^\s'\",\]]*)")
JWT = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")
REDACTED = "[REDACTED-JWT]"
STATEFUL = "Stateful tests"
REFRESH_S = 240  # refresh_interval of fuzz/hooks.py (FG-04)
INVALID_ENV_WARNINGS = ("not_served", "base_url_mismatch", "unmatched_filter")
COVERAGE_WARNINGS = ("missing_test_data", "missing_auth", "low_valid_rate")
TRIAGE_KINDS = ("real-bug", "spec-drift", "test-issue", "noise", "duplicate")
TRIAGE_COLUMNS = ("Chữ ký", "Bản", "Loại", "Id ca", "Lý do", "Liên kết")
TRIAGE_VERSIONS = ("with-bugs", "sprint5", "chỉ with-bugs", "chỉ sprint5", "cả hai", "không so được")
SIGNATURE = re.compile(r"^(ST\d{3})\s+(\*|(?:GET|POST|PUT|PATCH|DELETE|QUERY|HEAD|OPTIONS|TRACE) /\S*|Stateful tests)$")


class ReportError(Exception):
    """The run folder does not hold exactly one readable json report."""


# ---------- tokens (FG-15) ----------
# The ndjson stream of Schemathesis 4.36 stores bodies as {"$base64": "…"}: a debug error page echoing the
# Authorization header hides the token from a plain-text search (real run 2, FG-15).
BASE64_BODY = re.compile(r'("\$base64"\s*:\s*")([A-Za-z0-9+/]+={0,2})(")')


def _decoded(b64):
    try:
        return base64.b64decode(b64, validate=True).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None


def count_jwts(text):
    text = text or ""
    hidden = sum(len(JWT.findall(d)) for m in BASE64_BODY.finditer(text) if (d := _decoded(m.group(2))) is not None)
    return len(JWT.findall(text)) + hidden


def redact_text(text):
    count = 0

    def inner(m):
        nonlocal count
        d = _decoded(m.group(2))
        if d is None:
            return m.group(0)
        new, n = JWT.subn(REDACTED, d)
        if not n:
            return m.group(0)
        count += n
        return m.group(1) + base64.b64encode(new.encode("utf-8")).decode("ascii") + m.group(3)

    out = BASE64_BODY.sub(inner, text or "")
    out, n = JWT.subn(REDACTED, out)
    return out, count + n


# ---------- reading a run folder ----------
def load_run_dir(folder):
    """{"report", "junit", "stderr", "meta"} of a run folder; exactly one json report (FG-17)."""
    d = Path(folder)
    found = sorted(d.glob("json-*.json")) + ([d / "report.json"] if (d / "report.json").is_file() else [])
    if len(found) != 1:
        raise ReportError(f"{d.as_posix()}: cần đúng một báo cáo JSON (json-*.json hay report.json), có {len(found)}: "
                          "thư mục báo cáo phải mới và rỗng cho mỗi lần chạy")
    try:
        rep = json.loads(found[0].read_text(encoding="utf-8"))
    except ValueError as e:
        raise ReportError(f"{found[0].name}: JSON hỏng ({e})") from e
    junit = sorted(d.glob("junit-*.xml")) + ([d / "junit.xml"] if (d / "junit.xml").is_file() else [])
    meta = d / "meta.json"
    return {"report": rep, "report_file": found[0].name,
            "junit": junit[0].read_text(encoding="utf-8") if len(junit) == 1 else None,
            "stderr": (d / "stderr.txt").read_text(encoding="utf-8", errors="replace") if (d / "stderr.txt").is_file() else "",
            "meta": json.loads(meta.read_text(encoding="utf-8")) if meta.is_file() else {}}


def signatures(rep):
    return {(f["code"], op) for f in rep.get("failures") or [] for op in f.get("operations") or []}


def junit_ops(text):
    """Operations tested, from the testcase names of the JUnit report (the stateful pseudo-operation excluded)."""
    if not text:
        return []
    return [tc.get("name") for tc in ET.fromstring(text).iter("testcase") if tc.get("name") != STATEFUL]


def case_ids(text):
    """{(code, operation): [test case ids]} from the failure texts of the JUnit report."""
    out = {}
    if not text:
        return out
    for tc in ET.fromstring(text).iter("testcase"):
        for fail in tc.findall("failure"):
            blocks = re.split(r"^\d+\. Test Case ID: ", fail.text or "", flags=re.M)[1:]
            for b in blocks:
                cid = b.split()[0]
                for code in re.findall(r"^- (ST\d{3})\b", b, re.M):
                    out.setdefault((code, tc.get("name")), []).append(cid)
    return out


def auth_lines(stderr):
    return len(re.findall(r"^\[auth\] token ok\b", stderr or "", re.M))


def _rates(rep):
    acc, total = {}, {}
    for op, phases in (rep.get("valid_rates") or {}).items():
        acc[op] = sum((p or {}).get("accepted", 0) for p in phases.values())
        total[op] = sum(sum(v for v in (p or {}).values() if isinstance(v, int)) for p in phases.values())
    return acc, total


def _ops_in(entry):
    return [f"{m.group(1)} {m.group(2)}" for m in OPERATION.finditer(json.dumps(entry) if not isinstance(entry, str) else entry)]


def _time(text):
    try:
        return datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None


# Flags of `st run` set by lib/sut.py around st_args() (spec, URL, reports): not part of the scope.
RUNNER_FLAGS = ("--url", "-u", "--report", "--report-dir", "--no-color")


def _options(tokens):
    """[(flag, value)] of a command: words after an option up to the next option are its value, joined with a space
    (the report joins sys.argv with spaces, unquoted: "--include-name GET /brands"); "--flag=value" is split; words
    before the first option (program, sub-command, spec) are left out."""
    out = []
    for t in tokens:
        if t.startswith("-") and len(t) > 1 and not t[1:2].isdigit():
            flag, eq, val = t.partition("=")
            out.append([flag, val if eq else None])
        elif out:
            out[-1][1] = t if out[-1][1] is None else f"{out[-1][1]} {t}"
    return [tuple(x) for x in out]


def _option_issues(tok, run):
    """Every option of the command against st_args(run), as multisets: a flag outside the scope (--mode positive,
    --max-failures, -x …) or a flag of the scope missing is an error (FG-10)."""
    got = [o for o in _options(tok) if o[0] not in RUNNER_FLAGS]
    want = _options(scope_mod.st_args(run))
    extra, missing = list(got), []
    for o in want:
        if o in extra:
            extra.remove(o)
        else:
            missing.append(o)
    fmt = lambda xs: ", ".join(f if v is None else f"{f} {v}" for f, v in xs)  # noqa: E731
    out = []
    if extra:
        out.append(f"command có tham số ngoài fuzz/scope.json: {fmt(extra)} (FG-10)")
    if missing:
        out.append(f"command thiếu tham số của fuzz/scope.json: {fmt(missing)} (FG-10)")
    return out


def command_issues(command, run):
    """The command recorded in the report against the run entry of fuzz/scope.json (FG-02, FG-05, FG-09, FG-10, FG-12):
    named checks for the known flags, then the whole option list against scope.st_args(run)."""
    out = []
    try:
        tok = shlex.split(command or "")
    except ValueError:
        return [f"command không đọc được: {command!r}"]

    def values(flag, *aliases):
        names = (flag, *aliases)
        return [tok[i + 1] for i, t in enumerate(tok[:-1]) if t in names] + \
               [t.split("=", 1)[1] for t in tok if any(t.startswith(n + "=") for n in names)]

    if any(t == "--baseline" or t.startswith("--baseline") for t in tok):
        out.append("command có --baseline: lỗi đã biết không còn dừng operation, đường khám phá đổi (FG-12)")
    if any(t.startswith("--max-time") for t in tok):
        out.append("command có --max-time: số ca phụ thuộc tốc độ máy, không tất định")
    checks = values("--checks", "-c")
    if len(checks) != 1:
        out.append(f"--checks xuất hiện {len(checks)} lần: cấu hình thật khác cấu hình khai (FG-10)")
    elif checks[0] != run["checks"]:
        out.append(f"--checks {checks[0]} khác scope ({run['checks']}): bỏ check thì khai exclude_checks có quyết định (FG-09)")
    if values("-n", "--max-examples") != [str(run["max_examples"])]:
        out.append(f"-n của command {values('-n', '--max-examples')} khác max_examples {run['max_examples']} (FG-05)")
    if values("--seed") != [str(run["seed"])]:
        out.append(f"--seed của command {values('--seed')} khác seed {run['seed']} (FG-08)")
    if values("--phases") != [",".join(run["phases"])]:
        out.append(f"--phases của command {values('--phases')} khác {','.join(run['phases'])} (FG-09)")
    if values("--workers", "-w") != ["1"]:
        out.append("--workers phải là 1 (tất định)")
    excl = sorted(values("--exclude-checks"))
    if excl != sorted(x["check"] for x in run.get("exclude_checks", [])):
        out.append(f"--exclude-checks {excl} khác exclude_checks của scope")
    kind = next(iter(run["filter"]))
    flag = "--" + kind.replace("_", "-")
    others = sorted({t.split("=", 1)[0] for t in tok if (t.startswith("--include-") or t.startswith("--exclude-"))
                     and t.split("=", 1)[0] not in (flag, "--exclude-checks")})
    if others:
        out.append(f"bộ lọc khác loại {', '.join(others)}: các --include-* khác loại gộp bằng HOẶC (FG-02)")
    want = run["filter"][kind]
    # The command of the report is not shell-quoted: "--include-name GET /brands" is two words, read it as one value.
    got = re.findall(r"--include-name[ =]((?:GET|POST|PUT|PATCH|DELETE|QUERY|HEAD|OPTIONS|TRACE) \S+)", command or "") \
        if kind == "include_name" else values(flag)
    if sorted(got) != sorted([want] if isinstance(want, str) else want):
        out.append(f"{flag} của command {got} khác scope")
    return out + _option_issues(tok, run)


def analyze(rep, run, *, tested_ops, auth_lines, seeded_at, mode="draft"):
    """Buckets of the outcome table for one Schemathesis run (fuzz-env-probe section 6.4)."""
    r = {"run_error": [], "invalid_env": [], "incomplete": [], "findings": [], "not_comparable": [],
         "survey": {"no_accepted_case": [], "findings": [], "warnings": []}}
    ops = list(run["operations"])
    survey = set(run.get("survey_operations", []))
    triage = run["role"] == "triage"
    err, inv, inc = r["run_error"], r["invalid_env"], r["incomplete"]
    err += command_issues(rep.get("command"), run)
    if rep.get("seed") != run["seed"]:
        err.append(f"seed của báo cáo {rep.get('seed')} khác seed của scope {run['seed']} (FG-08)")
    if rep.get("exit_code") == 2:
        err.append("Schemathesis thoát 2 (0 operation khớp bộ lọc, lỗi cách gọi) (FG-01)")
    if rep.get("complete") is not True or rep.get("stop_reason") != "completed":
        err.append(f"báo cáo complete={rep.get('complete')}, stop_reason={rep.get('stop_reason')}: lần chạy không chạy hết")
    o = rep.get("operations") or {}
    if o.get("selected") != len(ops):
        err.append(f"đã chọn {o.get('selected')} operation, phạm vi có {len(ops)} (FG-01)")
    tested = set(tested_ops or [])
    missing, extra = sorted(set(ops) - tested), sorted(tested - set(ops))
    if missing:
        err.append(f"operation trong phạm vi không được thử: {', '.join(missing)} (FG-01)")
    if extra:
        err.append(f"operation ngoài phạm vi bị chọn: {', '.join(extra)} (FG-02)")
    if rep.get("errors"):
        err.append(f"Schemathesis có {len(rep['errors'])} lỗi: {json.dumps(rep['errors'], ensure_ascii=False)[:200]} (FG-03)")
    if o.get("errored"):
        err.append(f"{o['errored']} operation errored (đăng nhập hỏng, lỗi mạng) (FG-03)")
    if auth_lines < 1:
        err.append("hook xác thực không lấy được token lần nào (không có dòng [auth] token ok ở stderr) (FG-03)")
    auth = rep.get("auth") or {}
    if auth.get("reauth_broke"):
        err.append("auth.reauth_broke = true: làm mới token hỏng giữa chừng (FG-04)")
    need = max(1, math.ceil(float(rep.get("running_time") or 0) / REFRESH_S))
    if auth_lines >= 1 and auth_lines < need:
        err.append(f"lần chạy {rep.get('running_time')} s cần ≥ {need} lần lấy token (làm mới {REFRESH_S} s), có {auth_lines} (FG-04)")
    gen = (rep.get("test_cases") or {}).get("generated", 0)
    if gen < run["min_cases"]:
        err.append(f"{gen} ca sinh ra, dưới min_cases {run['min_cases']} của scope (FG-05)")
    if seeded_at is None:
        inv.append("DB không vừa seed (migrate:fresh --seed + cache:clear) trước lần chạy (FG-11)")
    else:
        s, t = _time(seeded_at), _time(rep.get("started_at"))
        if s is None or t is None or t < s:
            err.append(f"started_at {rep.get('started_at')} trước lần seed {seeded_at}: báo cáo của lần chạy khác (FG-17)")
    warnings = rep.get("warnings") or {}
    for k in INVALID_ENV_WARNINGS:
        if warnings.get(k):
            inv.append(f"cảnh báo {k}: {json.dumps(warnings[k], ensure_ascii=False)[:200]} (đặc tả hay URL không khớp bản đang chạy; FG-07)")
    for p, st in (rep.get("phases") or {}).items():
        if p in run["phases"] and (st or {}).get("status") == "skipped":
            reason = (st or {}).get("skip_reason")
            if (run.get("accepted_phase_skips") or {}).get(p) != reason:
                inc.append(f"pha {p} bị bỏ qua ({reason}) (FG-09)")
    if o.get("skipped"):
        inc.append(f"{o['skipped']} operation bị skipped ({o.get('skip_reasons')})")
    acc, total = _rates(rep)
    r["accepted"], r["cases"] = acc, total
    for op in ops:
        if total.get(op, 0) == 0:
            msg = f"{op}: không có ca nào (valid_rates) (FG-05)"
        elif acc.get(op, 0) == 0:
            msg = f"{op}: không ca nào được nhận (accepted = 0, chỉ 4xx / 404) (FG-06)"
        else:
            continue
        if op in survey:
            r["survey"]["no_accepted_case"].append(op)
        elif triage:
            inc.append(msg)
        else:
            r["not_comparable"].append(op)
    compared = [op for op in ops if op not in survey]
    if not triage and compared and all(acc.get(op, 0) == 0 for op in compared):
        inc.append("vai reference: không operation nào ngoài khảo sát có ca được nhận (accepted = 0 ở mọi operation; "
                   "tài khoản sai vai, token bị từ chối) (FG-03, FG-06)")
    for k in COVERAGE_WARNINGS:
        for entry in warnings.get(k) or []:
            named = [x for x in _ops_in(entry) if x in ops] or ([] if _ops_in(entry) else [None])
            for op in named:
                text = f"cảnh báo {k}: {op or json.dumps(entry, ensure_ascii=False)[:120]} (FG-06)"
                if op in survey:
                    r["survey"]["warnings"].append(text)
                elif triage or k == "missing_auth":
                    inc.append(text)  # reference: missing_auth still means requests were refused (FG-03)
    for sig in sorted(signatures(rep)):
        (r["survey"]["findings"] if sig[1] in survey else r["findings"]).append(sig)
    return r


# ---------- VCR ----------
def vcr_failures(text, keep_ids=None):
    """The cassette cut to its failed interactions (header kept); with keep_ids, only the failed interactions of those
    test case ids (the cases JUnit names per signature): what an official run commits (a full cassette is 10+ MB)."""
    head, sep, body = (text or "").partition("http_interactions:\n")
    if not sep:
        return text or ""
    blocks = [b for b in re.split(r"(?m)^(?=- id: )", body) if b.strip()]
    keep = [b for b in blocks if re.search(r"(?m)^  status: 'FAILURE'", b)
            and (keep_ids is None or re.match(r"- id: '([^']*)'", b) and re.match(r"- id: '([^']*)'", b).group(1) in keep_ids)]
    return head + sep + "".join(keep)


# ---------- triage ----------
def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_triage(path):
    """(rows, issues) of the first table of triage.md whose header has the columns of TRIAGE_COLUMNS."""
    p = Path(path)
    if not p.is_file():
        return [], []
    rows, issues, cols = [], [], None
    for n, line in enumerate(p.read_text(encoding="utf-8").replace("\r", "").split("\n"), 1):
        if not line.startswith("|"):
            if cols is not None:
                break
            continue
        cells = _cells(line)
        if cols is None:
            names = [c.strip("* ") for c in cells]
            if "Chữ ký" in names and "Loại" in names:
                missing = [c for c in TRIAGE_COLUMNS if c not in names]
                if missing:
                    issues.append(f"triage.md:{n}: bảng thiếu cột {', '.join(missing)}")
                cols = {c: names.index(c) for c in TRIAGE_COLUMNS if c in names}
            continue
        if set(cells[0]) <= set("-: "):
            continue
        get = lambda c: cells[cols[c]].strip("`") if c in cols and cols[c] < len(cells) else ""  # noqa: E731
        m = SIGNATURE.match(get("Chữ ký").strip())
        if not m:
            issues.append(f"triage.md:{n}: chữ ký {get('Chữ ký')!r} sai dạng \"STnnn METHOD /path\" (hay \"STnnn *\")")
            continue
        row = {"code": m.group(1), "op": m.group(2), "version": get("Bản"), "kind": get("Loại"), "case": get("Id ca"),
               "reason": get("Lý do"), "link": get("Liên kết"), "line": n}
        if row["op"] != "*" and "*" in row["op"]:
            issues.append(f"triage.md:{n}: chữ ký {get('Chữ ký')!r}: \"*\" chỉ được đứng một mình (\"STnnn *\"), "
                          "đường có * không khớp operation nào")
        elif row["op"] == "*" and row["kind"] != "noise":
            issues.append(f"triage.md:{n}: chữ ký {get('Chữ ký')!r}: \"STnnn *\" chỉ dùng cho loại noise "
                          "(một dòng cho mọi operation không được che lỗi thật)")
        if row["kind"] not in TRIAGE_KINDS:
            issues.append(f"triage.md:{n}: loại {row['kind']!r} ngoài {', '.join(TRIAGE_KINDS)}")
        if row["kind"] == "real-bug" and not re.search(r"\bBUG-\d+\b", row["link"]):
            issues.append(f"triage.md:{n}: real-bug cần liên kết BUG-nn ở defects.md")
        if row["kind"] == "spec-drift" and not re.search(r"\b(Q\d+|BUG-\d+)\b", row["link"]):
            issues.append(f"triage.md:{n}: spec-drift cần câu hỏi requirement Qn")
        if row["kind"] == "duplicate" and not SIGNATURE.match(row["link"].strip("`")) and "ST" not in row["link"]:
            issues.append(f"triage.md:{n}: duplicate cần chữ ký đại diện ở cột Liên kết")
        if row["version"] and row["version"] not in TRIAGE_VERSIONS:
            issues.append(f"triage.md:{n}: bản {row['version']!r} ngoài {', '.join(TRIAGE_VERSIONS)}")
        if not row["reason"] or row["reason"] in ("-", "–"):
            issues.append(f"triage.md:{n}: thiếu lý do")
        rows.append(row)
    return rows, issues


def untriaged(findings, rows, version=None):
    """Signatures without a triage row: the operation matches exactly; a row "STnnn *" covers every operation of the
    code only for the kind noise; a row "chỉ <other version>" does not cover a finding of the run version."""
    def covers(r, code, op):
        if r["code"] != code:
            return False
        if version and r["version"].startswith("chỉ ") and r["version"] != f"chỉ {version}":
            return False
        return r["op"] == op or (r["op"] == "*" and r["kind"] == "noise")

    return [(code, op) for code, op in findings if not any(covers(r, code, op) for r in rows)]
