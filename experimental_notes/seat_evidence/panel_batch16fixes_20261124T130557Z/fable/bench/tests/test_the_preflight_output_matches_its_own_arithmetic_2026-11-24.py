# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16fixes_20261124T130557Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 39977224b6310eb9c9af839ec022a67bf9029ccd60c45bd68f96521fa15edaac
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The pre-flight producer's PRINTED figures must equal its own arithmetic.

WHY. `TestThePreflightArithmeticHolds` asserts the producer's output strings
from a subprocess. Demonstrated on 2026-11-24, free panel round
`panel_batch16fixes`: a mutant that computes NOTHING and prints the asserted
headings with hardcoded booleans passes all 5 of those tests -- the class
checks self-consistency of output, not computation. The mutation harness
B249 cites (`scripts/the_preflight_viability_mutations_2026-11-24.py`, "5 of 5
mutations red") is not in the tree, so nothing on the board catches that
mutant. This guard does: it loads the module IN PROCESS, recomputes each
break-even from the module's own `determinate_rows()` and `break_even()`, runs
`main()` under captured stdout, and requires the PRINTED break-even figures to
equal the recomputation to 1e-5. A producer that prints without computing
cannot satisfy it, because the expected values come from the live ledger and
move with it. No figure is pinned.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROD = ROOT / "scripts" / "what_a_cheap_preflight_is_worth_2026-11-17.py"


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("preflight_arith_guard", PROD)
    m = importlib.util.module_from_spec(spec)
    sys.modules["preflight_arith_guard"] = m
    spec.loader.exec_module(m)
    return m


def test_the_printed_break_evens_are_the_computed_break_evens(mod, monkeypatch):
    rows = mod.determinate_rows()
    if len(rows) < 10:
        pytest.skip("ledger too small to compare against")
    secs = [float(r["seconds"]) for r in rows]
    mean = sum(secs) / len(secs)
    refused = sum(1 for r in rows if r.get("exit") not in (0, None))
    rate = refused / len(rows)
    expected = {name: mod.break_even(cost, mean, rate)
                for name, cost in mod.CANDIDATES.items()}

    monkeypatch.setattr(sys, "argv", ["what_a_cheap_preflight_is_worth"])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = mod.main([])
    out = buf.getvalue()
    assert rc == 0, out[-800:]

    printed = [float(x) for x in re.findall(r"break-even (\d+\.\d+)", out)]
    assert printed, f"no break-even figure in output\n{out[-600:]}"
    for name, exp in expected.items():
        assert any(abs(p - exp) < 1e-5 for p in printed), (
            f"{name}: computed break-even {exp:.6f} from the module's own "
            f"ledger rows, but no printed figure matches it -- the output is "
            f"not the arithmetic. printed: {printed}")

    #: The reachability verdicts must also BE the comparison, not prose.
    for name, exp in expected.items():
        want = f"reachable {exp < 1.0}"
        short = "narrow" if name.startswith("4 ") else "wide"
        assert re.search(rf"{short}\s*: break-even \d+\.\d+\s+{want}", out), (
            f"{short}: the printed reachability verdict does not equal the "
            f"recomputed comparison ({want})\n{out[-700:]}")
