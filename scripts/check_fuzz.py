#!/usr/bin/env python3
"""Checker of a fuzz project: python scripts/check_fuzz.py [<run-dir> ...]

Without argument: the static rules below on the project tree. With run folders (test-results/fuzz-*/<feature>/<run>/
<version>/st/, written by run_tests.py with a meta.json): the false-green rules of lib/report.py on each Schemathesis
report against fuzz/scope.json, printed by bucket (run-error, invalid-env, incomplete) with the findings.
Exit 0 no error; 1 an error (static) or a bucket not empty (run folder); 2 wrong input.

Static rules (❌ error, ⚠️ warning); the topic rule each one enforces is listed in the README of the starter:
  CF-0  every test file of tests/properties/<feature>/ and tests/negative-controls/<feature>/ belongs to a feature
        folder qa-runs/<feature>/
  CF-1  fuzz/scope.json valid (lib/scope.py validate: one filter kind, operations, four phases, checks all, no baseline)
  CF-2  no --baseline in tests/ (unit tests excepted), fuzz/, .github/ (FG-12)
  CF-3  every test of tests/properties/ and tests/negative-controls/ carries @pytest.mark.tc and @pytest.mark.version;
        no settings(derandomize=…, database=…) and no profile registered or loaded outside tests/conftest.py
        (the official profile decides, FG-08, FG-16)
  CF-4  property tests call the API through the api fixture (target of qa-targets.json): no http(s):// literal
  CF-5  negative controls never write under sut/downloads/ (they mutate a temporary copy, NC-1)
  CF-6  negative controls never publish a port (-p / --publish): the NC-2 proxy lives in the compose network only
  CF-7  every TC id of a test marker exists in qa-runs/<feature>/test-cases.csv
  CF-8  fuzz/hooks.py declares @schemathesis.auth(refresh_interval=N) with N ≤ 240 (sprint5 token lives 300 s, FG-04)
  CF-9  no token (JWT) in schemathesis-report/ or qa-runs/*/run-results/ (FG-15)
  CF-10 (warning) pytest.mark.skip / skipif in a property or negative test: a skipped test makes the run incomplete
  CF-11 every TC id of fuzz/scope.json (runs, properties, negative) exists in qa-runs/<feature>/test-cases.csv"""
import ast
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import report  # noqa: E402
import scope as scope_mod  # noqa: E402
from csvutil import read_csv  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEST_DIRS = ("tests/properties", "tests/negative-controls")
SETTINGS_OVERRIDE = re.compile(r"\bsettings\s*\([^)]*\b(derandomize|database)\s*=")
PROFILE_CALL = re.compile(r"\bsettings\.(register_profile|load_profile)\s*\(")
URL = re.compile(r"https?://")
WRITE = re.compile(r"""["']w[b+]?["']|\.write_(text|bytes)\s*\(|json\.dump\s*\(|shutil\.(copy|move)""")
PUBLISH = re.compile(r"""["']-p["']\s*,\s*["'][\d.:\[]|--publish\b|["']-p\s*\d|\s-p\s+\d""")  # -p <port>, not pytest -p <plugin>
REFRESH = re.compile(r"@schemathesis\.auth\s*\([^)]*refresh_interval\s*=\s*(\d+)")
SKIP = re.compile(r"\bpytest\.mark\.skip(if)?\b|\bpytest\.skip\s*\(")


def _py(root, rel):
    base = Path(root) / rel
    return sorted(p for p in base.rglob("*.py") if "__pycache__" not in p.parts) if base.is_dir() else []


def _rel(root, p):
    return Path(p).relative_to(root).as_posix()


def _csv_tcs(root, feature):
    f = Path(root) / "qa-runs" / feature / "test-cases.csv"
    return {r.get("tc_id") for r in read_csv(f)[1]} if f.is_file() else set()


def _tests(tree, src):
    """[(name, line, decorator source)] of test functions and test classes assigned at module level."""
    module_marks = "".join(ast.get_source_segment(src, n) or "" for n in tree.body
                           if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "pytestmark" for t in n.targets))
    out = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            out.append((n.name, n.lineno, module_marks + "".join(ast.get_source_segment(src, d) or "" for d in n.decorator_list)))
        elif isinstance(n, ast.Assign) and any(getattr(t, "id", "").startswith("test") for t in n.targets):
            out.append((n.targets[0].id, n.lineno, module_marks + (ast.get_source_segment(src, n.value) or "")))
        elif isinstance(n, ast.ClassDef) and n.name.startswith("Test"):
            out.append((n.name, n.lineno, module_marks + "".join(ast.get_source_segment(src, d) or "" for d in n.decorator_list)))
    return out


def static(root=ROOT):
    root = Path(root)
    errors, warns = [], []
    data = None
    sp = root / "fuzz" / "scope.json"
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
        errors += [f"CF-1 fuzz/scope.json: {x}" for x in scope_mod.validate(data)]
    except (OSError, ValueError) as e:
        errors.append(f"CF-1 fuzz/scope.json: không đọc được ({type(e).__name__})")
    scan = [p for d in ("tests", "fuzz", ".github") for p in sorted((root / d).rglob("*")) if p.is_file()
            and "unit" not in p.relative_to(root).parts and "__pycache__" not in p.parts]
    for p in scan:
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            if "--baseline" in line:
                errors.append(f"CF-2 {_rel(root, p)}:{i}: --baseline (lỗi đã biết đổi đường khám phá; FG-12)")
    for d in TEST_DIRS:
        for p in _py(root, d):
            rel = _rel(root, p)
            parts = p.relative_to(root / d).parts
            feature = parts[0] if len(parts) > 1 else None
            src = p.read_text(encoding="utf-8")
            lines = src.split("\n")
            if p.name != "conftest.py" and (feature is None or not (root / "qa-runs" / feature).is_dir()):
                errors.append(f"CF-0 {rel}: file test phải nằm trong {d}/<feature>/ có qa-runs/<feature>/")
            try:
                tree = ast.parse(src)
            except SyntaxError as e:
                errors.append(f"CF-3 {rel}:{e.lineno}: không phân tích được ({e.msg})")
                continue
            known = _csv_tcs(root, feature) if feature else set()
            for name, line, deco in _tests(tree, src):
                if "mark.tc(" not in deco:
                    errors.append(f"CF-3 {rel}:{line}: {name} thiếu @pytest.mark.tc(\"TC-xxx\")")
                if "mark.version(" not in deco:
                    errors.append(f"CF-3 {rel}:{line}: {name} thiếu @pytest.mark.version(\"<bản>\")")
                for tc in re.findall(r"TC-\d{3}", "".join(re.findall(r"mark\.tc\(([^)]*)\)", deco))):
                    if tc not in known:
                        errors.append(f"CF-7 {rel}:{line}: {tc} không có trong qa-runs/{feature}/test-cases.csv")
            for i, l in enumerate(lines, 1):
                if l.lstrip().startswith("#"):
                    continue
                if SETTINGS_OVERRIDE.search(l):
                    errors.append(f"CF-3 {rel}:{i}: settings(derandomize/database) ghi đè profile của lần chạy (FG-08, FG-16)")
                if PROFILE_CALL.search(l) and rel != "tests/conftest.py":
                    errors.append(f"CF-3 {rel}:{i}: profile Hypothesis chỉ đăng ký, nạp ở tests/conftest.py")
                if d == "tests/properties" and p.name != "conftest.py" and URL.search(l):
                    errors.append(f"CF-4 {rel}:{i}: URL viết cứng trong test thuộc tính: gọi qua fixture api (qa-targets.json)")
                if d == "tests/negative-controls" and "downloads" in l and WRITE.search(l):
                    errors.append(f"CF-5 {rel}:{i}: đối chứng âm ghi vào sut/downloads/: sửa bản sao tạm")
                if d == "tests/negative-controls" and PUBLISH.search(l):
                    errors.append(f"CF-6 {rel}:{i}: mở cổng ra máy (-p / --publish): proxy NC-2 chỉ chạy trong mạng compose")
                if SKIP.search(l):
                    warns.append(f"CF-10 {rel}:{i}: test bị bỏ qua làm lần chạy incomplete")
    hook = root / "fuzz" / "hooks.py"
    m = REFRESH.search(hook.read_text(encoding="utf-8")) if hook.is_file() else None
    if not m:
        errors.append("CF-8 fuzz/hooks.py: thiếu @schemathesis.auth(refresh_interval=N) (token sprint5 hết hạn sau 300 s)")
    elif int(m.group(1)) > report.REFRESH_S:
        errors.append(f"CF-8 fuzz/hooks.py: refresh_interval={m.group(1)} > {report.REFRESH_S} s (FG-04)")
    committed = [p for p in sorted((root / "schemathesis-report").rglob("*")) if p.is_file()] if (root / "schemathesis-report").is_dir() else []
    committed += [p for p in sorted((root / "qa-runs").glob("*/run-results/*")) if p.is_file()] if (root / "qa-runs").is_dir() else []
    for p in committed:
        n = report.count_jwts(p.read_text(encoding="utf-8", errors="replace"))
        if n:
            errors.append(f"CF-9 {_rel(root, p)}: {n} token JWT (python scripts/redact.py <thư mục>; FG-15)")
    if isinstance(data, dict) and isinstance(data.get("features"), dict):
        for name, f in data["features"].items():
            if not isinstance(f, dict) or not (root / "qa-runs" / name).is_dir():
                continue
            known = _csv_tcs(root, name)
            declared = [tc for run in (f.get("runs") or {}).values() if isinstance(run, dict) for tc in run.get("tc") or []]
            declared += [tc for k in ("properties", "negative") for tcs in (f.get(k) or {}).values() for tc in tcs or []]
            for tc in sorted(set(declared) - known):
                errors.append(f"CF-11 fuzz/scope.json: {name} khai {tc} không có trong qa-runs/{name}/test-cases.csv")
    return errors, warns


def check_run_dir(folder, root=ROOT):
    """Buckets of lib/report.py for one run folder (meta.json names feature, version, seeded_at, mode)."""
    loaded = report.load_run_dir(folder)
    meta = loaded["meta"]
    run = scope_mod.feature(scope_mod.load(root), meta["feature"])["runs"][meta["version"]]
    return report.analyze(loaded["report"], run, tested_ops=report.junit_ops(loaded["junit"]),
                          auth_lines=report.auth_lines(loaded["stderr"]), seeded_at=meta.get("seeded_at"),
                          mode=meta.get("mode", "draft"))


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if any(a.startswith("-") for a in argv):
        print("Dùng: python scripts/check_fuzz.py [<thư mục lần chạy> ...]")
        return 2
    if not argv:
        errors, warns = static(root)
        for e in errors:
            print(f"❌ {e}")
        for w in warns:
            print(f"⚠️ {w}")
        print(f"check_fuzz: {len(errors)} lỗi, {len(warns)} cảnh báo")
        return 1 if errors else 0
    bad = 0
    for a in argv:
        try:
            r = check_run_dir(a, root)
        except (report.ReportError, scope_mod.ScopeError, KeyError, OSError, ValueError) as e:
            print(f"❌ {a}: {e}")
            return 2
        for key in ("run_error", "invalid_env", "incomplete"):
            for x in r[key]:
                print(f"❌ {key} {x}")
            bad += len(r[key])
        print(f"{a}: {len(r['findings'])} chữ ký trong phạm vi, khảo sát {len(r['survey']['findings'])}, "
              f"không so được {len(r['not_comparable'])}")
        for code, op in r["findings"]:
            print(f"   {code} {op}")
    return 1 if bad else 0


if __name__ == "__main__":
    import env
    env.utf8_console()
    sys.exit(main())
