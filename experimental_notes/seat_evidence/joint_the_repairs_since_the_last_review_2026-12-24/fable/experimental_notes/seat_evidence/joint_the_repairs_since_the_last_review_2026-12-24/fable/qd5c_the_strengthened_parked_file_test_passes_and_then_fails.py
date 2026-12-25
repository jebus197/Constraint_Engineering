# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: adc2d0b6631efd288293750d5133a8505ac493238b7a609091f2999e47c387ef
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, pick 5, the repair. Seat `fable`, 2026-12-24. Starts no pytest.

bench/tests/test_the_parked_file_regenerates_without_losing_him_2026-10-17.py was strengthened
in place: `test_every_item_survives_a_real_apply` forgives a line by a pattern typed in the
test file, and no longer by `gen._OWN_LINE`, the pattern of the program it tests.

The function is CALLED 4 times: the test as it stood (its saved copy) and as strengthened, each
on the regenerator as it is and on a temporary copy whose `_OWN_LINE` is widened to any line in
italics. Exit 0 only if the strengthened test PASSES on the program as it is and FAILS on the
broken one.
"""
from __future__ import annotations

import inspect
import pathlib
import sys
import tempfile

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

NAME = "test_the_parked_file_regenerates_without_losing_him_2026-10-17.py"
WIDEN = lambda s: s.replace('_OWN_LINE = _re.compile(r"^\\*(?:SETTLED|RULED BY HIM)\\b.*\\*\\s*$", _re.M)',
                            '_OWN_LINE = _re.compile(r"^\\*.*\\*\\s*$", _re.M)')


def main() -> int:
    stood = pathlib.Path(__file__).with_name("qd_" + NAME + ".orig")
    tests = {"as it stood": H.load(H.TESTS / NAME, "qd_parked_stood",
                                   lambda s: stood.read_text(encoding="utf-8")),
             "strengthened": H.load(H.TESTS / NAME, "qd_parked_now")}
    got = {}
    for which, test in tests.items():
        real = test.GEN
        for label, edit in (("the program as it is", None), ("the program broken", WIDEN)):
            work = pathlib.Path(tempfile.mkdtemp(prefix="qd5c_"))
            src = real.read_text(encoding="utf-8")
            if edit:
                assert edit(src) != src, "the break changed nothing"
                src = edit(src)
            copy = work / "program" / real.name
            copy.parent.mkdir()
            copy.write_text(src, encoding="utf-8")
            mp = pytest.MonkeyPatch()
            mp.setattr(test, "GEN", copy)
            fn = test.test_every_item_survives_a_real_apply
            args = [work if p == "tmp_path" else H.load(real, "qd_parked_gen", edit)
                    for p in inspect.signature(fn).parameters]
            try:
                fn(*args)
                got[which, label] = "PASSES"
            except AssertionError as e:
                got[which, label] = "FAILS (" + " ".join(str(e).split())[:70] + ")"
            finally:
                mp.undo()
            print(f"the test {which:12} | {label:20} | {got[which, label]}")
    ok = (got["strengthened", "the program as it is"] == "PASSES"
          and got["strengthened", "the program broken"].startswith("FAILS"))
    print("THE STRENGTHENED TEST passes on the program as it is and fails on the broken one"
          if ok else "FALSIFIED: the strengthened test does not tell the 2 programs apart")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
