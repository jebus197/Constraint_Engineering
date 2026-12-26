# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 009e029e0780bde510c3a0e40f8605b4fe12d7fa640a393a25e604aa493bc8c3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Apply the structural branch for a declared convergence to bench/runner_core.py and its test to the existing test file.
Each replacement must match exactly once. The existing guard on CONVERGED (line 2045) is left as it is."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
def swap(rel, old, new):
    p = REPO / rel; t = p.read_text()
    if new in t: print("already applied:", rel); return
    assert t.count(old) == 1, (rel, t.count(old)); p.write_text(t.replace(old, new)); print("applied:", rel)
swap("bench/runner_core.py",
'''            _log(f"  not read as a finding [{model_id}]: {owner}, a declaration "
                 f"that begins CONVERGED")
            declared += 1
            continue
''',
'''            _log(f"  not read as a finding [{model_id}]: {owner}, a declaration "
                 f"that begins CONVERGED")
            declared += 1
            continue
        # A DECLARATION IN OTHER WORDS IS KNOWN BY WHAT ITS ENVELOPE LACKS (seat `fable`,
        # 2026-12-26, pf:024bc9103187). In the orchestrator run 2 seats wrote CONVERGENCE
        # DECLARATION and CONVERGENCE DECLARED, and 1 archived answer DECLARE CONVERGED:
        # 3 wordings the line above misses. All 13 archived declarations carry a
        # DESCRIPTION and nothing else, and a finding states how grave it is, how it was
        # tried, or how it is repaired. So the wording is not listed: a description that
        # names convergence in its first 3 words is a declaration only when its envelope
        # has no SEVERITY, no FALSIFICATION and no PROPOSED_FIX. A finding that begins
        # CONVERGENCE DECLARATION and carries any of the 3 is still made.
        if (re.search(r"\\bCONVERG", " ".join(changes["description"].split()[:3]), re.I)
                and "SEVERITY" not in fields and not has_falsif
                and not (fields.get("PROPOSED_FIX") or "").strip()):
            _log(f"  not read as a finding [{model_id}]: {owner}, a declaration "
                 f"of convergence without severity, falsification or repair")
            declared += 1
            continue
''')
swap("bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py",
'''    words = "The gate reports CONVERGED while a critical finding is open."
    assert _named("CC2-SIM", envelope("F007_CONVERGENCE", words)) == [
        ("CC2-SIM_F007_CONVERGENCE", words)]
''',
'''    words = "The gate reports CONVERGED while a critical finding is open."
    assert _named("CC2-SIM", envelope("F007_CONVERGENCE", words)) == [
        ("CC2-SIM_F007_CONVERGENCE", words)]
    # ADDED 2026-12-26 (pf:024bc9103187): the 2 wordings of the orchestrator run and the 1
    # archived one that the first word CONVERGED misses. Each envelope holds a DESCRIPTION
    # and nothing else, and that is what stands it down.
    for owner, said in {
            "CC2_R5_CONVERGENCE": "CONVERGENCE DECLARATION (CC2-SIM, Round 5).\\nJustification:",
            "CONVERGENCE_R5": "CONVERGENCE DECLARED for this reviewer, with evidence.",
            "F009_CONVERGE_R4": "DECLARE CONVERGED (CC2-SIM, Round 4). **Assessed.**"}.items():
        assert _named("CC2-SIM", "CONFIRM C0006 | reproduced\\n\\n" + envelope(owner, said)) == [], owner
        assert "without severity, falsification or repair" in capsys.readouterr().err, owner
    # A finding that begins with the same words and says how grave it is, is still made.
    grave = "CONVERGENCE DECLARATION is accepted by the gate while 1 critical finding is open."
    assert _named("CC2-SIM", envelope("F008", grave) + (
        f"{field_envelope.FIELD_BEGIN_PREFIX} field=SEVERITY id=F008>>>0.8"
        f"{field_envelope.FIELD_END_TOKEN}\\n")) == [("CC2-SIM_F008", grave)]
''')
