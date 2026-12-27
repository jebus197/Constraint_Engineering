# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f1badfaf558dfc0f49ece09d137d28cc24214a254aba8d04ae8e3fa50b3cd403
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B1(a): stored answers in which `FINDING_ID:` stands after words on its line and is followed, within
6 lines, by labelled lines of a finding (SEVERITY / DESCRIPTION / FLAW_CLASS at a line's head).
Those are the places the new head-of-line rule passes over while the old split began a finding there.
Prints counts over every stored answer (each once, by `registers.answers`) and up to 12 examples."""
import json, pathlib, re, sys, collections
EV = pathlib.Path(__file__).resolve().parents[3] / "experimental_notes/evidence/the_10_repairs_2026-12-26"
sys.path.insert(0, str(EV))
from registers import answers  # noqa: E402
PAT = r'\*{0,2}[Ff][Ii][Nn][Dd][Ii][Nn][Gg][\s_-]*[Ii][Dd]\*{0,2}\s*[:=\-]\s*'
HEAD = re.compile(rf'(?m)(?:^|[|｜]>)[^\w\n]*(?:\d+[^\w\n]+)?({PAT})')
ANY = re.compile(PAT)
LABELLED = re.compile(r'(?m)^[^\w\n]*(?:SEVERITY|DESCRIPTION|FLAW_CLASS)\b[^\w\n]*[:=]')
c, ex, dates = collections.Counter(), [], collections.Counter()
for f in answers():
    d = json.loads(pathlib.Path(f).read_text(errors="replace"))
    text = d.get("response") or ""
    c["answers"] += 1
    heads = {m.start(1) + len(m.group(1)) - len(m.group(1).lstrip('*')) for m in HEAD.finditer(text)}
    hit = False
    for m in ANY.finditer(text):
        if m.start() + len(m.group(0)) - len(m.group(0).lstrip('*')) in heads:
            continue
        line_start = text.rfind("\n", 0, m.start()) + 1
        rest = text[m.end():m.end() + 30]
        if not re.match(r'[`*\s]*[\w-]*F\d{2,4}', rest):
            continue
        after = "\n".join(text[m.end():].split("\n")[1:7])
        if LABELLED.search(after):
            c["label after words, then a finding's labelled lines"] += 1
            hit = True
            if len(ex) < 12:
                ex.append((pathlib.Path(f).parent.name, text[line_start:m.end() + 12].replace("\n", " ")))
    if hit:
        c["answers with such a place"] += 1
        dates[pathlib.Path(f).parent.name[-16:-8]] += 1
for k, v in c.items():
    print(f"{v:6d}  {k}")
print("by date of run (yyyymmdd):", dict(sorted(dates.items())[-12:]))
for run, line in ex:
    print(f"  {run[:44]:<44} | {line[:110]}")
