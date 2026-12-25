# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5e5960c502ee081379d4f1069858c8a5fc79cecffb8f769312384d2bf9c10c42
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# MATERIAL-IMPACT: DIRECTED
"""Question D, what is LEFT after the repair: (1) the archived stand-in answers in which a seat
withdraws, or says that nothing is new, and the reader still returns a finding; (2) made-up forms.

usage: python3 -B qd_the_forms_left_and_the_made_up_ones.py [path of the runner_core.py to test]
       from the project folder. Every row is read by the REAL reader now; a row that is no longer
       read as listed is printed as STALE, so the list cannot outlive the reader unnoticed.
"""
import contextlib, importlib.machinery, importlib.util, io, json, pathlib, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/runner_core.py"
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
loader.exec_module(R)                      # the REAL reader, nothing retyped
import field_envelope as FE
LOGS = REPO / "bench/logs"


def read(seat, rnd, answer):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return [(f.finding_id, f.severity) for f in R.parse_findings(seat, rnd, answer)]


#: (form, file pattern, the names the reader returns for the withdrawal or the close, severity)
ARCHIVED = [
    ("A withdrawal on labelled lines, SEVERITY 0.0",
     "commissioning_arm1_panel_20260921T215405Z/r5_cc2-sim_*.json", ["CC2-SIM_C0043", "CC2-SIM_C0046"], 0.0),
    ("A withdrawal on labelled lines, SEVERITY 0.0",
     "commissioning_arm1_panel_20260921T215405Z/r6_chatgpt-sim_*.json", ["ChatGPT-SIM_C0052"], 0.0),
    ("A withdrawal on labelled lines, SEVERITY 0.0",
     "commissioning_arm1_panel_20260921T215405Z/r6_gemini-sim_*.json", ["Gemini-SIM_F005"], 0.0),
    ("A withdrawal on labelled lines, SEVERITY 0.0",
     "commissioning_arm1_panel_20260921T215405Z/r7_gemini-sim_*.json", ["Gemini-SIM_F005"], 0.0),
    ("A withdrawal on labelled lines, SEVERITY 0.0",
     "commissioning_arm3_contrast_20260922T025824Z/r0_chatgpt-sim_*.json", ["ChatGPT-SIM_F003"], 0.0),
    ("A withdrawal on labelled lines, SEVERITY 0.0",
     "commissioning_arm3_contrast_20260922T025824Z/r3_codex-sim_*.json", ["Codex-SIM_F104"], 0.0),
    ("'Nothing new' filed under a finding number, SEVERITY 0.0",
     "free_run2_severity_spec_20261015T073418Z_20261015T073418Z/r3_chatgpt-sim_*.json", ["ChatGPT-SIM_F301"], 0.0),
    ("A withdrawal that QUOTES `FINDING_ID: Fnnn`, read at the default 0.5",
     "commissioning_arm1_panel_20260929T214647Z/r1_gemini-sim_*.json", ["Gemini-SIM_F001"], 0.5),
    ("A withdrawal that QUOTES `FINDING_ID: Fnnn`, read at the default 0.5",
     "commissioning_arm3_contrast_20260930T051219Z/r3_chatgpt-sim_*.json", ["ChatGPT-SIM_F004"], 0.5),
    ("A withdrawal that QUOTES `FINDING_ID: Fnnn`, read at the default 0.5",
     "leg3_final_shakedown_20261015T220118Z/r4_cc2-sim_*.json", ["CC2-SIM_F003"], 0.5),
    ("A withdrawal that QUOTES `FINDING_ID: Fnnn`, read at the default 0.5",
     "leg3_final_shakedown_20261015T220118Z/r4_chatgpt-sim_*.json", ["ChatGPT-SIM_F003"], 0.5),
    ("A withdrawal that QUOTES `FINDING_ID: Fnnn`, read at the default 0.5",
     "leg3_final_shakedown_20261015T220118Z/r4_codex-sim_*.json", ["Codex-SIM_F003"], 0.5),
]
print("== archived, still read as a finding (recorded and left)")
count = {}
for form, pattern, names, severity in ARCHIVED:
    file = sorted(LOGS.glob(pattern))[0]
    j = json.loads(file.read_text(encoding="utf-8"))
    got = read(j["model_label"], int(file.name[1]), j["response"])
    hit = [g for g in got if g[0] in names and g[1] == severity]
    count[form] = count.get(form, 0) + len(hit)
    print(f"  {'still read' if len(hit) >= len(names) else 'STALE     '}  {file.parent.name[:44]:44s} "
          f"{file.name.split('_2026')[0]:18s} {hit}")
for form, k in count.items():
    print(f"  {k:2d} finding(s): {form}")


def env(owner, words, field="DESCRIPTION"):
    return f"{FE.FIELD_BEGIN_PREFIX} field={field} id={owner}>>>\n{words}\n{FE.FIELD_END_TOKEN}\n"


V = "CONFIRM C0006 | reproduced\n\n"
MADE_UP = [
    ("heading, lower case", V + "### Codex-SIM_F201 — withdrawn\n\nSEVERITY: 0.0\nFIND: I withdraw this.\n"),
    ("heading, [WITHDRAWN]", V + "### Codex-SIM_F201 — [WITHDRAWN]\n\nSEVERITY: 0.0\nFIND: I withdraw this.\n"),
    ("heading, (withdrawn)", V + "### Codex-SIM_F201 (withdrawn)\n\nSEVERITY: 0.0\nFIND: I withdraw this.\n"),
    ("heading, RETRACTED", V + "### Codex-SIM_F201 — RETRACTED\n\nSEVERITY: 0.0\nFIND: I retract this.\n"),
    ("heading, WITHDRAW as a verb", V + "### Codex-SIM_F201 — WITHDRAW\n\nSEVERITY: 0.0\nFIND: I withdraw this.\n"),
    ("heading, WITHDRAWN (as archived, for comparison)", V + "### Codex-SIM_F201 — WITHDRAWN\n\nSEVERITY: 0.0\nFIND: I withdraw this.\n"),
    ("heading, the word first", V + "### WITHDRAWN: Codex-SIM_F201\n\nSEVERITY: 0.0\nFIND: I withdraw this.\n"),
    ("labelled lines, DESCRIPTION: WITHDRAWN", V + "FINDING_ID: F201\nSEVERITY: 0.0\nDESCRIPTION: WITHDRAWN. The claim was false.\n"),
    ("labelled lines, STATUS: WITHDRAWN", V + "FINDING_ID: F201\nSTATUS: WITHDRAWN\nSEVERITY: 0.0\nDESCRIPTION: the claim I made in round 2\n"),
    ("JSON, status withdrawn", V + '```json\n[{"finding_id": "F201", "status": "withdrawn", "severity": 0.0, "description": "withdrawn: the claim was false"}]\n```\n'),
    ("envelope, the seat's name and a number, WITHDRAWN", V + env("Codex-SIM_F301", "WITHDRAWN. The claim was false.")),
    ("envelope, a number, CONVERGED", V + env("F000", "CONVERGED. Justification: nothing material remains.")),
    ("envelope, the seat's name and a number, CONVERGED", V + env("Codex-SIM_F999", "CONVERGED. Justification: nothing material remains.")),
    ("envelope, a plain word, Converged in lower case", V + env("R2_CONVERGED", "Converged. Nothing material remains.")),
    ("envelope, a plain word, 'No new material defect'", V + env("R2_NULL", "No new material defect in the target this round.")),
    ("envelope, CC2-SIM-R1-CONVERGE (hyphens)", V + env("Codex-SIM-R1-CONVERGE", "CONVERGED. Justification: nothing material remains.")),
    ("envelope, CONV-R2 (hyphen)", V + env("CONV-R2", "CONVERGED. Justification: nothing material remains.")),
]
print("== made up, none of them archived")
for what, answer in MADE_UP:
    got = read("Codex-SIM", 5, answer)
    print(f"  {'READ AS A FINDING' if got else 'no finding       '}  {what}: {got}")
