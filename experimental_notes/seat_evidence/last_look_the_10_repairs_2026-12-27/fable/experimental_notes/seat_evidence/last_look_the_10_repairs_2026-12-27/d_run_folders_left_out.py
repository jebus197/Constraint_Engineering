# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9b942c59905a86e457d77c1b14ba907669a60f13b1b16a02d53803bd5c822010
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: the run folders that hold stored answers and that the 4th entry of the register cannot name.

`registers.answers()` takes each stored answer once, so a folder whose answers all stand in another folder too is never
counted.  Printed for each such folder: has it a report of its own, which folder holds the same answers, and is THAT folder
among the 94 of the entry.  Also checked: the sums of the entry, and its sentence `94 of the 102`.
Nothing is written into the project."""
import collections
import hashlib
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

entry = json.loads((REPO / "bench/directives/universal/archived_run_confounds.json").read_text())["confounds"][-1]
named = {pathlib.Path(p).parent.name for p in answers()}
holder = {}
for p in answers():
    d = json.loads(pathlib.Path(p).read_text(errors="replace"))
    if len(d.get("response") or "") > 200:
        holder[hashlib.sha256(f"{d['model_label']} {d['response']}".encode()).hexdigest()] = pathlib.Path(p).parent.name
folders = collections.defaultdict(list)
for f in sorted({p.resolve() for p in (REPO / "bench/logs").glob("*/r*_*.json")}):
    folders[f.parent.name].append(f)
print(f"{len(folders)} run folders hold stored answers; the list of answers names {len(named)}; the entry names {len(entry['runs'])}")
total = collections.Counter()
for n in entry["runs"].values():
    total.update(n)
print("the sums over its runs are its `in_all`:", dict(total) == entry["in_all"])
left = 0
for name in sorted(set(folders) - named):
    twins = collections.Counter()
    for f in folders[name]:
        try:
            d = json.loads(f.read_text(errors="replace"))
            twins[holder.get(hashlib.sha256(f"{d['model_label']} {d['response']}".encode()).hexdigest(), "?")] += 1
        except (ValueError, KeyError, TypeError):
            twins["unreadable"] += 1
    marked = {t: entry["runs"].get(t) for t in twins if t in entry["runs"]}
    left += bool(marked)
    print(f"   {name}: {len(folders[name])} answers, report of its own: {bool(list((REPO / 'bench/logs' / name).glob('*_report.json')))}; "
          f"the same answers stand in {dict(twins)}; of these in the entry: {marked or 'none'}")
print(f"{left} folder(s) hold answers that the entry counts under another folder's name, and are not named themselves")

# The runs with findings (each once) whose answers the list of answers cannot read at all: these are neither counted nor named.
from registers import registers  # noqa: E402

cannot = {}
for f, report, entries in registers():
    run = f.parent.name
    if run in named:
        continue
    held = cut = 0
    for r in sorted(f.parent.glob("round_*.json")):
        d = json.loads(r.read_text(errors="replace"))
        held += len(d.get("model_responses") or {})
        cut += bool(d.get("model_responses_truncated"))
    cannot[run] = (f"a run with {len(entries)} findings; its {held} answers stand only in its {len(list(f.parent.glob('round_*.json')))} round files, "
                   f"{cut} of them cut short, so none is read again and nothing is counted for it")
print("runs with findings that the entry can neither count nor name:", json.dumps(cannot, indent=1))
print("FALSIFIED: the entry is silent on them" if cannot and set(cannot) - set(entry.get("runs_that_could_not_be_read_again", {})) else "the entry names them")
