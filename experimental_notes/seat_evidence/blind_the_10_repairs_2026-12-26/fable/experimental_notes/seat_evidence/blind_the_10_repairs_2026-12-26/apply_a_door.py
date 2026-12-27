# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5e0f206e1404106c421570cc2b78c278f347b10fee3ad365782bb2403c982877
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies the rule that shuts the 2nd door for a vote (`_update_finding_statuses`) and its test.
Exact-match, once; a 2nd run changes nothing."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
f = ROOT / "bench/reference_runner_v3.py"
s = f.read_text(encoding="utf-8")
old = '''        _exec_backed = (entry.get("falsifier_verdict") == "CONFIRMED"
                        or bool(entry.get("bugzilla_verified")))
        if (entry["status"] in ("CONFIRMED", "CORROBORATED")
'''
new = '''        # A VERIFIED REPAIR DOES NOT SHOW THE FAULT (seat `fable`, 2026-12-26). The checks of
        # the Bugzilla loop say that the repaired file is clean. They closed a finding that
        # only a model's word supported, as a tool's doing: since the vote of CC2v lands as
        # CORROBORATED (pf:271d3c78b6c2), that was the way left for a vote to reach CLOSED
        # (experimental_notes/seat_evidence/blind_the_10_repairs_2026-12-26/
        # a_the_2nd_door_for_a_vote.py; 94 archived closures stand so, none since July). So
        # the checks count for a finding that a tool has confirmed, and a CORROBORATED one
        # closes when its own test has. It keeps `bugzilla_verified` and ends where a person
        # is shown it.
        _exec_backed = (entry.get("falsifier_verdict") == "CONFIRMED"
                        or (bool(entry.get("bugzilla_verified"))
                            and entry["status"] == "CONFIRMED"))
        if (entry["status"] in ("CONFIRMED", "CORROBORATED")
'''
if "A VERIFIED REPAIR DOES NOT SHOW THE FAULT" not in s:
    assert s.count(old) == 1, s.count(old)
    f.write_text(s.replace(old, new), encoding="utf-8"); print("runner: repaired")
else:
    print("runner: already repaired")

t = ROOT / "bench/tests/test_a_models_word_does_not_close_a_finding_2026-11-03.py"
s = t.read_text(encoding="utf-8")
old = '''    def test_the_string_form_of_the_claim_is_also_refused(self, rr3):
'''
new = '''    def test_a_vote_and_a_verified_repair_do_not_close_either(self, rr3):
        """Seat `fable`, 2026-12-26. The checks of the Bugzilla loop show that a repair is
        clean, not that there was a fault. With the vote of CC2v landing as CORROBORATED
        (pf:271d3c78b6c2) they were the door left for a vote: no test, 1 vote, a repair that
        passes ruff, mypy and bandit, and the finding stood CLOSED as a tool's doing."""
        e = _run(rr3, status="CORROBORATED", bugzilla_verified=True)
        assert e["status"] == "CORROBORATED", (
            f"a finding that no test ever showed closed on its repair's style checks: {e}")
        assert e["bugzilla_verified"] is True       # what the checks found is kept
        # Its own test confirms it: now the same entry closes.
        e = _run(rr3, status="CORROBORATED", bugzilla_verified=True,
                 falsifier_verdict="CONFIRMED")
        assert e["status"] == "CLOSED", e["status"]

    def test_the_string_form_of_the_claim_is_also_refused(self, rr3):
'''
if "test_a_vote_and_a_verified_repair_do_not_close_either" not in s:
    assert s.count(old) == 1, s.count(old)
    t.write_text(s.replace(old, new), encoding="utf-8"); print("test: added")
else:
    print("test: already there")
