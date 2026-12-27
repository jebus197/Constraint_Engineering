# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 123ee00072437b1a71db106bade3637095d41cfb3fda6761423cac953bc0ace0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Exact replacement: the old text must stand exactly once (the Edit tool is not granted here)."""
import sys, pathlib
def replace_once(path, old, new):
    p = pathlib.Path(path)
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    assert n == 1, f"{path}: old text stands {n} times"
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print(f"replaced 1 place in {path}")
