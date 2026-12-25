"""Outcome table and exit codes (lib/record.py), triage rules (lib/report.py), human gates (lib/gates.py)."""
from datetime import date

import fakes
import gates
import record
import report

TODAY = date(2026, 12, 25)


def part(**kw):
    base = {"part": "fuzz", "version": "with-bugs", "run_error": [], "invalid_env": [], "failed": [], "incomplete": []}
    base.update(kw)
    return base


def test_outcome_order_and_exit_codes():
    cases = [
        ([part(run_error=["x"], invalid_env=["y"], failed=["z"])], "run-error", 3),
        ([part(invalid_env=["y"], failed=["z"], incomplete=["w"])], "invalid-env", 3),
        ([part(failed=["z"], incomplete=["w"])], "failed", 1),
        ([part(incomplete=["w"])], "incomplete", 1),
        ([part()], "passed", 0),
    ]
    for parts, outcome, code in cases:
        r = record.evaluate(parts)
        assert r["outcome"] == outcome
        assert record.exit_code(r) == code
        assert r["valid"] is (outcome in ("passed", "failed", "incomplete"))


def test_environment_issue_and_run_error_outside_parts():
    assert record.evaluate([part()], env_issues=["digest"])["outcome"] == "invalid-env"
    assert record.evaluate([part()], run_errors=["proxy failed"])["outcome"] == "run-error"


def test_no_part_ran_is_run_error():
    assert record.evaluate([])["outcome"] == "run-error"


def test_pytest_part_failed_test_is_failed_and_exit_mismatch_is_run_error():
    rep = fakes.pytest_report([("t::a", "failed", ["TC-001"])])
    assert record.pytest_part(rep, ["TC-001"], mode="draft", part="negative", version="with-bugs")["failed"]
    rep2 = fakes.pytest_report([("t::a", "failed", ["TC-001"])], exitstatus=0)
    assert record.pytest_part(rep2, ["TC-001"], mode="draft", part="negative", version="with-bugs")["run_error"]
    rep3 = fakes.pytest_report([("t::a", "passed", [])])
    assert record.pytest_part(rep3, [], mode="draft", part="negative", version="with-bugs")["run_error"]


def test_scrub_env_removes_mutation_hook():
    env = record.scrub_env({"QA_NC": "NC-3", "PATH": "x", "HYP_PROFILE": "draft"})
    assert "QA_NC" not in env and env["PATH"] == "x"


TRIAGE = """# Triage

| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |
|---|---|---|---|---|---|
| `ST101 GET /brands/{brandId}` | chỉ with-bugs | real-bug | XbWdFI | 500 với id hợp lệ | BUG-01 |
| `ST108 GET /brands` | cả hai | spec-drift | lMSIud | tên brand kiểu số | Q3 |
| `ST204 *` | cả hai | noise | – | TRACE trả 405 không Allow | Q4 |
"""


def test_triage_rows_and_untriaged(tmp_path):
    f = fakes.write(tmp_path, "triage.md", TRIAGE)
    rows, issues = report.parse_triage(f)
    assert issues == [] and len(rows) == 3
    findings = [("ST101", "GET /brands/{brandId}"), ("ST108", "GET /brands"), ("ST204", "PUT /brands/{brandId}"),
                ("ST103", "PUT /brands/{brandId}")]
    assert report.untriaged(findings, rows) == [("ST103", "PUT /brands/{brandId}")]


def test_triage_rejects_bad_kind_and_missing_links(tmp_path):
    bad = TRIAGE.replace("| real-bug | XbWdFI | 500 với id hợp lệ | BUG-01 |", "| real-bug | XbWdFI | 500 | – |")
    bad = bad.replace("| noise |", "| maybe |")
    rows, issues = report.parse_triage(fakes.write(tmp_path, "triage.md", bad))
    text = " | ".join(issues)
    assert "BUG-" in text and "maybe" in text


def test_triage_missing_file_means_every_finding_untriaged(tmp_path):
    rows, issues = report.parse_triage(tmp_path / "triage.md")
    assert rows == [] and report.untriaged([("ST101", "GET /x")], rows) == [("ST101", "GET /x")]


def write_gates(root, feature="demo", **labels):
    base = f"qa-runs/{feature}"
    defaults = {"0": "2026-12-20, Người duyệt", "1": "2026-12-20, Người duyệt", "2": "2026-12-20, Người duyệt"}
    defaults.update(labels)
    fakes.write(root, f"{base}/intake.md", f"# x\n\n- **Chốt HITL #0**: {defaults['0']}\n")
    fakes.write(root, f"{base}/q-and-a.md", f"# x\n\n- **Chốt HITL #1**: {defaults['1']}\n" + labels.get("table", ""))
    fakes.write(root, f"{base}/fuzz-plan.md", f"# x\n\n- **Chốt HITL #2**: {defaults['2']}\n")


def test_gates_filled_forms(tmp_path):
    write_gates(tmp_path)
    assert gates.gate_issues(tmp_path, "demo", today=TODAY) == []
    write_gates(tmp_path, **{"0": "gộp HITL #1, 2026-12-20, Người duyệt"})
    assert gates.gate_issues(tmp_path, "demo", today=TODAY) == []


def test_gates_refuse_placeholder_future_and_negation(tmp_path):
    for value in ("<ngày, người duyệt>", "2027-01-01, Người duyệt", "2026-12-20, chưa duyệt", ""):
        write_gates(tmp_path, **{"2": value})
        assert gates.gate_issues(tmp_path, "demo", today=TODAY), value


def test_gates_delegated_form_needs_table_row(tmp_path):
    label = "ủy quyền cho qa-reviewer, xem bảng Cổng ủy quyền"
    write_gates(tmp_path, **{"2": label})
    assert any("Cổng ủy quyền" in x for x in gates.gate_issues(tmp_path, "demo", today=TODAY))
    table = ("\n## Cổng ủy quyền\n\n| Cổng | Người được ủy quyền | Ngày ủy quyền |\n|---|---|---|\n"
             "| HITL #2 | qa-reviewer | 2026-12-21 |\n")
    write_gates(tmp_path, table=table, **{"2": label})
    assert gates.gate_issues(tmp_path, "demo", today=TODAY) == []
    write_gates(tmp_path, table=table.replace("qa-reviewer |", "test-impl |"), **{"2": label})
    assert any("test-impl" in x for x in gates.gate_issues(tmp_path, "demo", today=TODAY))


def test_environment_issue_before_any_part_is_invalid_env():
    # Seen on a real run: a spec SHA-256 mismatch stopped every part and the run came out as run-error ("no part ran")
    r = record.evaluate([], env_issues=["with-bugs: GET /docs SHA-256 khác bản ghim"])
    assert r["outcome"] == "invalid-env" and "GET /docs" in r["reasons"][0]


def test_triage_star_only_alone_and_only_for_noise(tmp_path):
    # QA9B-09: "ST101 *" (real-bug) or "ST101 GET /*" would mark every new 5xx as triaged.
    wide = TRIAGE + "| `ST101 *` | cả hai | real-bug | – | mọi 500 | BUG-01 |\n| `ST108 GET /*` | cả hai | noise | – | x | Q4 |\n"
    rows, issues = report.parse_triage(fakes.write(tmp_path, "triage.md", wide))
    text = " | ".join(issues)
    assert "ST101 *" in text and "GET /*" in text
    new = [("ST101", "PUT /brands/{brandId}"), ("ST108", "GET /brands/{brandId}")]
    assert report.untriaged(new, rows) == new


def test_triage_row_only_for_other_version_does_not_cover(tmp_path):
    only5 = TRIAGE.replace("| chỉ with-bugs | real-bug |", "| chỉ sprint5 | real-bug |")
    rows, _ = report.parse_triage(fakes.write(tmp_path, "triage.md", only5))
    sig = [("ST101", "GET /brands/{brandId}")]
    assert report.untriaged(sig, rows, version="with-bugs") == sig
    assert report.untriaged(sig, rows, version="sprint5") == []
