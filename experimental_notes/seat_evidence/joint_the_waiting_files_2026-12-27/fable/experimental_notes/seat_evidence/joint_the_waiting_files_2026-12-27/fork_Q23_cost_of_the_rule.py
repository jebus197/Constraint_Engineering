# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d2574ea1ea86f3a643d8776e02f08be013e16def8604560e8069fc06dcb1f406
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23, Q3. THE COST of the rule "a child program that is not Python (or is Python
without the observer: -I, -E, -S) may not be handed a folder ABOVE a closed one, as an argument or as
its cwd". Counted over the archived falsifier sources with the project's own enumerator, by reading
each child-starting call with `ast` (STATIC: an argument built at run time is classed 'unknown').
Read-only; prints the program word and the cwd expression only."""
import ast, collections, importlib.util, math, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
def wilson(k, n, z=1.959963984540054):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))
STARTERS = {"run", "Popen", "call", "check_output", "check_call", "system", "popen", "getoutput", "getstatusoutput",
            "create_subprocess_exec", "create_subprocess_shell", "execv", "execvp", "posix_spawn", "spawnv"}
PY = re.compile(r"sys\.executable|^['\"]python[\d.]*['\"]$|python")
rows = list(producer.falsifier_sources()); n = len(rows)
kinds = collections.Counter(); per_source = {}; unparsed = 0
for run, cid, src in rows:
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError, RecursionError):
        unparsed += bool(re.search(r"subprocess|os\.system|os\.popen", src)); continue
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in STARTERS
                and isinstance(node.func.value, ast.Name) and node.func.value.id in ("subprocess", "os", "sp", "s", "asyncio")):
            continue
        first = node.args[0] if node.args else None
        if isinstance(first, (ast.List, ast.Tuple)) and first.elts:
            head = ast.get_source_segment(src, first.elts[0]) or "?"
            flags = [e.value for e in first.elts[1:3] if isinstance(e, ast.Constant) and isinstance(e.value, str)]
        elif isinstance(first, ast.Constant) and isinstance(first.value, str):
            head = repr(first.value.split()[0]) if first.value.split() else "''"; flags = first.value.split()[1:3]
        else:
            head = "<built at run time: " + (ast.get_source_segment(src, first) or "?")[:40] + ">"; flags = []
        cwd = next((ast.get_source_segment(src, k.value) for k in node.keywords if k.arg == "cwd"), None)
        python = bool(PY.search(head)) and not any(f in ("-I", "-E", "-S") for f in flags)
        kind = "python" if python else ("unknown" if head.startswith("<built") else "not python")
        kinds[kind] += 1
        per_source.setdefault((run, cid), []).append((kind, head[:60], cwd))
def rate(k): lo, hi = wilson(k, n); return f"{k} of {n}, Wilson [{lo:.4%}, {hi:.4%}]"
starts = len(per_source)
notpy = {k: v for k, v in per_source.items() if any(c[0] == "not python" for c in v)}
unknown = {k: v for k, v in per_source.items() if any(c[0] == "unknown" for c in v) and k not in notpy}
with_cwd = {k: v for k, v in per_source.items() if any(c[2] for c in v)}
print(f"archived falsifier sources: {n}; start a child (read with ast): {rate(starts)}; spawners that do not parse: {unparsed}")
print(f"child-starting calls: {sum(kinds.values())} -> {dict(kinds)}")
print(f"sources whose child is Python in every call: {rate(starts - len(notpy) - len(unknown))}")
print(f"sources with a child that is NOT Python: {rate(len(notpy))}")
for (run, cid), v in notpy.items():
    print(f"   {run[:42]:42} {cid}: " + "; ".join(f"{h} cwd={c}" for k, h, c in v if k == "not python")[:150])
print(f"sources with a child whose program is built at run time: {rate(len(unknown))}")
for (run, cid), v in list(unknown.items())[:8]:
    print(f"   {run[:42]:42} {cid}: " + "; ".join(f"{h} cwd={c}" for k, h, c in v if k == "unknown")[:150])
print(f"sources that give ANY child a cwd: {rate(len(with_cwd))}")
print("   cwd expressions:", collections.Counter(c[2] for v in with_cwd.values() for c in v if c[2]).most_common(12))
print(f"UPPER BOUND of what the rule can refuse (not Python, or built at run time): {rate(len(notpy) + len(unknown))}")
print(f"what a rule on EVERY child with cwd above a closed folder could refuse (any child with a cwd): {rate(len(with_cwd))}")
