"""CSV frames of viewpoint.csv and test-cases.csv (tooling-api-fuzzing-schemathesis.md section 5): one definition for
check_docs.py, check_fuzz.py and build_rtm.py."""
import csv
import io
import re
from pathlib import Path

# The 16 columns of the shared test case frame, then the three columns of the fuzz topic:
#   part      properties (Hypothesis), fuzz (Schemathesis run of fuzz/scope.json), negative (NC), manual
#   version   Toolshop version the case runs on: with-bugs, sprint5 or both
#   fuzz_ref  PR-n (property), FR-nn (Schemathesis run of fuzz-plan.md), NC-n (negative control); several with ;
TC_HEADER = (
    "tc_id", "viewpoint_id", "title", "preconditions", "steps", "expected_result", "test_data_ref", "priority", "type",
    "technique", "automation_feasibility", "linked_ac", "tags", "status", "notes", "screen",
    "part", "version", "fuzz_ref",
)
PARTS = ("properties", "fuzz", "negative", "manual")
VERSIONS = ("with-bugs", "sprint5", "both")
FUZZ_REF = re.compile(r"^(PR-\d+|FR-\d{2}|NC-\d+)$")
# The 8 columns of the shared viewpoint frame, then version; axis is the kind of check of the coverage table of step 1.
VP_HEADER = ("viewpoint_id", "axis", "description", "priority", "linked_ac", "scope", "source", "screen", "version")
VP_AXES = ("property", "state-machine", "operation", "auth", "version-diff", "negative-control")
SCOPES = ("in", "out")


def read_csv(path):
    """Header and rows as dicts; rows with more cells than the header keep the extra cells under None. A UTF-8 BOM (CSV
    saved by Excel) is dropped, so the first column keeps its name; check_docs.py still reports it."""
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return [], []
    header = rows[0]
    return header, [dict(zip(header, r)) | ({None: r[len(header):]} if len(r) > len(header) else {}) for r in rows[1:] if any(r)]


def split(cell):
    return [x.strip() for x in (cell or "").split(";") if x.strip() and x.strip() != "-"]
