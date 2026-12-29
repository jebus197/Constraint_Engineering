"""A severity in every form an answer may take, read on the scale of engineering and of biology (`count_severities_by`).
Each of 14 statements stands in each of 16 forms, and what comes out is held against what the statement means.
usage: severity_forms.py"""
import contextlib
import functools
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import runner_core  # noqa: E402
from bench.ordinal_gate import counted_severity  # noqa: E402


def marks(field, said):
    return f"<<<CDSFL_FIELD field={field} id=F001>>>{said}<<<CDSFL_FIELD_END>>>"


SAYS, STATED = "DESCRIPTION: the value is wrong\n", "{s}"
FORMS = {
    "a line": "FINDING_ID: F001\nSEVERITY: {s}\nFLAW_CLASS: 1\n" + SAYS + "PROPOSED_FIX: say 3\n",
    "bold labels": "**FINDING_ID:** F001\n**SEVERITY:** {s}\n**FLAW_CLASS:** 1\n**DESCRIPTION:** the value is wrong\n",
    "bold words": "**FINDING_ID**: F001\n**Severity**: {s}\n**FLAW_CLASS**: 1\n**DESCRIPTION**: the value is wrong\n",
    "an equals sign": "FINDING_ID: F001\nSeverity = {s}\nFLAW_CLASS: 1\n" + SAYS,
    "between bars": "FINDING_ID: F001 | SEVERITY: {s} | FLAW_CLASS: 1\n" + SAYS,
    "a table": "FINDING_ID: F001\n| SEVERITY | {s} |\n| FLAW_CLASS | 1 |\n" + SAYS,
    "a heading over the value": "### FINDING_ID\nF001\n### SEVERITY\n{s}\n### FLAW_CLASS\n1\n" + SAYS,
    "beside the name": "**F001** (severity {s})\nFIND: the value is wrong\nFIX: say 3\n",
    "a numbered heading": "### Finding 1: the value is wrong\n**Severity:** {s}\n**Description:** it says 4 and is 3\n",
    "JSON": '```json\n[{{"finding_id": "F001", "severity": "{s}", "flaw_class": 1, "description": "the value is wrong"}}]\n```\n',
    "JSON that breaks off": '[{{"finding_id": "F001", "severity": "{s}", "flaw_class": 1, "description": "the value is wrong", "verified": TRUE',
    "field marks": "\n".join(marks(f, s) for f, s in (("FINDING_ID", "F001"), ("SEVERITY", STATED), ("DESCRIPTION", "the value is wrong"))) + "\n",
    "marks behind the label": "**FINDING_ID:** F001\n**SEVERITY:** " + marks("SEVERITY", STATED) + "\n**FLAW_CLASS:** 1\n**DESCRIPTION:** the value is wrong\n",
    "marks below a heading": "FINDING_ID: F001\n### SEVERITY\n" + marks("SEVERITY", STATED) + "\n### FLAW_CLASS\n1\n" + SAYS,
    "marks over 3 lines": "FINDING_ID: F001\nSEVERITY:\n" + marks("SEVERITY", "\n{s}\n") + "\nFLAW_CLASS: 1\n" + SAYS,
    "marks and a milder line": "FINDING_ID: F001\nSEVERITY: 0.1 (1 no effect)\n" + SAYS + marks("SEVERITY", STATED) + "\n",
}
MEANS = {
    "engineering": {"0.7 (7-8 high)": 0.7, "7-8 high": 0.7, "8 (AIAG-VDA FMEA)": 0.7, "high": 0.7, "0.4 (4-6 moderate)": 0.4,
                    "0.1 (1 no effect)": 0.1, "1 (no effect)": 0.1, "0.9 (9-10 safety or regulatory)": 0.9, "0.65": 0.65, "0.7": 0.7},
    "biology": {"0.6 (Grade 3 severe or medically significant)": 0.6, "Grade 3 (CTCAE v6.0)": 0.6, "0.4 (Grade 2 moderate)": 0.4,
                "Grade 5": 1.0},
}
read = wrong = 0
for domain, statements in MEANS.items():
    runner_core.count_severities_by(functools.partial(counted_severity, domain=domain), 0.7 if domain == "engineering" else 0.6)
    for said, means in statements.items():
        for form, answer in FORMS.items():
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                got = [round(f.severity, 6) for f in runner_core.parse_findings("CC2", 1, answer.format(s=said))]
            read += 1
            if got != [means]:
                wrong += 1
                print(f"WRONG: {said!r} as {form}: {got}, and it means {means}")
runner_core.count_severities_by()
print(f"{read} answers read, {wrong} wrong")
