# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 969183328d3e68b44c07b1367c7c8cefee4adb269abe1169a99c61dba2829230
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Which text of the Claude program, printed with EXIT CODE 0, counts as a seat's answer?
usage: python3 -B qa_a_which_text_counts_as_an_answer.py [path of the sim_dispatch_shim.py to test]
Every text goes through the REAL shim (first route with and without the substance test, backup
route), the runner's own drop of near-empty answers (`_safety_check`) and the real reader.
`subprocess.run` is replaced, so no model is asked."""
import contextlib, importlib.machinery, importlib.util, io, pathlib, subprocess, sys, types
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
SHIM = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/tools/sim_dispatch_shim.py"
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench/tools")]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    loader = importlib.machinery.SourceFileLoader("shim_under_test", str(SHIM))
    S = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = S
    loader.exec_module(S)
R = S.R
S.STALL_RETRY_MIN_WAIT = 0                      # a stall is asked again at once here
MC = types.SimpleNamespace(label="CC2-SIM", api="sim")
PARTIAL = ("FINDING_ID: F1\nFLAW_CLASS: 1\nSEVERITY: 0.6\nTARGET_FILE: bench/dm/_memory.py\n"
           "DESCRIPTION: the store keeps a record it promised to drop\n\nFINDING_ID: F2\nSEVERITY: 0.")
PROSE = ("I read the target from its first line and began with the store. " * 14).strip()
TEXTS = {
    # the allowance
    "limit, as the test's CLAUDE prints it": "You've hit your session limit · resets 3am (Europe/London)",
    "limit, short form": "You've hit your limit · resets 3am",
    "out of extra usage": "You're out of extra usage · resets 3am (Europe/London)",
    # the account
    "credit": "Credit balance is too low",
    "login": "Not logged in · Please run /login",
    "token revoked": "OAuth token revoked · Please run /login",
    "model refused": "There's an issue with the selected model (claude-opus-4-8). It may not exist or you may not have access to it.",
    # the API
    "API 529": 'API Error: 529 {"type":"error","error":{"type":"overloaded_error","message":"Overloaded"},"request_id":"req_011CX"}',
    "API 500": 'API Error: 500 {"type":"error","error":{"type":"api_error","message":"Internal server error"}}',
    "repeated 529": "API Error: Repeated 529 Overloaded errors",
    "timed out": "API Error: Request timed out. Check your internet connection and proxy settings",
    "unable to connect": "Unable to connect to API. Check your internet connection",
    "output maximum": "API Error: Claude's response exceeded the 32000 output token maximum. To configure this behavior, set the CLAUDE_CODE_MAX_OUTPUT_TOKENS environment variable.",
    "prompt too long": "Prompt is too long",
    # the program's own fillers
    "no response requested": "No response requested.",
    "no content": "(no content)",
    "interrupted": "[Request interrupted by user]",
    "execution error": "Execution error",
    "max turns": "Error: Reached max turns (25)",
    # a stream that broke: the text of 2026-10-02, which 2.1.346 no longer holds, and its texts of today
    "OLD stall text alone": "API Error: Response stalled mid-stream. The response above may be incomplete.",
    "OLD stall text after a partial answer": PARTIAL + "\n\nAPI Error: Response stalled mid-stream. The response above may be incomplete.",
    "2.1.346 stopped arriving, alone": "API Error: The response stopped arriving. The response above may be incomplete.",
    "2.1.346 stopped arriving, after a partial answer": PARTIAL + "\n\nAPI Error: The response stopped arriving. The response above may be incomplete.",
    "2.1.346 connection lost, after a partial answer": PARTIAL + "\n\nAPI Error: Connection lost mid-response. The response above may be incomplete.",
    "2.1.346 server error, after 900 chars of prose": PROSE + "\n\nAPI Error: Server error mid-response. The response above may be incomplete.",
    "2.1.346 went to sleep, after 900 chars of prose": PROSE + "\n\nAPI Error: Your computer went to sleep mid-response. The response above may be incomplete.",
    "2.1.346 never arrived, after a partial answer": PARTIAL + "\n\nAPI Error: Part of the response never arrived. The response above may be incomplete.",
    "2.1.346 malformed, after a partial answer": PARTIAL + "\n\nAPI Error: The response stream was malformed. The response above may be incomplete.",
    "2.1.346 nothing produced": "API Error: The response stalled before a response was produced. Try again.",
    "2.1.346 connection lost, nothing produced": "API Error: Connection lost before a response was produced. Try again.",
    # controls
    "CONTROL an honest NO FINDINGS": "NO FINDINGS: the target was read from its first line to its last, and nothing is new.",
    "CONTROL a real finding": PARTIAL + "7\nDESCRIPTION: and a second one, complete\n",
}

def asked(call):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            call()
        return "ANSWER"
    except Exception as e:                              # the shim raises for a failed dispatch
        m = str(e)
        return ("refused: no substance" if "without answering" in m else
                "refused: stalled x3" if "stalled mid-stream on all" in m else
                "refused: exit code" if "exit code" in m else f"refused: {m[:40]}")

rows, falsified = [], []
for name, text in TEXTS.items():
    S.subprocess.run = lambda *a, _said=text, **k: subprocess.CompletedProcess(a, 0, stdout=_said, stderr="")
    shim = S.make_shim(model="opus", timeout=60)
    first = asked(lambda: shim(MC, "p", "c", require_substance=True))
    backup = asked(lambda: S.make_multiturn_shim(shim)(MC, "p", "c", "code", 3, "pattern", None))
    plain = asked(lambda: shim(MC, "p", "c"))
    kept = dict({"CC2-SIM": text})
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        R._safety_check(kept)
        found = [f.finding_id for f in R.parse_findings("CC2-SIM", 3, text)
                 if not f.finding_id.endswith("_UNSTRUCTURED")]
    in_round = "ANSWER" in (first, backup) and bool(kept)
    rows.append((name, len(text), first, backup, plain, "kept" if kept else "dropped (<50)",
                 len(found), "COUNTS AS A SEAT THAT ANSWERED" if in_round else "silent seat"))
    if in_round and not name.startswith("CONTROL"):
        falsified.append(name)
print(f"shim under test: {SHIM}")
print(f"{'text':52s} {'chars':>5s}  {'first route':22s} {'backup route':22s} {'no substance asked':20s} {'runner':14s} {'read':>4s}  in the round")
for r in rows:
    print(f"{r[0]:52s} {r[1]:5d}  {r[2]:22s} {r[3]:22s} {r[4]:20s} {r[5]:14s} {r[6]:4d}  {r[7]}")
plain_yes = [r[0] for r in rows if r[4] == "ANSWER" and not r[0].startswith("CONTROL")]
print(f"\naccepted where NO substance is asked (exit code 0): {len(plain_yes)} of {len(rows) - 2} texts that are no answer")
if falsified:
    print("FALSIFIED: with exit code 0 these texts of the program count as a seat's answer in a round:")
    for n in falsified:
        print("   ", n)
    raise SystemExit(1)
print("NOT FALSIFIED: no text of the program tried here counts as a seat's answer in a round")
