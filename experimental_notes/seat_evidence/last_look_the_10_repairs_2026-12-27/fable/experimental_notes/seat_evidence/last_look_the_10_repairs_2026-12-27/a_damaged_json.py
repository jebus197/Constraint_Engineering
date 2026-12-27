# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3706d4938647f3c32bbed1926030f1a2edff21d56ddd5834e38af58e50837379
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A, attack 3: JSON that Python cannot read because a quotation mark inside a value is not escaped.

4 replies, each stored by the reader of the closing round (PREV) and by another (default: this copy's; or a path as 1st
argument).  FALSIFIED is printed where the other reader does not store the words and the repair to the letter while the
reader of the closing round does.  Nothing is written into the project."""
import sys

import reader

OTHER = next((a for a in sys.argv[1:] if not a.startswith("-")), str(reader.REPO / "bench/runner_core.py"))
NOW, PREV = reader.load("now", OTHER), reader.load("prev", "/tmp/fable_last_prev/bench/runner_core.py")
BLOCK = '<<<< SEARCH m.py\nreturn {"status": "ok"}\n==== REPLACE\nreturn {"status": "ok", "count": n}\n>>>>'
WORDS = 'it prints "x" and stops'


def reply(words, repair, lines=True):
    sep = "\n  " if lines else " "
    body = sep.join(('"finding_id": "F001",', '"severity": 0.8,', '"flaw_class": 5,', '"abstraction_index": 0.4,',
                     f'"find": "{words}",', '"fix": "' + repair.replace("\n", "\\n") + '",', '"verified": "TRUE"'))
    return "[\n {" + sep + body + "\n }\n]" if lines else "[{" + body + "}]"


REPLIES = {
    "1 a quotation in the words, 1 key on a line": (reply(WORDS, "say so"), WORDS, "say so"),
    "2 a dict in the repair, 1 key on a line": (reply("a is wrong", BLOCK), "a is wrong", BLOCK),
    "3 a quotation in the words, all on 1 line": (reply(WORDS, "say so", lines=False), WORDS, "say so"),
    "4 a dict in the repair, all on 1 line": (reply("a is wrong", BLOCK, lines=False), "a is wrong", BLOCK),
}

if __name__ == "__main__":
    worse = 0
    for title, (text, words, repair) in REPLIES.items():
        got = {}
        for label, module in (("closing round", PREV), ("other", NOW)):
            found, _ = reader.quiet(module, "S", text)
            f = found[0] if found else None
            got[label] = bool(f) and (f.finding_id, f.description.split("\nFIX:")[0], f.proposed_fix) == ("S_F001", words, repair)
            if not got[label]:
                print(f"   {label:13s} {title}: stored {[(f.finding_id, f.description[:70], (f.proposed_fix or '')[:90]) for f in found]}")
        print(f"{title}: closing round {'to the letter' if got['closing round'] else 'NOT'}, other {'to the letter' if got['other'] else 'NOT'}")
        worse += got["closing round"] and not got["other"]
    if worse:
        print(f"FALSIFIED: {worse} of {len(REPLIES)} replies that the reader of the closing round stored to the letter are stored otherwise")
