#!/usr/bin/env python3
"""One run of a feature: python scripts/run_tests.py <feature> --draft [--part=properties|fuzz|negative] [--version=<v>]
                        python scripts/run_tests.py <feature> --official     (three parts, both versions; executor only)

Stop with exit 2 before any work when: arguments are wrong (exactly one of --draft / --official; no free Schemathesis
argument: the command comes from fuzz/scope.json only, FG-10); qa-runs/<feature>/ is missing; fuzz/scope.json is
missing, invalid or has no entry for the feature; check_fuzz.py finds an error; an origin of a version is not in
qa-targets.json; a spec file is missing or has another SHA-256; TS_EMAIL / TS_PASSWORD are not set; and, --official
only: a gate label is not filled (Chốt HITL #0 intake.md, #1 q-and-a.md, #2 fuzz-plan.md), a run file is not committed,
the tree is not clean (the record names the commit).
Environment (invalid-env, exit 3, nothing runs): a container not on its pinned digest or a port outside 127.0.0.1;
GET /docs of a version with another SHA-256 than the pinned spec (FG-07); an NC-2 proxy left from an earlier run.
Order for each version (both in fuzz/scope.json order, or --version for a draft):
  properties  stack seed, then pytest tests/properties/<feature>/ --qa-version=<v> with the Hypothesis profile of the
              run (HYP_PROFILE=draft|official), mutation hooks (QA_NC) removed from the environment
  fuzz        stack seed, then Schemathesis from the pinned image in the compose network (seed, -n, --checks all, four
              phases, --workers 1, filter of the scope) into a new empty folder; redact.py; the rules of lib/report.py;
              on a triage run every finding needs a row of qa-runs/<feature>/triage.md (else failed)
  negative    pytest tests/negative-controls/<feature>/ --qa-version=<v>: each NC seeds, runs its control and its break
  always      an NC-2 proxy left after the run makes it invalid-env and is removed
Outcome and exit (lib/record.py): passed 0; failed, incomplete 1; wrong input or closed gate 2; run-error, invalid-env 3.
Record: official qa-runs/<feature>/run-results/run-<UTC>.json; only a valid official run (passed, failed, incomplete)
replaces schemathesis-report/<feature>/<version>/ with its reports (redacted, cassette cut to the failed cases, RUN_ID);
a report that cannot be read or a token left after redaction makes the run a run-error and keeps the old reports.
Draft test-results/fuzz-draft/<feature>/run-<UTC>.json. Raw outputs and logs of every run stay under
test-results/fuzz-<mode>/<feature>/run-<UTC>/ (not committed)."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import check_fuzz  # noqa: E402
import env  # noqa: E402
import gates  # noqa: E402
import record  # noqa: E402
import report  # noqa: E402
import scope as scope_mod  # noqa: E402
import sources  # noqa: E402
import sut  # noqa: E402
from redact import redact_dir  # noqa: E402

ROOT = env.ROOT
PARTS = ("properties", "fuzz", "negative")
RUN_FILES = ["tests", "scripts", "fuzz", "nginx", "docker-compose.yml", "pytest.ini", "requirements.in",
             "requirements.lock", "qa-targets.json", "sut/sources.json"]
FEATURE_FILES = ["requirement/requirement.md", "test-cases.csv", "fuzz-plan.md", "intake.md", "q-and-a.md", "triage.md"]
TEST_DIR = {"properties": "tests/properties", "negative": "tests/negative-controls"}


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        print(f"run_tests: {message}")
        raise SystemExit(2)


def parse_args(argv):
    ap = _Parser(prog="run_tests.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("feature")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--official", dest="mode", action="store_const", const="official")
    mode.add_argument("--draft", dest="mode", action="store_const", const="draft")
    ap.add_argument("--part", choices=PARTS)
    ap.add_argument("--version", choices=list(env.VERSIONS))
    a = ap.parse_args(argv)
    if a.mode == "official" and (a.part or a.version):
        ap.error("--part, --version chỉ dùng với --draft (lần chính thức chạy đủ ba phần trên cả hai bản)")
    return a


def preflight(root, a):
    if not (Path(root) / "qa-runs" / a.feature).is_dir():
        return [f"không có thư mục qa-runs/{a.feature}/"], None
    issues = []
    try:
        feat = scope_mod.feature(scope_mod.load(root), a.feature)
    except scope_mod.ScopeError as e:
        return [str(e)], None
    issues += [f"check_fuzz {x}" for x in check_fuzz.static(root)[0]]
    try:
        for v in env.VERSIONS:
            env.assert_target(env.origin(v), root)
    except env.TargetError as e:
        issues.append(str(e))
    try:
        issues += sources.fetch(root, check=True)[1]
    except (OSError, ValueError) as e:
        issues.append(str(e))
    try:
        env.credentials()
    except env.EnvError as e:
        issues.append(str(e))
    if a.mode == "official":
        issues += gates.gate_issues(root, a.feature)
        issues += [f"chưa commit: {f}" for f in gates.uncommitted(root, RUN_FILES + [f"qa-runs/{a.feature}/{x}" for x in FEATURE_FILES])]
        dirty = gates.dirty_tree(root)
        if dirty:
            issues.append(f"cây chưa sạch ({len(dirty)} file: {', '.join(dirty[:5])}): lần chính thức ghi một commit")
    return issues, feat


def versions_of(feat, a):
    used = set(feat["runs"]) | set(feat.get("properties") or {}) | set(feat.get("negative") or {})
    return [a.version] if a.version else [v for v in env.VERSIONS if v in used]


def environment_issues(root, versions):
    issues = []
    for v in versions:
        issues += sut.container_issues(v, root)
        try:
            pinned = sources.spec_entry(v, root)["sha256"]
            issues += sources.spec_issues(v, docs_sha=sut.docs_sha(v, root),
                                          file_sha=sources.sha256(sources.spec_path(v, root).read_bytes()), pinned=pinned)
        except (OSError, ValueError, sut.SutError, env.TargetError) as e:
            issues.append(f"{v}: không đọc được GET /docs ({e})")
        issues += [f"{v}: proxy NC-2 còn chạy từ lần trước: {n} (python scripts/stack.py down)" for n in sut.leftover_proxies(v)]
    return issues


def run_pytest(root, part, feature, version, mode, run_dir):
    out = run_dir / version / part
    out.mkdir(parents=True, exist_ok=True)
    results = out / "pytest-record.json"
    e = record.scrub_env(os.environ) | {"TS_BASE": env.origin(version), "HYP_PROFILE": mode, "QA_VERSION": version,
                                        "QA_RESULTS_FILE": str(results), "QA_RUN_DIR": str(out),
                                        "PYTHONDONTWRITEBYTECODE": "1"}
    cmd = [sys.executable, "-m", "pytest", "-p", "pytest_record", f"{TEST_DIR[part]}/{feature}", f"--qa-version={version}",
           "-q", "-rA", "--tb=short"]
    r = subprocess.run(cmd, cwd=root, env=e, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (out / "pytest.log").write_text((r.stdout or "") + (r.stderr or ""), encoding="utf-8", newline="\n")
    # NC-1 / NC-2 leave Schemathesis cassettes under QA_RUN_DIR: the debug error page echoes the token (FG-15).
    _, left = redact_dir(out)
    try:
        return json.loads(results.read_text(encoding="utf-8")), r.returncode, left
    except (OSError, ValueError):
        return None, r.returncode, left


def run_fuzz(root, feature, version, run, run_dir, mode, triage_rows):
    p = record.new_part("fuzz", version)
    st_dir = run_dir / version / "st"
    seeded = sut.seed(version, root)
    spec = sources.spec_path(run["spec"], root)
    code, seconds = sut.run_schemathesis(version, spec, st_dir, scope_mod.st_args(run), root=root)
    (st_dir / "meta.json").write_text(json.dumps({"feature": feature, "version": version, "seeded_at": seeded,
                                                  "mode": mode, "st_exit": code, "seconds": seconds}, indent=1),
                                      encoding="utf-8", newline="\n")
    replaced, left = redact_dir(st_dir)
    summary = {"st_exit": code, "seconds": seconds, "seeded_at": seeded, "redacted": replaced}
    if left:
        p["run_error"].append(f"còn {left} token sau khi che (redact.py)")
    try:
        loaded = report.load_run_dir(st_dir)
    except report.ReportError as e:
        p["run_error"].append(f"{e}; st thoát {code}, xem {st_dir.relative_to(root).as_posix()}/stderr.txt")
        return p, summary
    rep = loaded["report"]
    r = report.analyze(rep, run, tested_ops=report.junit_ops(loaded["junit"]), auth_lines=report.auth_lines(loaded["stderr"]),
                       seeded_at=seeded, mode=mode)
    for k in ("run_error", "invalid_env", "incomplete"):
        p[k] += r[k]
    untriaged = report.untriaged(r["findings"], triage_rows, version) if run["role"] == "triage" else []
    p["failed"] += [f"phát hiện chưa triage: {c} {op}" for c, op in untriaged]
    ids = report.case_ids(loaded["junit"])
    summary |= {
        "role": run["role"], "command": rep.get("command"), "schemathesis_version": rep.get("schemathesis_version"),
        "seed": rep.get("seed"), "running_time": rep.get("running_time"), "operations": rep.get("operations"),
        "phases": {k: (v or {}).get("status") for k, v in (rep.get("phases") or {}).items()},
        "test_cases": (rep.get("test_cases") or {}).get("generated"), "auth_lines": report.auth_lines(loaded["stderr"]),
        "auth": rep.get("auth"), "signatures": [list(s) for s in r["findings"]],
        "survey": {**r["survey"], "findings": [list(s) for s in r["survey"]["findings"]]},
        "not_comparable": r["not_comparable"], "accepted": r["accepted"], "cases": r["cases"],
        "case_ids": {f"{c} {op}": v for (c, op), v in sorted(ids.items())},
        "untriaged": [list(s) for s in untriaged],
        "warnings": {k: v for k, v in (rep.get("warnings") or {}).items() if v},
    }
    return p, summary


def stage_reports(st_dir, stage, rid):
    """Official run: report.json, junit.xml, the cassette cut to the failed cases and RUN_ID, redacted, built in stage
    (under test-results/) first. Returns the problems; schemathesis-report/ is replaced only when there are none."""
    try:
        loaded = report.load_run_dir(st_dir)
    except report.ReportError as e:
        return [f"không công bố báo cáo: {e}"]
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)

    def lf(src, name):
        (stage / name).write_text(src.read_text(encoding="utf-8").replace("\r\n", "\n"), encoding="utf-8", newline="\n")

    lf(st_dir / loaded["report_file"], "report.json")
    if loaded["junit"] is not None:
        lf(sorted(st_dir.glob("junit-*.xml"))[0], "junit.xml")
    vcr = sorted(st_dir.glob("vcr-*.yaml"))
    if vcr:
        ids = {i for v in report.case_ids(loaded["junit"]).values() for i in v}
        (stage / "vcr-failures.yaml").write_text(report.vcr_failures(vcr[0].read_text(encoding="utf-8"), keep_ids=ids),
                                                 encoding="utf-8", newline="\n")
    (stage / "RUN_ID").write_text(f"{rid}\n", encoding="utf-8", newline="\n")
    _, left = redact_dir(stage)
    return [f"còn {left} token trong báo cáo sẽ công bố sau khi che (redact.py)"] if left else []


def publish_reports(root, feature, version, st_dir, rid):
    """Stage then replace schemathesis-report/<feature>/<version>/; returns the problems (nothing replaced if any)."""
    stage = Path(st_dir).parent / "publish"
    issues = stage_reports(Path(st_dir), stage, rid)
    if not issues:
        swap_reports(root, feature, version, stage)
    return issues


def swap_reports(root, feature, version, stage):
    dest = Path(root) / "schemathesis-report" / feature / version
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(stage, dest)


def test_entries(part, version, rep):
    return [{"part": part, "version": version, "nodeid": t["nodeid"], "tc": t.get("tc") or [], "outcome": t["outcome"],
             "where": t.get("where"), "exc": t.get("exc"), "crash": t.get("crash"), "properties": t.get("properties") or {}}
            for t in (rep or {}).get("tests") or []]


def bucket_outcome(p):
    for k, o in (("run_error", "error"), ("invalid_env", "error"), ("failed", "failed"), ("incomplete", "incomplete")):
        if p[k]:
            return o
    return "passed"


def main(argv=None, root=ROOT):
    a = parse_args(sys.argv[1:] if argv is None else argv)
    root = Path(root)
    rid = record.run_id()
    issues, feat = preflight(root, a)
    if issues:
        for i in issues:
            print(f"❌ {i}")
        print(f"run_tests: dừng trước khi chạy ({len(issues)} vấn đề), mã thoát 2")
        return 2
    versions = versions_of(feat, a)
    parts = [a.part] if a.part else list(PARTS)
    run_dir = root / "test-results" / f"fuzz-{a.mode}" / a.feature / rid
    run_dir.mkdir(parents=True, exist_ok=True)
    triage_rows, triage_issues = report.parse_triage(root / "qa-runs" / a.feature / "triage.md")
    env_issues = environment_issues(root, versions)
    run_errors = [f"triage.md: {x}" for x in triage_issues]
    result_parts, tests, fuzz, config = [], [], {}, {}
    for v in versions:
        run = feat["runs"].get(v)
        config[v] = {"image": sources.image(v, root), "schemathesis_image": sources.image("schemathesis", root),
                     "spec_sha256": sources.spec_entry(run["spec"] if run else v, root)["sha256"],
                     **({k: run[k] for k in ("seed", "max_examples", "phases", "operations")} if run else {})}
    if not env_issues:
        try:
            for v in versions:
                run = feat["runs"].get(v)
                for part in parts:
                    if part == "fuzz" and run:
                        print(f"[{v}] fuzz: seed, Schemathesis ({len(run['operations'])} operation, n={run['max_examples']}) …", flush=True)
                        p, summary = run_fuzz(root, a.feature, v, run, run_dir, a.mode, triage_rows)
                        fuzz[v] = summary
                        result_parts.append(p)
                        tests.append({"part": "fuzz", "version": v, "nodeid": f"schemathesis::{v}", "tc": run["tc"],
                                      "outcome": bucket_outcome(p)})
                    elif part in TEST_DIR and (feat.get(part) or {}).get(v):
                        want = feat[part][v]
                        print(f"[{v}] {part}: {len(want)} TC …", flush=True)
                        if part == "properties":
                            sut.seed(v, root)
                        rep, _, left = run_pytest(root, part, a.feature, v, a.mode, run_dir)
                        p = record.pytest_part(rep, want, mode=a.mode, part=part, version=v)
                        if left:
                            p["run_error"].append(f"còn {left} token trong đầu ra của phần sau khi che (redact.py)")
                        result_parts.append(p)
                        tests += test_entries(part, v, rep)
        except (sut.SutError, OSError, ValueError) as e:
            run_errors.append(f"bước chạy lỗi: {e}")
        finally:
            for v in versions:
                left = sut.leftover_proxies(v)
                if left:
                    env_issues.append(f"{v}: proxy NC-2 còn sau lần chạy: {', '.join(left)} (đã gỡ)")
                    for n in left:
                        sut.stop_proxy(n)
    def evaluate():
        if result_parts or env_issues or run_errors:
            return record.evaluate(result_parts, env_issues, run_errors)
        return record.evaluate([], run_errors=["không phần nào chạy: fuzz/scope.json không khai TC hay run cho phần, bản đã chọn"])

    res = evaluate()
    if a.mode == "official" and res["valid"] and fuzz:
        # Only a valid official run replaces the committed reports, every version staged before any is replaced.
        staged, problems = {}, []
        for v in fuzz:
            staged[v] = run_dir / v / "publish"
            problems += [f"{v}: {x}" for x in stage_reports(run_dir / v / "st", staged[v], rid)]
        if problems:
            run_errors += problems
            res = evaluate()
        else:
            for v, stage in staged.items():
                swap_reports(root, a.feature, v, stage)
    rec = {"run_id": rid, "mode": a.mode, "feature": a.feature, "outcome": res["outcome"], "valid": res["valid"],
           "reasons": res["reasons"], "commit": gates.head(root), "code_hash": record.code_hash(root),
           "parts": parts, "versions": versions, "config": config, "fuzz": fuzz, "tests": tests,
           "buckets": {p["part"] + "/" + p["version"]: {k: p[k] for k in ("run_error", "invalid_env", "failed", "incomplete")}
                       for p in result_parts}}
    if a.mode == "official":
        dest = root / "qa-runs" / a.feature / "run-results" / f"{rid}.json"
    else:
        dest = root / "test-results" / "fuzz-draft" / a.feature / f"{rid}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = report.redact_text(json.dumps(rec, ensure_ascii=False, indent=1))[0]
    dest.write_text(text + "\n", encoding="utf-8", newline="\n")
    for p in result_parts:
        n_sig = len(fuzz.get(p["version"], {}).get("signatures", [])) if p["part"] == "fuzz" else None
        print(f"  {p['version']}/{p['part']}: {bucket_outcome(p)}" + (f", {n_sig} chữ ký" if n_sig is not None else ""))
    for x in res["reasons"][:30]:
        print(f"  - {x}")
    print(f"run_tests {a.feature} --{a.mode}: {res['outcome']} → {dest.relative_to(root).as_posix()}; mã thoát {record.exit_code(res)}")
    return record.exit_code(res)


if __name__ == "__main__":
    env.utf8_console()
    sys.exit(main())
