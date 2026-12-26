# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 46c12b0f81a44bb59e2f590501ea77af6aee7a11b6431e6f84dbcfd37eaa7134
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Which honest short answer does the substance test refuse, and what does a refused seat cost?
usage: python3 -B qa_c_honest_short_answers.py     (project folder; asks no model)"""
import contextlib, inspect, io, pathlib, sys
ROOT = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from experiment_11_orchestrator import verdict_is_substantive
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import reference_runner_v3 as R
FORMS = [
    "NO FINDINGS: the target was read from its first line to its last, and nothing is new.",
    "No findings.",
    "No new findings.",
    "No new findings this round. All registry entries stand as recorded.",
    "Nothing new this round.",
    "CONVERGED. No new findings.",
    "CONVERGED",
    "declare(CONVERGED, justification, evidence)",
    "declare(CONVERGED, \"all hard assumptions tested and sound\", \"C0001..C0004 confirmed by tool\")",
    "VERDICT: CONVERGED",
    "[NO_NOVEL_FINDINGS]",
    "CONFIRM C0001 | read again",
    "CONFIRM C0001 | read again\nCONFIRM C0002 | read again",
    "I confirm C0001 and C0002 and have nothing to add.",
    "Round 4: I re-ran the falsifiers of C0001 and C0002; both still fail as recorded. Nothing to add.",
]
print("== the real verdict_is_substantive on short answers a seat may honestly give")
for t in FORMS:
    why = verdict_is_substantive(t)
    print(f"  {'REFUSED' if why else 'accepted':8s} {t[:92]!r}" + (f"   <- {why}" if why else ""))
print("\n== what a refused seat costs: the real required_quiet_run, 6 seats, 3 quiet rounds asked")
print("  signature:", inspect.signature(R.required_quiet_run))
for live in (6, 5, 4, 3, 2, 1, 0):
    try:
        print(f"  {live} of 6 answered: window", R.required_quiet_run(3, 6, live))
    except Exception as e:
        print(f"  {live}: {type(e).__name__}: {e}")
