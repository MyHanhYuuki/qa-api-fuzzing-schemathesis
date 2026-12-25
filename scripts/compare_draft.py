#!/usr/bin/env python3
"""Compares the newest draft run of a feature with its newest valid official run: python scripts/compare_draft.py <feature>

Why: CI runs a draft of every feature with the same seed and -n as the official run (official runs need the human gates
and happen on a local machine). With sprint5-with-bugs Schemathesis always finds the planted bugs, so the exit code of
the draft alone says nothing; CI asks instead: does the draft reproduce the official run?
- the draft is the newest file of test-results/fuzz-draft/<feature>/ (an unreadable file fails, never an older one),
  ran on the code of today (code_hash), is valid (passed, failed, incomplete) and not older than the official run;
- same configuration per version: seed, max_examples, image digest of the API and of Schemathesis, SHA-256 of the spec
  (else exit 2: the two runs cannot be compared, a signature differs by construction);
- same signatures (ST code, operation) per version, those of the survey operations (survey.findings) listed apart:
  a signature on one side only is listed;
- same tests (part, version, nodeid) with the same outcome, a failing test failing at the same place (where, exc);
- every negative control of the official run red the same way (signatures added by the break, shrunk example of NC-3,
  NC-4 after the ids are normalised: ULIDs of sprint5 change at every seed).
No valid official run yet: the draft must have run the three parts on both versions and passed.
Exit 0 same; 1 different or draft not valid; 2 configuration differs, or wrong input (no feature, no draft)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import nc  # noqa: E402
import record  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ALL_PARTS = ("properties", "fuzz", "negative")
CONFIG_KEYS = ("seed", "max_examples", "image", "schemathesis_image", "spec_sha256", "phases", "operations")


def draft_dir(root, feature):
    return Path(root) / "test-results" / "fuzz-draft" / feature


def latest_official(folder):
    ok = []
    for p in sorted(Path(folder).glob("run-*.json")):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue  # check_docs.py reports an unreadable official record
        if r.get("mode") == "official" and r.get("valid") and r.get("outcome") in record.VALID:
            ok.append(r)
    return ok[-1] if ok else None


def _key(t):
    return f"{t.get('part')}::{t.get('version')}::{t.get('nodeid')}"


def _ncs(t):
    out = []
    for x in (t.get("properties") or {}).get("negative_control") or []:
        added = sorted(tuple(s) for s in x.get("added") or [])
        out.append(f"{x.get('case')}|{added}|{nc.normalize(x.get('shrunk', ''))}")
    return sorted(out)


def compare(draft, official):
    """(exit code, problems)."""
    if draft.get("outcome") not in record.VALID or not draft.get("valid"):
        return 1, [f"lần nháp {draft.get('run_id')} không hợp lệ: {draft.get('outcome')} {draft.get('reasons', [])[:5]}"]
    if official is None:
        missing = [p for p in ALL_PARTS if p not in (draft.get("parts") or [])]
        if missing:
            return 1, [f"chưa có lần chính thức hợp lệ: lần nháp phải chạy đủ ba phần (thiếu {', '.join(missing)})"]
        if draft.get("outcome") != "passed":
            return 1, [f"chưa có lần chính thức hợp lệ, lần nháp phải đạt: {draft.get('outcome')}"]
        return 0, []
    if str(draft.get("run_id")) < str(official.get("run_id")):
        return 1, [f"lần nháp {draft.get('run_id')} cũ hơn lần chính thức {official.get('run_id')}: chạy nháp lại"]
    conf = []
    for v, oc in sorted((official.get("config") or {}).items()):
        dc = (draft.get("config") or {}).get(v)
        if dc is None:
            conf.append(f"{v}: lần nháp không chạy bản này")
            continue
        for k in CONFIG_KEYS:
            if oc.get(k) != dc.get(k):
                conf.append(f"{v}: {k} chính thức {oc.get(k)!r}, nháp {dc.get(k)!r}")
    if conf:
        return 2, conf
    problems = []
    for v, of in sorted((official.get("fuzz") or {}).items()):
        o = {tuple(s) for s in of.get("signatures") or []}
        d = {tuple(s) for s in ((draft.get("fuzz") or {}).get(v) or {}).get("signatures") or []}
        problems += [f"{v}: chữ ký chỉ ở lần chính thức: {c} {op}" for c, op in sorted(o - d)]
        problems += [f"{v}: chữ ký chỉ ở lần nháp: {c} {op}" for c, op in sorted(d - o)]
        os_ = {tuple(s) for s in (of.get("survey") or {}).get("findings") or []}
        ds = {tuple(s) for s in ((((draft.get("fuzz") or {}).get(v) or {}).get("survey")) or {}).get("findings") or []}
        problems += [f"{v}: chữ ký khảo sát chỉ ở lần chính thức: {c} {op}" for c, op in sorted(os_ - ds)]
        problems += [f"{v}: chữ ký khảo sát chỉ ở lần nháp: {c} {op}" for c, op in sorted(ds - os_)]
    dt = {_key(t): t for t in draft.get("tests") or []}
    ot = {_key(t): t for t in official.get("tests") or []}
    problems += [f"thiếu ở lần nháp: {k}" for k in sorted(set(ot) - set(dt))]
    problems += [f"không có ở lần chính thức: {k}" for k in sorted(set(dt) - set(ot))]
    for k in sorted(set(dt) & set(ot)):
        a, b = dt[k], ot[k]
        if a.get("outcome") != b.get("outcome"):
            problems.append(f"{k}: chính thức {b.get('outcome')}, nháp {a.get('outcome')}")
        elif a.get("outcome") == "failed" and (a.get("where"), a.get("exc")) != (b.get("where"), b.get("exc")):
            problems.append(f"{k}: hỏng ở chỗ khác: chính thức {b.get('where')} {b.get('exc')}, nháp {a.get('where')} {a.get('exc')}")
        lost = [x for x in _ncs(b) if x not in _ncs(a)]
        if lost:
            problems.append(f"{k}: đối chứng âm của lần chính thức không lặp lại ở lần nháp: {'; '.join(lost)}")
    return (1 if problems else 0), problems


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Dùng: python scripts/compare_draft.py <feature>")
        return 2
    feature = argv[0]
    if not (Path(root) / "qa-runs" / feature).is_dir():
        print(f"Không có qa-runs/{feature}/")
        return 2
    files = sorted(draft_dir(root, feature).glob("run-*.json"))
    if not files:
        print(f"Không có lần nháp của {feature} ở test-results/fuzz-draft/")
        return 2
    try:
        draft = json.loads(files[-1].read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"{feature}: lần nháp mới nhất {files[-1].name} không đọc được ({type(e).__name__}): chạy nháp lại")
        return 1
    if draft.get("code_hash") != record.code_hash(root):
        print(f"{feature}: lần nháp {draft.get('run_id')} chạy trên code khác code hiện tại (code_hash): chạy nháp lại")
        return 1
    official = latest_official(Path(root) / "qa-runs" / feature / "run-results")
    if official and official.get("code_hash") != draft.get("code_hash"):
        print(f"Lưu ý: code đã đổi sau {official['run_id']}; RTM ghi kết quả cũ là Hết hiệu lực")
    code, problems = compare(draft, official)
    ref = official["run_id"] if official else "chưa có lần chính thức"
    if problems:
        print(f"{feature}: lần nháp {draft.get('run_id')} khác {ref}{' (cấu hình khác, không so được)' if code == 2 else ''}:")
        for p in problems:
            print(f"  - {p}")
    else:
        sigs = sum(len(f.get("signatures") or []) for f in (draft.get("fuzz") or {}).values())
        print(f"{feature}: lần nháp {draft.get('run_id')} khớp {ref} ({len(draft.get('tests') or [])} test, {sigs} chữ ký)")
    return code


if __name__ == "__main__":
    import env
    env.utf8_console()
    sys.exit(main())
