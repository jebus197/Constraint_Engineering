"""The 42 links again, this time with the repair as the harness stores it (field proposed_fix) in place of the full corrected copy.

usage: pairs_by_stored_repair.py RUN_FOLDER COPY      (as pairs.py; nothing is run in the project or in the run itself)
It asks what fix_efficacy.probe_pair asks, by the same rule: a direction counts only when the repair silences its own test. The harness's own
apply function is used; only the surroundings are lighter (1 file swapped in place of a clone of the whole project for every test)."""
import collections, json, os, pathlib, sys, time
os.environ["CDSFL_SHADOW_LOG_DIR"] = os.environ.get("CDSFL_SHADOW_LOG_DIR") or "/private/tmp"
os.nice(10); RUN, COPY = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from recheck_findings import ALONE, TARGET, entries, fv, here  # noqa: E402
sys.path[:0] = [str(COPY / "bench"), str(COPY)]
from endocrine import _apply_fix_to_source  # noqa: E402
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE / "pairs.json").read_text())["links"]
t0 = time.monotonic(); file = COPY / TARGET; given = file.read_text(); e = {x["canonical_id"]: x for x in entries(RUN)}; ids = sorted(e); known = {}
patched = {i: _apply_fix_to_source(given, e[i].get("proposed_fix") or "") for i in ids}; patched = {i: p for i, p in patched.items() if p and p != given}
def run(i, on):
    if (i, on) not in known:
        file.write_text(patched[on]); (ALONE / "_memory.py").write_text(patched[on]); known[i, on] = fv.reverify_falsifier(here(e[i].get("falsifier_code") or ""), repo_root=str(COPY), cwd=str(COPY))
    return known[i, on]
def direction(fixer, other):
    if fixer not in patched: return "NO REPAIR"
    own, of_other = run(fixer, fixer), run(other, fixer)
    if own == "CONFIRMED": return "DOES NOT CURE"
    if own != "REFUTED" or of_other not in ("REFUTED", "CONFIRMED"): return "NO VERDICT"
    return "DIFFERENT" if of_other == "CONFIRMED" else "SAME"
try:
    own = collections.Counter("NO REPAIR" if i not in patched else run(i, i) for i in ids); rows = []
    for l in L:
        a, b = direction(l["later"], l["earlier"]), direction(l["earlier"], l["later"])
        rows.append((l["round"], l["later"], l["earlier"], l["reading"], a if a == b and a in ("SAME", "DIFFERENT") else "SAME 1 WAY, DIFFERENT THE OTHER" if {a, b} == {"SAME", "DIFFERENT"} else "UNDECIDED", a, b))
finally:
    file.write_text(given); (ALONE / "_memory.py").write_text(given)
print(f"{len(ids)} entries, {time.monotonic() - t0:.0f} s, the file is as it was: {file.read_text() == given}")
print("the stored repair against its own test:", dict(own), "| works for", own["REFUTED"], "of", len(ids))
print("links by the stored repair:", dict(collections.Counter(r[4] for r in rows)), "| by the corrected copy:", dict(collections.Counter(r[3] for r in rows)))
print("contradicted by the corrected copies and left open by the stored repair:", [(r[1], r[2], r[5], r[6]) for r in rows if r[3].startswith("DIFFERENT") and r[4] != "DIFFERENT"])
print("contradicted by the stored repair and not by the corrected copies:", [r[1:4] for r in rows if r[4] == "DIFFERENT" and not r[3].startswith("DIFFERENT")])
h = [8, 1, 0, 0, 0, 1]
for name, take in (("stored repair", lambda r: r[4] == "DIFFERENT"), ("corrected copies", lambda r: r[3].startswith("DIFFERENT"))):
    n = collections.Counter(r[0] for r in rows if take(r)); print(f"the harness's count with the links left out that the {name} contradict ({sum(n.values())}):", [h[r] + n[r] for r in range(6)])
