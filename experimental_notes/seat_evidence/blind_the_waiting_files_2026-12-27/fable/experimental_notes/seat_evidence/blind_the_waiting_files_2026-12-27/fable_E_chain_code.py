# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6ccdcb455e791b89153160d70388a665495b03dcdecea5cc9f1a44a593920fc2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: call the new chain test directly, as delivered and with the break of the record applied."""
import importlib.util, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
spec = importlib.util.spec_from_file_location("arc_tests", REPO / "bench/tests/test_arc_containment_gates_2026-09-08.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def run():
    out = []
    for code, goes_on in [(0, True), (1, False), (42, False), (130, False)]:
        try:
            m.test_a_leg_that_ends_with_another_code_stops_the_chain(code, goes_on); out.append("passed")
        except AssertionError:
            out.append("FAILED")
    return out
print("as delivered:        ", run())
real = m.SCRIPT
broken = pathlib.Path(__import__("tempfile").mkdtemp()) / "arc_sequencer.sh"
broken.write_text(real.read_text().replace("[ $RC -eq 0 ] || halt", "[ $RC -ge 0 ] || halt"))
m.SCRIPT = broken
m._line = lambda begins, _l=m._line: _l("[ $RC -ge 0 ]" if begins == "[ $RC -eq 0 ]" else begins)
print("with the check broken:", run())
