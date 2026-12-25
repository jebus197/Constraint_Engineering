# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a279284e31a56ac8cfa3ea40dbf5aba264a8c64aab8a2a6dd3fd761227ab2d7b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# What the REAL readers of the 3 routes without a substance test that B20 reaches by default make of a
# notice of the Claude program, were it to come with exit code 0. Nothing retyped; no model asked.
import contextlib, io, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R
NOTICES = [  # as the installed program 2.1.346 printed them (qa_what_the_claude_program_prints_and_exits_with.out)
    "You've hit your session limit · resets 3am (Europe/London)",
    "API Error: 529 Overloaded. This is a server-side issue, usually temporary — try again in a moment.",
    "Prompt is too long · the request is ~250000 tokens (limit 200000) but this conversation is only ~163 tokens",
    "API Error: Connection dropped (ECONNRESET). Check the gateway set in ANTHROPIC_BASE_URL, then try again.",
]
for n in NOTICES:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        found = R.parse_findings("CC2-SIM", 3, n)               # what _inround_reask reads (line 13489)
    print(json.dumps({"notice": n[:60], "in_round_reask_reads": [(f.finding_id, f.severity) for f in found],
                      "preflight_ok": len(n.strip()) > 5}))        # run_preflight's own test (line 19364)
