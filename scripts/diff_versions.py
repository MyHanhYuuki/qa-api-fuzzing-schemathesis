#!/usr/bin/env python3
"""Signatures of the two Toolshop versions side by side: python scripts/diff_versions.py <feature> [--run=<run file>]

Secondary evidence, never an oracle (fuzz-env-probe section 3.4): most differences come from operations present in one
spec only and from ids (integers on with-bugs, random ULIDs on sprint5), not from planted bugs. Only the operations of
BOTH runs count (shared operations), and a signature is compared only when its operation got an accepted case on both
versions; otherwise it is "không so được". Categories: chỉ with-bugs, chỉ sprint5, cả hai, không so được; they fill the
column Bản of triage.md by hand. Reads the newest valid official run (else the newest draft) and writes
qa-runs/<feature>/diff-versions.md (generated, never edited by hand).
Exit 0 always when the input is readable (the outcome of the run does not change); 2 wrong input."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import env  # noqa: E402

ROOT = env.ROOT
BASE, OTHER = "with-bugs", "sprint5"


def classify(base, other, acc_base, acc_other, shared):
    """{signature: category} over the shared operations."""
    out = {}
    for sig in sorted(set(base) | set(other)):
        op = sig[1]
        if op not in shared:
            continue
        if not acc_base.get(op) or not acc_other.get(op):
            out[sig] = "không so được"
        elif sig in base and sig in other:
            out[sig] = "cả hai"
        else:
            out[sig] = f"chỉ {BASE}" if sig in base else f"chỉ {OTHER}"
    return out


def newest(root, feature):
    for folder, mode in ((Path(root) / "qa-runs" / feature / "run-results", "official"),
                         (Path(root) / "test-results" / "fuzz-draft" / feature, "draft")):
        for p in sorted(folder.glob("run-*.json"), reverse=True):
            try:
                r = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if r.get("mode") == mode and r.get("valid") and {BASE, OTHER} <= set(r.get("fuzz") or {}):
                return r
    return None


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    pos = [a for a in argv if not a.startswith("--")]
    run_file = next((a.split("=", 1)[1] for a in argv if a.startswith("--run=")), None)
    if len(pos) != 1 or not (Path(root) / "qa-runs" / pos[0]).is_dir():
        print("Dùng: python scripts/diff_versions.py <feature> [--run=<file run-*.json>]")
        return 2
    feature = pos[0]
    try:
        run = json.loads(Path(run_file).read_text(encoding="utf-8")) if run_file else newest(root, feature)
    except (OSError, ValueError) as e:
        print(f"Không đọc được {run_file}: {e}")
        return 2
    if not run or not {BASE, OTHER} <= set(run.get("fuzz") or {}):
        print(f"Không có lần chạy hợp lệ của {feature} có phần fuzz của cả {BASE} và {OTHER}")
        return 2
    fb, fo = run["fuzz"][BASE], run["fuzz"][OTHER]
    shared = sorted(set(run["config"][BASE]["operations"]) & set(run["config"][OTHER]["operations"]))
    cat = classify({tuple(s) for s in fb["signatures"]}, {tuple(s) for s in fo["signatures"]},
                   fb.get("accepted") or {}, fo.get("accepted") or {}, set(shared))
    counts = {}
    for c in cat.values():
        counts[c] = counts.get(c, 0) + 1
    lines = [f"# So hai bản của feature {feature}", "",
             f"Chữ ký Schemathesis của {BASE} và {OTHER} trên các operation chung, sinh bằng `scripts/diff_versions.py`; "
             "bằng chứng phụ, không phải oracle; không sửa tay.", "",
             f"- **Lần chạy**: {run['run_id']} ({run['mode']})",
             f"- **Operation chung**: {len(shared)}",
             "- **Đếm**: " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "không có chữ ký"),
             "", "| Chữ ký | Bản | Ca nhận ở with-bugs | Ca nhận ở sprint5 |", "|---|---|---|---|"]
    for (code, op), c in sorted(cat.items()):
        lines.append(f"| `{code} {op}` | {c} | {(fb.get('accepted') or {}).get(op, 0)} | {(fo.get('accepted') or {}).get(op, 0)} |")
    out = Path(root) / "qa-runs" / feature / "diff-versions.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"diff_versions: {len(shared)} operation chung; " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "0 chữ ký")
          + f"; qa-runs/{feature}/diff-versions.md")
    return 0


if __name__ == "__main__":
    env.utf8_console()
    sys.exit(main())
