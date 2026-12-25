"""Does the check on a repair that a settings proposal names notice a broken target?

usage: small_faults.py COPY N SETTINGS.json [...]

COPY is a THROWAWAY copy of the project like the one a run works in: the tracked files
without bench/logs, bench/results and experimental_notes. Its target is overwritten and put
back. N small faults per target (a comparison or an operator turned round, or None handed
back), spread evenly over the file, the same ones for each proposal. Some faults may change
nothing that matters, so a MISSED is not proof of a gap.
"""
import ast, json, pathlib, shlex, subprocess, sys, time
SWAP = {ast.Lt: "<=", ast.LtE: "<", ast.Gt: ">=", ast.GtE: ">", ast.Eq: "!=", ast.NotEq: "==", ast.Add: "-", ast.Sub: "+", ast.Mult: "/", ast.Div: "*"}
def faults(src):
    lines = src.splitlines(keepends=True); tree = ast.parse(src); out = []
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef): continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Compare) and type(n.ops[0]) in SWAP and n.left.end_lineno == n.comparators[0].lineno:
                out.append((fn.name, n.left.end_lineno, n.left.end_col_offset, n.comparators[0].col_offset, f" {SWAP[type(n.ops[0])]} "))
            elif isinstance(n, ast.BinOp) and type(n.op) in SWAP and n.left.end_lineno == n.right.lineno:
                out.append((fn.name, n.left.end_lineno, n.left.end_col_offset, n.right.col_offset, f" {SWAP[type(n.op)]} "))
            elif isinstance(n, ast.Return) and n.value is not None and n.lineno == n.end_lineno and not isinstance(n.value, ast.Constant):
                out.append((fn.name, n.lineno, n.col_offset, n.end_col_offset, "return None"))
    out = sorted(set(out), key=lambda x: x[1:3]); res = []
    for name, ln, a, b, new in out:
        l = lines[ln - 1].encode(); m = lines.copy(); m[ln - 1] = (l[:a] + new.encode() + l[b:]).decode(); t = "".join(m)
        try: ast.parse(t)
        except SyntaxError: continue
        if t != src: res.append((f"{name}:{ln}{new}", t))
    return res
SEV = pathlib.Path(sys.argv[1]).resolve(); n = int(sys.argv[2]); by = {}
assert not (SEV / ".git").exists(), "COPY holds a .git: this program overwrites files"
for f in sys.argv[3:]:
    d = json.loads(pathlib.Path(f).read_text()); by.setdefault(d["test_article"], []).append((pathlib.Path(f).stem.rsplit("_", 1)[1], d["test_cmd"]))
for target, cmds in by.items():
    p = SEV / target; src = p.read_text(); fs = faults(src); step = max(1, len(fs) // n); fs = [("EMPTY FILE", "")] + fs[step // 2::step][:n]
    print(target, len(faults(src)), "possible,", len(fs), "tried", flush=True)
    try:
        for label, text in fs:
            p.write_text(text); row = []
            for who, cmd in cmds:
                try: rc = subprocess.run(shlex.split(cmd) + ["-x", "-p", "no:cacheprovider"], cwd=SEV, capture_output=True, timeout=120).returncode
                except subprocess.TimeoutExpired: rc = "late"
                row.append(f"{who}={'noticed' if rc else 'MISSED'}")
            print("  ", label[:60].replace("\n", " "), *row, sep=" | ", flush=True)
    finally: p.write_text(src)
