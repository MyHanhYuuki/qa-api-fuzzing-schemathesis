"""Shared fixtures of the property and negative-control tests, and the only place where Hypothesis profiles are
registered and loaded (check_fuzz.py CF-3).

Profiles (HYP_PROFILE, set by run_tests.py to the mode of the run; default draft):
  official, draft   the same settings, so CI can compare a draft with the official run test by test: derandomize=True
                    (examples derived from the test, the same in every run; FG-08), database=None (no example saved
                    from an earlier run; FG-16), deadline=None (the API answers in variable time), max_examples=30,
                    stateful_step_count=10 (a state machine step is an HTTP call plus a GET of the invariant)
TS_BASE (set by run_tests.py) is the origin of the version under test and must be in qa-targets.json (C-47)."""
import os

import httpx
import pytest
from hypothesis import HealthCheck, settings

import env

COMMON = dict(derandomize=True, database=None, deadline=None, max_examples=30, stateful_step_count=10,
              print_blob=False, suppress_health_check=[HealthCheck.too_slow, HealthCheck.filter_too_much])
settings.register_profile("official", **COMMON)
settings.register_profile("draft", **COMMON)
settings.load_profile(os.environ.get("HYP_PROFILE", "draft"))


@pytest.fixture(scope="session")
def version():
    return os.environ.get("QA_VERSION", "with-bugs")


@pytest.fixture(scope="session")
def base_url(version):
    url = os.environ.get("TS_BASE") or env.origin(version)
    return env.assert_target(url).rstrip("/")


@pytest.fixture(scope="session")
def api(base_url):
    with httpx.Client(base_url=base_url, timeout=20) as client:
        yield client
