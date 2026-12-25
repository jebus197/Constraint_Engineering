# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_gate_is_the_blocker_2026-12-10', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 67c75c3b92caaa4b61453eb76a61be22fe823564e6762327b203fad04137a57a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Which input dependencies does an in-process observed read-set MISS?

The cheapest live observer available on macOS without root is
`sys.addaudithook` (dtrace and fs_usage need root and SIP changes). This runs
6 ways a check can depend on a path and reports which raise an audit event
naming that path. A dependency with no event is one a read-set key built from
this observer would omit, so the key would say UNCHANGED when the input moved.
Prints FALSIFIED if any dependency is unobserved; exits 0 only if all are seen.
"""
import os, pathlib, subprocess, sys, tempfile

d = pathlib.Path(tempfile.mkdtemp(prefix="readset_"))
(d / "a.txt").write_text("x")
seen = []
sys.addaudithook(lambda ev, args: seen.append((ev, repr(args))))


def observed(label, fn):
    seen.clear()
    fn()
    hits = sorted({ev for ev, a in seen if str(d) in a})
    print(f"{label:44s} {'observed via ' + ','.join(hits) if hits else 'NOT OBSERVED'}")
    return bool(hits)


results = [
    observed("open() and read", lambda: open(d / "a.txt").read()),
    observed("glob over the directory", lambda: list(d.glob("*.txt"))),
    observed("os.path.exists (file present or absent)", lambda: os.path.exists(d / "absent.txt")),
    observed("os.stat().st_mtime (staleness checks)", lambda: os.stat(d / "a.txt").st_mtime),
    observed("pathlib.Path.is_file", lambda: (d / "a.txt").is_file()),
    observed("non-Python child reads it (/bin/cat)",
             lambda: [e for e in [subprocess.run(["/bin/cat", "a.txt"], cwd=d, capture_output=True)]
                      if False]),
]
missed = results.count(False)
print(f"\n{missed} of {len(results)} dependency kinds raise no event naming the path")
if missed:
    print("FALSIFIED: an audit-hook read-set is incomplete; a key built on it is unsound")
    sys.exit(1)
