# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5424cf63d23312d02b15d4f2088c0bab641b0a1ba3674ee367bb108cf36d4af1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, pick 5, second part. Seat `fable`, 2026-12-24. Starts no pytest.

Every test function of bench/tests/test_the_parked_file_regenerates_without_losing_him_2026-10-17.py
is CALLED twice: on the regenerator as it is, and on a temporary copy of it whose `_OWN_LINE`
is widened to any line in italics (the break of qd5_*.py). It answers 2 things:
  does ANY function of the file see the break;  and, run after the test file is strengthened,
  does the strengthened `test_every_item_survives_a_real_apply` pass on the program as it is
  and fail on the broken one.
Exit 1 when no function of the file sees the break.
"""
from __future__ import annotations

import inspect
import pathlib
import sys
import tempfile

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

WIDEN = lambda s: s.replace('_OWN_LINE = _re.compile(r"^\\*(?:SETTLED|RULED BY HIM)\\b.*\\*\\s*$", _re.M)',
                            '_OWN_LINE = _re.compile(r"^\\*.*\\*\\s*$", _re.M)')


def main() -> int:
    #: THE TEST AS IT STOOD before this seat strengthened it: its saved copy, standing
    #: where the real file stands, since it finds the project by its own path
    stood = pathlib.Path(__file__).with_name(
        "qd_test_the_parked_file_regenerates_without_losing_him_2026-10-17.py.orig")
    test = H.load(H.TESTS / "test_the_parked_file_regenerates_without_losing_him_2026-10-17.py",
                  "qd_parked_test_as_it_stood",
                  (lambda s: stood.read_text(encoding="utf-8")) if stood.is_file() else None)
    real = test.GEN
    names = [n for n, f in vars(test).items() if n.startswith("test_") and callable(f)]
    seen = {}
    for label, edit in (("as it is", None), ("broken", WIDEN)):
        work = pathlib.Path(tempfile.mkdtemp(prefix="qd5b_"))
        src = real.read_text(encoding="utf-8")
        if edit:
            assert edit(src) != src
            src = edit(src)
        copy = work / "program" / real.name
        copy.parent.mkdir()
        copy.write_text(src, encoding="utf-8")
        for n in names:
            mp = pytest.MonkeyPatch()
            mp.setattr(test, "GEN", copy)
            args = []
            for p in inspect.signature(getattr(test, n)).parameters:
                if p == "tmp_path":
                    d = work / n
                    d.mkdir()
                    args.append(d)
                elif p == "gen":
                    #: the same source, standing where the real one stands, since it finds
                    #: the programs beside it by its own path
                    args.append(H.load(real, "qd_parked_gen", edit))
                elif p == "monkeypatch":
                    args.append(mp)
                else:
                    raise SystemExit(f"{n} asks for {p}, which this script does not build")
            try:
                getattr(test, n)(*args)
                seen[label, n] = "passes"
            except AssertionError as e:
                seen[label, n] = "FAILS: " + " ".join(str(e).split())[:60]
            except pytest.skip.Exception as e:
                seen[label, n] = f"skipped: {e}"
            finally:
                mp.undo()
    red = [n for n in names if seen["broken", n].startswith("FAILS") and seen["as it is", n] == "passes"]
    for n in names:
        print(f"  {n[:66]:66} as it is: {seen['as it is', n][:28]:28} broken: {seen['broken', n][:40]}")
    print(f"{len(names)} functions; on the program as it is {sum(v == 'passes' for (l, _), v in seen.items() if l == 'as it is')} pass; "
          f"the break is seen by {len(red)}: {red}")
    if not red:
        print("FALSIFIED: no function of the file sees 94 lines that are not the program's leave his file")
    return 0 if red else 1


if __name__ == "__main__":
    sys.exit(main())
