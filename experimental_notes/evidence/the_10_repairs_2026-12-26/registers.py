"""The registers at the end of the archived runs, each of them once.

2 run folders are links to others, and 5 runs of September 2026 stand in 2 folders with the same register, 1 to 4 seconds apart by their names. Of such a
pair the folder that holds the reviewers' answers is taken. Until this was seen, some of the counts in this folder held those 5 runs twice. 16 stored
answers of older experiments stand in 2 folders as well. `other_names` says which folders are left out for which."""
import collections
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]


def registers():
    """(path of the report, the report, its entries) for every run whose report holds findings."""
    found = {}
    for f in sorted({p.resolve() for p in (ROOT / "bench/logs").glob("*/*_report.json")}):
        try:
            d = json.loads(f.read_text(errors="replace"))
            entries = d["registry"]["entries"]
            same = json.dumps([[c, e.get("description"), e.get("falsifier_code"), e.get("proposed_fix")] for c, e in entries.items()])
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        key, answers = hashlib.sha256(same.encode()).hexdigest(), len(list(f.parent.glob("r*_*.json")))
        if entries and (key not in found or answers > found[key][0]):
            found[key] = answers, f, d, entries
    return [v[1:] for v in found.values()]


def answers():
    """The path of every stored answer of a reviewer, each answer once."""
    found = {}
    for f in sorted({p.resolve() for p in (ROOT / "bench/logs").glob("*/r*_*.json")}):
        try:
            d = json.loads(f.read_text(errors="replace"))
            key = hashlib.sha256(f"{d['model_label']} {d['response']}".encode()).hexdigest() if len(d["response"] or "") > 200 else str(f)
        except (ValueError, KeyError, TypeError):
            continue
        found.setdefault(key, str(f))
    return list(found.values())


def other_names():
    """{a run folder that is left out: the folder that holds the same run and is counted}."""
    same, texts = collections.defaultdict(set), collections.defaultdict(set)
    for f in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
        try:
            entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
            if entries:
                same[json.dumps([[c, e.get("description"), e.get("falsifier_code"), e.get("proposed_fix")]
                                 for c, e in entries.items()])].add(f.parent.name)
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    for f in sorted((ROOT / "bench/logs").glob("*/r*_*.json")):
        try:
            texts[f.parent.name].add(json.loads(f.read_text(errors="replace"))["response"])
        except (ValueError, KeyError, TypeError):
            continue
    counted = {pathlib.Path(p).parent.name for p in answers()}
    left = {name: next(iter(names & counted), None) for names in same.values() for name in names - counted if names & counted}
    left.update({name: next((c for c in sorted(counted) if held <= texts[c]), None)
                 for name, held in texts.items() if held and name not in counted})
    return {name: twin for name, twin in sorted(left.items()) if twin}


if __name__ == "__main__":
    all_of_them = registers()
    print(len(all_of_them), "runs with findings,", sum(len(e) for _, _, e in all_of_them), "findings;", len(answers()), "stored answers")
