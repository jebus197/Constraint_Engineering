# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d155fe18638c6863053145e27db7dc208049490805669d4a2aa5c5bed32ea83a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The break-even producer exists, runs, and carries the catch-rate term.

DESTINATION `bench/tests/`. 2026-11-24. Wires
`scripts/is_the_pre_board_ladder_worth_its_cost_2026-11-24.py` to a caller so
it is not an addition nothing reaches (`additive-standard`, symmetric form).
"""
from __future__ import annotations

import pathlib
import subprocess
import sys


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if (c / "bench").is_dir() and (c / "hooks").is_dir() and (c / "scripts").is_dir():
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()
SUBJECT = REPO / "scripts" / "is_the_pre_board_ladder_worth_its_cost_2026-11-24.py"


def test_it_runs_and_the_catch_rate_term_is_present():
    r = subprocess.run([sys.executable, str(SUBJECT)], capture_output=True,
                       text=True, cwd=REPO, timeout=120)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "c*q > q*" in out, "the well-posed rule is missing"
    assert "WELL-POSED" in out and "NAIVE" in out
    assert "Wilson" in out, "a proportion is reported without an interval"
    assert "VERDICT" in out


def test_the_naive_and_well_posed_rules_can_disagree():
    #: with c pinned to 0 of 5 the well-posed side must say DOES NOT PAY even
    #: while the naive side says PAYS -- i.e. the added term can change the
    #: decision, so it is not decorative.
    r = subprocess.run([sys.executable, str(SUBJECT), "--catch", "0", "5"],
                       capture_output=True, text=True, cwd=REPO, timeout=120)
    assert r.returncode == 0, r.stderr
    lines = r.stdout.splitlines()
    naive = next(l for l in lines if "NAIVE" in l)
    posed = next(l for l in lines if "WELL-POSED" in l)
    assert "LADDER PAYS" in naive
    assert "DOES NOT PAY" in posed
