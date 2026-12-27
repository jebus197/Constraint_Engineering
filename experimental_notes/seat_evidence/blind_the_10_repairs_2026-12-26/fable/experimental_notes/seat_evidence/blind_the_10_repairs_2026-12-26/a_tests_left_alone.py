# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 779f8754f7c6c3ec5332fb6064c1e0a99c5ac00c51bafdcf691d7bc8850e6a26
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a): of the archived tests that `cannot_say_no` leaves alone, how many print FALSIFIED under
no condition all the same, and how many of those have nothing before the print that the absence
of the fault could change (no assertion, no branch, no loop, no try, no call that may raise
depending on the target is NOT judged here: only the syntax is). Every distinct test of every
archived register (complete list of bench/logs/*/*_report.json). Run: python3 <this file>"""
import ast, json, os, pathlib, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import bench.falsifier_verify as V
tests = {}
for f in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    try:
        entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
    except Exception:
        continue
    for cid, e in entries.items():
        code = isinstance(e, dict) and e.get("falsifier_code")
        if code and isinstance(code, str):
            tests.setdefault(code, (f.parent.name, cid, e.get("falsifier_verdict"), e.get("status")))
flagged = bare = uncond = 0
by_verdict = collections.Counter()
shown = []
for code, where in tests.items():
    if V.cannot_say_no(code):
        flagged += 1
        continue
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        continue
    functions = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    word = [s.lineno for s in V._always_run(tree.body, functions) if V._prints_the_word(s)]
    if not word:
        continue
    uncond += 1
    first = min(word)
    before = [n for n in ast.walk(tree) if getattr(n, "lineno", 10**9) < first]
    if not any(isinstance(n, (ast.Assert, ast.If, ast.Try, ast.While, ast.For, ast.Raise, ast.IfExp))
               for n in ast.walk(tree)):
        bare += 1
        by_verdict[where[2]] += 1
        if len(shown) < 2 and where[2] == "CONFIRMED":
            shown.append((where, code))
print(f"distinct archived tests: {len(tests)}; sent back by cannot_say_no: {flagged}")
print(f"left alone although they print FALSIFIED under no condition: {uncond}")
print(f"of those with no assertion, branch, loop, try or raise anywhere: {bare}; their verdicts: {dict(by_verdict)}")
for where, code in shown:
    print("\n---", where, "\n" + code[:900])
