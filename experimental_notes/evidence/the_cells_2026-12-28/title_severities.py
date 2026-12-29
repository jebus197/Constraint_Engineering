"""A severity that stands at the END of the title that names a finding, `**F010: the sum is off (severity 0.8)**`: is the
finding read whole, by the reader before 28 December 2026 (commit 0798b448) and by the present one?

14 titles, 4 beginnings of the fields below, alone, twice, before and behind a finding with its label: 224 replies. No
archived reply of 3,796 mixes the forms so; 1 (DeepSeek, 6 June 2026) heads 5 findings `## F001 — CRITICAL (Severity 1.0)`,
and they were filed at 0.5. A line of a list, `- **F010** the sum ... (severity 0.8)`, stays unread on purpose: so older
findings are told of.
usage: python3 -B title_severities.py [show]     (from the project folder; it writes nothing)"""
import collections
import contextlib
import io
import itertools
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "the_10_repairs_2026-12-26"))
import what_the_reader_lost as W  # noqa: E402

READERS = {"before 28 December": W.load("before_the_titles", subprocess.run(
    ["git", "-C", str(W.ROOT), "show", "0798b448:bench/runner_core.py"], capture_output=True, text=True, check=True).stdout),
    "the present one": W.NOW}
HEADS = {"heading": "### F010 — the sum is off (severity 0.8)\n", "heading, number first": "### F010 (Severity 0.8) — the sum is off\n",
         "heading, a level": "## F010 — CRITICAL (Severity 0.8)\n", "bold": "**F010: the sum is off (severity 0.8)**\n",
         "bold, number outside": "**F010 — the sum is off** (severity: 0.8)\n", "bold FINDING": "**FINDING F010: the sum is off (Severity: 0.8)**\n",
         "plain FINDING": "FINDING F010 — the sum is off (SEVERITY 0.8)\n", "behind a dash": "**F010 — the sum is off — SEVERITY: 0.8**\n",
         "behind a pipe": "**F010 | the sum is off | SEVERITY: 0.8**\n", "square": "**[F010] the sum is off [severity: 0.8]**\n",
         "Finding 10": "### Finding 10: the sum is off (severity 0.8)\n", "a line of a list": "- **F010** the sum is off (severity 0.8)\n",
         "with its level": "**F010: the sum is off (severity 0.8 (7-8 high))**\n", "DISCOVERY": "DISCOVERY F010: the sum is off (severity 0.8)\n"}
FIELDS = ["FIND: the 2nd value is off.\n", "**DESCRIPTION:** the 2nd value is off.\n", "\nFIND: the 2nd value is off.\n",
          "FLAW_CLASS: 2\nABSTRACTION_INDEX: 0.4\nFIND: the 2nd value is off.\n"]
REST = ("PROPOSED_FIX:\n<<<< SEARCH m.py\n    return total / 2\n====\n    return total / (2 - 1)\n>>>> REPLACE\n"
        "FALSIFIER:\n```python\nassert var([1, 2, 3]) == 1.0, 'FALSIFIED'\n```\nVERIFIED: TRUE\n\n")
LABELLED = "FINDING_ID: {}\nSEVERITY: 0.7\nFIND: the mean is off.\n" + REST

for who, reader in READERS.items():
    lost = collections.Counter()
    for (name, head), fields, around in itertools.product(HEADS.items(), FIELDS, ("alone", "twice", "before", "behind")):
        one = head + fields + REST
        reply = {"alone": one, "twice": one + one.replace("010", "011").replace("Finding 10", "Finding 11"),
                 "before": one + LABELLED.format("F011"), "behind": LABELLED.format("F009") + one}[around]
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            got = {f.finding_id[-4:]: f for f in reader.parse_findings("S", 0, reply)}
        f = got.get("F010")
        whole = set(got) == {"F010"} | {"twice": {"F011"}, "before": {"F011"}, "behind": {"F009"}}.get(around, set()) and (
            f.severity == 0.8 and "2 - 1" in f.proposed_fix and "var([1" in f.falsifier_code and "2nd value" in f.description)
        lost[name] += not whole
        if not whole and "show" in sys.argv:
            print(f"  {who} | {name} | {around} | {fields.split(':')[0].strip()} | read: { {k: v.severity for k, v in got.items()} }")
    print(f"{who}: {sum(lost.values())} of {len(HEADS) * len(FIELDS) * 4} replies lose something; by title:",
          ", ".join(f"{name} {n}" for name, n in lost.items() if n))
