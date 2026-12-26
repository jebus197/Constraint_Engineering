"""Which entries of a run speak of the same fault? Settled by running, not by comparing words.

usage: pairs.py RUN_FOLDER COPY [--json OUT]     COPY = a copy of the project; nothing is run in the project or in the run itself

Every entry's test is run on the file as given, on its own corrected copy and on every other entry's corrected copy, with the gate's
own checker. If 2 entries speak of the same fault, the correction of 1 must make the test of the other go quiet.
Written without reading the orchestrator's own probe of the same question (keep/turn_003_*), so that the 2 can be compared."""
import collections, hashlib, json, os, pathlib, sys, time
os.environ["CDSFL_SHADOW_LOG_DIR"] = "/private/tmp/claude-501/s/120065207919/scratchpad/b20"
os.nice(10)
RUN, COPY = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from recheck_findings import ALONE, TARGET, entries, fv, here  # noqa: E402  (reads the same 2 arguments)


def groups(ids, linked):
    """Connected groups of the entries, given the pairs that belong together."""
    of = {i: i for i in ids}
    def top(i):
        while of[i] != i: i = of[i]
        return i
    for a, b in linked:
        a, b = top(a), top(b)
        if a != b: of[max(a, b)] = min(a, b)
    out = collections.defaultdict(list)
    for i in ids: out[top(i)].append(i)
    return out


def main():
    t0 = time.monotonic(); file = COPY / TARGET; given = file.read_text()
    e = {x["canonical_id"]: x for x in entries(RUN)}; ids = sorted(e)
    copies = {i: e[i].get("corrected_copy") or "" for i in ids}
    tests = {i: here(e[i].get("falsifier_code") or "") for i in ids}
    store = pathlib.Path(__file__).with_name("pairs_known.json"); known = json.loads(store.read_text()) if store.is_file() else {}
    sha = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]; done = [0]

    def run(i, on):
        """The verdict of test i on the text `on`; a pair that has been run before is not run again."""
        if not tests[i].strip(): return "NO TEST"
        k = sha(tests[i]) + sha(on)
        if k not in known: known[k] = fv.reverify_falsifier(tests[i], repo_root=str(COPY), cwd=str(COPY)); done[0] += 1
        return known[k]
    said = {}
    try:
        for i in ids: said[i, "given"] = run(i, given)
        for j in ids:
            if not copies[j].strip(): continue
            file.write_text(copies[j]); (ALONE / "_memory.py").write_text(copies[j])
            for i in ids: said[i, j] = run(i, copies[j])
    finally:
        file.write_text(given); (ALONE / "_memory.py").write_text(given); store.write_text(json.dumps(known))
    fires = {i for i in ids if said[i, "given"] == "CONFIRMED"}
    able = {i for i in fires if said.get((i, i)) == "REFUTED"}                    # fires on the file as given, quiet on its own correction
    quiet = lambda i, j: said.get((i, j)) == "REFUTED" if i in fires else None    # does j's correction silence i's test?
    pairs = [(a, b) for n, a in enumerate(ids) for b in ids[n + 1:]]
    either = [(a, b) for a, b in pairs if quiet(a, b) or quiet(b, a)]
    both = [(a, b) for a, b in pairs if quiet(a, b) and quiet(b, a)]
    rounds = sorted({e[i].get("open_since_round") for i in ids})
    count = lambda g: {r: sum(1 for m in g.values() if min(e[x]["open_since_round"] for x in m) == r) for r in rounds}
    g_either, g_both = groups(ids, either), groups(ids, both)
    links = []
    for t in ids:
        for o in e[t].get("occasions") or []:
            d = o.get("from_canonical")
            if o.get("via") != "codiscovery" or not d or d == t or d not in e: continue
            one, other = said.get((d, t), "NO COPY"), said.get((t, d), "NO COPY")
            fair = d in able and t in able
            links.append({"later": d, "earlier": t, "round": o.get("round"), "likeness": next((c.get("similarity") for c in e[t].get("codiscovery") or [] if str(c.get("finding_id")) in str(o.get("alias"))), None),
                          "test of later on correction of earlier": one, "test of earlier on correction of later": other,
                          "reading": "SAME" if "REFUTED" in (one, other) else "DIFFERENT, both ways" if fair and one == other == "CONFIRMED" else "NOT DECIDED"})
    print(f"{RUN.name}: {len(ids)} entries, {len(said)} pairs, {done[0]} of them run now, {time.monotonic() - t0:.0f} s | the file is as it was: {file.read_text() == given}")
    print("tests that fire on the file as given:", len(fires), "| of these quiet on their own correction:", len(able), "| not:", " ".join(sorted(fires - able)))
    print("new faults per round, linked when EITHER correction silences the other's test:", count(g_either), "| only when BOTH do:", count(g_both))
    for r in rounds:
        here_ = [x for x in links if x["round"] == r]
        print(f"round {r}: the harness linked {len(here_)} |", dict(collections.Counter(x["reading"] for x in here_)))
        for x in here_: print("   ", x["later"], "->", x["earlier"], x["likeness"], "|", x["test of later on correction of earlier"], "|", x["test of earlier on correction of later"], "|", x["reading"])
    print("groups (EITHER):", " ; ".join("+".join(m) for m in g_either.values() if len(m) > 1))
    if "--json" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps({"said": {f"{a}|{b}": v for (a, b), v in said.items()}, "links": links, "either": count(g_either), "both": count(g_both), "groups_either": dict(g_either), "groups_both": dict(g_both)}, indent=1))


if __name__ == "__main__":
    main()
