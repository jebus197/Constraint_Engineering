# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0a4f6469c90488e9d994f8571ac592bf146125b8822107243302eb65894c0d36
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The repair of `_repair_beside_the_marks` (B2), as an exact replacement (the Edit tool is not
granted here). Each old text must stand exactly once. Run once from the project folder."""
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[3]


def swap(rel, old, new):
    path = REPO / rel
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (rel, text.count(old), old[:70])
    path.write_text(text.replace(old, new), encoding="utf-8")
    print("changed", rel)


swap("bench/runner_core.py",
     '''    marks = extract_field_envelopes(reply)[0]
    ends = [mark.start for mark in marks[1:]] + [len(reply)]
    texts = [reply[mark.end:end] for mark, end in zip(marks, ends) if mark.owner == owner]
    found = (_repair_under(label, text) for text in texts
             for label in _PLAIN_FIX.finditer(text))
    return next(filter(None, found), "")
''',
     '''    marks = extract_field_envelopes(reply)[0]
    ends = [mark.start for mark in marks[1:]] + [len(reply)]
    texts = [_own_text(owner, reply[mark.end:end])
             for mark, end in zip(marks, ends) if mark.owner == owner]
    found = (_repair_under(label, text) for text in texts
             for label in _PLAIN_FIX.finditer(text)
             if not re.search(r"\\bC\\d{4,}\\b", label.group()))
    return next(filter(None, found), "")
''')

swap("bench/runner_core.py",
     '''def _repair_beside_the_marks(owner: str, reply: str) -> str:
''',
     '''#: A line that begins a finding written without marks.
_A_FINDING_BEGINS = re.compile(
    r"^[^\\w\\n]*(?:\\d+[^\\w\\n]+)?\\*{0,2}FINDING[\\s_-]*ID\\b[^\\n]*$", re.IGNORECASE | re.MULTILINE)


def _own_text(owner: str, text: str) -> str:
    """`text` behind a mark of `owner`, as far as another finding begins in it.

    Seat `fable`, joint round of 2026-12-26: the text behind the last mark runs to the end of
    the reply, so a finding made of marks that had no repair took the one of the next finding,
    where that was written without marks, and both were filed with it. A line FIX that names a
    finding of the register (`PROPOSED_FIX: C0011`, the form the request for a repair asks
    for) is said of that finding and is passed over by the caller for the same reason.
    """
    mine = owner.strip("` ").upper()
    for head in _A_FINDING_BEGINS.finditer(text):
        if mine not in head.group().upper():
            return text[:head.start()]
    return text


def _repair_beside_the_marks(owner: str, reply: str) -> str:
''')

swap("bench/tests/test_fix_application_contract.py",
     '''    def test_a_block_that_is_not_under_the_label_is_none(self, behind):
        """And the repair of the next finding is not taken for it."""
        assert self._repairs(behind, f"FIX:\\n{self.C}") == ["", _emitted("m.py", "c = 3", "c = 30")]
''',
     '''    def test_a_block_that_is_not_under_the_label_is_none(self, behind):
        """And the repair of the next finding is not taken for it."""
        assert self._repairs(behind, f"FIX:\\n{self.C}") == ["", _emitted("m.py", "c = 3", "c = 30")]

    @pytest.mark.parametrize("behind", [
        "\\nFINDING_ID: F2\\nSEVERITY: 0.5\\nDESCRIPTION: c is wrong\\nFIX:\\n" + C,
        "\\n### 2. FINDING_ID: F2\\nSEVERITY: 0.5\\nDESCRIPTION: c is wrong\\nPROPOSED_FIX:\\n" + C,
        "\\nPROPOSED_FIX: C0011\\n" + C,
        "\\nFIX of C0011, quoted for comparison:\\n" + C])
    def test_the_repair_of_another_finding_further_down_is_not_taken(self, behind):
        """Seat `fable`, joint round of 2026-12-26. The text behind the last mark of a finding
        runs to the end of the reply: one made of marks, without a repair, was filed with the
        repair of the next finding where that was written without marks, and with the repair
        sent for a finding of the register (`PROPOSED_FIX: C0011`, as the request asks)."""
        out = parse_findings("S", 0, self._marked("F1", "a is wrong") + behind)
        assert [f.proposed_fix for f in out if f.finding_id == "S_F1"] == [""]
        assert [f.proposed_fix for f in out if f.finding_id == "S_F2"] in (
            [], [_emitted("m.py", "c = 3", "c = 30")])
        if "PROPOSED_FIX: C0011" in behind:
            assert repair_sent_for("C0011", behind) == _emitted("m.py", "c = 3", "c = 30")

    def test_its_own_name_written_again_does_not_cut_its_repair_off(self):
        [stored] = self._repairs("\\nFINDING_ID: F1\\nFIX:\\n" + self.A)
        assert stored == _emitted("m.py", "a = 1", "a = 10")
''')
