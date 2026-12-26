# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16fixes_20261124T130557Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 21b9a91187ee82101d5e231b30fa52b4931d781eb32d33c55c2a1211510ee7dc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The exclusion-sensitivity producer must RUN, and its criterion must be live.

Reaches `scripts/the_per_guard_trend_survives_exclusion_2026-11-24.py`, per the
unreached-producer rule. No figure is pinned: the ledger gains a row per board.
What is asserted is that the producer runs, reports all 3 exclusion variants,
and that `stopped()` -- the replacement falsification criterion -- can actually
FIRE on a constructed no-growth series and stays silent on a monotone one,
which is exactly the property the criterion it replaces lacked.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROD = ROOT / "scripts" / "the_per_guard_trend_survives_exclusion_2026-11-24.py"


def _mod():
    spec = importlib.util.spec_from_file_location("pg_excl_guard", PROD)
    m = importlib.util.module_from_spec(spec)
    sys.modules["pg_excl_guard"] = m
    spec.loader.exec_module(m)
    return m


def test_the_producer_runs_and_reports_all_three_variants():
    r = subprocess.run([sys.executable, str(PROD)], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, f"exit {r.returncode}\n{r.stdout}\n{r.stderr}"
    for needle in ("ALL rows", "WITHOUT the flagged row", "WITHOUT every",
                   "survives exclusion"):
        assert needle in r.stdout, f"missing {needle!r}\n{r.stdout}"


def test_the_stop_criterion_fires_on_no_growth_and_not_on_growth():
    m = _mod()
    flat = [10.0, 9.9, 10.1, 9.8, 10.2, 9.9, 10.0, 10.1, 9.7, 10.0,
            9.6, 9.5]                      # 2 consecutive below prior median
    assert m.stopped(flat), "a stopped series must be declarable as stopped"
    growing = [8.0 + 0.1 * i for i in range(20)]
    assert not m.stopped(growing), (
        "a strictly growing series must never satisfy the stopped criterion")
