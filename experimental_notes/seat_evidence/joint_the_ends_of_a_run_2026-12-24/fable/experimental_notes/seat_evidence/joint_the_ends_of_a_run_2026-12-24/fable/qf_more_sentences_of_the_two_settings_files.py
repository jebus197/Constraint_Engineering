# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 35e60c292934bac0409956f55883baa69d7e7afdbceb57755add3d59678c68f7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION F, seat `fable` (fork), 2026-12-24, 2nd part: the sentences the 1st part leaves.
Plays no run, runs no test and no start script; asks no model.

usage: python3 -B <this file>       from the project folder
"""
import ast
import json
import pathlib
import sys

REPO = pathlib.Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
DATA = REPO / "experimental_notes/data"
FILES = {n: json.loads((DATA / f"b20_settings_proposal_{n}.json").read_text()) for n in ("memory", "runner_core")}

print("== 9. _status: where the 2 reviewers' own proposals are kept")
below = [p for p in (REPO / "experimental_notes/seat_evidence").rglob("*")
         if p.is_file() and p.suffix != ".py" and "scratch" not in p.parts and p.name != "PROVENANCE.json"
         and "joint_the_ends_of_a_run_2026-12-24" not in p.parts      # today's copies are not theirs
         and '"test_article"' in p.read_text(encoding="utf-8", errors="replace")]
print(f"    files below experimental_notes/seat_evidence/ that hold settings (not scripts): {len(below)}")
own = sorted((REPO / "bench/logs").glob("*/sandbox_harvest/*/attempt-*/files/experimental_notes/data/b20_settings_proposal_*_joint.json"))
for p in own:
    s = json.loads(p.read_text())
    part = p.relative_to(REPO).parts
    target = "memory" if "memory" in p.name else "runner_core"
    print(f"    {part[2]}/{part[4]}/{part[5]}: {p.name}: max_rounds {s.get('max_rounds')}, seats {len(s.get('models') or [])}, "
          f"its check on a repair is today's: {s.get('test_cmd') == FILES[target]['test_cmd']}")
print(f"    b20_run_settings.json is there (a target is chosen): {(DATA / 'b20_run_settings.json').exists()}")

print("== 10. _check_on_a_repair: the intervals, and the tests left out by name")
from scipy.stats import binomtest, fisher_exact
from statsmodels.stats.proportion import proportion_confint
for k in (11, 8):
    a, b = binomtest(k, 14).proportion_ci(method="wilson"), proportion_confint(k, 14, method="wilson")
    print(f"    {k} of 14 = {k / 14:.4f}: Wilson SciPy [{a.low:.4f}, {a.high:.4f}], statsmodels [{b[0]:.4f}, {b[1]:.4f}]")
print(f"    Fisher's exact test, 2 sides, 11 of 14 against 8 of 14: p = {fisher_exact([[11, 3], [8, 6]]).pvalue:.4f}")


def tests_in(path, cls=None):
    out = []
    for node in ast.parse((REPO / path).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test") and cls in (None, node.name):
            out += [f"{node.name}.{f.name}" for f in node.body
                    if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test")]
        elif isinstance(node, ast.FunctionDef) and node.name.startswith("test") and cls is None:
            out.append(node.name)
    return out


for name, s in FILES.items():
    words = s["test_cmd"].split()
    left_out = words[words.index("--deselect") + 1]
    path, cls = left_out.split("::")
    print(f"    {name}: left out {left_out}: {len(tests_in(path, cls))} test functions; every file named is there: "
          f"{all((REPO / w.split('::')[0]).is_file() for w in words if w.startswith('bench/tests/'))}")
record = (REPO / "experimental_notes/evidence/repair_checks_2026-12-24/result.txt").read_text()
print(f"    the folder the note names holds the words 'passed' or 'skipped': {'passed' in record or 'skipped' in record}")
since = (REPO / "experimental_notes/evidence/changed_since_your_last_answers_2026-12-24.diff").read_text()
hunk = since[since.index("diff --git a/bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py"):]
hunk = hunk[:hunk.index("diff --git", 10)]
print(f"    tests added since to a file the 2nd check names: {[ln[5:ln.index('(')] for ln in hunk.splitlines() if ln.startswith('+def test_')]}")

print("== 11. _rounds: after which rounds the stall pause can come at all")
import hil_review_trigger as T  # noqa: E402
for limit in (4, 6):
    can = [i + 1 for i in range(limit) if T.assess(T.RunEvidence(
        round_idx=i, max_rounds=limit, gamma_critical=0.2, gamma_critical_threshold=0.41,
        gamma_critical_history=(0.2,) * (i + 1))).should_pause]
    print(f"    {limit} rounds: a stall pause can come after round(s) {can}; rounds left then: {[limit - r for r in can]}")

print("== 12. _what_counts_as_success: is the part report of a pause sealed?")
runner = (REPO / "bench/reference_runner_v3.py").read_text(encoding="utf-8").splitlines()
at = {what: [i + 1 for i, ln in enumerate(runner) if needle in ln] for what, needle in {
    "the pause writes its part report": "_write_report_json(partial_report, result)",
    "the round loop is over": "# ★ ALL ROUNDS PLAYED IS A REASON",
    "the seal is put into the report": 'result["merkle_chain"] = {',
    "stop_reason is put into the report": "result.update(stop_reason_fields(",
    "hil_paused_at is put into the report": 'result["hil_paused_at"] = {',
}.items()}
for what, where in at.items():
    print(f"    {what}: line(s) {where}")
print(f"    every part report of a pause is written before the seal exists: "
      f"{max(at['the pause writes its part report']) < min(at['the seal is put into the report'])}; "
      f"stop_reason and hil_paused_at are put in after the seal: "
      f"{min(at['stop_reason is put into the report'] + at['hil_paused_at is put into the report']) > max(at['the seal is put into the report'])}")
