"""The Claude program closes its answer again when a command ends that the reviewer had left running.

Part 1: the 5 stored answers of this program that are only the end of a review: they name findings of their own round as
filed or as proven, and hold none of them. They were found by reading the 126 answers that state neither a finding nor a
verdict and the 40 that point to a finding `above`; this part only checks what is said of them.
Part 2, with `--ask MODEL`: the real program is asked to leave a command running and to answer at once (free, 1 minute).
What it prints is read as the harness reads it.
usage: python3 -B late_closings.py [--ask haiku]     (from the project folder)"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[3]), str(HERE.parents[3] / "bench"), str(HERE.parents[1] / "the_10_repairs_2026-12-26")]
import experiment_11_orchestrator as O  # noqa: E402
import registers  # noqa: E402
import runner_core  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

ONLY_THE_END = {
    "sim45_memory_20260908T033012Z/r0_codex-sim_20260908T035627Z.json": ("the six findings do not depend on", "Both remaining runs are in flight"),
    "sim45_memory_20260901T003907Z/r3_fable-sim_20260901T012439Z.json": ("my F001 finding above was submitted", "That background `find /`"),
    "sim45_canary_20260901T145630Z_20260901T145632Z/r0_fable-sim_20260901T150100Z.json": ("No new findings beyond F001", None),
    "sim45_postfix_20260901T231824Z_20260901T231827Z/r1_gemini-sim_20260902T001434Z.json": ("**New (all tool-verified", None),
    "exp42_composer_confirm_20260606T184941Z/r1_cc2_20260606T191211Z.json": ("CC2_F005 falsifier confirmed", None)}

claude, seen = 0, 0
for path in registers.answers():
    if not re.search(r"(?i)cc2|fable|-sim|opus", Path(path).name):
        continue
    stored = json.loads(Path(path).read_text(encoding="utf-8", errors="replace"))
    reply = stored.get("response")
    if not isinstance(reply, str):
        continue
    claude += 1
    for tail, (names_its_own, still_running) in ONLY_THE_END.items():
        if path.endswith(tail):
            sys.stdout, out = open(os.devnull, "w"), sys.stdout
            found = [f.finding_id for f in runner_core.parse_findings("X", 0, reply) if not f.finding_id.endswith("UNSTRUCTURED")]
            sys.stdout = out
            assert names_its_own in reply and not found and (still_running is None or still_running in reply), (tail, found)
            seen += 1
            print(f"  {tail}: {len(reply):,} characters, 0 findings in it, though it says: {names_its_own!r}"
                  + (f"; it names a command: {still_running!r}" if still_running else ""))
low, high = proportion_confint(seen, claude, method="beta")
print(f"{seen} of {claude:,} stored answers of the Claude program are only the end of a review: {seen / claude:.4f} [{low:.4f}, {high:.4f}] (Clopper-Pearson)")

if "--ask" in sys.argv:
    model = sys.argv[sys.argv.index("--ask") + 1]
    ask = ("Start the shell command `sleep 12; echo finished` as a background task (use run_in_background). Do not wait for it. "
           "Right after starting it, answer with exactly these 2 lines and nothing else:\nFINDING_ID: F001\nSEVERITY: 0.5")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    with tempfile.TemporaryDirectory(dir="/private/tmp") as folder:
        said = subprocess.run(["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose", "--no-session-persistence",
                               "--allowedTools", "Bash", "--setting-sources", ""], input=ask, text=True, capture_output=True, cwd=folder, env=env, timeout=240)
    closings = [json.loads(line)["result"] for line in said.stdout.splitlines() if line.startswith("{") and json.loads(line).get("type") == "result"]
    version = subprocess.run(["claude", "--version"], text=True, capture_output=True).stdout.strip()
    print(f"\nthe real program, {version}, model {model}: {len(closings)} closings: {closings}")
    print("read by the harness before 29 December 2026:", repr(closings[-1]))
    print("read by the harness now:", repr(O._closing_text(said.stdout)))
