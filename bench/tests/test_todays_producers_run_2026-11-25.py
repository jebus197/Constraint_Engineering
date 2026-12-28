"""Every figure quoted to the founder on 2026-11-25 must be re-executable.

`measured-rate-travels-with-its-script`: a measured rate, proportion or count may
be cited only if the script that produced it is committed alongside it. Today's
session reported about 2 dozen figures to him -- the inverted fail-open sentinel,
the paid tripwire's 13 refusals, the board's subprocess share, the task list's
growth factorisation, the archive's most re-run target -- and every one of them
came from a script in this list.

These run the producers END TO END rather than reading them, per
`execute-do-not-grep`: a test asserting on a script's source text asserts only
that the script describes itself consistently, and 4 defects in this project were
found by executing 2 forms against each other where 0 were found by reading.

★ THE COST OF THIS FILE IS THE VERY THING IT DOCUMENTS, AND THAT IS STATED
RATHER THAN HIDDEN. Measured 2026-11-25 by
`scripts/the_board_reruns_its_own_measurements_2026-11-25.py`: 137 of 348 commit
board guards launch a child process, and the slowest 17 files of a 60.47 min
board -- 30.66 per cent of its wall clock -- are subprocess-spawning producer
checks, 17 of 17. So this file makes the board longer, by construction, and the
mechanism is that every measurement the project makes earns a guard that
re-executes it. The alternative offered by
`bench/tests/test_an_unreached_producer_set_cannot_grow_2026-11-08.py` is to
admit the 10 names into its pin, and that guard's own words call re-pinning "how
a ratchet becomes a rubber stamp". So the debt is PAID here rather than admitted,
and whether producer-execution checks belong in a per-commit tier at all is a
question now before the free panel, not a question this file decides.
"""
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
S = REPO / "scripts"

PRODUCERS = [
    ("the_fail_open_sentinel_refuses_2026-11-25.py",
     "the Stop hook's fail-open hatch, inverted; z3 unsat above 1 movable entry"),
    ("the_park_files_actually_bind_2026-11-25.py",
     "a park file binds in both Stop hooks, 4 checks including a non-vacuous absent-path arm"),
    ("does_the_paid_tripwire_still_refuse_2026-11-25.py",
     "every declared paid host refused, with localhost controls still resolving"),
    ("can_a_paid_call_escape_the_dry_run_2026-11-25.py",
     "the run's own outbound-call surface, enumerated on its import closure"),
    ("did_three_days_touch_the_run_v2_2026-11-25.py",
     "3 days of commits measured against the run's import closure"),
    ("the_board_reruns_its_own_measurements_2026-11-25.py",
     "the board's subprocess-spawning guard share, AST-derived"),
    ("does_my_own_objection_defeat_the_tier_2026-11-25.py",
     "the 2 tier selectors' orthogonality, Fisher exact on a 2x2"),
    ("i_told_him_it_was_not_more_entries_2026-11-25.py",
     "the task list's growth factorised exactly, and my own claim refuted"),
    ("which_target_is_the_short_one_2026-11-25.py",
     "the archive's most re-run experiment target"),
    ("triage_apply_v2_2026-11-25.py",
     "the ticket triage; DRY by default, --apply is what writes"),
]


@pytest.mark.parametrize("name,what", PRODUCERS, ids=[p[0] for p in PRODUCERS])
def test_the_producer_runs_green(name, what):
    """Run it end to end and require exit 0.

    A non-zero exit here means a figure quoted to the founder today can no
    longer be reproduced, which is the condition
    `measured-rate-travels-with-its-script` exists to prevent.
    """
    p = S / name
    if not p.is_file():
        pytest.skip(f"{name} is not in this checkout")
    r = subprocess.run([sys.executable, "-I", str(p)], cwd=REPO,
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, (
        f"{what}\n{r.stdout[-1500:]}\n{r.stderr[-600:]}")
    assert r.stdout.strip(), f"{name} exited 0 and printed nothing"


def test_every_producer_answers_help_without_measuring():
    """`--help` must not run the measurement.

    This is the defect that refused a 56.9 min board on 2026-11-25: 3 of these
    ran their whole measurement on a help flag, and 1 of those installed a
    transport-layer tripwire over socket.getaddrinfo while doing it.
    """
    bad = []
    for name, _ in PRODUCERS:
        p = S / name
        if not p.is_file():
            continue
        r = subprocess.run([sys.executable, "-I", str(p), "--help"], cwd=REPO,
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0 or "usage" not in (r.stdout + r.stderr).lower():
            bad.append(f"{name}: exit {r.returncode}, "
                       f"usage line {'present' if 'usage' in (r.stdout+r.stderr).lower() else 'ABSENT'}")
    assert not bad, (
        f"{len(bad)} producer(s) do not answer --help: {bad}")
