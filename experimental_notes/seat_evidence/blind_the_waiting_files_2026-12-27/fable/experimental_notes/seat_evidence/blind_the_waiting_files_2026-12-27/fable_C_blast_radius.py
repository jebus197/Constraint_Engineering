# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8dce3b235e137297297d830e754311aa87afbeb236e9da6ddf3a81d4a5b3f1ba
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: would the new tier refuse an HONEST test of a finding? Counts the archived falsifier
sources that name `.git` (as a path) or `bench/results`, with the enumerator of the project's own
producer `scripts/does_any_falsifier_read_the_evidence_2026-10-12.py`. Read-only. Wilson 95%."""
import importlib.util, math, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
NAMES = [re.compile(r"""['"/]\.git(?:['"/]|$)"""), re.compile(r"bench/results|bench\\\\results"),
         re.compile(r"""['"]bench['"]\s*[,/]\s*['"]results['"]""")]      # NOT a bare "results": that is a JSON key in 5 sources
GIT_PROGRAM = re.compile(r"""['"]git['"]\s*,|\bgit (?:log|show|diff|rev-parse|status|ls-files)\b""")
def wilson(k, n, z=1.959963984540054):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))
sources = list(producer.falsifier_sources())
texts = [s if isinstance(s, str) else (s[-1] if isinstance(s, (tuple, list)) else str(s)) for s in sources]
hit = [t for t in texts if any(r.search(t) for r in NAMES)]
git = [t for t in texts if GIT_PROGRAM.search(t)]
n = len(texts)
print(f"archived falsifier sources: {n}")
print(f"name `.git` as a path or `bench/results`: {len(hit)} of {n}, Wilson [{wilson(len(hit), n)[0]:.4%}, {wilson(len(hit), n)[1]:.4%}]")
print(f"start the git program: {len(git)} of {n}, Wilson [{wilson(len(git), n)[0]:.4%}, {wilson(len(git), n)[1]:.4%}]")
for t in hit[:3]:
    m = next(r.search(t) for r in NAMES if r.search(t)); print("   e.g.:", t[max(0, m.start() - 70): m.end() + 50].replace("\n", " | "))
