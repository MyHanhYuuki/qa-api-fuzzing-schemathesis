"""Red cases of the checkers: every way a fuzz run could report a false pass (FG-00 → FG-17 of the README table).

Each test feeds a fake Schemathesis report, pytest record or project tree into the code that decides the outcome and
asserts the bucket it lands in (run_error, invalid_env, incomplete) or the checker message."""
import fakes
import nc
import record
import report
import scope as scope_mod
import sources

RUN = fakes.scope_run()
TESTED = list(fakes.OPS)
SEEDED = "2026-12-24T17:58:00+00:00"


def analyze(rep=None, run=None, tested=None, auth=1, seeded=SEEDED, mode="draft"):
    run = run or fakes.scope_run()
    return report.analyze(rep or fakes.st_report(run), run, tested_ops=TESTED if tested is None else tested,
                          auth_lines=auth, seeded_at=seeded, mode=mode)


def joined(r, key):
    return " | ".join(r[key])


# FG-00: baseline, a clean report has no issue and its findings are the signatures of the report
def test_fg00_clean_report_has_no_issue():
    r = analyze()
    assert r["run_error"] == [] and r["invalid_env"] == [] and r["incomplete"] == []
    assert r["findings"] == [("ST101", "GET /brands/{brandId}"), ("ST108", "GET /brands")]


# FG-01: zero operations selected (st exit 2 "No operations matched") or fewer than the scope
def test_fg01_zero_operations_is_run_error():
    rep = fakes.st_report(exit_code=2, operations={"total": 57, "selected": 0, "tested": 0, "errored": 0, "skipped": 0})
    r = analyze(rep, tested=[])
    assert r["run_error"] and "0" in joined(r, "run_error")


def test_fg01_missing_operation_is_run_error():
    r = analyze(tested=TESTED[:2])
    assert any("DELETE /brands/{brandId}" in x for x in r["run_error"])


# FG-02: filters of different kinds are OR-ed by Schemathesis: a wider selection is caught by comparing sets
def test_fg02_extra_operation_is_run_error():
    rep = fakes.st_report(operations={"total": 57, "selected": 4, "tested": 4, "errored": 0, "skipped": 0})
    r = analyze(rep, tested=TESTED + ["GET /products"])
    assert any("GET /products" in x for x in r["run_error"])


def test_fg02_two_filter_kinds_is_run_error():
    rep = fakes.st_report(command=fakes.command(RUN, " --include-method GET"))
    assert any("--include-method" in x for x in analyze(rep)["run_error"])


def test_fg02_include_name_list_read_from_unquoted_command():
    run = fakes.scope_run(filter={"include_name": list(fakes.OPS)})
    assert analyze(fakes.st_report(run), run=run)["run_error"] == []
    short = fakes.st_report(fakes.scope_run(filter={"include_name": fakes.OPS[:2]}))
    assert any("--include-name" in x for x in analyze(short, run=run)["run_error"])


def test_fg02_scope_allows_one_filter_kind():
    bad = fakes.scope(**{"with-bugs": fakes.scope_run(filter={"include_path_regex": "^/b", "include_name": ["GET /b"]})})
    assert any("filter" in x for x in scope_mod.validate(bad))


# FG-03: broken auth, every request 401 "conforms to the spec"
def test_fg03_errors_or_errored_operations_are_run_error():
    assert analyze(fakes.st_report(errors=[{"title": "Authentication Error"}]))["run_error"]
    ops = {"total": 57, "selected": 3, "tested": 3, "errored": 2, "skipped": 0}
    assert analyze(fakes.st_report(operations=ops))["run_error"]


def test_fg03_no_token_line_is_run_error():
    r = analyze(auth=0)
    assert any("[auth] token ok" in x for x in r["run_error"])


def test_fg03_missing_auth_warning_is_incomplete():
    rep = fakes.st_report()
    rep["warnings"]["missing_auth"] = ["DELETE /brands/{brandId}"]
    assert any("missing_auth" in x for x in analyze(rep)["incomplete"])


# FG-04: token expired during a long run (sprint5 token lives 300 s; the hook refreshes every 240 s)
def test_fg04_too_few_token_refreshes_is_run_error():
    rep = fakes.st_report(running_time=600.0)
    assert analyze(rep, auth=1)["run_error"]
    assert not analyze(rep, auth=3)["run_error"]


def test_fg04_reauth_broke_is_run_error():
    rep = fakes.st_report(auth={"reauth_count": 1, "reauth_broke": True})
    assert any("reauth_broke" in x for x in analyze(rep)["run_error"])


# FG-05: -n or the number of generated cases too small
def test_fg05_other_max_examples_in_command_is_run_error():
    rep = fakes.st_report(command=fakes.command(fakes.scope_run(max_examples=1)))
    assert any("-n" in x for x in analyze(rep)["run_error"])


def test_fg05_fewer_cases_than_threshold_is_run_error():
    rep = fakes.st_report(test_cases={"generated": 3, "with_failures": 0, "unique_failures": 0, "without_checks": 0,
                                      "errored": 0})
    assert any("min_cases" in x for x in analyze(rep)["run_error"])


def test_fg05_operation_without_any_case_is_incomplete():
    rep = fakes.st_report()
    rep["valid_rates"]["GET /brands"] = {"fuzzing": {"accepted": 0, "unreachable": 0, "conflicts": 0, "rejected": 0}}
    assert any("GET /brands" in x for x in analyze(rep)["incomplete"])


# FG-06: an operation "passes" while it only ever got 404 / 4xx
def test_fg06_operation_with_no_accepted_case_is_incomplete():
    rep = fakes.st_report()
    rep["valid_rates"]["GET /brands/{brandId}"]["fuzzing"] = {"accepted": 0, "unreachable": 9, "conflicts": 0,
                                                             "rejected": 0}
    assert any("GET /brands/{brandId}" in x for x in analyze(rep)["incomplete"])


def test_fg06_missing_test_data_warning_is_incomplete():
    rep = fakes.st_report()
    rep["warnings"]["missing_test_data"] = ["GET /brands/{brandId}"]
    assert any("missing_test_data" in x for x in analyze(rep)["incomplete"])


def test_fg06_survey_and_reference_operations_do_not_count_as_incomplete():
    run = fakes.scope_run(survey_operations=["GET /brands/{brandId}"])
    rep = fakes.st_report(run)
    rep["valid_rates"]["GET /brands/{brandId}"]["fuzzing"]["accepted"] = 0
    r = analyze(rep, run=run)
    assert r["incomplete"] == [] and "GET /brands/{brandId}" in r["survey"]["no_accepted_case"]
    ref = fakes.scope_run(role="reference")
    rep2 = fakes.st_report(ref)
    rep2["valid_rates"]["GET /brands"]["fuzzing"]["accepted"] = 0
    r2 = analyze(rep2, run=ref)
    assert r2["incomplete"] == [] and r2["not_comparable"] == ["GET /brands"]


# FG-07: the spec does not match the running version
def test_fg07_served_warnings_are_invalid_env():
    for key in ("not_served", "base_url_mismatch", "unmatched_filter"):
        rep = fakes.st_report()
        rep["warnings"][key] = ["x"]
        assert any(key in x for x in analyze(rep)["invalid_env"]), key


def test_fg07_spec_sha_must_match_docs_and_pin():
    pin = "a" * 64
    assert sources.spec_issues("with-bugs", docs_sha=pin, file_sha=pin, pinned=pin) == []
    issues = sources.spec_issues("with-bugs", docs_sha="b" * 64, file_sha=pin, pinned=pin)
    assert issues and "b" * 64 in issues[0] and pin in issues[0]


# FG-08: seed not recorded or different; Hypothesis profile not the official one
def test_fg08_other_seed_is_run_error():
    assert any("seed" in x for x in analyze(fakes.st_report(seed=7))["run_error"])


def test_fg08_official_pytest_needs_official_profile():
    rep = fakes.pytest_report([("t::a", "passed", ["TC-001"])], profile="draft")
    part = record.pytest_part(rep, ["TC-001"], mode="official", part="properties", version="with-bugs")
    assert any("profile" in x for x in part["run_error"])
    rep2 = fakes.pytest_report([("t::a", "passed", ["TC-001"])], derandomize=False)
    assert record.pytest_part(rep2, ["TC-001"], mode="official", part="properties", version="with-bugs")["run_error"]


# FG-09: a check or a phase dropped
def test_fg09_fewer_checks_is_run_error():
    rep = fakes.st_report(command=fakes.command(fakes.scope_run(checks="not_a_server_error")))
    assert any("--checks" in x for x in analyze(rep)["run_error"])


def test_fg09_phase_missing_from_command_is_run_error():
    rep = fakes.st_report(command=fakes.command(fakes.scope_run(phases=["examples", "fuzzing"])))
    assert any("--phases" in x for x in analyze(rep)["run_error"])


def test_fg09_skipped_phase_is_incomplete_unless_accepted():
    rep = fakes.st_report()
    rep["phases"]["stateful"] = {"status": "skipped", "skip_reason": "No links"}
    assert any("stateful" in x for x in analyze(rep)["incomplete"])
    run = fakes.scope_run(accepted_phase_skips={"stateful": "No links"})
    assert analyze(rep, run=run)["incomplete"] == []


def test_fg09_official_scope_needs_four_phases():
    bad = fakes.scope(**{"with-bugs": fakes.scope_run(phases=["fuzzing"])})
    assert any("phases" in x for x in scope_mod.validate(bad))


# FG-10: repeated --checks or a free argument makes the real configuration differ from the declared one
def test_fg10_repeated_checks_is_run_error():
    rep = fakes.st_report(command=fakes.command(RUN, " --checks response_schema_conformance"))
    assert any("--checks" in x for x in analyze(rep)["run_error"])


def test_fg10_command_is_built_from_scope_only():
    args = scope_mod.st_args(RUN)
    assert args[:4] == ["--seed", "42", "-n", "5"]
    assert args.count("--checks") == 1 and "--include-path-regex" in args
    assert "--baseline" not in args and "--max-time" not in args


def test_fg10_any_flag_outside_scope_in_command_is_run_error():
    # QA9B-03, QA9B-08: the recorded command is compared with st_args(run) as a whole, not flag by flag.
    for extra in (" --mode positive", " --max-failures 1", " -x", " --generation-allow-x00 false",
                  " --mode=positive"):
        rep = fakes.st_report(command=fakes.command(RUN, extra))
        assert any(extra.strip().split()[0].split("=")[0] in x for x in analyze(rep)["run_error"]), extra


def test_fg10_command_order_and_include_name_values_do_not_matter():
    run = fakes.scope_run(filter={"include_name": list(fakes.OPS)},
                          exclude_checks=[{"check": "ignored_auth", "decision": "Q3"}])
    assert analyze(fakes.st_report(run), run=run)["run_error"] == []
    moved = "st run /spec/with-bugs.json --no-color --checks all --exclude-checks ignored_auth -n 5 --seed 42 " \
            "--phases examples,coverage,fuzzing,stateful --workers 1 --url http://web --report-dir /out " \
            "--report json,junit,vcr,ndjson " + " ".join(f"--include-name {o}" for o in fakes.OPS)
    assert analyze(fakes.st_report(run, command=moved), run=run)["run_error"] == []


# FG-11: dirty data or old cache: the run needs a seed (migrate:fresh --seed + cache:clear) right before it
def test_fg11_run_without_seed_is_invalid_env():
    assert any("seed" in x for x in analyze(seeded=None)["invalid_env"])


# FG-12: a baseline swallows failures
def test_fg12_baseline_in_command_is_run_error():
    rep = fakes.st_report(command=fakes.command(RUN, " --baseline known.json"))
    assert any("--baseline" in x for x in analyze(rep)["run_error"])


def test_fg12_baseline_key_in_scope_is_rejected():
    bad = fakes.scope(**{"with-bugs": fakes.scope_run(baseline="known.json")})
    assert any("baseline" in x for x in scope_mod.validate(bad))


# FG-13: PR-5 "green" because it was skipped on a version without /carts
def test_fg13_skipped_test_is_incomplete():
    rep = fakes.pytest_report([("t::pr5", "skipped", ["TC-002"])])
    part = record.pytest_part(rep, ["TC-002"], mode="official", part="properties", version="with-bugs")
    assert part["incomplete"] and not part["run_error"]


def test_fg13_module_skipped_at_collection_is_incomplete():
    rep = fakes.pytest_report([("t::a", "passed", ["TC-001"])], collect_skipped=["tests/x.py: no /carts"])
    part = record.pytest_part(rep, ["TC-001"], mode="draft", part="properties", version="with-bugs")
    assert any("no /carts" in x for x in part["incomplete"])


def test_fg13_other_tc_set_than_declared_is_run_error():
    rep = fakes.pytest_report([("t::a", "passed", ["TC-001"])])
    part = record.pytest_part(rep, ["TC-001", "TC-002"], mode="draft", part="properties", version="with-bugs")
    assert any("TC-002" in x for x in part["run_error"])


def test_fg13_zero_tests_is_run_error():
    rep = fakes.pytest_report([], exitstatus=5)
    assert record.pytest_part(rep, ["TC-001"], mode="draft", part="properties", version="with-bugs")["run_error"]


# FG-14: a negative control red in the wrong place
def test_fg14_negative_control_needs_exact_signature_difference():
    a, b, c = ("ST101", "PUT /brands/{brandId}"), ("ST101", "GET /brands/{brandId}"), ("ST101", "GET /brands/search")
    assert nc.nc_verdict({a}, {a, b}, {b})[0] is True
    assert nc.nc_verdict({a}, {a, b, c}, {b})[0] is False  # proxy regex too wide
    assert nc.nc_verdict({a}, {a}, {b})[0] is False  # control stayed green
    assert nc.nc_verdict({a}, {b}, {b})[0] is False  # a real finding disappeared: not the same run


def test_fg14_shrunk_example_must_be_in_output():
    out = "Falsifying example: test_pr2(\n    brand=None,\n    page=1,\n)"
    assert nc.shrunk(out, ["Falsifying example", "brand=None", "page=1"])
    assert not nc.shrunk("AssertionError", ["Falsifying example"])


# FG-15: a token leaks through the cassette (debug error page of Laravel echoes the Authorization header)
def test_fg15_redact_removes_every_token():
    text = fakes.vcr(leak=True)
    assert report.count_jwts(text) == 1
    new, n = report.redact_text(text)
    assert n == 1 and report.count_jwts(new) == 0 and "[REDACTED-JWT]" in new


# FG-16: a Hypothesis example database makes the official run differ from the draft
def test_fg16_example_database_is_run_error():
    rep = fakes.pytest_report([("t::a", "passed", ["TC-001"])], database="DirectoryBasedExampleDatabase")
    part = record.pytest_part(rep, ["TC-001"], mode="draft", part="properties", version="with-bugs")
    assert any("database" in x for x in part["run_error"])


# FG-17: a report of an older run read by mistake
def test_fg17_two_reports_in_a_run_dir_is_an_error(tmp_path):
    fakes.write(tmp_path, "json-20261224T000000Z.json", "{}")
    fakes.write(tmp_path, "json-20261224T000100Z.json", "{}")
    try:
        report.load_run_dir(tmp_path)
    except report.ReportError as e:
        assert "2" in str(e)
    else:
        raise AssertionError("two json reports accepted")


def test_fg17_report_started_before_seed_is_run_error():
    r = analyze(seeded="2026-12-24T18:30:00+00:00")
    assert any("started_at" in x for x in r["run_error"])


# FG-03 on a reference run (QA9B-04): a wrong-role account gets 401 everywhere, the login itself still works
def test_fg03_reference_missing_auth_is_incomplete():
    ref = fakes.scope_run(role="reference")
    rep = fakes.st_report(ref)
    rep["warnings"]["missing_auth"] = list(fakes.OPS)
    assert any("missing_auth" in x for x in analyze(rep, run=ref)["incomplete"])


def test_fg06_reference_with_no_accepted_case_anywhere_is_incomplete():
    ref = fakes.scope_run(role="reference", survey_operations=["GET /brands"])
    rep = fakes.st_report(ref)
    for op in fakes.OPS:
        rep["valid_rates"][op]["fuzzing"]["accepted"] = 0
    r = analyze(rep, run=ref)
    assert any("reference" in x for x in r["incomplete"])
    rep["valid_rates"]["GET /brands/{brandId}"]["fuzzing"]["accepted"] = 1
    assert analyze(rep, run=ref)["incomplete"] == []
