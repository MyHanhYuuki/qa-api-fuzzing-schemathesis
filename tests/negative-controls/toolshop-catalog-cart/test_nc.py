"""Negative controls of the feature toolshop-catalog-cart: each one runs a child process and passes only when it is red in the
right place (FG-14).

  NC-1 (TC-006)  copy of the spec with a fake required field in GET /products/{productId}: the break adds exactly
                 ST108 on that operation to the signatures of the control (same seed, freshly seeded database)
  NC-2 (TC-007)  mutation proxy answering 500 for GET /brands/{brandId}: the break adds exactly ST101 on it
  NC-3 (TC-008)  PR-2 with its oracle reversed (QA_NC=NC-3): the child pytest fails and prints the shrunk example
  NC-4 (TC-009)  PR-5 with a wrong model (QA_NC=NC-4, sprint5): the child fails with a short add → add sequence
Outputs of the child runs go under QA_RUN_DIR (set by run_tests.py). Each test records "negative_control" with the
signatures added by the break or the shrunk example: compare_draft.py compares them with the official run."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import env
import nc
import report
import sources
import sut

import nc1_spec

HERE = Path(__file__).resolve().parent
RUN_DIR = Path(os.environ.get("QA_RUN_DIR") or env.ROOT / "test-results" / "nc-local")
SEED = ["--seed", "42", "--workers", "1"]


def signatures(version, spec, out, args, url=env.INNER_URL):
    """Seed, run Schemathesis, return the set of signatures; a run that is not complete fails the control."""
    sut.seed(version)
    code, _ = sut.run_schemathesis(version, spec, out, SEED + args, url=url)
    loaded = report.load_run_dir(out)
    rep = loaded["report"]
    assert rep.get("complete") and not rep.get("errors"), f"st thoát {code}, báo cáo không trọn: {out}"
    assert report.auth_lines(loaded["stderr"]) >= 1, "hook không lấy được token"
    return report.signatures(rep)


def child_pytest(test_file, case, version):
    out = RUN_DIR / case
    out.mkdir(parents=True, exist_ok=True)
    results = out / "record.json"
    e = dict(os.environ) | {"QA_NC": case, "QA_RESULTS_FILE": str(results), "TS_BASE": env.origin(version),
                            "QA_VERSION": version, "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([sys.executable, "-m", "pytest", "-p", "pytest_record", str(test_file), f"--qa-version={version}",
                        "-q", "--tb=short"], cwd=env.ROOT, env=e, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    (out / "pytest.log").write_text(r.stdout + r.stderr, encoding="utf-8", newline="\n")
    rec = json.loads(results.read_text(encoding="utf-8"))
    return rec, r.stdout + r.stderr


def falsifying(output):
    """Shrunk example printed by Hypothesis ("Falsifying example: …" for @given, "Failing test case: <state machine>"
    for a state machine), as the lines that follow the marker in the failure report of pytest. The "Explanation:" block
    of Hypothesis that may follow is cut: it names the absolute path of the test file on the machine, which must not
    reach the run record (privacy, published repository)."""
    lines = output.splitlines()
    for i, line in enumerate(lines):
        body = re.sub(r"^E\s{0,3}", "", line)
        if body.startswith(("Falsifying example", "Failing test case")):
            out = [body]
            for nxt in lines[i + 1:]:
                if not nxt.startswith("E ") and not nxt.startswith("    "):
                    break
                if re.sub(r"^E\s{0,3}", "", nxt).startswith("Explanation:"):
                    break
                out.append(re.sub(r"^E\s{0,3}", "", nxt))
            return "\n".join(out).strip()
    return ""


@pytest.mark.tc("TC-006")
@pytest.mark.version("with-bugs")
def test_nc1_fake_required_field(record_property):
    folder = RUN_DIR / "nc1"
    folder.mkdir(parents=True, exist_ok=True)
    src = sources.spec_path("with-bugs")
    control = nc1_spec.mutate(src, folder / "control.json", broken=False)
    broken = nc1_spec.mutate(src, folder / "broken.json", broken=True)
    args = ["-n", "30", "--checks", "response_schema_conformance", "--phases", "examples,fuzzing",
            "--include-name", "GET /products/{productId}"]
    a = signatures("with-bugs", control, folder / "control", args)
    b = signatures("with-bugs", broken, folder / "broken", args)
    ok, msg = nc.nc_verdict(a, b, nc1_spec.EXPECTED)
    record_property("negative_control", {"case": "NC-1", "added": sorted(map(list, b - a)), "expected": sorted(map(list, nc1_spec.EXPECTED))})
    assert ok, msg


@pytest.mark.tc("TC-007")
@pytest.mark.version("with-bugs")
def test_nc2_mutation_proxy(record_property):
    folder = RUN_DIR / "nc2"
    spec = sources.spec_path("with-bugs")
    args = ["-n", "20", "--checks", "not_a_server_error", "--phases", "examples,fuzzing", "--include-path-regex", "^/brands"]
    a = signatures("with-bugs", spec, folder / "control", args)
    name = sut.start_proxy("with-bugs", HERE / "nc2_proxy.py",
                           {"NC2_UPSTREAM": env.INNER_URL, "NC2_METHOD": "GET", "NC2_PATH_REGEX": r"^/brands/(?!search$)[^/]+$"})
    try:
        b = signatures("with-bugs", spec, folder / "broken", args, url=f"http://{sut.PROXY_PREFIX}:8080")
    finally:
        sut.stop_proxy(name)
    expected = {("ST101", "GET /brands/{brandId}")}
    ok, msg = nc.nc_verdict(a, b, expected)
    record_property("negative_control", {"case": "NC-2", "added": sorted(map(list, b - a)), "expected": sorted(map(list, expected))})
    assert ok, msg


@pytest.mark.tc("TC-008")
@pytest.mark.version("with-bugs")
def test_nc3_reversed_sort_oracle(record_property):
    sut.seed("with-bugs")
    # Only the property itself: the data guard of the file (test_pr2_sorted_list_spans_pages) has no NC-3 hook.
    pr2 = env.ROOT / "tests/properties/toolshop-catalog-cart/test_pr2_sort.py"
    rec, output = child_pytest(f"{pr2}::test_pr2_price_ascending_across_pages", "NC-3", "with-bugs")
    failed = [t["nodeid"] for t in rec["tests"] if t["outcome"] == "failed"]
    shrunk = falsifying(output)
    record_property("negative_control", {"case": "NC-3", "failed": failed, "shrunk": shrunk})
    assert len(rec["tests"]) == 1 and len(failed) == 1, f"PR-2 phải đỏ đúng một test: {rec['tests']}"
    assert nc.shrunk(shrunk, ["brand=None", "page=1"]), f"không có ví dụ thu nhỏ brand=None, page=1: {shrunk!r}"


@pytest.mark.tc("TC-009")
@pytest.mark.version("sprint5")
def test_nc4_wrong_cart_model(record_property):
    sut.seed("sprint5")
    rec, output = child_pytest(env.ROOT / "tests/properties/toolshop-catalog-cart/test_pr5_cart.py", "NC-4", "sprint5")
    failed = [t["nodeid"] for t in rec["tests"] if t["outcome"] == "failed"]
    shrunk = falsifying(output)
    record_property("negative_control", {"case": "NC-4", "failed": failed, "shrunk": shrunk})
    assert len(rec["tests"]) == 1 and len(failed) == 1, f"PR-5 phải đỏ đúng một test: {rec['tests']}"
    steps = [s for s in re.findall(r"state\.(\w+)\(", shrunk) if s not in ("matches_model", "teardown", "new_cart")]
    assert steps == ["add", "add"] and len(set(re.findall(r"add\(idx=(\d+)", shrunk))) == 1, f"chuỗi thu nhỏ khác add → add: {shrunk}"
