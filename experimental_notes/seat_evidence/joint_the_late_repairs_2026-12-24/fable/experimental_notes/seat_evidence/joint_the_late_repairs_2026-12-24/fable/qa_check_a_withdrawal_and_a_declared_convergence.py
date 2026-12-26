# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a282d0b20af4e18047086cbfc4d61c51d00fdef0a956083d2d780a2eeeb9a3ba
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""My own check of fork A's finding A1 and of its repair (parent of the forks, seat `fable`).
The 3 archived stand-in answers, read by the REAL parse_findings of a given runner_core.py.

usage: python3 -B qa_check_...py <REPO> <runner_core.py to test>
Prints FALSIFIED iff a withdrawal or a declaration of convergence comes back as a finding.
"""
import contextlib, importlib.machinery, importlib.util, io, json, pathlib, sys
REPO, CORE = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_loader("runner_core_under_test", importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE)))
R = importlib.util.module_from_spec(spec); sys.modules["runner_core_under_test"] = R
spec.loader.exec_module(R)
CASES = [("commissioning_arm3_contrast_20260922T025824Z", "r5_codex-sim", ["F201", "F202"]),
         ("study_run1b_rerun_20261102T033919Z", "r4_deepseek-sim", ["F301"]),
         ("leg3_final_shakedown_20261015T220118Z", "r1_cc2-sim", ["CONVERGE"])]
bad = 0
for run, stem, names in CASES:
    f = sorted((REPO / "bench/logs").glob(f"{run}*/{stem}*.json"))[0]
    j = json.loads(f.read_text(encoding="utf-8"))
    seat, text = j["model_label"], j["response"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        got = R.parse_findings(seat, 0, text)
    ids = [g.finding_id for g in got]
    for n in names:
        line = next((ln for ln in text.splitlines() if n in ln), "")[:90]
        hit = [i for i in ids if i.endswith("_" + n)]
        bad += bool(hit)
        print(f"{run[:34]:36s}{stem:16s}{n:9s} the seat wrote: {line!r}\n{'':61s} read as a finding: {hit or 'no'}"
              f"   ({len(ids)} finding(s) read from the answer in all)")
print("FALSIFIED: a withdrawal or a declaration of convergence is read as a finding" if bad
      else "NOT FALSIFIED: none of the 4 is read as a finding")
