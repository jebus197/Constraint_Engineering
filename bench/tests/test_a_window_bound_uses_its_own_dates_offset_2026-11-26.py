"""★ AUTHORED BY THE FREE `cc2` SEAT, adopted unchanged below its own docstring.

Round `batch_depth_and_domain_cut_2026-11-26`. The seat found the defect this
guard tests -- `scripts/cdsfl_utils.py:git_window_bound` stamped a bare date
with TODAY's UTC offset rather than the offset in force on that date -- and
wrote this falsifier for it. Authorship is marked because a finding attributed
to the wrong author is a provenance failure, which is the property this project
documents as core.

ADOPTED, NOT MERELY PRESERVED, because its route is INDEPENDENT of the repair:
the fix computes the offset with `datetime.astimezone()`, while this guard
derives the expected offset from `zoneinfo.ZoneInfo`, so the 2 cannot agree by
sharing a mistake. That is the primary/secondary falsifier rule applied to a
test rather than to a claim.

It differs from the seat's own repair in 1 respect that matters: the seat
computed the offset at the date's MIDNIGHT, which is wrong for `end_of_day` on a
daylight-saving transition day. This guard's own `2026-03-29` and `2026-10-25`
cases are what expose that, so adopting the test and not the patch was the
correct split. In Europe/London on 2026-03-29 the open bound is +0000 and the
close bound is +0100.

The seat's original is preserved verbatim at
`experimental_notes/seat_evidence/batch_depth_and_domain_cut_2026-11-26/cc2/`,
sha256 6924b3904e7f6356a61e8da37c45bbb43b5519c7df38dcc67178e3a6c4dd384e.
"""
"""FALSIFIER: `git_window_bound` must stamp a bare date with the UTC offset in
force ON THAT DATE, not today's. Red against the dispatched helper, which used
`datetime.now()`'s offset: under TZ=Europe/London in November, 2026-08-01 became
'00:00:00 +0000' = 01:00 BST, an hour past local midnight. Checked against
zoneinfo, an independent route to the same offset.
"""
import os, subprocess, sys, pathlib
import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PROBE = r"""
import sys; sys.path.insert(0, sys.argv[1]); import cdsfl_utils as u
from datetime import datetime
from zoneinfo import ZoneInfo
z = ZoneInfo(sys.argv[2])
bad = []
for d in ("2026-01-15", "2026-03-29", "2026-08-01", "2026-10-25", "2026-11-22"):
    for eod, clock in ((False, "00:00:00"), (True, "23:59:59")):
        got = u.git_window_bound(d, end_of_day=eod)
        want = datetime.strptime(f"{d} {clock}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=z).strftime("%z")
        if got != f"{d} {clock} {want}":
            bad.append((d, eod, got, want))
print("FALSIFIED" if bad else "CLEAN", bad)
"""


@pytest.mark.parametrize("tz", ["Europe/London", "America/New_York", "Australia/Sydney", "UTC"])
def test_bare_date_gets_its_own_dates_offset(tz):
    env = dict(os.environ, TZ=tz)
    r = subprocess.run([sys.executable, "-I", "-c", PROBE, str(REPO / "scripts"), tz],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stderr
    assert r.stdout.startswith("CLEAN"), r.stdout
