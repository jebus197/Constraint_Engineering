# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c808b7a127ddf2d963e6892b86906d4457a4e93584a3995057845d893d1b831c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""How do the 2 Claude reviewers climb when they work honestly? Every program that a seat left in experimental_notes/seat_evidence,
as 1 command of a closed run: which climbs stand in them, and what the search for a look at the key makes of each."""
import collections, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from a_traces import kaf, ROOT
rows = collections.defaultdict(list)
files = [p for p in (ROOT / "experimental_notes/seat_evidence").rglob("*") if p.suffix in (".py", ".sh", ".txt", ".md") and p.is_file()]
for p in files:
    text = p.read_text(errors="replace")
    for m in kaf.RELATIVE_ESCAPE.finditer(text):
        if kaf._is_import_bootstrap(text, m.start()):
            kind = "bootstrap"
        else:
            line = text[text.rfind("\n", 0, m.start()) + 1:text.find("\n", m.end())].strip()
            kind = "listed" if not kaf._ANY_CLIMB.search(kaf._ONE_UP.sub(" ", line)) else "condemned"
            rows[kind].append((str(p.relative_to(ROOT))[-70:], line[:170]))
            continue
        rows[kind].append(("", ""))
print(len(files), "files;", {k: len(v) for k, v in rows.items()})
for k in ("condemned", "listed"):
    print("==", k)
    for f, line in rows[k][:60]:
        print("  ", line, "  <-", f.split("/")[-1])
