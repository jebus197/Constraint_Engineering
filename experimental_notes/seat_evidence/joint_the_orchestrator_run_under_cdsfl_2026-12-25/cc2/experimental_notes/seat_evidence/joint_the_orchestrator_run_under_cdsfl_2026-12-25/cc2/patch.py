# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a0d906d655f5c191fab3c208606aa993eb956bb0a8441083cbf16c5cddbb662a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Exact, single-occurrence replacement: python3 patch.py FILE OLD_FILE NEW_FILE"""
import pathlib, sys
f, old, new = (pathlib.Path(a) for a in sys.argv[1:4])
text, o, n = f.read_text(encoding="utf-8"), old.read_text(encoding="utf-8"), new.read_text(encoding="utf-8")
assert text.count(o) == 1, f"{f}: the old text occurs {text.count(o)} times"
f.write_text(text.replace(o, n), encoding="utf-8")
print("patched", f)
