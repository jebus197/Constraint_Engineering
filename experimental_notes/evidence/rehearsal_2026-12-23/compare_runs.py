"""Compare 2 rehearsed runs: what every seat was sent, what the runner saved, what the report says."""
import difflib, json, pathlib, re, sys
A, B = (pathlib.Path(x).resolve() for x in sys.argv[1:3])
TIMES = re.compile(r"elapsed|time|_at$|clock|duration|wall|stamp|seconds|_s$|latency|carried_on_at|hil_paused|pid", re.I)
def norm(t, root):
    t = t.replace(str(root), "<RUN>").replace(root.parent.name + "/" + root.name, "<RUN>")
    t = t.replace("CDSFL_review_targets/" + root.name + "/", "CDSFL_review_targets/<RUN>/").replace(root.name + "_home", "<HOME>")
    return re.sub(r"20\d\d-?\d\d-?\d\dT[0-9:.]+(Z|[+-]\d\d:\d\d)?", "<TIME>", t)
def walk(x, y, path, out):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y), key=str):
            if TIMES.search(str(k)): continue
            if k not in x or k not in y: out.append((path + "/" + str(k), "only in " + ("B" if k not in x else "A"))); continue
            walk(x[k], y[k], path + "/" + str(k), out)
    elif isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y): out.append((path, f"length {len(x)} against {len(y)}"))
        for i, (p, q) in enumerate(zip(x, y)): walk(p, q, f"{path}[{i}]", out)
    elif x != y: out.append((path, f"{str(x)[:90]!r} against {str(y)[:90]!r}"))
pa, pb = (r.parent / (r.name + "_prompts") for r in (A, B))
names = sorted({f.name for f in pa.glob("*.txt")} | {f.name for f in pb.glob("*.txt")})
same = 0
for n in names:
    if not (pa / n).exists() or not (pb / n).exists(): print("PROMPT only in 1:", n); continue
    x, y = norm((pa / n).read_text(), A), norm((pb / n).read_text(), B)
    if x == y: same += 1; continue
    d = [l for l in difflib.unified_diff(x.splitlines(), y.splitlines(), lineterm="", n=0) if l[:3] not in ("---", "+++")]
    print(f"PROMPT {n}: {len(d)} lines differ"); print("   " + "\n   ".join(l[:170] for l in d[:12]))
print(f"prompts equal: {same} of {len(names)}")
for f in ["runner_state.json"] + sorted({q.name for r in (A, B) for q in [*r.glob("rehearsal_hil_r*.json"), *r.glob("rehearsal_report.json")]}):
    if not ((A / f).exists() and (B / f).exists()): print(f, "only in 1 of the runs"); continue
    x, y = (json.loads(norm((r / f).read_text(), r)) for r in (A, B))
    out = []; walk(x, y, "", out)
    print(f"{f}: {len(out)} difference(s)")
    for p, w in out[:40]: print("   ", p, "|", w)
