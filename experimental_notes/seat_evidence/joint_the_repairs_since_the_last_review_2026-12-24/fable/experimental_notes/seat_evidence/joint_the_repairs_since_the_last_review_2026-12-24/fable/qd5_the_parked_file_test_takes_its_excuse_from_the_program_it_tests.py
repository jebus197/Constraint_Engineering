# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c619459bf0140337e84fbe36d9ef5c43bf5e41f9e083851d026019bc507258ca
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, pick 5. Seat `fable`, 2026-12-24. Starts no pytest.

bench/tests/test_the_parked_file_regenerates_without_losing_him_2026-10-17.py
    ::test_every_item_survives_a_real_apply
OLD: every body of PARKED_FOR_THE_FOUNDER.md, as it stood before, is in the regenerated file.
NEW: the same, after `body = gen._OWN_LINE.sub("", body).strip()` -- and `gen` is the program
     under test, so the lines the test forgives are whichever lines the program calls its own.

THE BREAK, in a temporary COPY of scripts/regenerate_the_parked_file_2026-10-17.py: `_OWN_LINE`
is widened from a line opening `*SETTLED` or `*RULED BY HIM` to any line written wholly in
italics. `strip_own_output` then deletes such lines from every body on each regeneration; 95 of
the file's lines are of that kind and are not the program's (measured), e.g.
`*Parked 2026-09-10T18:43:50+01:00.*`.

The new function is CALLED with the test file's `GEN` pointing at the copy, which is what it
would read if the real program held the break. Beside it: the old assertion, and the new one
with the pattern TYPED IN THE TEST instead of read from the program.
"""
from __future__ import annotations

import pathlib
import re
import sys
import tempfile

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

TYPED = re.compile(r"^\*(?:SETTLED|RULED BY HIM)\b.*\*\s*$", re.M)        # the pattern of today
WIDEN = lambda s: s.replace('_OWN_LINE = _re.compile(r"^\\*(?:SETTLED|RULED BY HIM)\\b.*\\*\\s*$", _re.M)',
                            '_OWN_LINE = _re.compile(r"^\\*.*\\*\\s*$", _re.M)')


def bodies(before: str):
    for p in re.split(r"^## ", before, flags=re.M)[1:]:
        tail = "\n".join(p.splitlines()[1:])
        yield p.splitlines()[0][:60], re.split(
            r"^(?:---\s*$|# |Written under CDSFL note standard)", tail, flags=re.M)[0].strip()


def main() -> int:
    #: THE TEST AS IT STOOD before this seat strengthened it: its saved copy, standing
    #: where the real file stands, since it finds the project by its own path
    stood = pathlib.Path(__file__).with_name(
        "qd_test_the_parked_file_regenerates_without_losing_him_2026-10-17.py.orig")
    test = H.load(H.TESTS / "test_the_parked_file_regenerates_without_losing_him_2026-10-17.py",
                  "qd_parked_test_as_it_stood",
                  (lambda s: stood.read_text(encoding="utf-8")) if stood.is_file() else None)
    real = test.GEN
    before = test.PARKED.read_text(encoding="utf-8")
    missed = 0
    for label, edit in (("THE PROGRAM AS IT IS", None), ("`_OWN_LINE` WIDENED to any italic line", WIDEN)):
        work = pathlib.Path(tempfile.mkdtemp(prefix="qd5_"))
        src = real.read_text(encoding="utf-8")
        if edit:
            assert edit(src) != src, "the break changed nothing"
            src = edit(src)
        copy = work / "program" / real.name
        copy.parent.mkdir()
        copy.write_text(src, encoding="utf-8")
        mp = pytest.MonkeyPatch()
        mp.setattr(test, "GEN", copy)
        gen = test._load(copy, "qd_parked_gen")
        (work / "new").mkdir()
        try:
            test.test_every_item_survives_a_real_apply(work / "new", gen)
            new = "PASSES"
        except AssertionError as e:
            new = "FAILS (" + " ".join(str(e).split())[:90] + ")"
        (work / "old").mkdir()
        r, out = test._run_apply(work / "old")
        after = out.read_text(encoding="utf-8")
        mp.undo()
        old_lost = [h for h, b in bodies(before) if b and b not in after]
        typed_lost = [h for h, b in bodies(before)
                      if TYPED.sub("", b).strip() and TYPED.sub("", b).strip() not in after]
        gone = [l for l in before.splitlines() if re.match(r"^\*.*\*\s*$", l)
                and not TYPED.match(l) and l not in after]
        print(f"\n{label}: the program exits {r.returncode}; "
              f"it says {'' if 'items preserved, bodies verbatim' in r.stdout else 'NOT '}'items preserved, bodies verbatim'")
        print(f"  lines of the file that are not the program's and are gone afterwards: {len(gone)}"
              + (f", e.g. {gone[0][:60]!r}" if gone else ""))
        print(f"  OLD assertion (whole body)                 : "
              f"{'PASSES' if not old_lost else f'FAILS, body lost in {len(old_lost)} of 86 items'}")
        print(f"  NEW function                               : {new}")
        print(f"  NEW with the pattern typed in the test     : "
              f"{'PASSES' if not typed_lost else f'FAILS, body lost in {len(typed_lost)} items, e.g. {typed_lost[0]!r}'}")
        if edit and old_lost and new == "PASSES":
            missed += 1
            print("  FALSIFIED: words that are not the program's are deleted and the new function passes")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
