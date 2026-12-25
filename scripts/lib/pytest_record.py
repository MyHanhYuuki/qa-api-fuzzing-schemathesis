"""pytest plugin loaded by run_tests.py (-p pytest_record): keeps the tests of one Toolshop version and writes a record
of the session to the JSON file named by QA_RESULTS_FILE. Kept out of tests/ so a test file cannot change how results
are recorded.

  --qa-version=<version>   deselects every test whose @pytest.mark.version does not name the version (a test without
                           the marker is kept and reported: check_fuzz.py CF-3 requires the marker)
Record: collected (after the selection), exitstatus, tests [{nodeid, tc, version, outcome, where, exc, crash,
properties}], collect_skipped (a module skipped at import, e.g. no /carts: FG-13), collect_errors, and the Hypothesis
settings in force (profile, derandomize, database, max_examples, version: FG-08, FG-16). Outcome of a test: error
(setup or teardown failed), failed, xpassed, xfailed, skipped, passed. Properties are the values a test wrote with
record_property (negative controls write "negative_control")."""
import json
import os

import pytest

_items, _phases, _collect_skipped, _collect_errors = {}, {}, [], []
_state = {"collected": 0, "hypothesis": {}}


def pytest_addoption(parser):
    parser.addoption("--qa-version", default=None, help="Toolshop version: keep the tests marked for it")


def pytest_collection_modifyitems(config, items):
    v = config.getoption("--qa-version")
    if not v:
        return
    keep, drop = [], []
    for it in items:
        names = [str(a) for m in it.iter_markers("version") for a in m.args]
        (keep if not names or v in names else drop).append(it)
    if drop:
        config.hook.pytest_deselected(items=drop)
        items[:] = keep


def pytest_collectreport(report):
    if report.skipped:
        lr = report.longrepr
        reason = lr[2] if isinstance(lr, tuple) and len(lr) == 3 else str(lr)
        _collect_skipped.append(f"{report.nodeid}: {reason}")
    elif report.failed:
        _collect_errors.append(f"{report.nodeid}: {str(report.longrepr).strip().splitlines()[-1][:300] if report.longrepr else ''}")


def _hypothesis():
    try:
        import hypothesis
        from hypothesis import settings
    except ImportError:
        return {}
    s = settings.default
    db = s.database
    return {"profile": settings.get_current_profile_name(), "derandomize": bool(s.derandomize),
            "database": None if db is None else type(db).__name__, "max_examples": s.max_examples,
            "stateful_step_count": s.stateful_step_count, "version": hypothesis.__version__}


def pytest_collection_finish(session):
    _state["collected"] = len(session.items)
    _state["hypothesis"] = _hypothesis()
    for it in session.items:
        _items[it.nodeid] = {"nodeid": it.nodeid,
                             "tc": [str(a) for m in it.iter_markers("tc") for a in m.args],
                             "version": [str(a) for m in it.iter_markers("version") for a in m.args]}


def _norm(p):
    return str(p or "").replace("\\", "/")


def _failure(report):
    test_file = _norm(report.location[0]) if report.location else ""
    lr = report.longrepr
    where = None
    for e in getattr(getattr(lr, "reprtraceback", None), "reprentries", None) or []:
        loc = getattr(e, "reprfileloc", None)
        if loc is not None and _norm(loc.path).endswith(test_file):
            where = f"{test_file}:{loc.lineno}"
    crash = getattr(lr, "reprcrash", None)
    first = ((crash.message if crash is not None else str(lr or "")).strip().splitlines() or [""])[0]
    exc = first.split(":", 1)[0].strip().rsplit(".", 1)[-1]
    return where, exc[:100], first[:300]


def pytest_runtest_logreport(report):
    p = _phases.setdefault(report.nodeid, {"phases": {}, "props": {}})
    state = report.outcome
    if hasattr(report, "wasxfail"):
        state = "xfailed" if report.skipped else "xpassed"
    p["phases"][report.when] = state
    for k, v in report.user_properties:
        p["props"].setdefault(k, [])
        if v not in p["props"][k]:
            p["props"][k].append(v)
    if report.failed and "where" not in p:
        p["where"], p["exc"], p["crash"] = _failure(report)
    if report.skipped and isinstance(report.longrepr, tuple) and len(report.longrepr) == 3:
        p["skip_reason"] = report.longrepr[2]


def _outcome(phases):
    if phases.get("setup") == "failed" or phases.get("teardown") == "failed":
        return "error"
    for s in ("failed", "xpassed", "xfailed", "skipped"):
        if s in phases.values():
            return s
    return "passed" if phases.get("call") == "passed" else "error"


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("QA_RESULTS_FILE")
    if not path:
        return
    tests = []
    for nodeid, meta in _items.items():
        if nodeid not in _phases:
            continue
        ph = _phases[nodeid]
        tests.append({**meta, "outcome": _outcome(ph["phases"]), "phases": ph["phases"], "properties": ph["props"],
                      "where": ph.get("where"), "exc": ph.get("exc"), "crash": ph.get("crash"),
                      "skip_reason": ph.get("skip_reason")})
    data = {"collected": _state["collected"], "exitstatus": int(exitstatus), "tests": tests,
            "collect_skipped": list(_collect_skipped), "collect_errors": list(_collect_errors),
            "hypothesis": _state["hypothesis"]}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1, default=str)
