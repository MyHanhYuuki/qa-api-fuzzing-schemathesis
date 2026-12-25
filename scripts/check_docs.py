#!/usr/bin/env python3
"""Document checker of a fuzz project: python scripts/check_docs.py [feature]
(default: every folder of qa-runs/ plus README.md, CLAUDE.md, docs/). Mechanical defects only, before the qa-reviewer.

Checks (❌ error, exit 1; ⚠️ warning; a feature given without qa-runs/<feature>/: exit 2):
   1 line endings and encoding: CRLF or a UTF-8 BOM in md / csv / json
   2 relative markdown links: the target exists inside the project
   3 test-cases.csv, viewpoint.csv: header equal to the frame (lib/csvutil.py TC_HEADER, VP_HEADER, tooling section 5),
     no row longer than it
   4 ids: TC-xxx well formed and unique; viewpoint_id points to a VP-nn of viewpoint.csv (warning when empty);
     linked_ac points to an AC-n of requirement/requirement.md; part, version, fuzz_ref (PR-n, FR-nn, NC-n) of the
     frame; viewpoint.csv: VP-nn unique, axis of VP_AXES, scope in or out, version of the frame
   5 triage.md: first table with the columns Chữ ký, Bản, Loại, Id ca, Lý do, Liên kết; signature "STnnn METHOD /path"
     (or "STnnn *"); Loại one of real-bug, spec-drift, test-issue, noise, duplicate; real-bug links BUG-nn, spec-drift
     links Qn (lib/report.py parse_triage, the same reader as run_tests.py)
   6 gates: a feature with an official run record needs Chốt HITL #0 (intake.md), #1 (q-and-a.md), #2 (fuzz-plan.md)
     filled (lib/gates.py, the same check as run_tests.py --official)
   7 privacy: e-mail addresses outside reserved test domains, machine paths of a user folder
   8 run records under run-results/: JSON readable, mode official, no password, no token (JWT)
   9 reviews/*.md: the label Kết luận (and Kết luận lượt n) holds exactly Đạt, Cần sửa or Phải làm lại
  10 gate written before the review of its step (warning): Chốt HITL #0 / #1 / #2 written while
     reviews/review-intake.md / review-test-design.md / review-test-impl.md is missing
  11 body layout (warning): a placeholder bound to a pipeline step outside "## Lịch sử thay đổi"; headings and files
     under reviews/ are skipped (doc-standard-core.md section 15; same expression as the kit checker)
  12 opening length, counted like wc -w over the paragraph after the title and the list right under it: README.md over
     85 words is an error, over 80 a warning (doc-standard-core.md section 1); docs/*.md over 85 a warning
     (docs/qa-kit/ skipped: kit files)"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import gates  # noqa: E402
import report  # noqa: E402
from csvutil import FUZZ_REF, PARTS, SCOPES, TC_HEADER, VERSIONS, VP_AXES, VP_HEADER, read_csv, split  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# Same literal as tools/check-kit.mjs of the kit, character for character (written in JavaScript syntax; translated below).
STEP_PLACEHOLDER = r"/(?<!\p{L})(?:(?:chờ|đợi|đọc|bổ sung|quan sát|điền|xem lại|cập nhật)(?: lại)? (?:ở |tại |sau |đến |tới )?bước \[?\d|(?:chờ|đợi) (?:đến |tới |sau )?(?:lúc|khi) viết (?:code|script)|sẽ (?:\p{L}+ ){1,3}(?:ở |tại |sau )bước \[?\d)/iu"
STEP_RE = re.compile(STEP_PLACEHOLDER[1:STEP_PLACEHOLDER.rindex("/")].replace(r"\p{L}", r"[^\W\d_]"), re.I)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
RESERVED = re.compile(r"@([a-z0-9-]+\.)*(example\.(com|net|org)|test|invalid|example|localhost)$|@users\.noreply\.github\.com$", re.I)
MACHINE_PATH = re.compile(r"\b[A-Za-z]:[\\/](Users|Documents and Settings)[\\/][^\\/\s]+|/(home|Users)/[a-z][\w.-]*/")
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PASSWORD = re.compile(r"\w+://[^/\s:@\"]+:[^@\s\"]+@|\"(?:password|passwd|pwd)\"\s*:", re.I)
VERDICT = re.compile(r"^\**(Đạt|Cần sửa|Phải làm lại)\**\.?\s*$")
VERDICT_LABEL = re.compile(r"^- \*\*Kết luận(?: lượt \d+)?\*\*:")
GATE_REVIEWS = {"Chốt HITL #0": "review-intake.md", "Chốt HITL #1": "review-test-design.md",
                "Chốt HITL #2": "review-test-impl.md"}
AC_DEF = re.compile(r"^(?:- \*\*|\|\s*|#+\s*)(AC-\d+)\b", re.M)
OPENING_WARN, OPENING_MAX = 80, 85


def opening_words(text):
    """Words of the opening of a Markdown text: the paragraph after the # title and the list right under it (wc -w)."""
    lines = text.replace("\r", "").split("\n")
    i = 0
    if lines and lines[0] == "---":
        i = lines.index("---", 1) + 1 if "---" in lines[1:] else 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or not lines[i].startswith("# "):
        return None
    i += 1
    take = []
    while i < len(lines) and not lines[i].strip():
        i += 1
    while i < len(lines) and lines[i].strip() and not re.match(r"^(#|```|~~~|\|)", lines[i]):
        take.append(lines[i])
        i += 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    if not (take and re.match(r"^\s*- ", take[0])):
        while i < len(lines) and re.match(r"^\s*- ", lines[i]):
            take.append(lines[i])
            i += 1
    return len(" ".join(take).split())


def files_of(root, rel):
    p = Path(root) / rel
    if p.is_file():
        return [rel]
    if not p.is_dir():
        return []
    return [x.relative_to(root).as_posix() for x in sorted(p.rglob("*")) if x.is_file() and ".git" not in x.parts]


def check(root=ROOT, feature=None):
    root = Path(root)
    errors, warns = [], []
    qa = root / "qa-runs"
    features = [feature] if feature else sorted(d.name for d in qa.iterdir() if d.is_dir()) if qa.is_dir() else []
    files = [f for ft in features for f in files_of(root, f"qa-runs/{ft}")]
    if not feature:
        files += [f for x in ("README.md", "CLAUDE.md", "docs") for f in files_of(root, x)]
    for f in [x for x in files if x.endswith((".md", ".csv", ".json"))]:
        raw = (root / f).read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"1 {f}: có BOM UTF-8 (thường do Excel): lưu lại UTF-8 không BOM")
        if b"\r\n" in raw:
            errors.append(f"1 {f}: CRLF (lưu LF)")
        lines = raw.decode("utf-8", "replace").replace("\r", "").split("\n")
        for i, line in enumerate(lines, 1):
            for m in EMAIL.finditer(line):
                if not RESERVED.search(m.group(0)):
                    errors.append(f"7 {f}:{i}: email {m.group(0)} (riêng tư)")
            if MACHINE_PATH.search(line):
                errors.append(f"7 {f}:{i}: đường dẫn máy có tên người dùng")
        if f.endswith(".json") and "/run-results/" in f:
            text = "\n".join(lines)
            if PASSWORD.search(text):
                errors.append(f"8 {f}: có mật khẩu (khoá password hay URL có mật khẩu)")
            if report.count_jwts(text):
                errors.append(f"8 {f}: có token JWT (che bằng scripts/redact.py trước khi ghi)")
            try:
                if json.loads(text).get("mode") != "official":
                    errors.append(f"8 {f}: mode khác official trong run-results/")
            except ValueError:
                errors.append(f"8 {f}: JSON hỏng")
        if not f.endswith(".md"):
            continue
        fence = history = False
        record_doc = "/reviews/" in f"/{f}"
        for i, line in enumerate(lines, 1):
            if re.match(r"^\s*(```|~~~)", line):
                fence = not fence
                continue
            if fence:
                continue
            if line.startswith("## "):
                history = bool(re.match(r"^## (Lịch sử thay đổi|Change history)", line, re.I))
            for m in LINK.finditer(re.sub(r"`[^`]*`", "", line)):
                target = m.group(1)
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                q = (root / f).parent / target.split("#")[0]
                try:
                    inside = q.resolve().is_relative_to(root.resolve())
                except OSError:
                    inside = False
                if not inside:
                    errors.append(f"2 {f}:{i}: link {target} ra ngoài đồ án")
                elif not q.exists():
                    errors.append(f"2 {f}:{i}: link {target} gãy")
            if not history and not record_doc and not line.lstrip().startswith("#") and STEP_RE.search(re.sub(r"`[^`]*`", "``", line)):
                warns.append(f"11 {f}:{i}: chữ hẹn theo bước (ghi trạng thái hiện tại, doc-standard-core.md mục 15)")
    if not feature:
        for f in [x for x in files if x.endswith(".md") and (x == "README.md" or (x.startswith("docs/") and not x.startswith("docs/qa-kit/")))]:
            n = opening_words((root / f).read_text(encoding="utf-8"))
            if n is None:
                continue
            if f == "README.md" and n > OPENING_MAX:
                errors.append(f"12 {f}: phần mở đầu {n} từ (đếm như wc -w; chuẩn ~{OPENING_WARN}, dung sai {OPENING_MAX})")
            elif n > (OPENING_WARN if f == "README.md" else OPENING_MAX):
                warns.append(f"12 {f}: phần mở đầu {n} từ (chuẩn ~{OPENING_WARN}, dung sai {OPENING_MAX})")
    for ft in features:
        e, w = check_feature(root, ft)
        errors += e
        warns += w
    return errors, warns


def check_feature(root, ft):
    errors, warns = [], []
    base = root / "qa-runs" / ft
    req = base / "requirement" / "requirement.md"
    acs = set(AC_DEF.findall(req.read_text(encoding="utf-8"))) if req.is_file() else set()
    vpf = base / "viewpoint.csv"
    vp_ids = {r.get("viewpoint_id") for r in read_csv(vpf)[1]} if vpf.is_file() else None
    tcf = base / "test-cases.csv"
    if tcf.is_file():
        header, rows = read_csv(tcf)
        if tuple(header) != TC_HEADER:
            errors.append(f"3 qa-runs/{ft}/test-cases.csv: dòng tiêu đề khác khuôn ({len(header)} cột, khuôn {len(TC_HEADER)})")
        seen = set()
        for n, r in enumerate(rows, 2):
            where = f"qa-runs/{ft}/test-cases.csv:{n}"
            if None in r:
                errors.append(f"3 {where}: dòng nhiều ô hơn tiêu đề")
            tc = r.get("tc_id", "")
            if not re.fullmatch(r"TC-\d{3}", tc or ""):
                errors.append(f"4 {where}: tc_id {tc!r} sai dạng TC-xxx")
            elif tc in seen:
                errors.append(f"4 {where}: {tc} lặp")
            seen.add(tc)
            for ac in split(r.get("linked_ac")):
                if acs and ac not in acs:
                    errors.append(f"4 {where}: {ac} không có trong requirement/requirement.md")
            for vp in split(r.get("viewpoint_id")):
                if vp_ids is not None and vp not in vp_ids:
                    errors.append(f"4 {where}: {vp} không có trong viewpoint.csv")
            if vp_ids and not split(r.get("viewpoint_id")):
                warns.append(f"4 {where}: {tc} để trống viewpoint_id")
            if r.get("part") and r["part"] not in PARTS:
                errors.append(f"4 {where}: part {r['part']!r} ngoài {', '.join(PARTS)}")
            if r.get("version") and r["version"] not in VERSIONS:
                errors.append(f"4 {where}: version {r['version']!r} ngoài {', '.join(VERSIONS)}")
            for x in split(r.get("fuzz_ref")):
                if not FUZZ_REF.match(x):
                    errors.append(f"4 {where}: fuzz_ref {x!r} khác PR-n, FR-nn, NC-n")
    if vpf.is_file():
        header, rows = read_csv(vpf)
        if tuple(header) != VP_HEADER:
            errors.append(f"3 qa-runs/{ft}/viewpoint.csv: dòng tiêu đề khác khuôn ({len(header)} cột, khuôn {len(VP_HEADER)})")
        seen = set()
        for n, r in enumerate(rows, 2):
            where = f"qa-runs/{ft}/viewpoint.csv:{n}"
            if None in r:
                errors.append(f"3 {where}: dòng nhiều ô hơn tiêu đề")
            vp = r.get("viewpoint_id", "")
            if not re.fullmatch(r"VP-\d{2,3}", vp or "") or vp in seen:
                errors.append(f"4 {where}: viewpoint_id {vp!r} sai dạng VP-nn hay lặp")
            seen.add(vp)
            if r.get("axis") not in VP_AXES:
                errors.append(f"4 {where}: axis {r.get('axis')!r} ngoài {', '.join(VP_AXES)}")
            if r.get("scope") not in SCOPES:
                errors.append(f"4 {where}: scope {r.get('scope')!r} khác in, out")
            if r.get("version") and r["version"] not in VERSIONS:
                errors.append(f"4 {where}: version {r['version']!r} ngoài {', '.join(VERSIONS)}")
            for ac in split(r.get("linked_ac")):
                if acs and ac not in acs:
                    errors.append(f"4 {where}: {ac} không có trong requirement/requirement.md")
    tr = base / "triage.md"
    if tr.is_file():
        rows, issues = report.parse_triage(tr)
        errors += [f"5 qa-runs/{ft}/{x}" for x in issues]
        if not rows and not issues:
            errors.append(f"5 qa-runs/{ft}/triage.md: không có bảng có cột {', '.join(report.TRIAGE_COLUMNS)}")
    rv = base / "reviews"
    for f in sorted(rv.glob("*.md")) if rv.is_dir() else []:
        for i, line in enumerate(f.read_text(encoding="utf-8").replace("\r", "").split("\n"), 1):
            if VERDICT_LABEL.match(line) and not VERDICT.match(line.split("**:", 1)[1].strip()):
                errors.append(f"9 qa-runs/{ft}/reviews/{f.name}:{i}: kết luận ngoài Đạt, Cần sửa, Phải làm lại (agent qa-reviewer)")
    for gf, name in gates.GATES:
        if gates.written(gates.label_line(base / gf, name)) and not (rv / GATE_REVIEWS[name]).is_file():
            warns.append(f"10 qa-runs/{ft}/{gf}: {name} đã ghi nhưng chưa có reviews/{GATE_REVIEWS[name]} "
                         "(nhãn cổng ghi sau review của bước)")
    rr = base / "run-results"
    if rr.is_dir() and any(rr.glob("run-*.json")):
        errors += [f"6 {x}" for x in gates.gate_issues(root, ft)]
    return errors, warns


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if argv and not (Path(root) / "qa-runs" / argv[0]).is_dir():
        print(f"❌ không có thư mục qa-runs/{argv[0]}/ (tên feature sai?)")
        print("check_docs: dừng, mã thoát 2")
        return 2
    errors, warns = check(root, argv[0] if argv else None)
    for e in errors:
        print(f"❌ {e}")
    for w in warns:
        print(f"⚠️ {w}")
    print(f"check_docs: {len(errors)} lỗi, {len(warns)} cảnh báo")
    return 1 if errors else 0


if __name__ == "__main__":
    import env
    env.utf8_console()
    sys.exit(main())
