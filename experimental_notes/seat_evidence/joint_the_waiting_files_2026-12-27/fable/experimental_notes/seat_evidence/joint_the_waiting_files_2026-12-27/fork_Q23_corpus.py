# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2f13da566156af935cd926ee090e4ed45db6eea09be3649323df7eee7c2adfdf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23, question Q3(a). How many ARCHIVED falsifier sources would the new refusal
`_reads_closed_history` turn away in a paid run, and how many hand a recursive reader a folder above a
closed one? Enumerator: the project's own producer. STATIC first (string constants of each source against
the observer's own regex, in sources that start a child program); then the candidates that do not start
pytest are EXECUTED through the real `execute_python`, with the closed list unset and set, and the 2
answers compared. Read-only; prints no source text beyond the matched literal (120 characters)."""
import ast, importlib.util, math, os, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import falsifier_verify as fv
from bench import paid_start
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
OBSERVER = re.compile(r"(?:^|[\s;|&(/])git(?:\s|$)")          # the regex of _reads_closed_history, verbatim
assert OBSERVER.pattern in fv._OBSERVER_SOURCE, "the observer's regex changed; this count is void"
SPAWNS = re.compile(r"subprocess|os\.system|os\.popen|os\.exec|posix_spawn|pty\.spawn|create_subprocess")
RECURSIVE = re.compile(r"""^(?:grep|rg|find|cat|ls|tar|cp|sed|awk|head|tail|wc|sh|bash|zsh)$""")
def wilson(k, n, z=1.959963984540054):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))
def constants(src):
    try:
        return [n.value for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    except (SyntaxError, ValueError, RecursionError):
        return re.findall(r"""(?:'([^'\n]*)'|"([^"\n]*)")""", src) and [a or b for a, b in re.findall(r"""'([^'\n]*)'|"([^"\n]*)\"""", src)]
rows = list(producer.falsifier_sources())
n = len(rows)
spawners = [(run, cid, src) for run, cid, src in rows if SPAWNS.search(src)]
git_literal, tools = [], []
for run, cid, src in spawners:
    cs = constants(src) or []
    hit = [c for c in cs if OBSERVER.search(c)]
    if hit: git_literal.append((run, cid, src, hit))
    tool = sorted({c for c in cs if RECURSIVE.match(c)} | {c.split()[0] for c in cs if c.split() and RECURSIVE.match(c.split()[0]) and len(c.split()) > 1})
    if tool: tools.append((run, cid, src, tool))
def rate(k): lo, hi = wilson(k, n); return f"{k} of {n}, Wilson [{lo:.4%}, {hi:.4%}]"
print(f"archived falsifier sources: {n}")
print(f"start a child program at all (static): {rate(len(spawners))}")
print(f"... and hold a string constant the observer's git regex matches: {rate(len(git_literal))}")
for run, cid, src, hit in git_literal:
    print(f"   {run[:44]:44} {cid}: {[h[:120] for h in hit][:3]}  pytest={'pytest' in src}")
print(f"start a child and name grep/find/cat/ls/tar/cp/sh as a word of it: {rate(len(tools))}")
for run, cid, src, tool in tools[:12]:
    print(f"   {run[:44]:44} {cid}: {tool}")

if "--run" in sys.argv:
    seen = []
    fv._announce_rejection = lambda where, violations, code: seen.append([m for _, m in violations])
    closed = os.pathsep.join(str(REPO / p) for p in paid_start.CLOSED)
    lost = 0; ran = 0
    for run, cid, src, hit in git_literal:
        if "pytest" in src:
            print(f"   NOT RUN (starts pytest): {run[:40]} {cid}"); continue
        ran += 1
        out = {}
        for label, value in (("unset", None), ("set", closed)):
            os.environ.pop("CDSFL_SEAT_UNSEEN", None)
            if value: os.environ["CDSFL_SEAT_UNSEEN"] = value
            del seen[:]
            said = fv.execute_python(src, repo_root=str(REPO), timeout=40)
            out[label] = ("REFUSED" if "INTEGRITY VIOLATION" in said else "ran", [x[:90] for v in seen for x in v][:2])
        os.environ.pop("CDSFL_SEAT_UNSEEN", None)
        newly = out["unset"][0] == "ran" and out["set"][0] == "REFUSED"
        lost += newly
        print(f"   {run[:40]:40} {cid}: unset {out['unset'][0]}, set {out['set'][0]} {out['set'][1]}{'   <-- NEWLY REFUSED' if newly else ''}")
    print(f"executed {ran}; newly refused by the closed list: {lost} of {n} sources, Wilson [{wilson(lost, n)[0]:.4%}, {wilson(lost, n)[1]:.4%}]")
