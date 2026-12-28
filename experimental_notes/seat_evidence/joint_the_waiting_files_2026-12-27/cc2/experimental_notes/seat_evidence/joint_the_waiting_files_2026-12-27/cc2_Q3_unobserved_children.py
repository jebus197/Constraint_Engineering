# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9fa2f4a5dab2fcee65284e0ad896fbcfaa0d337b354e60fe9b39b677c90a4841
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q3, seat cc2: how many archived falsifier sources start a child Python the observer cannot follow
(isolation flags -I/-E/-S, or an explicit env= that may drop PYTHONPATH)? Same corpus as
cc2_Q3_blast_radius.py. Wilson 95% by statsmodels."""
import importlib.util, pathlib, re
from statsmodels.stats.proportion import proportion_confint
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
texts = [s if isinstance(s, str) else (s[-1] if isinstance(s, (tuple, list)) else str(s)) for s in producer.falsifier_sources()]
n = len(texts)
FLAG = re.compile(r"""(?:sys\.executable|['"]python3?['"])\s*,\s*['"]-[a-zA-Z]*[IES][a-zA-Z]*['"]|python3?\s+-[a-zA-Z]*[IES]\b""")
ENV = re.compile(r"""(?:subprocess\.\w+|Popen)\([^)]*\benv\s*=""", re.S)
def w(k):
    lo, hi = proportion_confint(k, n, method="wilson"); return f"{k} of {n}, Wilson [{lo:.4%}, {hi:.4%}]"
f = [t for t in texts if FLAG.search(t)]
e = [t for t in texts if ENV.search(t)]
print(f"archived sources: {n}")
print(f"start a child Python with -I/-E/-S: {w(len(f))}")
print(f"start a child with an explicit env=: {w(len(e))}")
for t in (f + e)[:4]:
    m = FLAG.search(t) or ENV.search(t); print("   e.g.:", t[max(0, m.start() - 40): m.end() + 60].replace("\n", " | ")[:180])
