"""fuzz/scope.json: the approved scope of every feature (HITL #0 / #2) and the only source of the Schemathesis arguments.

Layout (tooling-api-fuzzing-schemathesis.md section 5):
  {"features": {"<feature>": {
      "account": "<role of TS_EMAIL, e.g. admin>",
      "runs": {"<version>": {
          "role": "triage" | "reference",   triage: every finding needs a row of triage.md, every operation an accepted
                                            case; reference: findings and coverage are recorded for diff_versions.py
          "spec": "<version whose pinned spec file is used>",
          "filter": {"include_path_regex": "<one regex>"} | {"include_name": ["METHOD /path", ...]}   one kind only
          "operations": ["METHOD /path", ...]   exactly the operations the filter selects (FG-01, FG-02)
          "survey_operations": [...]            subset of operations surveyed, not triaged (no FG-06)
          "seed": int, "max_examples": int, "phases": the four phases, "checks": "all",
          "exclude_checks": [{"check": "<name>", "decision": "<Q-n or decision of fuzz-plan.md>"}],
          "accepted_phase_skips": {"<phase>": "<skip_reason accepted>"},
          "min_cases": int (FG-05), "tc": ["TC-xxx"] (test cases of test-cases.csv the run covers)}},
      "properties": {"<version>": ["TC-xxx", ...]},   TC ids of the property tests that must run on the version
      "negative": {"<version>": ["TC-xxx", ...]}}}}  TC ids of the negative-control tests
The command never takes a free argument: st_args() builds it from the run entry, and report.analyze() compares the
command recorded in the report with it (FG-10). --baseline and --max-time are never built and are refused (FG-12)."""
import json
import re
from pathlib import Path

import env

PHASES = ["examples", "coverage", "fuzzing", "stateful"]
ROLES = ("triage", "reference")
OPERATION = re.compile(r"^(GET|POST|PUT|PATCH|DELETE|QUERY|HEAD|OPTIONS|TRACE) /\S*$")
TC = re.compile(r"^TC-\d{3}$")
FORBIDDEN = ("baseline", "max_time", "max-time", "extra_args", "args")


class ScopeError(Exception):
    """fuzz/scope.json missing, unreadable or invalid."""


def load(root=env.ROOT):
    p = Path(root) / "fuzz" / "scope.json"
    if not p.is_file():
        raise ScopeError("không có fuzz/scope.json (phạm vi đã duyệt ở HITL #0)")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        raise ScopeError(f"fuzz/scope.json hỏng: {e}") from e
    issues = validate(data)
    if issues:
        raise ScopeError("fuzz/scope.json sai: " + "; ".join(issues))
    return data


def feature(data, name):
    f = (data.get("features") or {}).get(name)
    if f is None:
        raise ScopeError(f"fuzz/scope.json không có feature {name}")
    return f


def _run_issues(where, run):
    out = []
    for k in FORBIDDEN:
        if k in run:
            out.append(f"{where}: khoá {k} không được dùng (baseline đổi đường khám phá, max_time không tất định; FG-12)")
    if run.get("role") not in ROLES:
        out.append(f"{where}: role phải là {', '.join(ROLES)}")
    if run.get("spec") not in env.VERSIONS:
        out.append(f"{where}: spec {run.get('spec')!r} ngoài {', '.join(env.VERSIONS)}")
    f = run.get("filter")
    if not isinstance(f, dict) or len(f) != 1 or not (
            isinstance(f.get("include_path_regex"), str) and f["include_path_regex"]
            or isinstance(f.get("include_name"), list) and f["include_name"]):
        out.append(f"{where}: filter cần đúng một loại: include_path_regex (một biểu thức) hay include_name (danh sách); "
                   "các --include-* khác loại gộp bằng HOẶC (FG-02)")
    ops = run.get("operations")
    if not isinstance(ops, list) or not ops or not all(isinstance(o, str) and OPERATION.match(o) for o in ops):
        out.append(f"{where}: operations phải là danh sách không rỗng dạng \"METHOD /path\" (FG-01)")
        ops = []
    elif len(set(ops)) != len(ops):
        out.append(f"{where}: operations lặp")
    survey = run.get("survey_operations", [])
    if not isinstance(survey, list) or any(o not in ops for o in survey):
        out.append(f"{where}: survey_operations phải là tập con của operations")
    for k in ("seed", "max_examples", "min_cases"):
        if not isinstance(run.get(k), int) or isinstance(run.get(k), bool) or run[k] < (0 if k == "seed" else 1):
            out.append(f"{where}: {k} phải là số nguyên dương")
    if run.get("phases") != PHASES:
        out.append(f"{where}: phases phải đủ bốn pha theo thứ tự {','.join(PHASES)} (FG-09)")
    if run.get("checks") != "all":
        out.append(f"{where}: checks phải là \"all\"; bỏ check bằng exclude_checks có quyết định (FG-09)")
    for i, x in enumerate(run.get("exclude_checks", [])):
        if not isinstance(x, dict) or not x.get("check") or not x.get("decision"):
            out.append(f"{where}: exclude_checks[{i}] cần check và decision (quyết định đã ghi ở fuzz-plan.md)")
    skips = run.get("accepted_phase_skips", {})
    if not isinstance(skips, dict) or any(p not in PHASES for p in skips):
        out.append(f"{where}: accepted_phase_skips chỉ nhận pha của {','.join(PHASES)}")
    tcs = run.get("tc")
    if not isinstance(tcs, list) or not tcs or not all(isinstance(t, str) and TC.match(t) for t in tcs):
        out.append(f"{where}: tc phải là danh sách TC-xxx không rỗng")
    return out


def validate(data):
    """Problems of a scope document (empty list = valid)."""
    if not isinstance(data, dict) or not isinstance(data.get("features"), dict) or not data["features"]:
        return ["features phải là object không rỗng"]
    out = []
    for name, f in data["features"].items():
        if not isinstance(f, dict):
            out.append(f"features.{name} phải là object")
            continue
        runs = f.get("runs")
        if not isinstance(runs, dict) or not runs:
            out.append(f"features.{name}.runs phải là object không rỗng")
            runs = {}
        for v, run in runs.items():
            where = f"features.{name}.runs.{v}"
            if v not in env.VERSIONS:
                out.append(f"{where}: bản {v} ngoài {', '.join(env.VERSIONS)}")
            out += _run_issues(where, run if isinstance(run, dict) else {})
        for key in ("properties", "negative"):
            m = f.get(key, {})
            if not isinstance(m, dict):
                out.append(f"features.{name}.{key} phải là object")
                continue
            for v, tcs in m.items():
                if v not in env.VERSIONS:
                    out.append(f"features.{name}.{key}: bản {v} ngoài {', '.join(env.VERSIONS)}")
                if not isinstance(tcs, list) or not all(isinstance(t, str) and TC.match(t) for t in tcs):
                    out.append(f"features.{name}.{key}.{v}: cần danh sách TC-xxx")
    return out


def st_args(run):
    """Arguments of `st run` after the spec and --url, built from the run entry only (FG-10)."""
    args = ["--seed", str(run["seed"]), "-n", str(run["max_examples"]), "--workers", "1", "--checks", run["checks"]]
    for x in run.get("exclude_checks", []):
        args += ["--exclude-checks", x["check"]]
    args += ["--phases", ",".join(run["phases"])]
    f = run["filter"]
    if "include_path_regex" in f:
        args += ["--include-path-regex", f["include_path_regex"]]
    else:
        for n in f["include_name"]:
            args += ["--include-name", n]
    return args
