# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5275a36f15c9997f9dcafa54d785083b7c73d5e47cc91f3598032391d1d8f58b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Attacks on the reader of tests (question A). Runs the REAL bench/runner_core.py.

Usage: python3 a_attacks.py [path-to-bench-dir]   (default: the repo's bench)
Prints, per case, the test each finding is handed, and FALSIFIED where a finding
gets a test that is not its own.
"""
import sys, pathlib, importlib
REPO = pathlib.Path(__file__).resolve().parents[4]
bench = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench"
sys.path[:0] = [str(bench), str(REPO)]
import runner_core
print("reader:", runner_core.__file__)
F = "```"

def section(fid, test="", label="FALSIFIER:", head="## {0}\n\nFINDING_ID: {0}\n"):
    block = f"{label}\n{F}python\n{test}\n{F}\n" if test else ""
    return (head.format(fid) + "SEVERITY: 0.8\nFLAW_CLASS: 1\nABSTRACTION_INDEX: 0.3\n\n"
            f"FIND: the claim of {fid} in `bench/dm/_memory.py:10`.\n\n"
            f"FOLLOW: traced.\n\nANALYSE: CONFIRMED.\n\n"
            f"FALSIFICATION: tried to break it.\n\n{block}\nVERIFIED: TRUE\n\n---\n\n")

def given(reply, seat="CC2-SIM"):
    return {f.finding_id.removeprefix(seat + "_"): (f.falsifier_code or "")
            for f in runner_core.parse_findings(seat, 0, reply)}

appendix = ("## Runnable falsifiers\n\nFor F001:\n\nFALSIFIER:\n" f"{F}python\nassert F001\n{F}\n\n"
            "For F002:\n\nFALSIFIER:\n" f"{F}python\nassert F002\n{F}\n\n")
cases = {
  # the shipped rule's own case: withheld from both
  "1 appendix alone": (section("F001") + section("F002") + appendix,
                       {"F001": "assert F001", "F002": "assert F002"}),
  # Layer 3 of pattern cdsfl: a global P-pass after the tests, its heading names a finding
  "2 appendix, then a Layer-3 heading naming F001": (
      section("F001") + section("F002") + appendix
      + "## Layer 3 — global P-pass\n\n### Pass 1: F001 against F002\n\nNo contradiction.\n",
      {"F001": "assert F001", "F002": "assert F002"}),
  # the same with a sentence that begins with FINDING
  "3 appendix, then 'Pass 2 — FINDING F001 stands.'": (
      section("F001") + section("F002") + appendix + "Pass 2 — FINDING F001 stands.\n",
      {"F001": "assert F001", "F002": "assert F002"}),
  # Layer 3 surfaced a new finding, appended after the tests
  "4 appendix, then a finding the P-pass surfaced": (
      section("F001") + section("F002") + appendix + section("F003"),
      {"F001": "assert F001", "F002": "assert F002", "F003": ""}),
  # only 1 test stands in the appendix: the >1 condition does not hold
  "5 appendix with 1 test, for F001": (
      section("F001") + section("F002") + "## Runnable falsifiers\n\nFor F001:\n\nFALSIFIER:\n"
      f"{F}python\nassert F001\n{F}\n\n", {"F001": "assert F001", "F002": ""}),
  # 2 tests for F001 and none for F002 below it
  "6 F002 last, 2 tests: the 2nd is F001's own replacement": (
      section("F001") + section("F002", "assert F002")
      + "**Replacement for F001** (the old one did not import the target):\n\nFALSIFIER:\n"
      f"{F}python\nassert F001_new\n{F}\n", {"F001": "assert F001_new", "F002": "assert F002"}),
}
bad = 0
for name, (reply, right) in cases.items():
    got = given(reply)
    wrong = {k: v for k, v in got.items() if v and v != right.get(k)}
    lost = {k for k, v in right.items() if v and got.get(k) != v}
    bad += bool(wrong)
    print(f"{name}: {got} | WRONG {wrong or '-'} | lost {sorted(lost) or '-'}"
          + ("  FALSIFIED" if wrong else ""))
print("cases with a wrong test:", bad, "of", len(cases))

print("\n(b) right tests that a repair takes away")
p_pass = ("P-PASS: my first falsifier did not import the real module; corrected:\n\nFALSIFIER:\n"
          f"{F}python\nassert F002_corrected\n{F}\n")
own2 = section("F002", "assert F002_first").replace("\nVERIFIED", "\n" + p_pass + "\nVERIFIED")
taken = 0
for name, reply, right in [
    ("7 fable rule: the last finding's 2 own tests, F001 has none (non-critical)",
     section("F001") + own2, {"F002": ("assert F002_first", "assert F002_corrected")}),
    ("8 cc2 rule: a bold entry inside the finding, above its own test",
     section("F001", "assert F001").replace("FALSIFICATION:", "**C0028** — the same mechanism, see the test below.\n\nFALSIFICATION:"),
     {"F001": ("assert F001",)}),
    ("9 cc2 rule: '**C0028**:' as a line of FOLLOW, above its own test",
     section("F001", "assert F001").replace("FOLLOW: traced.", "FOLLOW:\n\n**C0028**: fixed the caller; this finding is the callee.\n"),
     {"F001": ("assert F001",)})]:
    got = given(reply)
    lost = [k for k, ok in right.items() if got.get(k) not in ok]
    taken += bool(lost)
    print(f"{name}: {got} | own test taken from {lost or '-'}" + ("  FALSIFIED" if lost else ""))
print("cases where a right test is taken away:", taken, "of 3")
