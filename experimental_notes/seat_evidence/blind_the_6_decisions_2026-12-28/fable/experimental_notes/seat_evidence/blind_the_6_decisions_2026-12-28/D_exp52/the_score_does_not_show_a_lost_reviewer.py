# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b6fa837cf16f084658e4ddaa30223f79d2e9efba57cdbfb2b1a1d7e9b684e150
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(b): 2 made-up cells with the same registry, 1 of which lost CC2 in 9 of its rounds.

A key and 2 reports of my own, in a scratch folder; no exam text, no real key. FALSIFIED is printed when
the scorer's result for the 2 cells is the same, so that the loss cannot be read from it.
"""
import json, os, pathlib, sys, tempfile

scratch = pathlib.Path(tempfile.mkdtemp(prefix="D_exp52_score_"))
os.environ["CDSFL_SHADOW_LOG_DIR"] = str(scratch / "shadow")
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from bench import score_exam

key = scratch / "key.json"
key.write_text(json.dumps({"claims": {f"ZZ-{i:02d}": {"truth": i > 2} for i in range(1, 7)},
                           "planted_false": ["ZZ-01", "ZZ-02"]}))
entry = {"description": "ZZ-01 is false: the bound is reversed.", "falsifier_verdict": "CONFIRMED",
         "severity": 0.9, "open_since_round": 0, "status": "CLOSED"}
lost = [{"round": r, "model": "CC2", "primary_error": "TimeoutError: no answer in 900 s",
         "secondary_attempted": True} for r in range(1, 10)]
results = {}
for cell, flags in (("full", []), ("lost", lost)):
    run = scratch / cell
    run.mkdir()
    (run / "x_report.json").write_text(json.dumps(
        {"registry": {"entries": {"C0001": entry}}, "persistent_empty_flags": flags}))
    out = score_exam.score(run, key)
    out.pop("run")
    results[cell] = json.dumps(out, sort_keys=True, default=str)
print("recall of both cells:", json.loads(results["full"])["recall"], json.loads(results["lost"])["recall"])
print("the cell that lost CC2 in 9 rounds names it in its score:", "CC2" in results["lost"])
if results["full"] == results["lost"]:
    print("FALSIFIED: the 2 scores are the same text; 9 reviewer-rounds without an answer are in the run's "
          "report (persistent_empty_flags) and nowhere in what the scorer gives")
