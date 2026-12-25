"""Verdict of a negative control and normalisation of shrunk examples (FG-14, compare_draft.py).

NC-1 and NC-2 run Schemathesis twice with the same seed on a freshly seeded database: the control on the real target,
the break on the broken one (spec copy, mutation proxy). The control passes only when the signatures added by the
break are EXACTLY the expected set and none disappeared: a wider proxy regex, a green break or a different run all
fail. NC-3 and NC-4 pass only when the child pytest failed with the shrunk example printed."""
import re

ULID = re.compile(r"\b[0-9a-hjkmnp-tv-zA-HJKMNP-TV-Z]{26}\b")
NUMERIC_ID = re.compile(r"(?<=[=(/,\s])\d{1,9}(?=[,)\s/]|$)")
ADDRESS = re.compile(r"\b0x[0-9A-Fa-f]{6,}\b")  # repr of an object (api=<httpx.Client object at 0x…>)


def nc_verdict(control, broken, expected):
    """(ok, message): ok when broken - control == expected and control - broken is empty."""
    control, broken, expected = set(map(tuple, control)), set(map(tuple, broken)), set(map(tuple, expected))
    added, lost = broken - control, control - broken
    if not added:
        return False, "lần phá không đỏ thêm chữ ký nào: đối chứng âm xanh"
    if lost:
        return False, f"chữ ký của lần đối chứng mất ở lần phá: {sorted(lost)} (hai lần không cùng điều kiện)"
    if added != expected:
        return False, f"lần phá đỏ {sorted(added)}, mong đợi đúng {sorted(expected)} (đỏ sai chỗ hay rộng hơn)"
    return True, f"đỏ đúng chỗ: {sorted(added)}"


def shrunk(output, needles):
    """Every needle (e.g. "Falsifying example", "brand=None") appears in the output of the child pytest."""
    return all(n in (output or "") for n in needles)


def normalize(text):
    """Shrunk example with ids and object addresses replaced (ULIDs of sprint5 change at every seed; numeric ids of
    with-bugs; the repr of a fixture object holds its memory address)."""
    return NUMERIC_ID.sub("<id>", ULID.sub("<ulid>", ADDRESS.sub("<addr>", text or "")))
