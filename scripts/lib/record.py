"""Outcome of a run, exit code, run id, code hash, and the reading of a pytest record (lib/pytest_record.py).

A run has parts (properties, fuzz, negative) per version; each part brings four lists (run_error, invalid_env, failed,
incomplete). The first bucket that is not empty, in this order, decides (fuzz-env-probe section 6.4):
  run-error     results cannot be trusted (report missing or incomplete, 0 operation, auth broken, other command than
                the scope, pytest collected 0 or another set of tests, Hypothesis profile not the one of the run …)
  invalid-env   the environment is not the pinned one (digest, port, spec SHA-256, no fresh seed, NC proxy left …)
  failed        an untriaged finding of a triage run, a property red, a negative control green or red elsewhere
  incomplete    an in-scope operation without accepted case, a skipped phase or test (PR-5 on a version without carts)
  passed        none of the above: findings triaged, properties green, negative controls red in the right place
Exit codes: passed 0; failed, incomplete 1; run-error, invalid-env 3 (2 = wrong input, before any work).
Only passed, failed and incomplete are valid runs; build_rtm.py and compare_draft.py ignore the others."""
import hashlib
from datetime import datetime, timezone
from pathlib import Path

VALID = ("passed", "failed", "incomplete")
ORDER = (("run_error", "run-error"), ("invalid_env", "invalid-env"), ("failed", "failed"), ("incomplete", "incomplete"))
MUTATION_VARS = ("QA_NC",)  # hooks of the negative controls: never set for a normal part (FG of the NC hooks)


def run_id(now=None):
    return "run-" + (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")


def new_part(part, version):
    return {"part": part, "version": version, "run_error": [], "invalid_env": [], "failed": [], "incomplete": []}


def evaluate(parts, env_issues=(), run_errors=()):
    reasons = {"run_error": list(run_errors), "invalid_env": list(env_issues), "failed": [], "incomplete": []}
    if not parts and not reasons["invalid_env"]:
        reasons["run_error"].append("không phần nào chạy")
    for p in parts:
        tag = f"{p.get('part')}/{p.get('version')}"
        for key, _ in ORDER:
            reasons[key] += [f"{tag}: {x}" for x in p.get(key, [])]
    for key, outcome in ORDER:
        if reasons[key]:
            return {"outcome": outcome, "valid": outcome in VALID, "reasons": reasons[key], "all_reasons": reasons}
    return {"outcome": "passed", "valid": True, "reasons": [], "all_reasons": reasons}


def exit_code(result):
    outcome = result["outcome"] if isinstance(result, dict) else result
    return {"passed": 0, "failed": 1, "incomplete": 1}.get(outcome, 3)


def scrub_env(env):
    """Environment of a normal pytest part: without the mutation hooks of the negative controls."""
    return {k: v for k, v in env.items() if k not in MUTATION_VARS}


def pytest_part(rep, expected_tcs, *, mode, part, version):
    """Part dict from the record of lib/pytest_record.py; expected_tcs = TC ids declared in fuzz/scope.json."""
    p = new_part(part, version)
    err = p["run_error"]
    if rep is None:
        err.append("không có bản ghi của pytest (tiến trình dừng giữa chừng)")
        return p
    tests = rep.get("tests") or []
    status = rep.get("exitstatus")
    if status not in (0, 1):
        err.append(f"pytest thoát {status} (2 dừng giữa chừng, 3 lỗi nội bộ, 4 sai tham số, 5 không có test)")
    if not tests:
        err.append("pytest không chạy test nào")
    if rep.get("collected") != len(tests):
        err.append(f"pytest thu {rep.get('collected')} test, bản ghi có {len(tests)}")
    err += [f"lỗi nạp file test: {x}" for x in rep.get("collect_errors") or []]
    err += [f"lỗi ở setup / teardown: {t['nodeid']}" for t in tests if t["outcome"] == "error"]
    err += [f"test không có mã TC: {t['nodeid']}" for t in tests if not t.get("tc")]
    got = sorted({tc for t in tests for tc in t.get("tc") or []})
    want = sorted(set(expected_tcs))
    if got != want:
        err.append(f"TC đã chạy {got} khác TC khai ở fuzz/scope.json {want} (FG-13)")
    failing = [t for t in tests if t["outcome"] in ("failed", "xpassed")]
    if status == 0 and failing:
        err.append("pytest thoát 0 nhưng có test hỏng")
    if status == 1 and not failing and not any(t["outcome"] == "error" for t in tests):
        err.append("pytest thoát 1 nhưng không test nào hỏng")
    hyp = rep.get("hypothesis") or {}
    if hyp.get("profile") != mode:
        err.append(f"profile Hypothesis {hyp.get('profile')!r} khác lần chạy {mode!r} (FG-08)")
    if hyp.get("derandomize") is not True:
        err.append("profile Hypothesis không derandomize: ví dụ đổi giữa các lần chạy (FG-08)")
    if hyp.get("database") is not None:
        err.append(f"profile Hypothesis có database {hyp.get('database')!r}: ví dụ lưu từ lần trước (FG-16)")
    p["failed"] += [f"{t['nodeid']}: {t.get('crash') or t.get('exc') or 'failed'}" for t in failing]
    p["incomplete"] += [f"{t['nodeid']}: {t['outcome']}" for t in tests if t["outcome"] in ("skipped", "xfailed")]
    p["incomplete"] += [f"bỏ qua lúc thu: {x} (FG-13)" for x in rep.get("collect_skipped") or []]
    return p


# Files that decide what a run does; their hash ties a result to the code that produced it (build_rtm.py, C-05).
CODE_PATHS = ("tests", "scripts", "fuzz", "nginx", "docker-compose.yml", "pytest.ini", "requirements.lock",
              "qa-targets.json", "sut/sources.json")
SKIP_PARTS = {"__pycache__", "downloads", ".pytest_cache", "unit"}


def code_files(root):
    root = Path(root)
    out = []
    for p in CODE_PATHS:
        q = root / p
        files = [q] if q.is_file() else sorted(x for x in q.rglob("*") if x.is_file()) if q.is_dir() else []
        out += [f for f in files if not SKIP_PARTS & set(f.relative_to(root).parts) and f.suffix != ".pyc"]
    return out


def code_hash(root):
    h = hashlib.sha256()
    for f in code_files(root):
        h.update(f.relative_to(root).as_posix().encode() + b"\0")
        h.update(f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()
