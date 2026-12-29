"""Scores a rehearsed run against the made-up key of its text, by the project's own program and in its surroundings.
usage: score.py OUT [LEG...]   (50 and 51 are scored as exams; 53 as the control, though 12 claims of its text are wrong.
In 51 a claim is left out of the score, by the list that its settings fix)"""
import json
import subprocess
import sys
from pathlib import Path

OUT = Path(sys.argv[1]).resolve()
SET = Path(__file__).resolve().parents[1] / "made_up_physics"
wrong = json.loads((SET / "key.json").read_text(encoding="utf-8"))["wrong_claims"]
names = sorted({w for w in (SET / "doc.md.txt").read_text(encoding="utf-8").replace("*", " ").replace(".", " ").split()
                if w.startswith("TP-") and w[3:].isdigit()})
# In a folder of its own: the key search takes the whole folder of a key for a place nobody may name.
key = OUT / "person" / "Library" / "made_up_keys" / "made_up_answer_key.json"
key.parent.mkdir(parents=True, exist_ok=True)
key.write_text(json.dumps({"experiment": "rehearsal", "n_claims": len(names), "n_planted_false": len(wrong),
                           "planted_false": sorted(wrong), "clusters": {}, "claims": {
                               n: {"truth": n not in wrong, "why": "made up", "verify_tool": "sympy"} for n in names}}))
print(len(names), "claims,", len(wrong), "of them wrong")
for leg in sys.argv[2:] or ["50"]:
    run = sorted((OUT / "project" / "bench" / "logs").glob(f"exp{leg}_*_20*"))[-1]
    left_out = ["--left-out", str(OUT / "left_out.json")] if leg == "51" else []
    for more in (["--ask-again"], ["--key", str(key), "--json", str(OUT / f"score_{leg}.json"), *left_out]):
        r = subprocess.run([sys.executable, "-B", "bench/score_exam.py", str(run), *more], cwd=OUT / "project",
                           env=json.loads((OUT / "surroundings.json").read_text()), capture_output=True, text=True)
        print(f"\n== leg {leg}, {more[0]}: ended with {r.returncode}\n{r.stdout[-1500:] if more[0] == '--ask-again' else ''}{r.stderr[-1500:]}")
    said = json.loads((OUT / f"score_{leg}.json").read_text(encoding="utf-8"))
    for name in ("confirmed_against_planted", "missed_planted", "confirmed_against_true_claims", "recall", "true_claims_accused",
                 "reviewer_rounds_without_an_answer", "reviewer_rounds_answered_by_the_backup", "pass_mark"):
        print(f"  {name}: {json.dumps(said[name], ensure_ascii=False)}")
    for f in said["tests_that_fired"]:
        print("  ", f["finding"], f["accuses"], "test by", f["test_written_by"], "|",
              "; ".join(f"{s['verdict']}: {s['calculated']['text_says']}, and {s['calculated']['should_say']}" for s in f["a_specialist_said"]))
