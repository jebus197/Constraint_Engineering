# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 38ddfd21b74d4e54d25f68cf2bb1651fcd72883ebfd96dfda9c88ea68e1cf107
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A / section 1: every archived block of a repair whose 1st lines differ in depth, old against new.

For each: the depth (blanks) of the 1st and 2nd line of the old and of the new text as the reviewer wrote them, and what the
reader of the closing round (PREV) and this copy's reader (NOW) store.  A stored block is then put into a file made of the
old text at 3 depths (as written, 4 blanks deeper, flush) and the result compared with the new text moved the same way:
`fits` means the block applies and gives exactly that.  Nothing is written into the project."""
import collections
import json
import pathlib
import re
import sys

import reader

sys.path.insert(0, str(reader.REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

NOW = reader.load("now", next((a for a in sys.argv[1:] if not a.startswith("-")), str(reader.REPO / "bench/runner_core.py")))
PREV = reader.load("prev", "/tmp/fable_last_prev/bench/runner_core.py")


def depth(line):
    return len(line) - len(line.lstrip(" \t"))


def parts(stored):
    m = re.match(r"<<<< SEARCH[^\n]*\n(.*)\n==== REPLACE\n(.*)\n>>>>\Z", stored, re.S)
    return (m.group(1), m.group(2)) if m else None


def fits(stored, old, new):
    """Does the stored block, put into a file that holds `old`, give `new`?"""
    p = parts(stored)
    if not p or not p[0]:
        return False
    file = f"top\n{old}\nend\n"
    return file.count(p[0]) == 1 and file.replace(p[0], p[1], 1) == f"top\n{new}\nend\n"


if __name__ == "__main__":
    seen, count, rows = set(), collections.Counter(), []
    for path in answers():
        d = json.loads(pathlib.Path(path).read_text(errors="replace"))
        reply = d.get("response") or ""
        if not isinstance(reply, str) or "<<<<" not in reply:
            continue
        month = (re.search(r"20\d{4}", path.split("/logs/")[1]) or ["?"])[0]
        for block in NOW._REPAIR_BLOCK.finditer(NOW._without_marks(reply)):
            if block.group() in seen:
                continue
            seen.add(block.group())
            count["blocks"] += 1
            old, new = (re.sub(r"\A(?:[ \t]*\n)+|\s+\Z", "", part) for part in block.group(2, 3))
            if not old.strip() or not new.strip() or depth(old) == depth(new):
                continue
            count["blocks whose 1st lines differ in depth"] += 1
            count[f"   of these since September: {month >= '202609'}"] += 1
            a, b = PREV.repair_of(block.group())[0], NOW.repair_of(block.group())[0]
            ol, nl = old.split("\n"), new.split("\n")
            ds = (depth(ol[0]), depth(ol[1]) if len(ol) > 1 else None, depth(nl[0]), depth(nl[1]) if len(nl) > 1 else None)
            as_written = (fits(a, old, new), fits(b, old, new))
            count[f"   as the reviewer wrote both texts: closing round fits {as_written[0]}, now fits {as_written[1]}"] += 1
            # the 1st old line written flush, the file holding it at the depth of the 2nd line (or of the new 1st line)
            if len(ol) > 1 and ds[0] < ds[1] and not ol[0].rstrip().endswith((":", "(", "[", "{", ",", "\\")):
                kind = "the 1st old line stands flush, less deep than its 2nd, and opens nothing"
                file_old = " " * (ds[2] - ds[0]) + old if ds[2] > ds[0] else old
                flush = (fits(a, file_old, new), fits(b, file_old, new))
                count[f"   {kind}: closing round fits {flush[0]}, now fits {flush[1]}"] += 1
            else:
                kind = "a change of depth, or 1 line"
            rows.append((month, pathlib.Path(path).parent.name[:40], ds, kind, as_written, ol[0][:50], nl[0][:50]))
    for k, v in count.items():
        print(f"{v:6d}  {k}")
    for row in rows:
        print("   ", row)
