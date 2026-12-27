# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6cb936de901320f47a5a6689a509d8fc7b57855849b4546f0654dcfdd9e49943
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""F(a): does the close wait for the orchestrator's word on a round that was never played?

It imports the REAL `wait_for_the_orchestrator` and the REAL defaults of `RunnerConfig`, and plays
the header of the round loop as `run_experiment` writes it (bench/reference_runner_v3.py, "Main
loop": `loop_cap = cfg.extension_cap`, `effective_max = cfg.max_rounds`,
`for round_idx in range(start_round, loop_cap): if round_idx >= effective_max: break`). The
orchestrator of this play has said GO ON on EVERY round that was played. So nothing is left to wait
for, and a close that waits to its limit all the same is the fault: FALSIFIED.
Exits cleanly when the close does not wait.
Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import io, json, os, pathlib, re, sys, tempfile, time, contextlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import bench.reference_runner_v3 as R

src = (ROOT / "bench/reference_runner_v3.py").read_text()
# the 3 lines this play copies stand in the runner as they are played here
assert re.search(r"\n    loop_cap = cfg\.extension_cap\n", src) and re.search(
    r"\n    effective_max = cfg\.max_rounds\n", src) and re.search(
    r"for round_idx in range\(start_round, loop_cap\):\n        if round_idx >= effective_max:\n"
    r"            break\n", src), "setup: the loop header is no longer as this play copies it"
assert "wait_for_the_orchestrator(brain.logs_dir, round_idx)" in src, "setup: the call has changed"

def play(name, effective_max, loop_cap, stops_before=None):
    """Rounds are played until the loop ends as the runner's does; then the close."""
    here = pathlib.Path(tempfile.mkdtemp(prefix="fable_wait_"))
    home = here / "orchestrator"; home.mkdir()
    (home / "run.pid").write_text(f"{os.getpid()} then")          # its loop started this process
    round_idx, played = -1, []
    for round_idx in range(0, loop_cap):
        if round_idx >= effective_max:
            break
        if stops_before == round_idx:                              # the wall clock cap, at the top
            break
        (here / f"round_{round_idx:02d}.json").write_text("{}")
        with (home / "decisions.jsonl").open("a") as fh:           # as `orchestrator_sim.ask` writes
            fh.write(json.dumps({"turn": round_idx + 1, "happened": f"New: round_{round_idx:02d}.json.",
                                 "decision": "GO ON"}) + "\n")
        played.append(round_idx)
    said, began = io.StringIO(), time.monotonic()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        R.wait_for_the_orchestrator(here, round_idx, at_most_s=1.5, look_s=0.05)
    took = time.monotonic() - began
    waited = took > 1.0
    print(f"{name}: rounds played 0..{played[-1]}, every one answered GO ON; the loop leaves "
          f"round_idx={round_idx}; the close waited {took:.2f} s of at most 1.5"
          + ("  <-- to its limit, for a round nobody played" if waited else ""))
    return waited

cfg = R.RunnerConfig
results = [
    play(f"the defaults (max_rounds={cfg.max_rounds}, extension_cap={cfg.extension_cap}), all rounds used up",
         cfg.max_rounds, cfg.extension_cap),
    play("the wall clock cap before round 3 could start", 16, 16, stops_before=3),
    play("a run that converged in its last played round (control)", 6, 6),
]
assert results[2] is False, "setup: the control waited, so this play proves nothing"
if any(results[:2]):
    print("FALSIFIED: the close waits to its limit (70 minutes in a run) for a round that was never played")
