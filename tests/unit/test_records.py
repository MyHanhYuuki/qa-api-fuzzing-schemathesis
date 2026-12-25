"""compare_draft.py, build_rtm.py (Bug column), diff_versions.py on fake run records."""
import json

import build_rtm
import compare_draft
import csvutil
import diff_versions
import fakes
import record


def run(mode="official", run_id="run-20261225T010000Z", sigs=None, tests=None, outcome="passed", code_hash="h",
        config=None, parts=("properties", "fuzz", "negative"), versions=("with-bugs", "sprint5")):
    sigs = sigs if sigs is not None else {"with-bugs": [["ST101", "GET /brands/{brandId}"]], "sprint5": []}
    tests = tests if tests is not None else [
        {"part": "properties", "version": "with-bugs", "nodeid": "t::pr2", "tc": ["TC-001"], "outcome": "passed"},
        {"part": "negative", "version": "with-bugs", "nodeid": "t::nc1", "tc": ["TC-003"], "outcome": "passed",
         "properties": {"negative_control": [{"case": "NC-1", "added": [["ST108", "GET /products/{productId}"]]}]}},
    ]
    config = config or {v: {"seed": 42, "max_examples": 50, "image": "img@sha256:1", "spec_sha256": "s" + v}
                        for v in versions}
    return {"run_id": run_id, "mode": mode, "outcome": outcome, "valid": outcome in record.VALID, "reasons": [],
            "code_hash": code_hash, "config": config, "parts": list(parts), "versions": list(versions),
            "fuzz": {v: {"signatures": s} for v, s in sigs.items()}, "tests": tests}


def test_compare_same_runs():
    assert compare_draft.compare(run(mode="draft", run_id="run-20261225T020000Z"), run()) == (0, [])


def test_compare_other_configuration_is_exit_2():
    d = run(mode="draft", run_id="run-20261225T020000Z")
    d["config"]["with-bugs"]["max_examples"] = 20
    code, problems = compare_draft.compare(d, run())
    assert code == 2 and "max_examples" in problems[0]


def test_compare_signature_test_and_nc_differences_are_exit_1():
    d = run(mode="draft", run_id="run-20261225T020000Z", sigs={"with-bugs": [], "sprint5": []})
    code, problems = compare_draft.compare(d, run())
    assert code == 1 and any("ST101" in p for p in problems)
    d2 = run(mode="draft", run_id="run-20261225T020000Z")
    d2["tests"][0]["outcome"] = "failed"
    assert compare_draft.compare(d2, run())[0] == 1
    d3 = run(mode="draft", run_id="run-20261225T020000Z")
    d3["tests"][1]["properties"]["negative_control"][0]["added"] = [["ST108", "GET /brands"]]
    code, problems = compare_draft.compare(d3, run())
    assert code == 1 and any("NC-1" in p for p in problems)


def test_compare_shrunk_example_ignores_ids():
    o = run()
    o["tests"].append({"part": "negative", "version": "sprint5", "nodeid": "t::nc4", "tc": ["TC-004"],
                       "outcome": "passed", "properties": {"negative_control": [
                           {"case": "NC-4", "shrunk": "add(pid='01kme3r7v1jbz8x2qk0n3e5w7a', qty=1)"}]}})
    d = json.loads(json.dumps(o))
    d["mode"], d["run_id"] = "draft", "run-20261225T020000Z"
    d["tests"][-1]["properties"]["negative_control"][0]["shrunk"] = "add(pid='01kme9zzzzzzzzzzzzzzzzzzzz', qty=1)"
    assert compare_draft.compare(d, o) == (0, [])


def test_compare_without_official_needs_full_passed_draft():
    full = run(mode="draft")
    assert compare_draft.compare(full, None) == (0, [])
    part = run(mode="draft", parts=("fuzz",))
    assert compare_draft.compare(part, None)[0] == 1
    assert compare_draft.compare(run(mode="draft", outcome="failed"), None)[0] == 1


def test_compare_invalid_or_stale_draft():
    assert compare_draft.compare(run(mode="draft", outcome="run-error"), run())[0] == 1
    assert compare_draft.compare(run(mode="draft", run_id="run-20261224T000000Z"), run())[0] == 1


def feature(tmp_path):
    fakes.write(tmp_path, "qa-runs/demo/requirement/requirement.md", "# R\n\n- **AC-1**: a\n- **AC-2**: b\n")
    head = ",".join(csvutil.TC_HEADER)
    rows = ["TC-001,VP-01,PR-2,,,,,high,property,PBT,automatable,AC-1,,approved,,,properties,with-bugs,PR-2",
            "TC-003,VP-02,NC-1,,,,,high,negative,EG,automatable,AC-2,,approved,,,negative,with-bugs,NC-1",
            "TC-005,VP-03,Fuzz,,,,,high,fuzz,Fuzz,automatable,AC-2,,approved,,,fuzz,with-bugs,FR-01"]
    fakes.write(tmp_path, "qa-runs/demo/test-cases.csv", "\n".join([head, *rows]) + "\n")
    fakes.write(tmp_path, "qa-runs/demo/defects.md", "# D\n\n| Bug | TC | Trạng thái | AC |\n|---|---|---|---|\n"
                "| BUG-01 | TC-005 | Mở | AC-2 |\n")
    return tmp_path


def test_build_rtm_with_bug_column(tmp_path):
    root = feature(tmp_path)
    r = run(code_hash=record.code_hash(root))
    r["tests"].append({"part": "fuzz", "version": "with-bugs", "nodeid": "schemathesis::with-bugs", "tc": ["TC-005"],
                       "outcome": "passed"})
    fakes.write(root, "qa-runs/demo/run-results/run-20261225T010000Z.json", json.dumps(r))
    res, warns = build_rtm.build(root, "demo")
    text = (root / "qa-runs/demo/rtm.md").read_text(encoding="utf-8")
    assert res["TC-001"]["status"] == "Passed" and res["TC-005"]["status"] == "Passed"
    assert "| Bug |" in text and "BUG-01 (Mở)" in text


def test_build_rtm_ignores_drafts_and_old_code(tmp_path):
    root = feature(tmp_path)
    fakes.write(root, "qa-runs/demo/run-results/run-20261225T010000Z.json", json.dumps(run(code_hash="old")))
    res, _ = build_rtm.build(root, "demo")
    assert res["TC-001"]["status"] == "Hết hiệu lực"
    fakes.write(root, "qa-runs/demo/run-results/run-20261225T010000Z.json",
                json.dumps(run(mode="draft", code_hash=record.code_hash(root))))
    res, _ = build_rtm.build(root, "demo")
    assert "TC-001" not in res


def test_diff_versions_categories():
    shared = ["GET /brands", "GET /brands/{brandId}", "PUT /brands/{brandId}"]
    base = {("ST108", "GET /brands"), ("ST101", "PUT /brands/{brandId}"), ("ST101", "GET /x-only-base")}
    other = {("ST108", "GET /brands"), ("ST204", "GET /brands/{brandId}")}
    acc_b = {"GET /brands": 3, "GET /brands/{brandId}": 4, "PUT /brands/{brandId}": 2}
    acc_o = {"GET /brands": 3, "GET /brands/{brandId}": 1, "PUT /brands/{brandId}": 0}
    cat = diff_versions.classify(base, other, acc_b, acc_o, shared)
    assert cat[("ST108", "GET /brands")] == "cả hai"
    assert cat[("ST204", "GET /brands/{brandId}")] == "chỉ sprint5"
    assert cat[("ST101", "PUT /brands/{brandId}")] == "không so được"
    assert ("ST101", "GET /x-only-base") not in cat


def test_compare_shrunk_example_ignores_object_addresses():
    import nc
    a = "Failing test case: test_pr2(\n    api=<httpx.Client object at 0x000001A2B3C4D5E6>,\n    brand=None,\n)"
    b = a.replace("0x000001A2B3C4D5E6", "0x00000277FFEE1122")
    assert nc.normalize(a) == nc.normalize(b)


def test_compare_survey_findings_differences_are_exit_1():
    # QA9B-13: a new or lost 5xx on a surveyed operation (POST /products on with-bugs) made no difference.
    o = run()
    o["fuzz"]["with-bugs"]["survey"] = {"findings": [["ST101", "POST /products"]]}
    d = json.loads(json.dumps(o))
    d["mode"], d["run_id"] = "draft", "run-20261225T020000Z"
    assert compare_draft.compare(d, o) == (0, [])
    d["fuzz"]["with-bugs"]["survey"]["findings"] = [["ST202", "POST /products"]]
    code, problems = compare_draft.compare(d, o)
    assert code == 1 and any("khảo sát" in p and "ST101" in p for p in problems) \
        and any("khảo sát" in p and "ST202" in p for p in problems)
