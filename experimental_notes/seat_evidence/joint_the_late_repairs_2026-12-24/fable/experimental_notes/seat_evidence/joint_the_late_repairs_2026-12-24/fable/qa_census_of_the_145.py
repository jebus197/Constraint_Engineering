# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8b37e92a1134bf8b95f8c1fd184a3d5f46dfeff101fcafbd138e4af4e232931a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(a): all 145 new stand-in names (and the 27 real), 1 line each: which line of the answer
names it first as a heading or a FINDING_ID label, and how the new reader's description begins."""
import json, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[4]
E = pathlib.Path(__file__).resolve().parent
b = json.loads((E / "qa_archive_new.json").read_text())
L = json.loads((E / "qa_lists.json").read_text())
kind_wanted = sys.argv[1] if len(sys.argv) > 1 else "stand-in"
forms = collections.Counter()
rows = []
for kind, f, name in sorted(L["new"]):
    if kind != kind_wanted:
        continue
    resp = json.loads((ROOT / "bench" / "logs" / f).read_text())["response"]
    tok = re.search(r"F\d{2,4}$", name).group(0) if re.search(r"F\d{2,4}$", name) else name
    lines = resp.splitlines()
    first = next((l for l in lines if re.search(rf"(?<![A-Za-z0-9]){tok}(?![0-9])", l)
                  and (l.lstrip().startswith("#") or re.search(r"(?i)finding[\s_-]*id", l))), "")
    got = next(x for x in b[f][2] if x[0] == name)
    form = ("heading " if first.lstrip().startswith("#") else "label ") + (
        "DISCOVERY" if re.search(r"(?i)discovery", first) else
        "NEW FINDING" if re.search(r"(?i)new\s+finding", first) else
        "FINDING_ID" if re.search(r"(?i)finding[\s_-]*id", first) else
        "FINDING" if re.search(r"(?i)finding", first) else "bare")
    form += " +own name" if re.search(r"(?i)[A-Za-z0-9]+-SIM[_:\-]" + tok, first) else ""
    forms[form] += 1
    rows.append((f.split("/")[0][:28], f.split("/")[1].split("_")[0] + "_" + f.split("/")[1].split("_")[1][:8],
                 name, got[2], first.strip()[:70], got[3][:60].replace("\n", " ")))
for r in rows:
    print(" | ".join(str(x) for x in r))
print()
for k, v in forms.most_common():
    print(f"{v:4d}  {k}")
