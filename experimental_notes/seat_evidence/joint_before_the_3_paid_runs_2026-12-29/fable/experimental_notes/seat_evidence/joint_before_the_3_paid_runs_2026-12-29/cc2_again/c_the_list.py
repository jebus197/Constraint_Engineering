# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 635952c5dee0995d8c6942446884766010ad45c62805907944ee041a96015fc1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5acf4756d3fd3eb5453b7bdbf40cef30d5dcf8101260dc573995078ee28fe372
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: the list of claims left out, against the settings of exam 51. A made-up run under that name, a made-up key with
made-up claims. usage: c_the_list.py [SCORER.py]   (default: bench/score_exam.py)"""
import importlib.util, json, pathlib, sys, tempfile, os
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
where = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "bench/score_exam.py"
spec = importlib.util.spec_from_file_location("scorer", where); s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
s.__file__ = str(ROOT / "bench/score_exam.py")
t = pathlib.Path(tempfile.mkdtemp()); name = "exp51_biology_exam_live"; run = t / f"{name}_20260101T000000Z"; run.mkdir()
e = lambda d: {"description": d, "proposed_fix": "", "severity": 0.8, "falsifier_verdict": "CONFIRMED", "status": "CLOSED", "open_since_round": 1}
(run / f"{name}_report.json").write_text(json.dumps({"experiment": name, "target_file": "/x/MADE-UP.md", "target_hashes": {"1": "h"},
    "registry": {"entries": {"C1": e("ZZ-01 is wrong"), "C2": e("ZZ-02 is wrong"), "C3": e("ZZ-03 is wrong")}}}))
key = t / "k.json"; key.write_text(json.dumps({"planted_false": ["ZZ-01"], "claims": {f"ZZ-0{i}": {"truth": i != 1} for i in range(1, 5)}}))
grown = t / "left_out.json"; grown.write_text(json.dumps({"MADE-UP.md": {"sha256": "h", "claims": ["ZZ-02", "ZZ-03"], "why": "written after the run"}}))
for what, given in (("--left-out forgotten", None), ("a list written after the run", grown)):
    try:
        out = s.score(run, key, given); print(f"{what}: scored; true claims refuted: {out['confirmed_against_true_claims']}")
    except SystemExit as why: print(f"{what}: {str(why)[:230]}")
