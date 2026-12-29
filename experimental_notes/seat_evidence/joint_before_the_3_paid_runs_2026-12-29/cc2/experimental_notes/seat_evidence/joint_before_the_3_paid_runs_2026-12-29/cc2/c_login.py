# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 86d2acd40dd280d5afbc08264e59498445d45c3cd28d3c5d597f77609c88dd1c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A (c): login_kept with stand-ins for the Claude program. No Claude program is started.
Its 120 s are cut to 2 s here, its 240 s to 0.5 s; everything else is the real function."""
import io, os, pathlib, stat, sys, tempfile, threading, time, contextlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import experiment_11_orchestrator as seats
import subprocess as sp
real_run = sp.run
def shorter(*a, **k):
    if k.get("timeout") == 120:
        k["timeout"] = 2
    return real_run(*a, **k)
seats.subprocess.run = shorter
seats._LOGIN_EVERY_S = 0.5
CASES = {
 "answers": "#!/bin/sh\necho ready\n",
 "asks for input and never ends": "#!/bin/sh\ncat >/dev/null; sleep 60\n",
 "leaves a child that holds the pipe": "#!/bin/sh\n(sleep 20) &\necho ready\n",
 "takes no signal but kill": "#!/bin/sh\ntrap '' TERM INT\nsleep 60\n",
 "fails with the same words": "#!/bin/sh\necho 'API Error: 401 OAuth access token has expired'; exit 1\n",
 "fails with other words each time": "#!/bin/sh\necho \"401 request id $$\"; exit 1\n",
 "fails, but ends with 0": "#!/bin/sh\necho 'Failed to authenticate. API Error: 401 OAuth access token has expired.'; exit 0\n",
 "is not there": None,
 "writes 20 MB": "#!/bin/sh\nhead -c 20000000 /dev/zero\n",
}
for name, body in CASES.items():
    with tempfile.TemporaryDirectory() as t:
        cli = pathlib.Path(t) / "claude"
        if body is not None:
            cli.write_text(body); cli.chmod(0o755)
        seats.CLAUDE_CLI = str(cli)
        said, kept = [], seats._log
        seats._log = said.append
        t0 = time.monotonic()
        try:
            with seats.login_kept():
                t1 = time.monotonic() - t0
                time.sleep(1.4)
                raise KeyError("the run fell over")
        except KeyError as e:
            t2 = time.monotonic() - t0
        time.sleep(2.6)
        n = len(said)
        time.sleep(1.2)
        seats._log = kept
        print(f"{name:38} began after {t1:4.1f} s, over after {t2:4.1f} s, said {n} (later {len(said) - n}): {said[:2]}"[:330])
