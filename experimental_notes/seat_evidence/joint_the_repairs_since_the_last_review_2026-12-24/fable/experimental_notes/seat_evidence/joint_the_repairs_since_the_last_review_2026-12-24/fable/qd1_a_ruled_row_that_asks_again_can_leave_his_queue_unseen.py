# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ab6661a0a992ca86f01467bfbd864921d7cfe34a20970771bb3a5fc371ebb142
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, picks 1 and 2. Seat `fable`, 2026-12-24. Starts no pytest.

PICK 1  bench/tests/test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py
        ::TestTheInverseDirectionAlsoHolds::test_every_authored_heading_is_rendered_or_pinned
    OLD (from the diff):  unrendered = sorted(self._authored() - rendered)
    NEW:                  unrendered = sorted(self._authored() - rendered - self._answered())
    where `_answered()` is every row of the authored detail that carries `ruled`.

PICK 2  bench/tests/test_a_store_key_is_not_an_identifier_2026-11-07.py
        ::(the class is found by the function name)::test_the_decision_queue_is_the_measured_size
    OLD:  assert 1 <= n <= 40      NEW:  assert n <= 40

THE STATE is the project's own made-up list (`_planted_decisions`): he owes 3, and 1 of the 3,
B9001, he ruled on 2026-11-08 and was asked about again on 2026-11-20.

BREAK A is the fault this project has met before (the generator's own comment: "This was the
OPERATIVE suppression of the 3 that existed, and it moved an item out on ANY ruling date"):
`main()` moves every ruled decision out of section 1 without asking `ruling_is_spent`.
BREAK B: `still_asks` answers False where it must fail open, so nothing reaches section 1.

Each new test function is CALLED. The old assertion is evaluated beside it on the same state.
Prints FALSIFIED where the new function passes on a break the old assertion fails on.
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

A_OLD = ("    ruled_now = [d for d in decs\n"
         "                 if d.get(\"ruled\")\n"
         "                 and not ruling_is_spent(d.get(\"ident\") or \"\", d.get(\"ruled\"),\n"
         "                                         d.get(\"state\"))]\n")
A_NEW = "    ruled_now = [d for d in decs if d.get(\"ruled\")]\n"
B_OLD = "        d = mod.classify_text((e.state or \"\"), e.ruled, bodies.get(ident, \"\"))\n        return bool(d[\"live_asks\"])\n"
B_NEW = "        return False\n"


def call(fn, *args) -> str:
    try:
        fn(*args)
    except AssertionError as e:
        return "FAILS  (" + " ".join(str(e).split())[:110] + ")"
    except pytest.skip.Exception as e:
        return f"SKIPPED ({e})"
    return "PASSES"


def main() -> int:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="qd1_"))
    tasklist, detail = H.made_up_project(tmp)
    two = H.test_module("test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py")
    key = H.test_module("test_a_store_key_is_not_an_identifier_2026-11-07.py")
    settled = H.test_module("test_a_settled_item_is_not_a_decision_2026-11-01.py")
    mp = pytest.MonkeyPatch()
    mp.setattr(two, "REPO", tmp)        # `_authored()` and `_answered()` read the made-up detail
    inverse = two.TestTheInverseDirectionAlsoHolds()
    queue = next(getattr(key, n)() for n in dir(key) if n.startswith("Test")
                 and hasattr(getattr(key, n), "test_the_decision_queue_is_the_measured_size"))
    rows = json.loads(detail.read_text(encoding="utf-8"))
    missed = []
    for label, edit in (("UNBROKEN", None),
                        ("BREAK A (any ruling date moves it out)", lambda s: s.replace(A_OLD, A_NEW)),
                        ("BREAK B (`still_asks` fails closed)", lambda s: s.replace(B_OLD, B_NEW))):
        rc, md, gen = H.generate(tasklist, detail, edit)
        surfaces = H.load(H.SURFACES, "qd_surfaces")
        shown = surfaces.decisions_in(md, rows)
        surfaces.derived = lambda shown=shown: shown   # as the file's own anti-vacuity cases do
        rendered = {i for i, _ in shown}
        old_1 = sorted(u for u in inverse._authored() - rendered
                       if u not in inverse.RENDERED_NOWHERE_BY_DESIGN)
        new_1 = call(inverse.test_every_authored_heading_is_rendered_or_pinned, surfaces)
        old_2 = 1 <= len(shown) <= 40
        new_2 = call(queue.test_the_decision_queue_is_the_measured_size, surfaces)
        #: what else in the changed tests sees the same state: the `on_either` fixture of
        #: test_a_settled_item_is_not_a_decision asserts this of the generator's own output
        elsewhere = settled._shown(gen) == ["B9001", "B9002", "B9003"]
        print(f"\n{label}: generator exit {rc}, section 1 = {sorted(rendered)}")
        print(f"  pick 1  OLD assertion: {'FAILS, names ' + str(old_1) if old_1 else 'PASSES'}")
        print(f"  pick 1  NEW function : {new_1}")
        print(f"  pick 2  OLD assertion (1 <= n <= 40), n = {len(shown)}: {'PASSES' if old_2 else 'FAILS'}")
        print(f"  pick 2  NEW function : {new_2}")
        print(f"  elsewhere, `on_either` of test_a_settled_item (made-up list): "
              f"{'PASSES' if elsewhere else 'FAILS, so the break is seen there'}")
        if edit is not None:
            if old_1 and new_1 == "PASSES":
                missed.append(f"pick 1 under {label}")
            if not old_2 and new_2 == "PASSES":
                missed.append(f"pick 2 under {label}")
    mp.undo()
    for m in missed:
        print(f"FALSIFIED: the new function passes where the old assertion failed -- {m}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
