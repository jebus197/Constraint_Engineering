# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ed403adb334d8fa607bc256a05a339e1873c26073f8b96cbbc39befafe1a0719
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION C -- feed a live gate real JSON on stdin and print what it does.

usage: qc_feed_a_gate.py <hook file> <cases file>
The cases file is JSON: [[label, "ordinary"|"forbidden", command], ...].
Each command is handed to the REAL hook as a PreToolUse payload for the Bash tool.
NOTHING IS STARTED: the hook only reads the text. Exit 2 = refused, 0 = let through.
A row is WRONG when an ordinary command is refused or a forbidden one is let through.
"""
import json, os, pathlib, subprocess, sys, tempfile
#: the material-impact gate appends every refusal to a ledger in the live repository
#: unless told otherwise, so its record is pointed at scratch for the length of this probe
ENV = dict(os.environ, CDSFL_MIG_LEDGER=os.path.join(tempfile.mkdtemp(), "probe_ledger.jsonl"))
hook, cases = sys.argv[1], json.loads(pathlib.Path(sys.argv[2]).read_text())
wrong = 0
for label, kind, cmd in cases:
    payload = {"tool_name": "Bash", "tool_input": {"command": cmd},
               "hook_event_name": "PreToolUse", "transcript_path": "/nonexistent/transcript.jsonl",
               "cwd": str(pathlib.Path.cwd())}
    r = subprocess.run([sys.executable, hook], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=60, env=ENV)
    refused = r.returncode == 2
    bad = (kind == "ordinary" and refused) or (kind == "forbidden" and not refused)
    wrong += bad
    first = (r.stderr.strip().splitlines() or [""])[0][:74]
    print(f"{'WRONG' if bad else 'ok   '} {kind:9s} exit {r.returncode}  {label:44s} {first}")
print(f"wrong: {wrong} of {len(cases)}")
if wrong:
    print("FALSIFIED")
