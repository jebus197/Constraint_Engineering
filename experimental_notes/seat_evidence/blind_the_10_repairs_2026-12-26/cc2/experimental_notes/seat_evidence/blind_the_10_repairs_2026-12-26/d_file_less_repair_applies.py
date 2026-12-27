# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7763941f75bd7fb1334f7d0200b8a7d81b29846261de17edba746faf40763c7e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER, Question D: a repair whose block names no file is stored so that it never applies.

Real `runner_core.repair_of` (what is stored), real `reference_runner_v3.parse_search_replace_blocks`
and `apply_fix_blocks` (what every trial applies), real `check_sk_format_admissible` (what the S_k
gate and `take_repairs_sent_again` call readable). Forms: the request's own (`<<<< SEARCH <path>`),
a bare `<<<< SEARCH`, the `<<<< OLD / ==== NEW` labels the parser's own comment names, and 2 bare
blocks. Prints FALSIFIED for each form whose stored repair does not change the target as written.
"""
import os, sys, tempfile, pathlib
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from runner_core import repair_of
from reference_runner_v3 import parse_search_replace_blocks, apply_fix_blocks
from dm._sk_format import check_sk_format_admissible
TARGET = "def f():\n    a = 1\n    return a\n\n\ndef g():\n    b = 2\n    return b\n"
WANT = TARGET.replace("a = 1", "a = 10").replace("b = 2", "b = 20")
WANT1 = TARGET.replace("a = 1", "a = 10")
FORMS = {
    "with its path": ("<<<< SEARCH bench/t.py\n    a = 1\n==== REPLACE\n    a = 10\n>>>>\n", WANT1),
    "bare SEARCH": ("<<<< SEARCH\n    a = 1\n====\n    a = 10\n>>>> REPLACE\n", WANT1),
    "OLD/NEW labels": ("<<<< OLD\n    a = 1\n==== NEW\n    a = 10\n>>>>\n", WANT1),
    "2 bare SEARCH blocks": ("<<<< SEARCH\n    a = 1\n====\n    a = 10\n>>>> REPLACE\n\n"
                             "<<<< SEARCH\n    b = 2\n====\n    b = 20\n>>>> REPLACE\n", WANT),
}
bad = 0
for name, (reply, want) in FORMS.items():
    stored, where, written, kept = repair_of(reply)
    blocks = parse_search_replace_blocks(stored)
    new, _, why = apply_fix_blocks(TARGET, blocks, "bench/t.py") if blocks else (None, 0, "no block read")
    ok = new == want
    print(f"{name}: file read as {where!r}; blocks {written} written, {kept} kept; "
          f"admissible {check_sk_format_admissible(stored)[0]}; applies as written: {ok}"
          + ("" if ok else f" ({why})"))
    bad += not ok
if bad:
    print(f"FALSIFIED: {bad} of {len(FORMS)} forms are stored so that the repair does not apply")
