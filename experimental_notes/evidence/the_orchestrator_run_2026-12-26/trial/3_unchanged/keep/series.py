import json, pathlib
d = json.load(open(pathlib.Path(__file__).resolve().parent.parent / "keep" / "crossprobe_edges.json"))
osr = d["open_since_round"]
def series(keep):
    parent = {}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for r in d["edges"]:
        if not keep(r): continue
        a, b = r["dup"], r["target"]
        parent.setdefault(a, a); parent.setdefault(b, b)
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    comp = {}
    for n in parent: comp.setdefault(find(n), []).append(n)
    disc = set()
    for mem in comp.values():
        rep = min(mem, key=lambda m: (osr[m], m))
        disc |= {m for m in mem if m != rep}
    s = [0] * 6
    for c, r in osr.items():
        if c not in disc: s[r] += 1
    return s, max((len(m) for m in comp.values()), default=1)
one_way = lambda r: r["verdict"] == "DIFFERENT" and "REFUTED" in (r["dup_falsifier_on_target_fix"], r["target_falsifier_on_dup_fix"])
print("recorded (all 42 edges)            ", series(lambda r: True))
print("SAME + INCONCLUSIVE + one-way      ", series(lambda r: r["verdict"] != "DIFFERENT" or one_way(r)))
print("SAME + INCONCLUSIVE (drop 13 DIFF) ", series(lambda r: r["verdict"] != "DIFFERENT"))
print("SAME + one-way only                ", series(lambda r: r["verdict"] == "SAME" or one_way(r)))
print("SAME only (11 edges)               ", series(lambda r: r["verdict"] == "SAME"))
print("no edges (raw registrations)       ", series(lambda r: False))
print("two-way DIFFERENT:", [(r["dup"], r["target"]) for r in d["edges"] if r["verdict"] == "DIFFERENT" and not one_way(r)])
print("one-way DIFFERENT:", [(r["dup"], r["target"]) for r in d["edges"] if one_way(r)])
