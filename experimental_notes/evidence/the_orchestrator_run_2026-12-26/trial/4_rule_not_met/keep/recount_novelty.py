"""Orchestrator-SIM, turn 1. Re-count per-round novelty from the saved registry.

A plain re-implementation of _corroborated_discounts / _corroborated_novelty_series
(bench/reference_runner_v3.py:11658-11826), reading runner_state.json only. It imports
nothing from the harness and writes nothing. Usage: python3 -I recount_novelty.py <logs_dir>
"""
import json, sys, pathlib
NON_NOVEL = {"MERGED", "DUPLICATE", "UNCONFIRMED", "REFUTED"}

def discounts(entries):
    edges = []
    for tid, t in entries.items():
        tr = t.get("open_since_round")
        for occ in t.get("occasions") or []:
            if not isinstance(occ, dict) or occ.get("via") != "codiscovery":
                continue
            d = occ.get("from_canonical")
            if not d or d == tid or d not in entries:
                continue
            if tr is None or entries[d].get("open_since_round") is None:
                continue
            edges.append((d, tid))
    parent = {}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        parent.setdefault(a, a); parent.setdefault(b, b)
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    comps = {}
    for n in parent:
        comps.setdefault(find(n), []).append(n)
    out = {}
    for members in comps.values():
        countable = [m for m in members if entries[m].get("status") not in NON_NOVEL]
        pool = countable or members
        rep = min(pool, key=lambda m: (entries[m].get("open_since_round"), m))
        for m in members:
            if m != rep:
                out[m] = rep
    return out, edges

def series(entries, max_round, corroborated=True):
    disc = discounts(entries)[0] if corroborated else {}
    s = [0] * (max_round + 1)
    for cid, e in entries.items():
        r = e.get("open_since_round")
        if r is None or r < 0 or r > max_round:
            continue
        if e.get("status") in NON_NOVEL:
            continue
        if e.get("canonical_id", cid) in disc:
            continue
        s[r] += 1
    return s

if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1])
    st = json.load(open(d / "runner_state.json"))
    for name in ("registry_before_the_close", "registry"):
        ent = st[name]["entries"]
        disc, edges = discounts(ent)
        print(name, "entries", len(ent))
        print("  settled     ", series(ent, 5, corroborated=False))
        print("  corroborated", series(ent, 5, corroborated=True))
        r4 = sorted(c for c, e in ent.items() if e.get("open_since_round") == 4)
        for c in r4:
            e = ent[c]
            print("   round-4 entry", c, e.get("status"), "sev", e.get("severity"),
                  "discounted_against", disc.get(c),
                  "occasions", [(o.get("via"), o.get("from_canonical"), o.get("round")) for o in e.get("occasions") or []])
        print("  edges touching round-4 entries:", [x for x in edges if x[0] in r4 or x[1] in r4])
    print("stored novelty_counts", st["novelty_counts"], "raw", st["raw_counts"])
    print("stored rho_history   ", st["rho_history"])
    print("stored gate_history  ", st["gate_history"])
