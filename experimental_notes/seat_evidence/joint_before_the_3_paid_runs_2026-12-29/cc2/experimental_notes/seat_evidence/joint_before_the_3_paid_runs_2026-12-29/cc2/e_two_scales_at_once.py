# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c264e26f43061e2e924ff83d343763181f8e7cbea26810f5e445216476922a18
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Exam 51: the domain layer names CTCAE grades, the question the FMEA scale, and the core directive asks for BOTH where 2 domains are
in scope. How are severities read that a reviewer then writes? `least` = the mildest value that would not play the statement down."""
import os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import bench.reference_runner_v3 as rr, runner_core as core
core._log = rr._log = lambda s: None
cfg = rr.RunnerConfig.from_json(str(ROOT / "bench/exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json")); rr.wire_module_mirrors(cfg)
milder = 0
for least, words in ((0.7, "0.7 (7-8 high); CTCAE v6.0: Grade 3"), (0.7, "0.7 (7-8 high) and Grade 3 (CTCAE v6.0)"), (0.7, "Grade 3 (CTCAE v6.0); 0.7 (7-8 high)"),
                     (0.7, "Grade 3 (CTCAE v6.0), FMEA 7-8 high"), (0.7, "CTCAE v6.0: Grade 3"), (0.7, "Grade 4"), (0.7, "(3, CTCAE v6.0)"), (0.7, "(0.7, AIAG-VDA FMEA)"),
                     (0.7, "AIAG-VDA FMEA severity 1-10: 7"), (0.9, "AIAG-VDA FMEA 9; CTCAE Grade 5"), (0.7, "3 (CTCAE)"), (0.7, "CTCAE 3 / FMEA 7"),
                     (0.4, "0.4 (4-6 moderate); CTCAE: none applies"), (0.2, "0.2 (2-3 very minor to minor), CTCAE Grade 1"), (0.7, "Grade 3 of CTCAE v6.0, i.e. 7 on the FMEA scale")):
    f = core.parse_findings("Opus", 0, f"FINDING_ID: F001\nSEVERITY: {words}\nFLAW_CLASS: 2\nABSTRACTION_INDEX: 0.2\nDESCRIPTION: ZZ-01 is wrong.\nPROPOSED_FIX: say 13.5 kg\nVERIFIED: TRUE\n")[0]
    stated = getattr(f.severity, "stated", True); bad = f.severity < least; milder += bad
    print(f"  {words:58} read as {f.severity:.3g}{'' if stated else ' (none stated)'}{'   MILDER THAN STATED' if bad else ''}")
print("read milder than stated:", milder)
