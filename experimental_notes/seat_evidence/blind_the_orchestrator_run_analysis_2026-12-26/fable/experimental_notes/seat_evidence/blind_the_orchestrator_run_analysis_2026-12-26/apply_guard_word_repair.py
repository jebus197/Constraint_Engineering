# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8fe341637e6f7b8694c6d43d67f6bfe28b3729bd139b4f621d08860365081b5e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Apply the smaller repair of pf:93ec621daba0 to bench/falsifier_verify.py and its test to the existing test file."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
def swap(rel, old, new):
    p = REPO / rel; t = p.read_text()
    if new in t: print("already applied:", rel); return
    assert t.count(old) == 1, (rel, t.count(old)); p.write_text(t.replace(old, new)); print("applied:", rel)
swap("bench/falsifier_verify.py",
'''        if re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                     stderr, re.IGNORECASE):
            return "ERROR"
''',
'''        # ... UNLESS THE SAME LINE DECLARES THE FAULT (2026-12-26, pf:93ec621daba0).
        # `guard` is also a word of the code under review: "FALSIFIED: the duplicate
        # guard accepted a repeat" was read as broken equipment in the orchestrator
        # run. A line that says NOT FALSIFIED declares nothing and stays an ERROR.
        _said = re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b[^\\n]*",
                          stderr, re.IGNORECASE)
        if _said and not (
                re.search(r"(?<![A-Z_])FALSIFIED\\b", _said.group(0))
                and not re.search(r"\\bNOT[\\s_-]?FALSIFIED\\b", _said.group(0),
                                  re.IGNORECASE)):
            return "ERROR"
''')
swap("bench/tests/test_exp43_fixes.py",
'''        assert _read_verdict(
            "", "AssertionError: test setup failed: policy was not mutated", 1) == "ERROR"
''',
'''        assert _read_verdict(
            "", "AssertionError: test setup failed: policy was not mutated", 1) == "ERROR"

    def test_a_guard_word_in_a_line_that_declares_the_fault_is_no_breakage(self):
        """pf:93ec621daba0 (2026-12-26): `guard` is a word of the reviewed code too."""
        from bench.falsifier_verify import _read_verdict
        said = "AssertionError: FALSIFIED: the duplicate guard accepted a repeat"
        assert _read_verdict("", said, 1) == "CONFIRMED"
        # the same words without the declaration, and a denial, stay breakage
        assert _read_verdict("", "AssertionError: the duplicate guard accepted a repeat", 1) == "ERROR"
        assert _read_verdict("", "AssertionError: NOT FALSIFIED, the guard held", 1) == "ERROR"
        # FALSIFIED printed elsewhere does not take a setup failure out of the rule
        assert _read_verdict("FALSIFIED", "AssertionError: setup failed: no target", 1) == "ERROR"
''')
