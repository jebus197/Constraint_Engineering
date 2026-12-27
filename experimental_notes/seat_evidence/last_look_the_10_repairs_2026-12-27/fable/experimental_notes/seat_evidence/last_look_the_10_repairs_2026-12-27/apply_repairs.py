# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2a81e6674d1dd556e158c3fed38c16a3fccb4a4c8206554bc3a3bdff71b252ee
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Puts my repairs of this round into the copy: each old text must stand exactly once, or nothing is written.

`python3 apply_repairs.py`         applies what is not yet applied and says what it did
`python3 apply_repairs.py --check` only says which changes are in

1. bench/runner_core.py `_json_as_lines`: a quotation mark that a damaged value holds unescaped ends neither the value
   nor its line (2 changes, measured together and apart by a_damaged_json.py).
2. bench/runner_core.py `_names_in`: a name behind words begins a finding also where its own line holds nothing behind it
   but fields with a number, as the reader of the closing round did and the test of that round pinned.
3. bench/reference_runner_v3.py `findings_for_a_person`: the critical rows stand first, undecided before proven, then the
   others (measured by c_the_order_of_the_list.py).  The number of lines of that file stays the same.
4. the tests of all 3, in the files that cover the subject, and the deliberate faults that those tests must notice.
5. bench/directives/universal/archived_run_confounds.json, 4th entry: the run that could not be read again is named
   (d_run_folders_left_out.py prints it), and 1 sentence no longer says more than was measured."""
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
CHANGES = {
    "bench/runner_core.py": [
        ('''    block. A backslash that JSON does not know (`\\\\d` in a pattern) stands for itself.
    """
    def line(m: re.Match) -> str:
        key, value, below = m.group(1).upper().replace(" ", "_"), m.group(2), ""
        if value.startswith('"'):
            try:
                value = str(json.JSONDecoder(strict=False).raw_decode(value)[0])
            except ValueError:      # an escape JSON does not know, or it goes on below
''', '''    block. A backslash that JSON does not know (`\\\\d` in a pattern) stands for itself.

    A quotation mark that a value holds unescaped ends neither the value nor its line: `"FIND":
    "it prints "x" and stops"` was stored as `it prints `, and `{"status": "ok", "count": n}`
    in a repair was taken apart, 1 key on a line (seat `fable`, 2026-12-27; the reader of the
    closing round had stored both to the letter).
    """
    def line(m: re.Match) -> str:
        key, value, below = m.group(1).upper().replace(" ", "_"), m.group(2), ""
        if value.startswith('"'):
            try:
                read, end = json.JSONDecoder(strict=False).raw_decode(value)
                if value[end:].strip(" \\t\\r,}]"):       # that mark stood inside the value
                    raise ValueError
                value = str(read)
            except ValueError:      # an escape JSON does not know, or it goes on below
'''),
        ('''    text = re.sub(r'(?<=[{,])\\s*(?="[A-Za-z_ ]+"\\s*:)', "\\n", text)     # 1 key on a line
''', '''    # 1 key on a line, but none of those that a value holds between its own marks.
    text = re.sub(r'(?<=[{,])\\s*(?="[A-Za-z_ ]+"\\s*:)|("(?:[^"\\\\\\n]|\\\\.)*")',
                  lambda m: m.group(1) or "\\n", text)
'''),
        ('''    `as my round-1 finding (FINDING_ID: F003, SEVERITY: 0.6)` begins none: F003 took the rest
    of the finding that said so, its repair too (seat `cc2`, 2026-12-27).
    """
    fields = r"(?:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX|DESCRIPTION|FIND)"
''', '''    `as my round-1 finding (FINDING_ID: F003, SEVERITY: 0.6)` begins none: F003 took the rest
    of the finding that said so, its repair too (seat `cc2`, 2026-12-27). But a line that holds
    nothing behind the name except fields with a number, `[NEW] FINDING_ID: F004 | SEVERITY:
    0.7`, is a heading whatever the next line says: closing the case above had cost every
    finding of such a reply, and the test that held it (seat `fable`, the same day).
    """
    fields = r"(?:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX|DESCRIPTION|FIND)"
    alone = (r"(?i)\\W*[\\w-]+(?:\\W+(?:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX)\\W*[:=]\\W*[\\w.]+"
             r"(?:\\s*\\([^()\\n]*\\))?)+[\\s|*]*")
'''),
        ('''                          or re.search(r"(?i)\\b(?:DESCRIPTION|FIND)\\W*[:=]", m.group(1)))
''', '''                          or re.search(r"(?i)\\b(?:DESCRIPTION|FIND)\\W*[:=]", m.group(1))
                          or re.fullmatch(alone, m.group(1)))
'''),
    ],
    "bench/reference_runner_v3.py": [
        ('''    AND THE PROVEN ONES STAND BEHIND ALL OTHERS (seat `cc2`, 2026-12-27): sorted in between, they
    would have pushed 18 critical findings that no tool settled below the 10th row, in 7 of the
    51 archived runs (`for_a_person.py`).
''', '''    AND THE PROVEN ONES STAND BEHIND THE OTHERS OF THEIR GRADE (seats `cc2` and `fable`, 2026-12-27):
    sorted in between they pushed 18 critical findings that no tool settled below the 10th row, in 7
    archived runs; behind all others, 41 critical proven ones stood there in 15 (`for_a_person.py`).
'''),
        ('''    return waiting + proven
''', '''    return sorted(waiting + proven, key=lambda row: grave(row) < CRITICAL_SEVERITY_THRESHOLD)
'''),
    ],
    "bench/tests/test_status_vocabulary_catalogue.py": [
        ('''        Reviewer `cc2`, 2026-12-27: and the proven ones push none of the others down."""
''', '''        Reviewer `cc2`, 2026-12-27: and the proven ones push none of the others down. Reviewer
        `fable`, the same day: none of their grade, that is. Behind all others, 41 critical proven
        rows of 15 archived runs stood below the 10th row and lesser undecided ones above them."""
'''),
        ('''                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "severity": 0.8},
''', '''                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED",
                 "severity": rr.CRITICAL_SEVERITY_THRESHOLD},       # the level itself is critical
'''),
        ('''        assert listed == [ids[2], ids[1], ids[0], ids[4], ids[3], ids[6], ids[5]], listed
''', '''        assert listed == [ids[2], ids[1], ids[6], ids[5], ids[0], ids[4], ids[3]], listed
'''),
    ],
    "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py": [
        ('''        when it comes back after another repair (seat `fable`)."""
''', '''        when it comes back after another repair (seat `fable`), or after 2 others: all that
        were credited are kept, not the last ones."""
'''),
        ('''        for trial in (CURED, None, "INDETERMINATE_OTHER", CURED, NOT_CURED, CURED, "another repair", "the 1st again"):
            clear_stale_resolution_stamps(entry)        # what a new test in its place does
            if trial in ("another repair", "the 1st again"):
                entry["proposed_fix"] = first + "\\n" * (trial == "another repair")
                trial = CURED
''', '''        texts = {"another repair": first + "\\n", "a 3rd repair": first + "\\n\\n", "the 1st again": first}
        for trial in (CURED, None, "INDETERMINATE_OTHER", CURED, NOT_CURED, CURED, "another repair", "the 1st again",
                      "a 3rd repair", "the 1st again"):
            clear_stale_resolution_stamps(entry)        # what a new test in its place does
            if trial in texts:
                entry["proposed_fix"] = texts[trial]
                trial = CURED
'''),
        ('''        assert risk == [0.367] * 6 + [0.263] * 2
''', '''        assert risk == [0.367] * 6 + [0.263] * 2 + [0.194] * 2
'''),
    ],
    "bench/tests/test_fix_application_contract.py": [
        ('''    @pytest.mark.parametrize("form", ["a list", "TRUE"])
    def test_a_verdict_and_a_companion_are_no_findings(self, form, capsys):
''', '''    @pytest.mark.parametrize("indent", [2, None])
    def test_a_quotation_mark_that_is_not_escaped_ends_no_value(self, indent):
        """Seat `fable`, 2026-12-27: `"FIND": "it prints "x" and stops"` was stored as `it prints `,
        and a dict in a repair was taken apart into fields, 1 key on a line. The reader of the
        closing round stored both to the letter where each key stood on a line of its own."""
        old, new = 'return {"status": "ok"}', 'return {"status": "ok", "count": n}'
        row = {"FINDING_ID": "F001", "SEVERITY": 0.8, "FIND": 'it prints "x" and stops',
               "FOLLOW": "no", "FIX": _written(old, new), "VERIFIED": "TRUE"}
        [finding] = parse_findings("S", 0, json.dumps([row], indent=indent).replace('\\\\"', '"'))
        assert (finding.severity, finding.description, finding.proposed_fix) == (
            0.8, 'it prints "x" and stops', _emitted("m.py", old, new))

    @pytest.mark.parametrize("form", ["a list", "TRUE"])
    def test_a_verdict_and_a_companion_are_no_findings(self, form, capsys):
'''),
    ],
    "bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py": [
        ('''    ('it was said before.\\nThe entry "FINDING_ID: F003\\nSEVERITY: 0.50" has no description', "a = 2"),
''', '''    ('it was said before.\\nThe entry "FINDING_ID: F003\\nSEVERITY: 0.50" has no description', "a = 2"),
    # Seat `fable`, the same day: words behind the fields of such a line, and it is no heading.
    ("a is wrong.\\nIt is FINDING_ID: F003, SEVERITY: 0.6 over again, now in g.", "a = 2"),
'''),
        ('''    ("[NEW] FINDING_ID", " | SEVERITY: 0.7 | FIND: {} is wrong\\n")])
''', '''    ("[NEW] FINDING_ID", " | SEVERITY: 0.7 | FIND: {} is wrong\\n"),
    # Seat `fable`, 2026-12-27: these 2 were read until `cc2`'s case was closed, and then lost.
    ("[NEW] FINDING_ID", " | SEVERITY: 0.7\\nTARGET: m.py\\nDESCRIPTION: {} is wrong\\n"),
    ("[NEW] FINDING_ID", " | SEVERITY: HIGH (0.75) | FLAW_CLASS: 5 (correctness) | ABSTRACTION_INDEX: 0.4"
                         "\\n\\nIn m.py the following holds.\\nFIND: {} is wrong\\n")])
'''),
    ],
}
# The last change of the round. Until 2026-12-26 `sk_credited` held the hash of the last credited
# repair alone, a str (`since_the_closing_round.diff`), and a run carried on from such a checkpoint
# took it for 16 letters. 1 line for 1 line: the tool that cites lines of this file needs its count.
_CREDITED = '[*([_h16] if isinstance(_h16 := entry.get("sk_credited", ()), str) else _h16), _text]'
CHANGES["bench/reference_runner_v3.py"] += [
    ('                entry["sk_credited"] = [*entry.get("sk_credited", ()), _text]\n',
     '                entry["sk_credited"] = ' + _CREDITED + '\n'),
    ('        # 2nd credit. All credited ones are kept, because 1 may come back after another.\n',
     '        # 2nd credit. All credited ones are kept, because 1 may come back after another; an older checkpoint holds 1 str.\n'),
]
CHANGES["bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py"] += [(
    '''        assert said[:5] + said[6:7] == ["ADMISSIBLE"] * 4 + ["REJECTED", "ADMISSIBLE"]
''', '''        assert said[:5] + said[6:7] == ["ADMISSIBLE"] * 4 + ["REJECTED", "ADMISSIBLE"]

    def test_a_checkpoint_that_holds_1_credited_repair_alone_is_carried_on(self):
        """Seat `fable`, 2026-12-27. Until 2026-12-26 `sk_credited` was the hash of the last
        credited repair alone, a str. A run carried on from such a checkpoint took it for a
        list of its 16 letters, so the repair credited before the stop was credited a 2nd
        time when it came back after another one."""
        reg, carry = _mk_registry([1]), {}
        [entry] = reg.entries.values()
        entry["status"], first = "CONFIRMED", entry["proposed_fix"]
        risk = []
        for text in (first, first + "\\n", first):
            entry["proposed_fix"], entry["fix_efficacy"] = text, {"outcome": CURED}
            _evaluate_sk_for_findings(reg, TARGET_SRC, "toy_target.py", baseline=_BASELINE,
                                      round_idx=len(risk), rk_carry=carry)
            if not risk:                                # as the checkpoint of that day held it
                [entry["sk_credited"]] = entry["sk_credited"]
            risk.append(round(carry[1], 3))
        assert risk == [0.367, 0.263, 0.263]
        assert len(entry["sk_credited"]) == 2
'''),
]

# Marks that do not pair on a line: found after the rest, see the reply of the seat.
CHANGES["bench/runner_core.py"] += [('    # 1 key on a line, but none of those that a value holds between its own marks.\n    text = re.sub(r\'(?<=[{,])\\s*(?="[A-Za-z_ ]+"\\s*:)|("(?:[^"\\\\\\n]|\\\\.)*")\',\n                  lambda m: m.group(1) or "\\n", text)\n', '    shared = re.search(r\'(?i)"finding_id"\\s*:[^{}\\n]*,[ \\t]*"severity"\\s*:\', text)\n    # 1 key on a line, but none of those that a value holds between its own marks.\n    text = re.sub(r\'(?<=[{,])\\s*(?="[A-Za-z_ ]+"\\s*:)|("(?:[^"\\\\\\n]|\\\\.)*")\',\n                  lambda m: m.group(1) or "\\n", text)\n    if shared:      # fields on 1 line: where the marks of a line do not pair they say nothing\n        text = re.sub(                                      # of that, and each key begins a line\n            r\'(?m)^.*$\', lambda m: m.group() if len(re.findall(r\'(?<!\\\\)"\', m.group())) % 2 == 0\n            else re.sub(r\'(?<=[{,])[ \\t]*(?="[A-Za-z_ ]+"[ \\t]*:)\', "\\n", m.group()), text)\n')]
CHANGES["bench/tests/test_fix_application_contract.py"] += [('    @pytest.mark.parametrize("indent", [2, None])\n    def test_a_quotation_mark_that_is_not_escaped_ends_no_value(self, indent):\n', '    @pytest.mark.parametrize("words, indent", [\n        (\'the 5" disk fails\', None), (\'it says "x" and 5" more\', None),\n        (\'the row {"a": 1, "b": 2} on the 5" disk\', 2)])\n    def test_marks_that_do_not_pair_swallow_no_field(self, words, indent):\n        """Seat `fable`, 2026-12-27. With all on 1 line, a mark alone in the words was paired\n        with the 1st mark of the next key, and the repair was stored as words: where a reply\n        writes its fields on 1 line and the marks of a line do not pair, each key begins a\n        line, as it did before that day. Where each field has a line of its own, none does."""\n        row = {"FINDING_ID": "F001", "SEVERITY": 0.8, "FIND": words, "FOLLOW": "no",\n               "FIX": _written("a = 1", "a = 2"), "VERIFIED": "TRUE"}\n        [finding] = parse_findings("S", 0, json.dumps([row], indent=indent).replace(\'\\\\"\', \'"\'))\n        assert (finding.description, finding.proposed_fix) == (\n            words, _emitted("m.py", "a = 1", "a = 2"))\n\n    @pytest.mark.parametrize("indent", [2, None])\n    def test_a_quotation_mark_that_is_not_escaped_ends_no_value(self, indent):\n')]

ROWS = {
    "a reply written as JSON is read like 1 in lines": [
        ["bench/runner_core.py", "a quotation mark inside a damaged value ends it",
         'if value[end:].strip(" \\t\\r,}]"):', "if False:",
         "test_a_quotation_mark_that_is_not_escaped_ends_no_value"],
        ["bench/runner_core.py", "a key inside a damaged value is put on a line of its own",
         '''|("(?:[^"\\\\\\n]|\\\\.)*")',''', '''|(\\b\\B)',''',
         "test_a_quotation_mark_that_is_not_escaped_ends_no_value"],
    ],
    "what waits for a person is listed": [
        ["bench/reference_runner_v3.py", "a critical proven row stands behind every undecided one",
         "    return sorted(waiting + proven, key=lambda row: grave(row) < CRITICAL_SEVERITY_THRESHOLD)\n",
         "    return waiting + proven\n",
         "test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over"],
        ["bench/reference_runner_v3.py", "a row at the critical level itself stands among the lesser ones",
         "key=lambda row: grave(row) < CRITICAL_SEVERITY_THRESHOLD)", "key=lambda row: grave(row) <= CRITICAL_SEVERITY_THRESHOLD)",
         "test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over"],
    ],
    "only a repair that has cured moves the risk": [
        ["bench/reference_runner_v3.py", "only the last 2 credited repairs are kept",
         _CREDITED, _CREDITED + '[-2:]',
         "test_a_new_test_does_not_bring_the_same_repair_a_2nd_credit"],
        ["bench/reference_runner_v3.py", "the 1 hash of an older checkpoint is taken for its letters",
         _CREDITED, '[*entry.get("sk_credited", ()), _text]',
         "test_a_checkpoint_that_holds_1_credited_repair_alone_is_carried_on"],
    ],
    "a name in a sentence or in code begins no finding": [
        ["bench/runner_core.py", "a name whose line holds only its fields begins none when the next line is no field",
         "                          or re.fullmatch(alone, m.group(1)))\n", "                          or False)\n",
         "test_a_name_behind_words_begins_a_finding_where_its_fields_follow"],
        ["bench/runner_core.py", "words behind the fields on the line of a name make no difference",
         '''r"(?:\\s*\\([^()\\n]*\\))?)+[\\s|*]*")''', '''r"(?:\\s*\\([^()\\n]*\\))?)+.*")''',
         "test_a_name_quoted_in_a_sentence_or_in_code_begins_no_finding"],
    ],
}
#: Rows that pointed at a line I changed: (group, title) -> the old text as it stands now (and the new one, where given).
ROWS.setdefault('a reply written as JSON is read like 1 in lines', []).extend([['bench/runner_core.py', 'marks that do not pair on a line hide the keys behind them', 'r\'(?<!\\\\)"\', m.group())) % 2 == 0', 'r\'(?<!\\\\)"\', m.group())) % 2 < 2', 'test_marks_that_do_not_pair_swallow_no_field'], ['bench/runner_core.py', 'a line whose marks do not pair is taken apart where each field has a line of its own', '    if shared:      # fields on 1 line', '    if True:        # fields on 1 line', 'test_marks_that_do_not_pair_swallow_no_field']])

REWRITTEN = {
    ('only a repair that has cured moves the risk', "a repair that comes back after another one is credited again"): _CREDITED,
    ("what waits for a person is listed", "the proven ones stand before the undecided ones"): (
        "    return sorted(waiting + proven, key=lambda row: grave(row) < CRITICAL_SEVERITY_THRESHOLD)\n",
        "    return sorted(proven + waiting, key=lambda row: grave(row) < CRITICAL_SEVERITY_THRESHOLD)\n"),
    ("a reply written as JSON is read like 1 in lines", "damaged JSON on 1 line is not taken apart"):
        """    # 1 key on a line, but none of those that a value holds between its own marks.
    text = re.sub(r'(?<=[{,])\\s*(?="[A-Za-z_ ]+"\\s*:)|("(?:[^"\\\\\\n]|\\\\.)*")',
                  lambda m: m.group(1) or "\\n", text)
""",
}

REGISTER = "bench/directives/universal/archived_run_confounds.json"
NOT_READ = {"sim45_memory_20260830T161215Z": "a run with 19 findings; its 24 answers stand only in its 4 round files, 4 of them cut short, "
                                             "so none is read again and nothing is counted for it"}
SAID = ("Since 2026-12-27 an answer is stored as it was written (_parse_findings_core and its helpers in",
        "Since 2026-12-27 the reader keeps what is counted below (_parse_findings_core and its helpers in")
ALSO = ["1 more run with findings could not be read again at all, and nothing below says anything of it:",
        "it is named under `runs_that_could_not_be_read_again` (experimental_notes/seat_evidence/",
        "last_look_the_10_repairs_2026-12-27/d_run_folders_left_out.py)."]


def register(check):
    path = REPO / REGISTER
    raw = path.read_text()
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) + "\n" == raw, "the register is not written as expected"
    entry = next(c for c in data["confounds"] if c["id"] == "changed-or-lost-by-the-reader-of-the-answers")
    if entry.get("runs_that_could_not_be_read_again") == NOT_READ:
        print(f"in:      {REGISTER}: the run that could not be read again")
        return
    print(f"{'missing' if check else 'applied'}: {REGISTER}: the run that could not be read again, and 1 sentence")
    if check:
        return
    assert entry["corrected_going_forward"][0] == SAID[0]
    entry["corrected_going_forward"][0] = SAID[1]
    entry["what"] += ALSO
    entry["runs_that_could_not_be_read_again"] = NOT_READ
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    check = "--check" in sys.argv
    register(check)
    for file, changes in CHANGES.items():
        path = REPO / file
        text = path.read_text()
        for old, new in changes:
            if new in text:
                print(f"in:      {file}: {new.strip().splitlines()[0][:70]}")
                continue
            assert text.count(old) == 1, f"{file}: the old text stands {text.count(old)} times: {old[:80]!r}"
            print(f"{'missing' if check else 'applied'}: {file}: {new.strip().splitlines()[0][:70]}")
            text = text.replace(old, new)
        if not check:
            path.write_text(text)
    path = REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json"
    raw = path.read_text()
    data = json.loads(raw)
    added = 0
    for group, rows in ROWS.items():
        for row in rows:
            if row not in data[group]["cases"]:
                assert (REPO / row[0]).read_text().count(row[2]) == 1 or check, f"the old text of {row[1]!r} does not stand exactly once"
                data[group]["cases"].append(row)
                added += 1
    for (group, title), old in REWRITTEN.items():
        row = next(r for r in data[group]["cases"] if r[1] == title)
        old, new = old if isinstance(old, tuple) else (old, row[3])
        if row[2:4] != [old, new]:
            assert (REPO / row[0]).read_text().count(old) == 1 or check, f"the new old text of {title!r} does not stand exactly once"
            row[2:4] = [old, new]
            added += 1
    print(f"deliberate faults: {added} row(s) {'missing or to rewrite' if check else 'added or rewritten'}")
    if added and not check:
        indent = len(raw.split("\n")[1]) - len(raw.split("\n")[1].lstrip())
        path.write_text(json.dumps(data, indent=indent, ensure_ascii=raw.isascii()) + ("\n" if raw.endswith("\n") else ""))
