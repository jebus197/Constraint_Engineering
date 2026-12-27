# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a1274ae50b38ee8cc34668b30bad32410dba6a1946cbf4e8dbb06e32e5192a3a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies the reason a person is given for a test that was sent back (`FindingRegistry.resolve`)
and its test. Exact-match, once; a 2nd run changes nothing."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
f = ROOT / "bench/reference_runner_v3.py"
s = f.read_text(encoding="utf-8")
old = '''            entry.setdefault(
                "hil_reason",
                f"falsifier {entry.get('falsifier_verdict')}: the instrument "
                f"never ran, so {status!r} would record a result nothing "
                f"produced — equipment failure is UNRESOLVED (HIL + re-routing)")
'''
new = '''            # SAY WHICH, HERE TOO (seat `fable`, 2026-12-26). Since pf:97547ecf3edd an ERROR
            # is also the yes of a test that can only say yes. That test ran. Its author is
            # told so (`_rejection_lines`), and the person who reads the list at the end was
            # told that the instrument never ran.
            from bench.falsifier_verify import cannot_say_no as _cannot_say_no
            _only_yes = (_cannot_say_no(entry.get("falsifier_code") or "")
                         if entry.get("falsifier_verdict") == "ERROR" else "")
            entry.setdefault(
                "hil_reason",
                (f"falsifier ERROR: the test ran and was sent back, because {_only_yes}. "
                 f"It shows nothing, so {status!r} would record a result nothing "
                 f"produced — UNRESOLVED (HIL + re-routing)") if _only_yes else
                f"falsifier {entry.get('falsifier_verdict')}: the instrument "
                f"never ran, so {status!r} would record a result nothing "
                f"produced — equipment failure is UNRESOLVED (HIL + re-routing)")
'''
if "SAY WHICH, HERE TOO" not in s:
    assert s.count(old) == 1, s.count(old)
    f.write_text(s.replace(old, new), encoding="utf-8"); print("runner: repaired")
else:
    print("runner: already repaired")

t = ROOT / "bench/tests/test_status_vocabulary_catalogue.py"
s = t.read_text(encoding="utf-8")
old = '''    def test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over(self):
'''
new = '''    def test_a_test_that_was_sent_back_is_not_called_one_that_never_ran(self):
        """Seat `fable`, 2026-12-26. A test that can only say yes ran, and its yes is an ERROR
        (pf:97547ecf3edd). With a CONFIRM vote on the same finding, the person was told that
        the instrument never ran, while the author was told that it ran and was sent back."""
        only_yes = "x = 1\\nassert x == 2, 'the sum is wrong'\\nprint('FALSIFIED: the sum')\\n"
        for code, says, not_says in ((only_yes, "ran and was sent back", "never ran"),
                                     ("import nothing_there\\n", "never ran", "sent back")):
            reg, (cid,) = _registry(severity=0.8)
            reg.entries[cid].update(falsifier_code=code, falsifier_verdict="ERROR")
            reg.resolve(cid, "CONFIRMED", 1, adjudicator="tool")    # as the vote is passed
            (row,) = rr.findings_for_a_person(reg)
            assert row["status"] == "UNCONFIRMED", row
            assert says in row["message"] and not_says not in row["message"], row["message"]

    def test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over(self):
'''
if "test_a_test_that_was_sent_back_is_not_called_one_that_never_ran" not in s:
    assert s.count(old) == 1, s.count(old)
    t.write_text(s.replace(old, new), encoding="utf-8"); print("test: added")
else:
    print("test: already there")
