# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 605ec7562358ee793997959f9b49978cfeb87d3c3bbfbd6e6227e52d97beffc6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Restore what this batch lost of the joint round: `[NEW] FINDING_ID: F016 | SEVERITY: 0.7` on 1
line, `TARGET:` below, began a finding until this batch, and its test case was deleted with it.
A field behind a BAR right after the name begins 1 again; a recalled name in a sentence,
`(FINDING_ID: F003, SEVERITY: 0.6)`, has a comma there and still begins none. The case comes
back, 1 case pins FIND on the name's line without a bar, and 1 deliberate-fault row is added.
Each old text is asserted to stand exactly once. Run once from the repository root."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]


def swap(path, old, new):
    p = ROOT / path
    text = p.read_text()
    assert text.count(old) == 1, (path, text.count(old), old[:80])
    p.write_text(text.replace(old, new))


OLD = '                          or re.search(r"(?i)\\b(?:DESCRIPTION|FIND)\\W*[:=]", m.group(1)))\n'
BAR = ('                          or re.match(r"\\S+\\s*[|\\u00b7]\\s*(?i:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX)\\W*[:=]",\n'
       '                                      m.group(1)))\n')
swap("bench/runner_core.py",
     "    of the finding that said so, its repair too (seat `cc2`, 2026-12-27).\n",
     "    of the finding that said so, its repair too (seat `cc2`, 2026-12-27). A field behind a bar right\n"
     "    after the name does, `[NEW] FINDING_ID: F016 | SEVERITY: 0.7`, as it did since the joint round.\n")
swap("bench/runner_core.py", OLD, OLD[:-2] + "\n" + BAR)
T = "bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py"
swap(T, '    ("[NEW] FINDING_ID", " | SEVERITY: 0.7 | FIND: {} is wrong\\n")])\n',
        '    ("[NEW] FINDING_ID", " | SEVERITY: 0.7 | FIND: {} is wrong\\n"),\n'
        '    # Seat `cc2`, last look: the 1st was deleted in this batch, and its form was lost with it.\n'
        '    ("[NEW] FINDING_ID", " | SEVERITY: 0.7\\nTARGET: m.py\\nDESCRIPTION: {} is wrong\\n"),\n'
        '    ("[NEW] FINDING_ID", " | FIND: {} is wrong\\nTARGET: m.py\\nSEVERITY: 0.7\\n")])\n')
path = ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json"
rows = json.loads(path.read_text())
rows["a name in a sentence or in code begins no finding"]["cases"].append([
    "bench/runner_core.py", "a field behind a bar on the name's line begins no finding", BAR,
    "                          )\n", "test_a_name_behind_words_begins_a_finding_where_its_fields_follow"])
path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print("applied")
