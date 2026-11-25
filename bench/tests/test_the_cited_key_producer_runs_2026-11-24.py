#!/usr/bin/env python3
"""The producer `hooks/cy_monitor_gate.py` CITES must exist, run, and still say what it is cited for.

DESTINATION `bench/tests/`. Entry B215.

WHY THIS GUARD EXISTS. The B209 repair shipped in commit `15e5f283` carries a
comment naming `scripts/which_cy_refusal_key_survives_2026-11-23.py` as the
source of its 6-scenario measurement, and on 2026-11-24 that path was absent
from the working tree, absent from git HEAD, and touched by 0 commits in the
whole history. A committed repair whose justification cannot be re-run is
`measured-rate-travels-with-its-script` breached inside the repair's own comment.

IT FAILS RATHER THAN SKIPS WHEN THE PRODUCER IS ABSENT, and that is deliberate.
A skip would make this guard silent in exactly the state it was written to
detect, which is the vacuity this project records repeatedly -- a falsifier on a
satisfied precondition proves nothing. The gate cites the file; the citation is
the requirement.

IT ASSERTS A RELATION, NOT A LEVEL. The scores may legitimately improve, so
pinning `5/6` would make a better gate go red -- the defect of pinning current
behaviour as correct. What is pinned is the CLAIM the repair rests on: that the
composed form dominates every single mechanism, and that the shipped row scores
no worse than any ablation row. Both are read out of the producer's own output.

AND IT PINS THE HONEST LIMIT. The producer reports S6 as a bound it does NOT
close -- pid reuse makes 2 activities observationally identical to 1 -- and a
later edit that quietly dropped that disclosure would make the repair look
complete. The disclosure is asserted too.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import pytest


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start, *start.parents]:
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()
PRODUCER = REPO / "scripts" / "which_cy_refusal_key_survives_2026-11-23.py"
GATE = REPO / "hooks" / "cy_monitor_gate.py"


@pytest.fixture(scope="module")
def run():
    assert PRODUCER.is_file(), (
        f"{PRODUCER.relative_to(REPO)} is ABSENT, and "
        f"hooks/cy_monitor_gate.py cites it by name as the source of its "
        f"6-scenario measurement. A cited producer that no clone can run is "
        f"not evidence. Recover it or remove the citation -- do not leave both.")
    r = subprocess.run([sys.executable, str(PRODUCER)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, f"producer exited {r.returncode}\n{r.stderr[-2000:]}"
    return r.stdout


class TestTheGateStillCitesIt:
    def test_the_gate_names_the_producer(self):
        """If the citation goes, this guard's reason goes with it -- so the
        guard says so rather than passing on a gate that no longer cites it."""
        txt = GATE.read_text(encoding="utf-8")
        assert PRODUCER.name in txt, (
            f"hooks/cy_monitor_gate.py no longer names {PRODUCER.name}. If the "
            f"citation was removed deliberately, retire this guard in the same "
            f"commit; a guard whose premise is gone passes for the wrong reason.")


class TestItStillSaysWhatItIsCitedFor:
    def test_the_domination_verdict_is_present_and_true(self, run):
        m = re.search(r"the composed fix STRICTLY dominates every single fix\s*:\s*(\w+)",
                      run)
        assert m, ("the producer no longer prints a strict-domination verdict; "
                   "the repair's justification rests on that line")
        assert m.group(1) == "True", (
            f"the producer now reports domination {m.group(1)!r}. The composed "
            f"repair is SHIPPED in hooks/cy_monitor_gate.py on the strength of "
            f"this being True -- if it is False the shipped fix is no longer "
            f"warranted under the 2026-10-02 composability ruling.")

    def test_the_shipped_row_scores_no_worse_than_any_ablation(self, run):
        """A RELATION, not a level: the scores may improve, the ordering may not
        invert without the repair's ground disappearing."""
        rows = dict(re.findall(r"^\s*\(([^)]+)\)\s+\S+.*?(\d+)/6\s*$", run, re.M))
        assert rows, f"no candidate rows parsed from the producer's table:\n{run[:600]}"
        shipped = [v for k, v in rows.items() if "ceiling" in k and "+" in k]
        assert shipped, f"no composed row found among {sorted(rows)}"
        best_single = max(int(v) for k, v in rows.items()
                          if not ("+" in k and "ceiling" in k))
        assert int(shipped[0]) >= best_single, (
            f"the composed row scores {shipped[0]}/6 against a best single "
            f"mechanism at {best_single}/6, so the composition no longer "
            f"dominates and the shipped repair loses its stated ground")

    def test_the_unclosed_bound_is_still_disclosed(self, run):
        """The producer reports S6 as a bound no candidate closes. A quiet
        removal of that disclosure would make the repair look complete."""
        assert "S6" in run, "S6 is no longer mentioned at all"
        assert re.search(r"BOUND THIS HARNESS DOES NOT CLOSE", run), (
            "the producer no longer discloses the bound it cannot close; pid "
            "reuse still makes 2 activities observationally identical to 1, so "
            "the disclosure is still true and must still be printed")


class TestItIsNotVacuous:
    def test_the_table_has_more_than_one_candidate(self, run):
        """A 1-row table would make the domination claim trivially true."""
        rows = re.findall(r"^\s*\(([^)]+)\)\s+\S+.*?\d+/6\s*$", run, re.M)
        assert len(rows) >= 4, (
            f"only {len(rows)} candidate row(s); domination over fewer than 3 "
            f"single mechanisms is not the claim the repair rests on")
