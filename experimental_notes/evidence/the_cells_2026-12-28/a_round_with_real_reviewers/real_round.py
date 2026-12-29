"""The harness with real reviewers, for nothing: CC2 and Fable, over the subscription, on the made-up physics text.

usage, from the root of a copy of the project without a key file:
    python3 -B real_round.py TEXT NAME_OF_THE_TEXT ROUNDS

It is the start, the fence, the questions, the reader, the tests of findings, the calculation and the record of a paid exam, with the
settings of experiment 50 but for the text, the folder, the 2 reviewers, the number of rounds and the pause for a person.
No key is loaded, and every paid address is closed."""
import json
import os
import sys
import time
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "scripts")]

if __name__ == "__main__":          # a call to a reviewer loads this file again
    text, name, rounds = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3])
    if (REPO / ".env").exists() or [k for k in os.environ if k.endswith("_API_KEY")]:
        sys.exit("REFUSED: a key is within reach")
    from bench import launcher_core, paid_start
    from bench.reference_runner_v3 import run_experiment
    if [k for k in os.environ if k.endswith("_API_KEY")]:
        sys.exit("REFUSED: a key was loaded")
    settings = json.loads((REPO / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json").read_text(encoding="utf-8"))
    folder = Path.home() / "CDSFL_review_targets" / os.environ.get("REAL_ROUND_FOLDER", "real_round")
    folder.mkdir(parents=True, exist_ok=True)
    stands_at = folder / name
    stands_at.unlink(missing_ok=True)
    stands_at.write_text(text.read_text(encoding="utf-8"), encoding="utf-8")
    stands_at.chmod(0o444)
    if sorted(p.name for p in folder.iterdir()) != [name]:
        sys.exit(f"REFUSED: {folder} holds more than the text: {sorted(p.name for p in folder.iterdir())}")
    settings |= {"experiment_name": "real_round_on_a_made_up_text", "models": ["CC2", "Fable"], "test_article": str(stands_at),
                 "panel_cwd": str(folder), "max_rounds": rounds, "extension_cap": rounds, "hil_review": False}
    args = type("Args", (), {"resume": False})()
    cfg = launcher_core.build_runner_config_from_dict(settings, args)
    exp = launcher_core.load_experiment_config()
    began = time.time()
    with paid_start.prepared(exp, cfg) as run:
        print("THE FOLDER OF THIS RUN:", run, flush=True)
        try:
            result = run_experiment(exp, launcher_core.load_cdsfl_directive(), cfg)
            print("ended:", {k: result.get(k) for k in ("status", "stop_reason", "convergence_reason", "failure_reason", "rounds_completed")})
        finally:
            print(f"it took {(time.time() - began) / 60:.1f} minutes", flush=True)
