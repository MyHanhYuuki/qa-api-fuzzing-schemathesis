#!/usr/bin/env python3
"""Requirement traceability matrix: python scripts/build_rtm.py <feature>  ->  qa-runs/<feature>/rtm.md (never edited by hand)

Reads requirement/requirement.md (AC-n), test-cases.csv, run-results/run-*.json and, when present, the first table of
defects.md whose header has Bug (or Mã), TC and Trạng thái (optional column AC): every bug is listed with its status on
the rows of its TCs and of their ACs; a bug without TC goes on the row of its AC and is a warning.
A result counts only from a VALID OFFICIAL run (passed, failed, incomplete; never run-error, invalid-env, a draft).
The tests of a run record are the property and negative-control tests (TC from @pytest.mark.tc) and one entry per
Schemathesis run (TC from the tc list of fuzz/scope.json; outcome passed when every finding is triaged and every
in-scope operation has an accepted case, failed with an untriaged finding, incomplete with a coverage gap).
Status of a TC: every test carrying its id in every valid official run of the current code_hash counts, the worst
wins (Failed > Lỗi chạy > Chưa đủ bằng chứng > Skipped > Passed); several runs of the same code are listed under
"chạy lại cùng code". Only results of another code_hash: Hết hiệu lực (C-05). No valid official run: Chưa chạy.
An AC is "Đạt" only when it has TCs and every one is Passed. Exit 0; 1 when the feature folder or the CSV is missing, or the CSV has no tc_id column."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import record  # noqa: E402
from csvutil import read_csv, split  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
AC_DEF = re.compile(r"^(?:- \*\*|\|\s*|#+\s*)(AC-\d+)\b")
STATUS = {"passed": "Passed", "failed": "Failed", "xpassed": "Failed", "skipped": "Skipped", "xfailed": "Skipped",
          "incomplete": "Chưa đủ bằng chứng", "error": "Lỗi chạy"}
ORDER = ("Failed", "Lỗi chạy", "Chưa đủ bằng chứng", "Skipped", "Passed")
BUG = re.compile(r"\bBUG-\d+\b")
TC_ID = re.compile(r"\bTC-\d{3}\b")
AC_ID = re.compile(r"\bAC-\d+\b")


def worst(statuses):
    known = [s for s in statuses if s in ORDER]
    return min(known, key=ORDER.index) if known else "Lỗi chạy"


def results_by_tc(runs, code_hash):
    per = {}
    for run in sorted(runs, key=lambda r: r.get("run_id", "")):
        if run.get("mode") != "official" or not run.get("valid"):
            continue
        seen = {}
        for t in run.get("tests") or []:
            for tc in t.get("tc") or []:
                seen.setdefault(tc, []).append(STATUS.get(t.get("outcome"), "Lỗi chạy"))
        for tc, st in seen.items():
            per.setdefault(tc, []).append((run["run_id"], run.get("code_hash") == code_hash, st))
    res = {}
    for tc, items in per.items():
        cur = [x for x in items if x[1]]
        if not cur:
            res[tc] = {"status": "Hết hiệu lực", "tests": "–", "runs": [x[0] for x in items], "note": "kết quả của code cũ: chạy lại"}
            continue
        rows = [(rid, worst(st), sum(s == "Passed" for s in st), len(st)) for rid, _, st in cur]
        res[tc] = {"status": worst([r[1] for r in rows]), "tests": f"{sum(r[2] for r in rows)}/{sum(r[3] for r in rows)}",
                   "runs": [r[0] for r in rows],
                   "note": ("chạy lại cùng code: " + " → ".join(f"{s} {p}/{n}" for _, s, p, n in rows)) if len(rows) > 1 else ""}
    return res


def defects(path):
    """[(bug, [TC], status, [AC])] of the first table of defects.md with columns Bug (or Mã), TC, Trạng thái."""
    if not Path(path).is_file():
        return None
    out, cols = [], None
    for line in Path(path).read_text(encoding="utf-8").replace("\r", "").split("\n"):
        if not line.startswith("|"):
            if cols is not None and out:
                break
            cols = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            names = [c.strip("* ") for c in cells]
            bug = next((i for i, c in enumerate(names) if c in ("Bug", "Mã")), None)
            if bug is not None and "TC" in names and "Trạng thái" in names:
                cols = (bug, names.index("TC"), names.index("Trạng thái"), names.index("AC") if "AC" in names else None)
            continue
        if len(cells) <= max(c for c in cols if c is not None) or set(cells[0]) <= set("-: "):
            continue
        m = BUG.search(cells[cols[0]])
        if m:
            status = (cells[cols[2]].split() or ["?"])[0].strip("`*")
            out.append((m.group(0), TC_ID.findall(cells[cols[1]]), status,
                        AC_ID.findall(cells[cols[3]]) if cols[3] is not None else []))
    return out


def cell(s):
    return str(s or "").replace("|", "\\|").replace("\n", " ")


def build(root, feature):
    fdir = Path(root) / "qa-runs" / feature
    if not (fdir / "test-cases.csv").is_file():
        raise FileNotFoundError(f"qa-runs/{feature}/test-cases.csv")
    acs = []
    req = fdir / "requirement" / "requirement.md"
    if req.is_file():
        for line in req.read_text(encoding="utf-8").splitlines():
            m = AC_DEF.match(line)
            if m and m.group(1) not in acs:
                acs.append(m.group(1))
    header, rows = read_csv(fdir / "test-cases.csv")
    if "tc_id" not in header:
        raise FileNotFoundError(f"cột tc_id ở qa-runs/{feature}/test-cases.csv (tiêu đề: {', '.join(header[:3])}…)")
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((fdir / "run-results").glob("run-*.json"))]
    res = results_by_tc(runs, record.code_hash(root))
    ids = {r["tc_id"] for r in rows}
    warns = [f"{tc} có kết quả nhưng không có trong test-cases.csv" for tc in res if tc not in ids]
    bugs = defects(fdir / "defects.md")
    bugs_of, bugs_of_ac = {}, {}
    for bug, tcs, status, bacs in bugs or []:
        for tc in tcs:
            bugs_of.setdefault(tc, []).append(f"{bug} ({status})")
        warns += [f"{bug} ở defects.md trỏ {tc} không có trong test-cases.csv" for tc in tcs if tc not in ids]
        if not tcs:
            for ac in bacs:
                bugs_of_ac.setdefault(ac, []).append(f"{bug} ({status})")
            warns.append(f"{bug} ở defects.md không trỏ TC nào: " + (f"gắn vào dòng {', '.join(bacs)}" if bacs else "không vào dòng nào của RTM"))
    valid = sorted([r for r in runs if r.get("mode") == "official" and r.get("valid")], key=lambda r: r.get("run_id", ""))
    last = valid[-1] if valid else None
    lines = [f"# RTM của feature {feature}", "",
             "Ma trận truy vết AC → TC → kết quả lần chạy chính thức hợp lệ → bug, sinh bằng `scripts/build_rtm.py`; không sửa tay.", "",
             f"- **Lần chạy đọc được**: {len(runs)}, hợp lệ chính thức {len(valid)}",
             f"- **Lần chạy chính thức mới nhất**: " + (f"{last['run_id']}, commit {last.get('commit') or '–'}, kết cục {last.get('outcome')}" if last else "chưa có"),
             f"- **Bug**: {f'{len(bugs)} ở defects.md' if bugs is not None else 'chưa có defects.md'}",
             f"- **AC**: {len(acs)}; TC {len(rows)}",
             "- **Luật**: mọi test của TC trong mọi lần chạy chính thức hợp lệ của code hiện tại, xấu nhất thắng",
             "", "## Theo AC", "", "| AC | TC | Kết quả TC | Kết luận AC | Bug |", "|---|---|---|---|---|"]
    for ac in acs:
        tcs = [r["tc_id"] for r in rows if ac in split(r.get("linked_ac"))]
        st = [res.get(tc, {}).get("status", "Chưa chạy") for tc in tcs]
        verdict = "Đạt" if tcs and all(s == "Passed" for s in st) else "Không đạt" if "Failed" in st else "Cần xem lại"
        b = list(dict.fromkeys([x for tc in tcs for x in bugs_of.get(tc, [])] + bugs_of_ac.get(ac, [])))
        lines.append(f"| {ac} | {', '.join(tcs) or '–'} | {', '.join(st) or '–'} | {verdict} | {'; '.join(b) or '–'} |")
    lines += ["", "## Chi tiết", "",
              "| TC | Tiêu đề | Phần | Bản | Tham chiếu | Kết quả | Test đạt | Lần chạy | Bug | Ghi chú |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        x = res.get(r["tc_id"], {})
        lines.append(f"| {r['tc_id']} | {cell(r.get('title'))} | {cell(r.get('part')) or '–'} | {cell(r.get('version')) or '–'} | "
                     f"{cell(r.get('fuzz_ref')) or '–'} | {x.get('status', 'Chưa chạy')} | {x.get('tests', '–')} | "
                     f"{', '.join(x.get('runs', [])) or '–'} | {'; '.join(bugs_of.get(r['tc_id'], [])) or '–'} | {cell(x.get('note')) or '–'} |")
        if not x and r.get("automation_feasibility") == "automatable":
            warns.append(f"{r['tc_id']} automatable chưa có kết quả hợp lệ")
    if warns:
        lines += ["", "## Cảnh báo", ""] + [f"- {w}" for w in warns]
    (fdir / "rtm.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return res, warns


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Cần đúng một tham số: <feature>")
        return 2
    try:
        res, warns = build(root, argv[0])
    except FileNotFoundError as e:
        print(f"Không có {e}")
        return 1
    print(f"rtm: qa-runs/{argv[0]}/rtm.md, {len(res)} TC có kết quả, {len(warns)} cảnh báo")
    return 0


if __name__ == "__main__":
    import env
    env.utf8_console()
    sys.exit(main())
