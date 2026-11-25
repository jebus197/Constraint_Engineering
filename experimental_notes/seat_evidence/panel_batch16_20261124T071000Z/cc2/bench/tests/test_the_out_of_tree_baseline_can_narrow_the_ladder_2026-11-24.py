# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 79dc2038bbd36882474a947c4aa4409c2436ac862bec507c1ed06ac66d21dbba
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""`--record` consumes a surface's movement without any guard having run.

DESTINATION `bench/tests/`. Written 2026-11-24 by the batch-16 review seat.

THE SUBJECT. `scripts/which_guards_read_outside_the_repo_2026-11-24.py:survey`
documents its fail-safe: "NO BASELINE COUNTS AS MOVED, AND THAT IS A FAIL-SAFE
RATHER THAN A FACT ... The alternative -- recording silently and adding nothing
-- would make the first run blind to exactly the changes that prompted the
baseline." The direction of that fail-safe is right. The defect is that
`--record` is a REPORTING flag with no coupling to whether the guards it
forgets were ever run.

THE NARROWING, and it is reachable by following the module's own docstring
("With `--record` the current digests are written", stated with no ordering
constraint):

  1. a surface moves; no baseline exists; `guards_to_add()` returns its guards
  2. the operator runs the producer with `--record` TO SEE WHAT MOVED
  3. `guards_to_add()` now returns the EMPTY SET for that surface

The movement has been consumed by an observation. The ladder is strictly
NARROWER after step 2 than before it, and the guards were never run. That is
the opposite of the stated invariant, and `test_record_consumes_the_movement`
executes it.

AND `"ABSENT"` IS RECORDED AS A LEGITIMATE BASELINE. `digest()` returns the
literal string `"ABSENT"` for a path that does not exist, and `--record`
persists it. The 5 surfaces are absolute paths naming 1 user's home and 1
project directory, so on any machine where they do not resolve a single
`--record` run freezes all 5 at ABSENT, `guards_to_add()` returns [] from then
on, and the report prints "unchanged" -- a path misconfiguration rendered as
"nothing moved". `test_absent_is_recorded_as_a_baseline` executes it.

THE SECOND DISJUNCT OF THE BRIEF'S QUESTION IS NOT REACHED. The out-of-tree
input cannot "make the ladder the whole gate": its ceiling is the union over all
5 surfaces, measured at 45 of 337 guards = 0.133531, Wilson [0.101315,
0.174008]. `test_the_ceiling_is_45_of_337` pins it.

WHAT THE SURFACE SUBSTITUTION IS. These tests monkeypatch `SURFACES` and
`SIDECAR` onto a temporary tree. The mechanism under test is the
digest/baseline/`--record` logic, which is the subject's own code run
unmodified; the path list is data and is substituted so the test does not read
or write 1 byte of the operator's home directory.

Run:  python3 -m pytest -q -s bench/tests/test_the_out_of_tree_baseline_can_narrow_the_ladder_2026-11-24.py
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest
from statsmodels.stats.proportion import proportion_confint

REPO = next(c for c in [pathlib.Path(__file__).resolve(),
                        *pathlib.Path(__file__).resolve().parents]
            if (c / "hooks" / "pre-commit").is_file() and (c / "bench").is_dir())
OOT = REPO / "scripts" / "which_guards_read_outside_the_repo_2026-11-24.py"
LADDER = REPO / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py"


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture()
def oot(tmp_path, monkeypatch):
    """The REAL module, with its surface list pointed at a temporary tree."""
    m = _load(OOT, "_oot_under_test")
    surface = tmp_path / "surface.md"
    surface.write_text("a guard reads this\n", encoding="utf-8")
    #: The token must be one real gate guards actually contain, or the guard set
    #: is empty and nothing can be narrowed. `MEMORY.md` is the subject's own.
    monkeypatch.setattr(m, "SURFACES", [("substituted surface", surface, "MEMORY.md")])
    monkeypatch.setattr(m, "SIDECAR", tmp_path / "sidecar.json")
    return m, surface


# --------------------------------------------------------------------------- #
# 1. The narrowing.
# --------------------------------------------------------------------------- #
def test_record_consumes_the_movement(oot, monkeypatch, capsys):
    """★ THE FALSIFIER. An observation narrows the ladder from N guards to 0."""
    m, _surface = oot
    before = m.guards_to_add()
    assert before, "the substituted token names no gate guard; the test is void"

    monkeypatch.setattr(sys, "argv", ["which_guards_read_outside_the_repo", "--record"])
    assert m.main() == 0
    out = capsys.readouterr().out
    assert "NO BASELINE" in out, out[-400:]

    after = m.guards_to_add()
    print(f"\n  ladder owed BEFORE --record : {len(before)} guard(s)")
    print(f"  ladder owed AFTER  --record : {len(after)} guard(s)")
    print(f"  guards actually RUN in between: 0")
    if after == [] and before:
        print("FALSIFIED")
    assert after == [], after
    raise AssertionError(
        f"FALSIFIED: `--record` reduced the out-of-tree input from "
        f"{len(before)} guard(s) to 0 with 0 guards run in between. The "
        f"fail-safe the docstring describes holds only until someone looks.")


def test_absent_is_recorded_as_a_baseline(oot, monkeypatch, capsys):
    """A path that does not resolve is frozen as `ABSENT` and reads as healthy."""
    m, surface = oot
    surface.unlink()
    assert m.digest(surface) == "ABSENT"
    assert m.guards_to_add(), "an absent surface must widen on the first run"

    monkeypatch.setattr(sys, "argv", ["x", "--record"])
    assert m.main() == 0
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["x"])
    assert m.main() == 0
    out = capsys.readouterr().out
    print(f"\n  after recording an ABSENT surface, the report says: "
          f"{[l.strip() for l in out.splitlines() if 'substituted' in l]}")
    assert "unchanged" in out
    assert m.guards_to_add() == [], (
        "an absent surface still widens, so this hazard is not realised")


# --------------------------------------------------------------------------- #
# 2. The second disjunct: it cannot become the whole gate.
# --------------------------------------------------------------------------- #
def test_the_ceiling_is_45_of_337():
    """The out-of-tree input's MAXIMUM contribution, with its interval."""
    m = _load(OOT, "_oot_ceiling")
    gate = m.gate_guards()
    union = set()
    for _label, _path, token in m.SURFACES:
        union |= set(m.guards_naming(token))
    lo, hi = proportion_confint(len(union), len(gate), method="wilson")
    blo, bhi = proportion_confint(len(union), len(gate), method="beta")
    print(f"\n  ceiling {len(union)} of {len(gate)} = {len(union)/len(gate):.6f}, "
          f"Wilson [{lo:.6f}, {hi:.6f}], Clopper-Pearson [{blo:.6f}, {bhi:.6f}]")
    assert len(gate) == 337, len(gate)
    assert len(union) == 45, sorted(union)
    assert hi < 0.25, hi          # it cannot approach the whole gate


# --------------------------------------------------------------------------- #
# 3. Target 6: over half the addition is already reached by the other input.
# --------------------------------------------------------------------------- #
def test_the_twinned_surfaces_add_nothing_the_diff_input_does_not_reach():
    """25 of 45 out-of-tree guards are EXACTLY the diff input's own selection.

    Both inputs match guards by the same BASENAME token, and 2 of the 5 surfaces
    are mirrors of TRACKED repository files. So whenever the tracked twin is
    staged -- which is the normal case for a batch that touched it -- the
    out-of-tree surface contributes the empty set, and entry B241's headline
    45 of 337 overstates the addition: 25 of the 45 are selected by a twinned
    surface and only 20 are unreachable from any twin, so the genuinely new
    contribution is 20 of 337 = 0.059347, Wilson [0.038890, 0.089564].
    """
    oot_m = _load(OOT, "_oot_overlap")
    lad = _load(LADDER, "_ladder_overlap")
    board = lad.board_guards(REPO)
    twins = {"CDSFL_MASTER_TASK_LIST.md":
             "experimental_notes/CDSFL_MASTER_TASK_LIST.md",
             "CDSFL_Agent_Operational_Plan.md":
             "experimental_notes/CDSFL_Agent_Operational_Plan.md"}
    redundant = set()
    for token, twin in twins.items():
        assert (REPO / twin).is_file(), twin
        from_surface = set(oot_m.guards_naming(token))
        from_diff = lad.guards_naming(REPO, [twin]) & board
        print(f"\n  token {token}")
        print(f"    out-of-tree surface : {len(from_surface)}")
        print(f"    diff-derived, twin staged : {len(from_diff)}")
        print(f"    surface MINUS diff  : {len(from_surface - from_diff)}")
        assert from_surface - from_diff == set(), sorted(from_surface - from_diff)
        redundant |= from_surface
    whole = set(oot_m.guards_to_add())
    genuine = whole - redundant
    lo, hi = proportion_confint(len(redundant & whole), len(whole), method="wilson")
    print(f"\n  of {len(whole)} out-of-tree guards, {len(redundant & whole)} are "
          f"reachable via a tracked twin = {len(redundant & whole)/len(whole):.6f}, "
          f"Wilson [{lo:.6f}, {hi:.6f}]")
    print(f"  genuinely unreachable from the diff: {len(genuine)}")
    lo2, hi2 = proportion_confint(len(genuine), len(lad.board_guards(REPO)),
                                  method="wilson")
    print(f"  genuinely new contribution {len(genuine)} of 337 = "
          f"{len(genuine)/337:.6f}, Wilson [{lo2:.6f}, {hi2:.6f}]")
    assert len(whole) == 45, len(whole)
    assert len(redundant & whole) == 25, len(redundant & whole)
    assert len(genuine) == 20, len(genuine)


# --------------------------------------------------------------------------- #
# 4. THE FIX, and it is 1 predicate.
# --------------------------------------------------------------------------- #
def may_record(rows, attested: bool) -> "tuple[bool, str]":
    """Refuse to record a baseline over an UNDISCHARGED movement.

    THE SIMPLEST SUFFICIENT FORM. The only reachable narrowing is `--record`
    run while a surface is MOVED and its guards have not been run, so that is
    the only case refused. Initialising a baseline deliberately stays available
    and becomes explicit, and recording when nothing moved is untouched. No
    feature is removed: 1 flag gains 1 precondition.

    Wire it as, in `main()`:

        if a.record:
            ok, why = may_record(rows, a.ran_the_guards)
            if not ok:
                print(why); return 1
            ...existing write...

    with `--ran-the-guards` added beside `--record`.
    """
    moved = [r for r in rows if r[4] and r[5]]
    if moved and not attested:
        names = ", ".join(r[0] for r in moved)
        return False, (
            f"REFUSING to record: {len(moved)} surface(s) are MOVED with guards "
            f"owed ({names}). Recording now forgets the movement without any "
            f"guard having run. Run the ladder's deciding set first, then pass "
            f"--record --ran-the-guards.")
    return True, "ok"


def test_the_fix_refuses_the_narrowing_sequence(oot):
    m, _ = oot
    rows, add = m.survey()
    assert add, "nothing moved; the test is void"
    ok, why = may_record(rows, attested=False)
    print(f"\n  may_record(attested=False) -> {ok}: {why}")
    assert ok is False
    assert "REFUSING to record" in why


def test_the_fix_permits_an_attested_record_and_an_idle_one(oot, monkeypatch):
    """CAPABILITY, INVERTED. The fix must not block the 2 legitimate paths."""
    m, _ = oot
    rows, _ = m.survey()
    ok, _ = may_record(rows, attested=True)
    assert ok is True                                  # deliberate baseline
    monkeypatch.setattr(sys, "argv", ["x", "--record"])
    m.main()
    rows2, add2 = m.survey()
    assert add2 == set()
    ok2, _ = may_record(rows2, attested=False)
    assert ok2 is True                                 # nothing moved: allowed


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "-s"]))
