"""check_docs.py, check_target.py and the static rules of check_fuzz.py on small temporary trees."""
import json

import check_docs
import check_fuzz
import check_target
import csvutil
import fakes

HEADER = ",".join(csvutil.TC_HEADER)
VP = ",".join(csvutil.VP_HEADER)


def project(tmp_path, tc_rows=None, vp_rows=None, readme="# Đồ án\n\nMột câu.\n\n- **A**: b\n"):
    fakes.write(tmp_path, "README.md", readme)
    fakes.write(tmp_path, "qa-runs/demo/requirement/requirement.md", "# R\n\n- **AC-1**: x\n- **AC-2**: y\n")
    rows = tc_rows if tc_rows is not None else [
        "TC-001,VP-01,PR-2,,,,,high,property,PBT,automatable,AC-1,,approved,,,properties,with-bugs,PR-2"]
    fakes.write(tmp_path, "qa-runs/demo/test-cases.csv", "\n".join([HEADER, *rows]) + "\n")
    vps = vp_rows if vp_rows is not None else ["VP-01,property,Sắp xếp,high,AC-1,in,requirement,,with-bugs"]
    fakes.write(tmp_path, "qa-runs/demo/viewpoint.csv", "\n".join([VP, *vps]) + "\n")
    return tmp_path


def codes(msgs):
    return [m.split(" ", 1)[0] for m in msgs]


def test_check_docs_clean_tree(tmp_path):
    errors, warns = check_docs.check(project(tmp_path))
    assert errors == [], errors


def test_check_docs_frame_and_ids(tmp_path):
    rows = ["TC-01,VP-09,x,,,,,high,property,PBT,automatable,AC-7,,approved,,,unit,v9,ZZ-1"]
    errors, _ = check_docs.check(project(tmp_path, tc_rows=rows))
    text = " | ".join(errors)
    for needle in ("TC-01", "VP-09", "AC-7", "unit", "v9", "ZZ-1"):
        assert needle in text, needle


def test_check_docs_header_mismatch(tmp_path):
    p = project(tmp_path)
    fakes.write(p, "qa-runs/demo/test-cases.csv", "tc_id,title\nTC-001,x\n")
    assert "3" in codes(check_docs.check(p)[0])


def test_check_docs_opening_length_rule_12(tmp_path):
    long = "# Đồ án\n\n" + " ".join(["từ"] * 90) + "\n"
    assert any(e.startswith("12 ") for e in check_docs.check(project(tmp_path, readme=long))[0])
    assert check_docs.opening_words("# T\n\nmột hai ba\n\n- **A**: b c\n") == 7


def test_check_docs_run_record_without_gates_and_with_token(tmp_path):
    p = project(tmp_path)
    fakes.write(p, "qa-runs/demo/run-results/run-20261225T000000Z.json",
                json.dumps({"mode": "official", "note": fakes.jwt()}))
    errors = check_docs.check(p)[0]
    assert "6" in codes(errors) and "8" in codes(errors)


def test_check_docs_triage_columns_and_kind(tmp_path):
    p = project(tmp_path)
    fakes.write(p, "qa-runs/demo/triage.md", "# T\n\n| Chữ ký | Loại |\n|---|---|\n| `ST101 GET /x` | bug |\n")
    errors = check_docs.check(p)[0]
    assert any(e.startswith("5 ") for e in errors)


def test_check_docs_privacy(tmp_path):
    p = project(tmp_path)
    fakes.write(p, "qa-runs/demo/intake.md", "# I\n\nNgười: someone@" + "realmail.vn\n")
    assert "7" in codes(check_docs.check(p)[0])
    fakes.write(p, "qa-runs/demo/intake.md", "# I\n\nNgười: qa@example.com\n")
    assert "7" not in codes(check_docs.check(p)[0])


def targets(tmp_path, origins):
    fakes.write(tmp_path, "qa-targets.json", json.dumps({"targets": [{"origin": o} for o in origins]}))
    return tmp_path


def test_check_target_exit_codes(tmp_path):
    root = targets(tmp_path, ["http://127.0.0.1:8091", "http://127.0.0.1:8092"])
    assert check_target.main(["http://127.0.0.1:8091/products"], root=root) == 0
    assert check_target.main(["http://localhost:8092"], root=root) == 0
    assert check_target.main(["http://127.0.0.1:9999"], root=root) == 1
    assert check_target.main(["https://example.com/x"], root=root) == 1
    assert check_target.main([], root=root) == 2


def test_check_target_refuses_public_entries(tmp_path):
    root = targets(tmp_path, ["http://shop.example.org"])
    assert check_target.main(["http://shop.example.org"], root=root) == 2


GOOD_PROPERTY = '''import pytest
from hypothesis import given, strategies as st


@pytest.mark.tc("TC-001")
@pytest.mark.version("with-bugs")
@given(page=st.integers(1, 3))
def test_pr2(api, page):
    assert api.get("/products", params={"page": page}).status_code == 200
'''
GOOD_HOOK = "\n".join(["import schemathesis", "", "", "@schemathesis.auth(refresh_interval=240)", "class A:", "    pass", ""])


def fuzz_tree(tmp_path, prop=GOOD_PROPERTY, hook=GOOD_HOOK, nc="", scope=None, ci=""):
    project(tmp_path)
    fakes.write(tmp_path, "tests/properties/demo/test_pr2.py", prop)
    fakes.write(tmp_path, "fuzz/hooks.py", hook)
    fakes.write(tmp_path, "fuzz/scope.json", json.dumps(scope or fakes.scope()))
    fakes.write(tmp_path, "tests/negative-controls/demo/test_nc.py", nc or "import pytest\n")
    fakes.write(tmp_path, ".github/workflows/checks.yml", ci or "name: checks\n")
    fakes.write(tmp_path, "qa-runs/demo/test-cases.csv", "\n".join([
        HEADER, *[f"TC-00{i},VP-01,x,,,,,high,property,PBT,automatable,AC-1,,approved,,,properties,with-bugs,PR-2"
                  for i in range(1, 7)]]) + "\n")
    return tmp_path


def fz(root):
    errors, warns = check_fuzz.static(root)
    return [e.split(" ", 1)[0] for e in errors], [w.split(" ", 1)[0] for w in warns]


def test_check_fuzz_clean_tree(tmp_path):
    assert fz(fuzz_tree(tmp_path)) == ([], [])


def test_check_fuzz_scope_invalid(tmp_path):
    bad = fakes.scope(**{"with-bugs": fakes.scope_run(seed="x")})
    assert "CF-1" in fz(fuzz_tree(tmp_path, scope=bad))[0]


def test_check_fuzz_baseline_anywhere(tmp_path):
    assert "CF-2" in fz(fuzz_tree(tmp_path, ci="run: st run x --baseline known.json\n"))[0]


def test_check_fuzz_property_without_marks_or_with_settings_override(tmp_path):
    no_tc = GOOD_PROPERTY.replace('@pytest.mark.tc("TC-001")\n', "")
    assert "CF-3" in fz(fuzz_tree(tmp_path, prop=no_tc))[0]
    override = GOOD_PROPERTY.replace("@given", "@settings(derandomize=False)\n@given")
    assert "CF-3" in fz(fuzz_tree(tmp_path, prop=override))[0]


def test_check_fuzz_hard_coded_host(tmp_path):
    host = GOOD_PROPERTY.replace('api.get("/products"', 'httpx.get("http://127.0.0.1:8091/products"')
    assert "CF-4" in fz(fuzz_tree(tmp_path, prop=host))[0]


def test_check_fuzz_nc_writes_downloads_or_publishes_port(tmp_path):
    w = 'open("sut/downloads/specs/with-bugs.json", "w").write("{}")\n'
    assert "CF-5" in fz(fuzz_tree(tmp_path, nc=w))[0]
    p = 'args = ["docker", "run", "-p", "8080:8080", "img"]\n'
    assert "CF-6" in fz(fuzz_tree(tmp_path, nc=p))[0]


def test_check_fuzz_unknown_tc(tmp_path):
    prop = GOOD_PROPERTY.replace("TC-001", "TC-099")
    assert "CF-7" in fz(fuzz_tree(tmp_path, prop=prop))[0]


def test_check_fuzz_hook_refresh_interval(tmp_path):
    assert "CF-8" in fz(fuzz_tree(tmp_path, hook=GOOD_HOOK.replace("240", "600")))[0]
    assert "CF-8" in fz(fuzz_tree(tmp_path, hook="import schemathesis\n"))[0]


def test_check_fuzz_token_in_committed_report(tmp_path):
    root = fuzz_tree(tmp_path)
    fakes.write(root, "schemathesis-report/demo/with-bugs/vcr-failures.yaml", fakes.vcr(leak=True))
    assert "CF-9" in fz(root)[0]


def test_check_fuzz_skip_mark_is_warning(tmp_path):
    prop = GOOD_PROPERTY.replace("@given", "@pytest.mark.skip(reason='later')\n@given")
    assert "CF-10" in fz(fuzz_tree(tmp_path, prop=prop))[1]


def test_check_fuzz_pytest_plugin_flag_is_not_a_port(tmp_path):
    p = 'cmd = [sys.executable, "-m", "pytest", "-p", "pytest_record", "tests"]\n'
    assert "CF-6" not in fz(fuzz_tree(tmp_path, nc=p))[0]


# ---------- QA9B-05: a property over an empty result is vacuously true; each property file has a data guard ----------
def _load(rel):
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / rel
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Api:
    def __init__(self, body):
        self.body = body

    def get(self, path, params=None):
        body = self.body

        class R:
            status_code, text = 200, json.dumps(body)

            def json(self):
                return body
        return R()


def test_property_guards_fail_on_empty_data():
    import pytest as _pytest
    empty = {"data": [], "total": 0, "last_page": 1}
    full = {"data": [{"price": "5.0"}, {"price": "9.5"}], "total": 30, "last_page": 3}
    for rel, name in (("properties/toolshop-catalog-cart/test_pr1_price_range.py", "test_pr1_range_has_products"),
                      ("properties/toolshop-catalog-cart/test_pr2_sort.py", "test_pr2_sorted_list_spans_pages")):
        guard = getattr(_load(rel), name)
        with _pytest.raises(AssertionError):
            guard(_Api(empty))
        guard(_Api(full))


def test_check_docs_unknown_feature_is_exit_2(tmp_path, capsys):
    # QA9B-11: a typo in the feature name read nothing and printed "0 lỗi", exit 0.
    p = project(tmp_path)
    assert check_docs.main(["dmeo"], root=p) == 2
    assert "dmeo" in capsys.readouterr().out
    assert check_docs.main(["demo"], root=p) == 0


def test_csv_saved_with_bom_is_read_and_reported(tmp_path):
    # QA9B-12: a CSV saved by Excel (UTF-8 with BOM) kept "\ufefftc_id" as the first column name.
    p = project(tmp_path)
    f = p / "qa-runs/demo/test-cases.csv"
    f.write_bytes(b"\xef\xbb\xbf" + f.read_bytes())
    header, rows = csvutil.read_csv(f)
    assert header[0] == "tc_id" and rows[0]["tc_id"] == "TC-001"
    errors = check_docs.check(p)[0]
    assert any("BOM" in e and "test-cases.csv" in e for e in errors)


def test_build_rtm_csv_without_tc_id_column_is_a_message(tmp_path, capsys):
    import build_rtm
    p = project(tmp_path)
    f = p / "qa-runs/demo/test-cases.csv"
    f.write_text(f.read_text(encoding="utf-8").replace("tc_id", "id", 1), encoding="utf-8", newline="\n")
    assert build_rtm.main(["demo"], root=p) == 1
    assert "tc_id" in capsys.readouterr().out
