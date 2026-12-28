# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 13910816224249e0f15dd706fd1052b3cbd6be6a96b490e8d36c973f98f38427
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Re-run of the other seat's finding 7(a), seat cc2: the chain's `[ $RC -eq 0 ] || halt` line is held by
`test_the_chain_goes_on_only_after_the_code_0` (renamed by the brief). Calls it for codes 0, 1, 42, 130
against bench/arc_sequencer.sh as it stands, then against a copy whose line no longer halts."""
import importlib.util, pathlib, re, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("arc_tests", REPO / "bench/tests/test_arc_containment_gates_2026-09-08.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def play():
    out = []
    for code in (0, 1, 42, 130):
        try:
            m.test_the_chain_goes_on_only_after_the_code_0(code); out.append("passed")
        except AssertionError:
            out.append("FAILED")
    return out
print("line:", m._line("[ $RC -eq 0 ]"))
print("as delivered:", play())
src = m.SCRIPT.read_text()
line = m._line("[ $RC -eq 0 ]")
broken = pathlib.Path(tempfile.mkdtemp()) / "arc_sequencer.sh"
broken.write_text(src.replace(line, "[ $RC -eq 0 ] || true", 1))
m.SCRIPT = broken
print("with the line no longer halting:", play())
