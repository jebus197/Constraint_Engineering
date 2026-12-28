# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b0eb4235606346b439aeb098edfe0e913f2dac89bea0ca7afc4a7ab05a55e5a5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q3, seat cc2: how many archived falsifier sources start a RECURSIVE reader (grep -r/-R, find, tar,
rsync, cp -r, du, ls -R, zip -r, rg) in a child, which would descend into `.git` or `bench/results` when
handed a folder above them? Same corpus as cc2_Q3_blast_radius.py. Wilson 95% by statsmodels."""
import importlib.util, pathlib, re
from statsmodels.stats.proportion import proportion_confint
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
texts = [s if isinstance(s, str) else (s[-1] if isinstance(s, (tuple, list)) else str(s)) for s in producer.falsifier_sources()]
SPAWN = re.compile(r"subprocess|os\.system|os\.popen|Popen|check_output")
REC = re.compile(r"""['"\s](?:grep|egrep|rg)['"]?\s*,?\s*['"]?-[a-zA-Z]*[rR]|['"\s]find['"]?\s*[, ]|['"\s](?:tar|rsync|du|zip)['"\s]|['"\s]cp['"]?\s*,?\s*['"]?-[a-zA-Z]*[rR]|['"\s]ls['"]?\s*,?\s*['"]?-[a-zA-Z]*R""")
hits = [t for t in texts if SPAWN.search(t) and REC.search(t)]
n, k = len(texts), len(hits)
lo, hi = proportion_confint(k, n, method="wilson")
print(f"archived falsifier sources starting a recursive reader in a child: {k} of {n}, Wilson [{lo:.4%}, {hi:.4%}]")
for t in hits[:5]:
    m = REC.search(t); print("   e.g.:", t[max(0, m.start() - 80): m.end() + 60].replace("\n", " | ")[:200])
