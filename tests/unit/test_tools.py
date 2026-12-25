"""fetch_sources (retries, full SHA-256), redact.py, repro.py, report readers, run_tests.py arguments, scope.json."""
import base64
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

import fakes
import redact
import repro
import report
import run_tests
import scope as scope_mod
import sources

BODY = b'{"openapi": "3.0.0"}'
SHA = hashlib.sha256(BODY).hexdigest()


def tree(tmp_path, sha=SHA):
    fakes.write(tmp_path, "sut/sources.json", json.dumps({"files": [
        {"path": "specs/with-bugs.json", "version": "with-bugs", "url": "https://example.org/a.json",
         "sha256": sha}]}))
    return tmp_path


class Opener:
    def __init__(self, *answers):
        self.answers, self.calls = list(answers), 0

    def __call__(self, url):
        self.calls += 1
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return a  # (status, body, headers)


def test_fetch_retries_5xx_429_and_network_errors(tmp_path):
    op = Opener((503, b"", {}), (429, b"", {"Retry-After": "1"}), (200, BODY, {}))
    files, problems = sources.fetch(tree(tmp_path), opener=op, retry_delay=0)
    assert problems == [] and op.calls == 3
    assert (tmp_path / "sut/downloads/specs/with-bugs.json").read_bytes() == BODY
    op2 = Opener(OSError("reset"), (200, BODY, {}))
    (tmp_path / "sut/downloads/specs/with-bugs.json").unlink()
    assert sources.fetch(tmp_path, opener=op2, retry_delay=0)[1] == [] and op2.calls == 2


def test_fetch_does_not_retry_404_and_gives_up_after_three(tmp_path):
    op = Opener((404, b"", {}))
    _, problems = sources.fetch(tree(tmp_path), opener=op, retry_delay=0)
    assert op.calls == 1 and "404" in problems[0]
    op2 = Opener((502, b"", {}), (502, b"", {}), (502, b"", {}))
    _, problems = sources.fetch(tmp_path, opener=op2, retry_delay=0)
    assert op2.calls == 3 and "3" in problems[0]


def test_fetch_wrong_sha_prints_both_in_full_and_deletes(tmp_path):
    pinned = "0" * 15 + "1" + "0" * 48
    op = Opener((200, BODY, {}))
    _, problems = sources.fetch(tree(tmp_path, sha=pinned), opener=op, retry_delay=0)
    assert SHA in problems[0] and pinned in problems[0]
    assert not list((tmp_path / "sut/downloads").rglob("*.json*"))


def test_fetch_check_mode_downloads_nothing(tmp_path):
    op = Opener()
    _, problems = sources.fetch(tree(tmp_path), check=True, opener=op)
    assert op.calls == 0 and "chưa tải" in problems[0]


def test_redact_folder(tmp_path):
    fakes.write(tmp_path, "vcr.yaml", fakes.vcr(leak=True))
    fakes.write(tmp_path, "report.json", json.dumps({"note": "Bearer " + fakes.jwt(2)}))
    assert redact.main([str(tmp_path)]) == 0
    for f in tmp_path.iterdir():
        assert report.count_jwts(f.read_text(encoding="utf-8")) == 0
    assert redact.main([]) == 2


def test_redact_token_inside_base64_body_of_ndjson(tmp_path):
    # Real run 2 (Schemathesis 4.36.5): the ndjson stream stores bodies as {"$base64": …}; the debug error page of a
    # 500 echoes "authorization: Bearer <jwt>" inside it, out of reach of a plain-text search.
    page = f"<html>* **authorization**: Bearer {fakes.jwt(3)}\n</html>".encode()
    encoded = base64.b64encode(page).decode()
    line = json.dumps({"response": {"body": {"$base64": encoded}}, "other": {"$base64": base64.b64encode(b"{}").decode()}})
    assert report.count_jwts(line) == 1
    fakes.write(tmp_path, "ndjson-1.ndjson", line + "\n")
    assert redact.main([str(tmp_path)]) == 0
    out = json.loads((tmp_path / "ndjson-1.ndjson").read_text(encoding="utf-8"))
    body = base64.b64decode(out["response"]["body"]["$base64"]).decode()
    assert report.count_jwts(body) == 0 and report.REDACTED in body and body.startswith("<html>")
    assert base64.b64decode(out["other"]["$base64"]) == b"{}"


def test_vcr_failures_only_keeps_failed_cases():
    text = fakes.vcr()
    cut = report.vcr_failures(text)
    assert "XbWdFI" in cut and "okCase" not in cut and cut.startswith("command:")


def test_repro_builds_curl_on_loopback_without_token():
    case = repro.find_case(fakes.vcr(), "XbWdFI")
    assert case["method"] == "PUT" and case["status"] == 500 and case["auth"] is True
    cmd = repro.curl(case, "http://127.0.0.1:8091")
    assert "http://127.0.0.1:8091/brands/3" in cmd and "$TS_TOKEN" in cmd and "web" not in cmd.split("/brands")[0]
    assert "--data-raw" in cmd
    assert repro.find_case(fakes.vcr(), "nope") is None


def test_junit_readers():
    text = fakes.junit()
    assert report.junit_ops(text) == list(fakes.OPS)
    ids = report.case_ids(text)
    assert ids[("ST101", "GET /brands/{brandId}")] == ["XbWdFI"]


def test_auth_lines():
    assert report.auth_lines("x\n[auth] token ok expires_in=300\n[auth] token ok expires_in=300\n") == 2


def test_run_args():
    a = run_tests.parse_args(["demo", "--draft", "--part=fuzz", "--version=sprint5"])
    assert (a.feature, a.mode, a.part, a.version) == ("demo", "draft", "fuzz", "sprint5")
    for bad in (["demo"], ["demo", "--draft", "--official"], ["demo", "--official", "--part=fuzz"],
                ["demo", "--draft", "--part=x"], ["demo", "--draft", "--", "--baseline", "x"],
                ["demo", "--draft", "--checks", "all"]):
        with pytest.raises(SystemExit) as e:
            run_tests.parse_args(bad)
        assert e.value.code == 2, bad


def test_scope_valid_and_errors():
    assert scope_mod.validate(fakes.scope()) == []
    bad = fakes.scope(**{"v9": fakes.scope_run(), "with-bugs": fakes.scope_run(operations=[], survey_operations=["GET /z"],
                                                                              exclude_checks=[{"check": "x"}])})
    text = " | ".join(scope_mod.validate(bad))
    for needle in ("v9", "operations", "survey_operations", "decision"):
        assert needle in text, needle


def test_vcr_failures_can_keep_only_listed_cases():
    text = fakes.vcr(case_id="AAAAAA") + "\n".join(fakes.vcr(case_id="BBBBBB").split("http_interactions:\n", 1)[1:])
    cut = report.vcr_failures(text, keep_ids={"BBBBBB"})
    assert "BBBBBB" in cut and "AAAAAA" not in cut


def test_publish_normalises_line_endings(tmp_path):
    st = tmp_path / "st"
    fakes.write(st, "json-20261225T000000Z.json", json.dumps(fakes.st_report()))
    (st / "junit-20261225T000000Z.xml").write_bytes(fakes.junit().replace("\n", "\r\n").encode())
    fakes.write(st, "vcr-20261225T000000Z.yaml", fakes.vcr())
    assert run_tests.publish_reports(tmp_path, "demo", "with-bugs", st, "run-x") == []
    dest = tmp_path / "schemathesis-report/demo/with-bugs"
    assert b"\r\n" not in (dest / "junit.xml").read_bytes()
    assert "XbWdFI" in (dest / "vcr-failures.yaml").read_text(encoding="utf-8")


def test_repro_finds_bug_by_signature_not_by_stale_case_id(tmp_path):
    # Case ids are random per run: triage.md holds the id of the run that was triaged; repro.py looks the signature up
    # in the JUnit report of the published run and takes the case id of that run.
    fakes.write(tmp_path, "qa-runs/demo/triage.md", "# T\n\n| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |\n"
                "|---|---|---|---|---|---|\n| `ST101 GET /brands/{brandId}` | with-bugs | real-bug | OLDID1 | 500 | BUG-01 |\n")
    rep = tmp_path / "schemathesis-report/demo/with-bugs"
    fakes.write(rep, "junit.xml", fakes.junit())
    fakes.write(rep, "vcr-failures.yaml", fakes.vcr(case_id="XbWdFI"))
    version, case = repro.locate(tmp_path, "demo", "BUG-01")
    assert version == "with-bugs" and case["id"] == "XbWdFI"


# ---------- run_tests.main, lần chính thức: chỉ công bố báo cáo của lần hợp lệ (QA9B-01, QA9B-02, QA9B-10) ----------
def official_main(tmp_path, monkeypatch, parts, write_st=None, left=0):
    """run_tests.main --official with the Docker steps replaced: parts = {version: fuzz part buckets}."""
    feat = fakes.scope()["features"]["demo"]
    feat = {"account": "admin", "runs": feat["runs"]}
    monkeypatch.setattr(run_tests, "preflight", lambda root, a: ([], feat))
    monkeypatch.setattr(run_tests, "environment_issues", lambda root, versions: [])
    monkeypatch.setattr(run_tests.sources, "image", lambda v, root: "img@sha256:" + "0" * 64)
    monkeypatch.setattr(run_tests.sources, "spec_entry", lambda v, root: {"sha256": "a" * 64})
    monkeypatch.setattr(run_tests.sut, "leftover_proxies", lambda v: [])
    monkeypatch.setattr(run_tests.gates, "head", lambda root: "c0ffee")
    monkeypatch.setattr(run_tests.record, "code_hash", lambda root: "h")
    monkeypatch.setattr(run_tests.record, "run_id", lambda: "run-20261225T000000Z")
    real_redact = run_tests.redact_dir
    monkeypatch.setattr(run_tests, "redact_dir", lambda d: (0, left) if left else real_redact(d))

    def fake_fuzz(root, feature, version, run, run_dir, mode, triage_rows):
        st = run_dir / version / "st"
        (write_st or good_st)(st)
        p = run_tests.record.new_part("fuzz", version)
        for k, v in parts[version].items():
            p[k] += v
        return p, {"signatures": []}

    monkeypatch.setattr(run_tests, "run_fuzz", fake_fuzz)
    old = fakes.write(tmp_path, "schemathesis-report/demo/with-bugs/report.json", '{"old": true}')
    code = run_tests.main(["demo", "--official"], root=tmp_path)
    recs = sorted((tmp_path / "qa-runs/demo/run-results").glob("*.json"))
    return code, old, recs


def good_st(st):
    fakes.write(st, "json-20261225T000000Z.json", json.dumps(fakes.st_report()))
    fakes.write(st, "junit-20261225T000000Z.xml", fakes.junit())


def two_reports_st(st):
    good_st(st)
    fakes.write(st, "json-20261225T000100Z.json", "{}")


def test_official_publish_skips_run_dir_without_one_report(tmp_path, monkeypatch):
    # QA9B-01: st wrote two json reports, run_fuzz recorded the ReportError: run-error 3, the record is written and the
    # reports of the previous official run stay in place (no traceback, no rmtree before reading).
    ok = {"run_error": []}
    bad = {"run_error": ["cần đúng một báo cáo JSON, có 2"]}
    code, old, recs = official_main(tmp_path, monkeypatch, {"with-bugs": bad, "sprint5": ok}, write_st=two_reports_st)
    assert code == 3 and len(recs) == 1
    assert json.loads(recs[0].read_text(encoding="utf-8"))["outcome"] == "run-error"
    assert old.read_text(encoding="utf-8") == '{"old": true}'


def test_official_publish_only_when_run_is_valid(tmp_path, monkeypatch):
    # QA9B-02: with-bugs fuzz is clean but sprint5 has a run error (auth broken): nothing of this run is published.
    code, old, recs = official_main(tmp_path, monkeypatch, {"with-bugs": {}, "sprint5": {"run_error": ["FG-03"]}})
    assert code == 3 and old.read_text(encoding="utf-8") == '{"old": true}'
    assert not (tmp_path / "schemathesis-report/demo/sprint5").exists()


def test_official_valid_run_publishes_with_run_id(tmp_path, monkeypatch):
    code, old, recs = official_main(tmp_path, monkeypatch, {"with-bugs": {}, "sprint5": {}})
    assert code == 0 and "old" not in old.read_text(encoding="utf-8")
    for v in ("with-bugs", "sprint5"):
        assert (tmp_path / f"schemathesis-report/demo/{v}/RUN_ID").read_text(encoding="utf-8").strip() == \
            "run-20261225T000000Z"


def test_official_token_left_after_redaction_is_run_error(tmp_path, monkeypatch):
    # QA9B-10: a token left in the published folder makes the run a run-error (exit 3), not a passed run with a note.
    code, old, recs = official_main(tmp_path, monkeypatch, {"with-bugs": {}, "sprint5": {}}, left=1)
    assert code == 3
    rec = json.loads(recs[0].read_text(encoding="utf-8"))
    assert rec["outcome"] == "run-error" and any("token" in x for x in rec["reasons"])
    assert old.read_text(encoding="utf-8") == '{"old": true}'


def test_pytest_part_outputs_are_redacted(tmp_path, monkeypatch):
    # QA9B-06: NC-1 / NC-2 write Schemathesis cassettes under QA_RUN_DIR (run_dir/<version>/negative/); a debug error
    # page there echoes the admin token. run_pytest redacts the whole part folder and reports a token it cannot remove.
    def fake_run(cmd, cwd, env, **kw):
        out = Path(env["QA_RUN_DIR"])
        fakes.write(out, "nc2/control/vcr-20261225T000000Z.yaml", fakes.vcr(leak=True))
        fakes.write(out, "pytest-record.json", json.dumps(fakes.pytest_report([("t::nc2", "passed", ["TC-007"])])))
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(run_tests.subprocess, "run", fake_run)
    monkeypatch.setattr(run_tests.env, "origin", lambda v: "http://127.0.0.1:8091")
    rep, code, left = run_tests.run_pytest(tmp_path, "negative", "demo", "with-bugs", "draft", tmp_path / "run")
    cassette = tmp_path / "run/with-bugs/negative/nc2/control/vcr-20261225T000000Z.yaml"
    assert left == 0 and report.count_jwts(cassette.read_text(encoding="utf-8")) == 0
    assert rep["tests"][0]["nodeid"] == "t::nc2"
