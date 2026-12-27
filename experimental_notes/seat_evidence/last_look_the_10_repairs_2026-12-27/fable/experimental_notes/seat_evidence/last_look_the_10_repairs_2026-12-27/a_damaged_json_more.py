# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c628162789e6f144f2708a63e4c6992e7fba68a8efc8593003f9139ff13ece2c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A, attack 3 carried on: marks that do not pair. 1 mark alone in the words, a row of JSON quoted in
the words, 3 marks; each with 1 key on a line and all on 1 line.  3 readers: the one of the closing round, the one
dispatched (a path as 1st argument, default /tmp/fable_last_orig/runner_core.py) and this copy's.  For each reply
and reader: whether the words and the repair are stored to the letter, and whether the repair is kept at all.
FALSIFIED is printed where this copy's reader keeps less than the dispatched one.  Nothing is written into the project."""
import sys

import reader
from a_damaged_json import reply

BLOCK = '<<<< SEARCH m.py\na = 1\n==== REPLACE\na = 2\n>>>>'     # no mark in it: the best case of each reader

ORIG = next((a for a in sys.argv[1:] if not a.startswith("-")), "/tmp/fable_last_orig/runner_core.py")
READERS = (("closing round", reader.load("prev", "/tmp/fable_last_prev/bench/runner_core.py")),
           ("dispatched", reader.load("orig", ORIG)), ("this copy", reader.load("now", str(reader.REPO / "bench/runner_core.py"))))
WORDS = {"1 mark alone": 'the 5" disk fails', "a row quoted": 'the row {"a": 1, "b": 2} is wrong',
         "3 marks": 'it says "x" and 5" more', "a key quoted": 'the key "fix": is read 2 times',
         "a row and 1 mark": 'the row {"a": 1, "b": 2} on the 5" disk'}

if __name__ == "__main__":
    worse = 0
    for title, words in WORDS.items():
        for lines in (True, False):
            text, kept = reply(words, BLOCK, lines=lines), {}
            for label, module in READERS:
                found, _ = reader.quiet(module, "S", text)
                f = next((x for x in found if x.finding_id == "S_F001"), None)
                got = (f.description.split("\nFIX:")[0], f.proposed_fix) if f else (None, None)
                kept[label] = (got[0] == words) + (got[1] == BLOCK)
                print(f"{title:13s} {'1 key on a line' if lines else 'all on 1 line  '} {label:13s}: words "
                      f"{'to the letter' if got[0] == words else repr(got[0])[:60]}; repair "
                      f"{'to the letter' if got[1] == BLOCK else repr(got[1])[:70]}")
            worse += kept["this copy"] < kept["dispatched"]
    print(f"FALSIFIED: {worse} reply(ies) of which this copy's reader keeps less than the dispatched one" if worse
          else "of no reply does this copy's reader keep less than the dispatched one")
