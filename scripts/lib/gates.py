"""Human gates of a feature and committed run files: checked by run_tests.py --official and check_docs.py (rule 6)."""
import re
import subprocess
from datetime import date
from pathlib import Path

# (file of qa-runs/<feature>/, label). Filled = one of the forms of template-intake-core.md (core), with a real date
# not after today, no <…> placeholder and no word saying it is not approved anywhere in the value (chưa, không, TBD …):
#  - "YYYY-MM-DD, <approver>";
#  - HITL #0 only, merged into HITL #1: "gộp HITL #1, YYYY-MM-DD, <approver>";
#  - a gate delegated to an agent: "ủy quyền cho <agent>, xem bảng Cổng ủy quyền …"; the date lives in the table under
#    the heading "## Cổng ủy quyền" of q-and-a.md (read outside HTML comments and code blocks, first table after the
#    heading only), so the row of the gate ("HITL #n", not a later "HITL #n (bổ sung k)") must be there, name the same
#    agent in the column "Người được ủy quyền" and hold a real date not after today in the column "Ngày ủy quyền"
#    (pipeline-principles-core.md section 3, "Ủy quyền cổng"). The confirmation date of the owner is not needed to
#    run: an unconfirmed gate only keeps the feature from being done.
GATES = (
    ("intake.md", "Chốt HITL #0"),
    ("q-and-a.md", "Chốt HITL #1"),
    ("fuzz-plan.md", "Chốt HITL #2"),
)


def label_line(path, name):
    if not Path(path).is_file():
        return None
    for line in Path(path).read_text(encoding="utf-8").replace("\r", "").split("\n"):
        if line.startswith(f"- **{name}**:"):
            return line
    return None


APPROVAL = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*,\s*(\S.*)$")
MERGED = re.compile(r"^gộp HITL #1\s*,\s*(\d{4}-\d{2}-\d{2})\s*,\s*(\S.*)$", re.I)
DELEGATED = re.compile(r"^(?:ủy|uỷ) quyền cho\s+([^,]+?)\s*,\s*xem bảng Cổng (?:ủy|uỷ) quyền\b", re.I)
NOT_APPROVED = re.compile(r"chưa|không|từ chối|tbd|todo|pending|\?", re.I)
DELEGATION_FILE = "q-and-a.md"
TABLE_HEADING = re.compile(r"^##\s+Cổng (?:ủy|uỷ) quyền\s*$")
HIDDEN = re.compile(r"<!--.*?-->", re.S)
FENCE = re.compile(r"^\s*(```|~~~)")


def real_date(text, today=None):
    """A real ISO date, not after today (a date in the future approves nothing yet)."""
    try:
        d = date.fromisoformat((text or "").strip())
    except ValueError:
        return False
    return d <= (today or date.today())


def value(line):
    if not line or re.search(r"<[^>]*>", line) or ":" not in line:
        return None
    return line.split(":", 1)[1].strip()


def agent_name(text):
    return (text or "").strip().strip("`*").strip().lower()


def delegated(line):
    """The agent of a delegated label (frame of template-intake-core.md), or None; a negation anywhere refuses it."""
    v = value(line) or ""
    m = DELEGATED.match(v)
    return agent_name(m.group(1)) if m and not NOT_APPROVED.search(v) else None


def filled(line, today=None):
    """Label written in the dated form "YYYY-MM-DD, <approver>", or for HITL #0 the merged form "gộp HITL #1, …"
    (a delegated label is checked by gate_issues)."""
    v = value(line) or ""
    m = APPROVAL.match(v)
    if m is None and line and line.startswith("- **Chốt HITL #0**:"):
        m = MERGED.match(v)
    return bool(m and not NOT_APPROVED.search(m.group(2)) and real_date(m.group(1), today))


def written(line):
    """Label written in one of the two forms (dated or delegated), whatever the table says."""
    return filled(line) or delegated(line) is not None


def visible_lines(text):
    """Lines of a Markdown file outside HTML comments and fenced code blocks."""
    out, fenced = [], False
    for line in HIDDEN.sub("", text.replace("\r", "")).split("\n"):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return out


def delegation_rows(path):
    """{gate: (agent, date of delegation)} from the first table under the heading "## Cổng ủy quyền" of q-and-a.md
    (columns Cổng, Người được ủy quyền, Ngày ủy quyền); a table elsewhere, in a comment or a code block is not read."""
    rows = {}
    if not Path(path).is_file():
        return rows
    under, cols, done = False, None, False
    for line in visible_lines(Path(path).read_text(encoding="utf-8")):
        if line.startswith("#"):
            under, cols = bool(TABLE_HEADING.match(line)) and not done, None
            continue
        if not under:
            continue
        if not line.startswith("|"):
            if cols is not None:
                under, done = False, True
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            names = [c.strip("* ") for c in cells]
            day = next((i for i, c in enumerate(names) if re.match(r"Ngày (ủy|uỷ) quyền", c)), None)
            who = next((i for i, c in enumerate(names) if re.match(r"Người được (ủy|uỷ) quyền", c)), None)
            if names and names[0] == "Cổng" and day is not None and who is not None:
                cols = (who, day)
            else:
                under, done = False, True
            continue
        if len(cells) > max(cols) and not set(cells[0]) <= set("-: "):
            rows[cells[0]] = (agent_name(cells[cols[0]]), cells[cols[1]])
    return rows


def gate_issues(root, feature, today=None):
    base = Path(root) / "qa-runs" / feature
    table = delegation_rows(base / DELEGATION_FILE)
    issues = []
    for f, name in GATES:
        line = label_line(base / f, name)
        gate = name.replace("Chốt ", "")
        if filled(line, today):
            continue
        agent = delegated(line)
        if agent:
            who, day = table.get(gate, (None, None))
            if not real_date(day, today):
                issues.append(f"qa-runs/{feature}/{f}: {name} ủy quyền nhưng bảng dưới tiêu đề \"## Cổng ủy quyền\" của "
                              f"{DELEGATION_FILE} chưa có dòng {gate} có ngày ủy quyền thật, không sau hôm nay")
            elif who != agent:
                issues.append(f"qa-runs/{feature}/{f}: {name} ủy quyền cho {agent} nhưng dòng {gate} của bảng Cổng ủy "
                              f"quyền ghi {who or 'trống'}")
            continue
        issues.append(f"qa-runs/{feature}/{f}: thiếu nhãn \"- **{name}**:\" đã điền dạng YYYY-MM-DD, người duyệt "
                      "hay ủy quyền cho <agent>, xem bảng Cổng ủy quyền")
    return issues


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8")


def uncommitted(root, paths):
    """Files under paths that differ from HEAD or are untracked; a folder that is not a git repo counts as unclean."""
    r = git(root, "rev-parse", "--show-toplevel")
    if r.returncode != 0 or Path(r.stdout.strip()).resolve() != Path(root).resolve():
        return ["(không phải repo git)"]
    if git(root, "rev-parse", "--verify", "-q", "HEAD").returncode != 0:
        return ["(repo chưa có commit)"]
    st = git(root, "status", "--porcelain", "--untracked-files=all", "--", *paths)
    return [line[3:].strip().strip('"') for line in st.stdout.splitlines() if line.strip()]


def head(root):
    r = git(root, "rev-parse", "HEAD")
    return r.stdout.strip() if r.returncode == 0 else None


def dirty_tree(root):
    """Every uncommitted file of the tree (ignored files excluded): an official run records a commit of a clean tree."""
    return uncommitted(root, ["."])
