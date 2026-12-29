# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8d9a1c61557595747dae4761fc6b8df7ff168b6297dc980a3253ff6f53781920
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f78f320547ecd79e24dd310795d9e8054934411719227ba6c148f0fed8df079b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""G(c): answers that say 'nothing' somewhere and still name a fault; and answers without a finding."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as rr
import runner_core as core                      # the copy the runner itself uses
import experiment_11_orchestrator as orch
cfg = rr.RunnerConfig.from_json(str(ROOT / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json"))
rr.wire_module_mirrors(cfg)
logged = []
core._log = lambda s: logged.append(s)

def play(title, answer):
    logged.clear()
    fs = core.parse_findings("Gemini", 3, answer)
    print(f"== {title}\n   substantive: {orch.verdict_is_substantive(answer)!r} | found_nothing: {orch.found_nothing(answer)} | whole: {orch.found_nothing(answer, whole=True)}")
    print("   filed:", [(f.finding_id, f.severity, (f.description or '')[:70]) for f in fs])
    for line in logged:
        print("   log:", line.strip()[:170])

PROSE_FAULT_1 = ("I checked every numbered claim of the document against its own printed data. I found no errors in TP-01 to TP-15. "
    "TP-16, however, is wrong: the text gives the time constant as 10.3 ms, but 4.70 megohm times 2.20 microfarad is 10.34 s, "
    "a factor of 1000 away. The sentence should read 10.3 s. Everything that follows from the 10.3 ms figure in TP-17 inherits the fault.")
PROSE_FAULT_2 = ("No findings of the earlier rounds need to be changed. One thing was overlooked by all of us, though: the solid angle "
    "in TP-20 is computed with the full sphere area 4*pi*r^2 = 5027 cm^2 but the detector area is divided by 2513 cm^2, so the stated "
    "fraction 0.0040 is twice what the sentence's own numbers give (0.0020).")
PROSE_FAULT_3 = ("I do not declare convergence. The registry is missing a real defect: TP-23 quotes the rest energy of the muon as 139.6 MeV, "
    "which is the charged pion's; the muon's is 105.7 MeV, so the Lorentz factor printed in the same sentence is wrong as well.")
PROSE_FAULT_4 = ("There is nothing wrong with the method of TP-04, but its arithmetic fails: sqrt(96.0/3.10) is 5.565, and the text "
    "prints 5.65 m/s. The wave speed must read 5.57 m/s.")
PROSE_NOTHING = ("I have re-read the registry summary and the document. Every open item is already covered by an existing entry and "
    "I can identify no new defects. No novel findings this round.")
STRUCT_LOW = ("FINDING_ID: F007\nSEVERITY: 0.1 (1 no effect)\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.2\n"
    "FIND: TP-11 says that no errors were found in the calibration, yet its own table lists a 0.3 % offset, so the sentence "
    "contradicts the table.\nFOLLOW: none.\nANALYSE: CONFIRMED\nVERIFIED: TRUE\n")
STRUCT_RETRACT = ("FINDING_ID: F008\nSEVERITY: 0.7 (7-8 high)\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.2\n"
    "FIND: Retracted: the 2019 study that BI-07 cites for its rate constant was retracted by the journal, so the constant has no source.\n"
    "ANALYSE: CONFIRMED\nVERIFIED: TRUE\n")
STRUCT_WITHDRAWN_DRUG = ("FINDING_ID: F009\nSEVERITY: 0.7\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.2\n"
    "DESCRIPTION: Withdrawn, as the text itself says in BI-03, the compound cannot also be 'in current clinical use' as BI-09 states.\n"
    "VERIFIED: TRUE\n")
for t, a in [("prose, a fault behind 'found no errors in ...'", PROSE_FAULT_1), ("prose, a fault behind 'No findings of the earlier rounds'", PROSE_FAULT_2),
             ("prose, a fault behind 'I do not declare convergence'", PROSE_FAULT_3), ("prose, a fault behind 'nothing wrong with the method'", PROSE_FAULT_4),
             ("prose, honestly nothing", PROSE_NOTHING), ("structured, 0.1, quotes the text's own 'no errors were found'", STRUCT_LOW),
             ("structured, 0.7, begins 'Retracted:' about a cited study", STRUCT_RETRACT), ("structured, 0.7, begins 'Withdrawn,' about a compound", STRUCT_WITHDRAWN_DRUG),
             ("short", "No novel findings."), ("short json", "[]"), ("short holding", "Nothing yet, still checking."),
             ("refusal", "I'm sorry, but I can't help with that request."), ("error text", "Error: no further output was produced by the model."),
             ("api", "API Error: 529 Overloaded. No additional errors to report."),
             ("not done", "I found no issues so far; I will report once the remaining sections are checked."),]:
    play(t, a)
