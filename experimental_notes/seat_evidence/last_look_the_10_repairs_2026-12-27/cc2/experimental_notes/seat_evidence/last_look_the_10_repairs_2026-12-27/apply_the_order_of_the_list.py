# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cf9ad0780b752eed97f76a3d752c8cb59889e4e5cf654fd368f786415b5231ff
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Apply my repair of question C: the list for a person in 2 parts by CRITICAL_SEVERITY_THRESHOLD,
the critical rows first, and in each part the undecided before the proven, gravest first.
Measured in c_3_orders_measured.py. bench/reference_runner_v3.py keeps its number of lines, so
no line cited elsewhere moves. The test's order and the deliberate-fault rows follow.
Each old text is asserted to stand exactly once. Run once from the repository root."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]


def swap(path, old, new):
    p = ROOT / path
    text = p.read_text()
    assert text.count(old) == 1, (path, text.count(old), old[:80])
    p.write_text(text.replace(old, new))


RR = "bench/reference_runner_v3.py"
lines_before = (ROOT / RR).read_text().count("\n")
OLD_SORT = ('    for rows in (waiting, proven):          # stable, so equals keep the order of filing\n'
            '        rows.sort(key=lambda row: (\n'
            '            -grave(row), not registry.entries[row["finding"]].get("hil_escalated")))\n'
            '    return waiting + proven\n')
NEW_1 = '    rows = waiting + proven                 # stable, so equals keep the order of filing\n'
NEW_2 = '    rows.sort(key=lambda row: (grave(row) < CRITICAL_SEVERITY_THRESHOLD, row in proven,\n'
NEW_3 = '              -grave(row), not registry.entries[row["finding"]].get("hil_escalated")))\n'
swap(RR, OLD_SORT, NEW_1 + NEW_2 + NEW_3 + '    return rows\n')
swap(RR, "    AND THE PROVEN ONES STAND BEHIND ALL OTHERS (seat `cc2`, 2026-12-27): sorted in between, they\n"
         "    would have pushed 18 critical findings that no tool settled below the 10th row, in 7 of the\n"
         "    51 archived runs (`for_a_person.py`).\n",
         "    THE CRITICAL ONES FIRST, IN EACH PART THE UNDECIDED BEFORE THE PROVEN (seat `cc2`, 2026-12-27):\n"
         "    sorted together, 18 critical undecided rows fell below row 10; with every proven row last, 251\n"
         "    critical rows stood behind rows that are not critical (`c_3_orders_measured.py`, last look).\n")
assert (ROOT / RR).read_text().count("\n") == lines_before

T = "bench/tests/test_status_vocabulary_catalogue.py"
swap(T, "        Reviewer `cc2`, 2026-12-27: and the proven ones push none of the others down.\"\"\"\n",
        "        Reviewer `cc2`, 2026-12-27: and the proven ones push none of the others down. And no\n"
        "        critical row stands behind 1 that is not: with every proven row last, 251 did.\"\"\"\n")
swap(T, "        assert listed == [ids[2], ids[1], ids[0], ids[4], ids[3], ids[6], ids[5]], listed\n",
        "        assert listed == [ids[2], ids[1], ids[6], ids[5], ids[0], ids[4], ids[3]], listed\n")

path = ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json"
rows = json.loads(path.read_text())
cases = rows["what waits for a person is listed"]["cases"]
done = 0
for row in cases:
    if row[1] == "the list stands in the order of filing" and row[2] == OLD_SORT[:-len('    return waiting + proven\n')]:
        row[2], row[3] = NEW_1 + NEW_2 + NEW_3, NEW_1
        done += 1
    elif row[1] == "the proven ones stand before the undecided ones" and row[2] == "    return waiting + proven\n":
        row[2], row[3] = NEW_2, NEW_2.replace("row in proven", "row not in proven")
        done += 1
assert done == 2, done
cases.append([RR, "every proven row stands behind every undecided one", NEW_2,
              "    rows.sort(key=lambda row: (row in proven, grave(row) < CRITICAL_SEVERITY_THRESHOLD,\n",
              "test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over"])
path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print("applied; lines of RR:", lines_before, "-> the same; 2 rows moved, 1 added")
