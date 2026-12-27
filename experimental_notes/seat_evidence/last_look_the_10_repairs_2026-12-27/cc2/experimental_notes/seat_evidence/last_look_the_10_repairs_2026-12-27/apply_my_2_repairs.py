# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6df37bdd2beb216775c957e3dcd228972c44313bde737e457248b9664f5d47af
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Apply my 2 repairs of question A to the tree, each old text asserted to stand exactly once.

1. A severity is read behind a WORD OF SEVERITY only (bench/runner_core.py, sev_match): behind
   any word, `severity = max(0.0, min(1.0, s))` in a repair gave 0.0 and `min(1.0, s)` 1.0.
2. Damaged JSON (step 4c) is read only where the row begins a line or follows `[`: quoted code
   `rows.append({"finding_id": "F001", "severity": 0.9, ...})` in a reply that declares no
   finding was filed as F001 at 0.9.
Each comes with 1 test in the file that covers it and 1 deliberate-fault row; the rows that
pointed at the 2 changed lines are rewritten to the new lines. Run once from the repository root.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]


def swap(path, old, new):
    p = ROOT / path
    text = p.read_text()
    assert text.count(old) == 1, (path, text.count(old), old[:80])
    p.write_text(text.replace(old, new))


OLD_SEV = "            r'\\s*[:=\\-][\\s*`]*(?:[A-Za-z]+\\s*\\()?(\\d*\\.?\\d+)', block\n        )\n        fc_match"
NEW_SEV = "            rf'\\s*[:=\\-][\\s*`]*(?:(?i:{\"|\".join(_WORD_SEVERITY)})\\s*\\()?(\\d*\\.?\\d+)', block\n        )\n        fc_match"
OLD_4C = "            r'(?i)\"finding_id\"\\s*:[^{}]*,\\s*\"severity\"\\s*:', _reply):\n"
NEW_4C = "            r'(?im)(?:^|\\[)[\\s\\[,]*\\{[^{}]*\"finding_id\"\\s*:[^{}]*,\\s*\"severity\"\\s*:', _reply):\n"

swap("bench/runner_core.py",
     "        # behind its word, `HIGH (0.75)` (CC2): 0.5 is no answer to that (`what_the_reader_lost.py`).\n",
     "        # behind its word, `HIGH (0.75)` (CC2): 0.5 is no answer to that (`what_the_reader_lost.py`).\n"
     "        # A word of severity only: behind any word `severity = max(0.0, min(1.0, s))` in a repair\n"
     "        # gave 0.0, and `min(1.0, s)` 1.0 (seat `cc2`, 2026-12-27).\n")
swap("bench/runner_core.py", OLD_SEV, NEW_SEV)
swap("bench/runner_core.py",
     "    # ── 4c. JSON that Python cannot read ─────────────────────────────\n" + "    if not findings and json_arms and re.search(\n" + OLD_4C,
     "    # ── 4c. JSON that Python cannot read ─────────────────────────────\n"
     "    # Its row begins a line or follows `[`: `rows.append({\"finding_id\": \"F001\", \"severity\": 0.9`\n"
     "    # quoted in a reply that declares no finding was filed as F001 at 0.9 (seat `cc2`, 2026-12-27).\n"
     "    if not findings and json_arms and re.search(\n" + NEW_4C)

swap("bench/tests/test_deepseek_header_adapter.py",
     "    def test_a_class_in_an_unknown_word_is_the_same_in_every_process(self):\n",
     '''    @pytest.mark.parametrize("new", ["severity = min(1.0, s)", "severity = max(0.0, min(1.0, s))"])
    def test_a_severity_is_not_read_out_of_code(self, new):
        """Seat `cc2`, 2026-12-27: behind any word and a bracket, `min(1.0` gave 1.0 and `max(0.0`
        0.0 to a finding that states none. Such code stands in 13 stored answers."""
        [f] = parse_findings("S", 0, "FINDING_ID: F001\\nFLAW_CLASS: 2\\nDESCRIPTION: a score above 1 is kept\\n"
                                     f"PROPOSED_FIX:\\n<<<< SEARCH m.py\\n    sev = s\\n====\\n    {new}\\n>>>> REPLACE\\n")
        assert (f.severity, f.flaw_class) == (0.5, 2)

    def test_a_class_in_an_unknown_word_is_the_same_in_every_process(self):
''')
swap("bench/tests/test_fix_application_contract.py",
     "    def test_the_brackets_inside_a_damaged_value_are_its_own(self):\n",
     '''    def test_code_that_builds_a_row_is_no_finding(self):
        """Seat `cc2`, 2026-12-27: a reply that declares no finding and quotes code that builds a row
        was read as JSON that Python cannot read, and F001 was filed at 0.9."""
        reply = ('No new findings. C0004 is fixed: `rows.append({"finding_id": "F001", "severity": 0.9, '
                 '"description": d})` now runs once.\\n')
        assert parse_findings("S", 0, reply) == []

    def test_the_brackets_inside_a_damaged_value_are_its_own(self):
''')

# The deliberate-fault rows: those on the 2 lines follow them, and 1 new row for each repair.
path = ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json"
raw = path.read_text()
rows = json.loads(raw)
moved = 0
for group in rows.values():
    for row in group["cases"]:
        for old, new in ((OLD_SEV, NEW_SEV), (OLD_4C, NEW_4C)):
            if row[2] == old:
                head, tail = old.split("(?:[A-Za-z]+\\s*\\()?") if old is OLD_SEV else (None, None)
                if old is OLD_SEV:
                    assert row[3].startswith("            r'") and row[3] != old
                    # the fault is the same change, made in the new line
                    fault = {"            r'\\s*[:=\\-]\\s*(?:[A-Za-z]+\\s*\\()?(\\d*\\.?\\d+)', block\n        )\n        fc_match":
                             NEW_SEV.replace("[\\s*`]*", "\\s*", 1),
                             "            r'\\s*[:=\\-][\\s*`]*(\\d*\\.?\\d+)', block\n        )\n        fc_match":
                             "            r'\\s*[:=\\-][\\s*`]*(\\d*\\.?\\d+)', block\n        )\n        fc_match",
                             "            r'\\s*[:=\\-][\\s*`]*(?:[A-Za-z]+\\s*\\()?([\\d.]+)', block\n        )\n        fc_match":
                             NEW_SEV.replace("(\\d*\\.?\\d+)", "([\\d.]+)", 1)}[row[3]]
                else:
                    fault = {"            r'\"finding_id\"\\s*:[^{}]*,\\s*\"severity\"\\s*:', _reply):\n":
                             NEW_4C.replace("(?im)", "(?m)", 1),
                             "            r'(?i)\"finding_id\"\\s*:\\s*\"[^\"]*\"\\s*,\\s*\"severity\"\\s*:', _reply):\n":
                             NEW_4C.replace("[^{}]*,\\s*\"severity\"", "\\s*\"[^\"]*\"\\s*,\\s*\"severity\"", 1)}[row[3]]
                assert fault != new
                row[2], row[3] = new, fault
                moved += 1
assert moved == 5, moved
rows["a numbered heading takes nothing from its finding"]["cases"].append(
    ["bench/runner_core.py", "a severity is read out of code behind any word", NEW_SEV, OLD_SEV,
     "test_a_severity_is_not_read_out_of_code"])
rows["a reply written as JSON is read like 1 in lines"]["cases"].append(
    ["bench/runner_core.py", "code that builds a row in a reply without findings is a finding", NEW_4C, OLD_4C,
     "test_code_that_builds_a_row_is_no_finding"])
indent = 1 if raw.startswith("{\n \"") else 2
path.write_text(json.dumps(rows, indent=indent, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
print("applied; 5 rows moved to the new lines, 2 rows added")
