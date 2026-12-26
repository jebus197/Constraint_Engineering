# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_depth_and_domain_cut_2026-11-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6924b3904e7f6356a61e8da37c45bbb43b5519c7df38dcc67178e3a6c4dd384e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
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
