"""Builders of fake inputs for the unit tests: Schemathesis reports (shape of the json report of 4.36.5), JUnit text,
VCR cassettes, pytest records of lib/pytest_record.py, a small project tree. No network, no Docker.

A token-shaped value is built at run time (jwt()), never written as a literal: a secret scanner would flag the file."""
import copy
import json
from pathlib import Path

OPS = ["GET /brands", "GET /brands/{brandId}", "DELETE /brands/{brandId}"]
PHASES = ["examples", "coverage", "fuzzing", "stateful"]


def jwt(n=1):
    part = "a" * (12 + n)
    return ".".join(["eyJ" + part, "eyJ" + part[::-1], "s" * 20])


def scope_run(**over):
    run = {
        "role": "triage",
        "spec": "with-bugs",
        "filter": {"include_path_regex": "^/brands"},
        "operations": list(OPS),
        "survey_operations": [],
        "seed": 42,
        "max_examples": 5,
        "phases": list(PHASES),
        "checks": "all",
        "exclude_checks": [],
        "accepted_phase_skips": {},
        "min_cases": 10,
        "tc": ["TC-005"],
    }
    run.update(over)
    return run


def scope(**runs):
    return {
        "about": "unit test scope",
        "features": {
            "demo": {
                "account": "admin",
                "runs": runs or {"with-bugs": scope_run(),
                                 "sprint5": scope_run(role="reference", spec="sprint5", tc=["TC-006"])},
                "properties": {"with-bugs": ["TC-001"], "sprint5": ["TC-002"]},
                "negative": {"with-bugs": ["TC-003"], "sprint5": ["TC-004"]},
            }
        },
    }


def command(run, extra=""):
    f = run["filter"]
    filt = (f"--include-path-regex {f['include_path_regex']}" if "include_path_regex" in f
            else " ".join(f"--include-name {n}" for n in f["include_name"]))  # recorded unquoted by Schemathesis
    excl = "".join(f" --exclude-checks {c['check']}" for c in run.get("exclude_checks", []))
    return (f"st run /spec/{run['spec']}.json --url http://web --seed {run['seed']} -n {run['max_examples']} --workers 1 "
            f"--checks {run['checks']}{excl} --phases {','.join(run['phases'])} --report json,junit,vcr,ndjson "
            f"--report-dir /out --no-color {filt}{extra}").strip()


def st_report(run=None, **over):
    run = run or scope_run()
    ops = run["operations"]
    rep = {
        "schemathesis_version": "4.36.5",
        "command": command(run),
        "seed": run["seed"],
        "started_at": "2026-12-24T17:59:00.613309+00:00",
        "running_time": 9.1,
        "stop_reason": "completed",
        "complete": True,
        "exit_code": 1,
        "operations": {"total": 57, "selected": len(ops), "tested": len(ops), "errored": 0, "skipped": 0,
                       "skip_reasons": []},
        "phases": {p: {"status": "failure", "skip_reason": None} for p in PHASES},
        "test_cases": {"generated": 120, "with_failures": 2, "unique_failures": 2, "without_checks": 0, "errored": 0},
        "failures": [
            {"type": "ServerError", "code": "ST101", "title": "Server error", "severity": "critical", "count": 1,
             "operations": [ops[1]]},
            {"type": "JsonSchemaError", "code": "ST108", "title": "Response violates schema", "severity": "high",
             "count": 1, "operations": [ops[0]]},
        ],
        "errors": [],
        "baseline": None,
        "filtered": 0,
        "warnings": {k: [] for k in ("missing_auth", "base_url_mismatch", "missing_test_data", "validation_mismatch",
                                     "unmatched_filter", "low_valid_rate", "not_served", "rate_limited")},
        "valid_rates": {op: {"fuzzing": {"accepted": 5, "unreachable": 0, "conflicts": 0, "rejected": 3}} for op in ops},
        "auth": {"reauth_count": 0, "reauth_broke": False},
    }
    for k, v in over.items():
        rep[k] = v
    return rep


def junit(ops=OPS, failures=None):
    """failures: {op: [(case_id, [codes])]} -> JUnit text in the layout of Schemathesis 4.36."""
    failures = failures if failures is not None else {OPS[1]: [("XbWdFI", ["ST101"])], OPS[0]: [("lMSIud", ["ST108"])]}
    out = ['<?xml version="1.0" encoding="utf-8"?>', '<testsuites>', '<testsuite name="schemathesis">']
    for op in list(ops) + ["Stateful tests"]:
        cases = failures.get(op, [])
        if not cases:
            out.append(f'<testcase name="{op}" time="0.1"/>')
            continue
        codes = sorted({c for _, cs in cases for c in cs})
        body = "\n\n".join(f"{i}. Test Case ID: {cid}\n\n" + "\n".join(f"- {c} Title" for c in cs)
                           for i, (cid, cs) in enumerate(cases, 1))
        out.append(f'<testcase name="{op}" time="0.1"><failure type="failure" message="{", ".join(codes)}">{body}'
                   '</failure></testcase>')
    out += ["</testsuite>", "</testsuites>"]
    return "\n".join(out)


def vcr(case_id="XbWdFI", method="PUT", uri="http://web/brands/3", body='{"name": "x"}', code="500", auth=True,
        leak=False):
    headers = ['      "User-Agent":', '      - "schemathesis/4.36.5"']
    if auth:
        headers += ['      "Authorization":', '      - "[Filtered]"']
    headers += ['      "Content-Type":', '      - "application/json"']
    resp = f"<pre>Authorization: Bearer {jwt()}</pre>" if leak else "{}"
    return "\n".join([
        "command: 'st run'", "recorded_with: 'Schemathesis 4.36.5'", "seed: 42", "http_interactions:",
        "- id: 'okCase'", "  status: 'SUCCESS'", "  request:", "    uri: 'http://web/brands'", "    method: 'GET'",
        "    headers:", '      "Accept":', '      - "*/*"', "", "  response:", "    status:", "      code: '200'",
        "    body:", "      encoding: 'utf-8'", '      string: "[]"',
        f"- id: '{case_id}'", "  status: 'FAILURE'", "  request:", f"    uri: '{uri}'", f"    method: '{method}'",
        "    headers:", *headers, "",
        "    body:", "      encoding: 'utf-8'", "      string: " + json.dumps(body),
        "  response:", "    status:", f"      code: '{code}'", '      message: "Error"', "    body:",
        "      encoding: 'utf-8'", "      string: " + json.dumps(resp), "    http_version: '1.1'", ""])


def pytest_report(tests, collected=None, exitstatus=None, profile="official", derandomize=True, database=None,
                  collect_skipped=()):
    """Record of lib/pytest_record.py: tests = [(nodeid, outcome, [tc])]."""
    rows = [{"nodeid": n, "outcome": o, "tc": tc, "version": [], "where": None, "exc": None, "crash": None,
             "properties": {}} for n, o, tc in tests]
    failing = any(o == "failed" for _, o, _ in tests)
    return {"collected": len(rows) if collected is None else collected,
            "exitstatus": (1 if failing else 0) if exitstatus is None else exitstatus,
            "tests": rows, "collect_skipped": list(collect_skipped), "collect_errors": [],
            "hypothesis": {"profile": profile, "derandomize": derandomize, "database": database, "max_examples": 30,
                           "version": "6.178.0"}}


def write(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    return p


def deep(d):
    return copy.deepcopy(d)
