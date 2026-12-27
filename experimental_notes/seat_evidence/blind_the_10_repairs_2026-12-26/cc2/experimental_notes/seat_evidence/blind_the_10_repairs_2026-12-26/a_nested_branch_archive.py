# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 95ff5128e61ee4f7cffd16423fc5ebd5061bdb67840f443235550bea91dce83e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(a), counted: archived tests of the branch form (b) that stand inside main()
or under the main guard, which `cannot_say_no` (shipped) reads only at the outer level.
Corpus and dedup exactly as tests_that_can_only_confirm.py part 3 (reports, (test, description)).
Each hit is also checked to have 1 branch whose failing assertion `_read_verdict` reads as proof.
"""
import ast, json, pathlib, sys
from statsmodels.stats.proportion import proportion_confint
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import falsifier_verify as fv

def widened(code):
    """The shipped check with the branch rule read over the always-run statements."""
    shipped = fv.cannot_say_no(code)
    if shipped:
        return shipped
    if fv.re.search(r"NOT[\s_-]?FALSIFIED", code or "", fv.re.IGNORECASE):
        return ""
    try:
        tree = ast.parse(code or "")
    except (SyntaxError, ValueError):
        return ""
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n):
            return ""
        if isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit")
                                        or getattr(n.func, "attr", "") in ("exit", "_exit")):
            return ""
    functions = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    for n in fv._always_run(tree.body, functions):
        if not (isinstance(n, ast.If) and n.orelse):
            continue
        for says, other in ((n.body, n.orelse), (n.orelse, n.body)):
            if (any(fv._prints_the_word(s) for s in fv._always_run(says, functions))
                    and any(fv._counts_as_proof(s) and (isinstance(s, ast.Raise)
                            or (isinstance(s.test, ast.Constant) and not s.test.value))
                            for s in fv._always_run(other, functions))):
                return "nested branch form"
    return ""

seen, total, shipped, wide, examples = set(), 0, 0, 0, []
for rep in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in reg.items() if isinstance(reg, dict) else []:
        if not isinstance(x, dict) or not (x.get("falsifier_code") or "").strip():
            continue
        key = (x["falsifier_code"], x.get("description"))
        if key in seen:
            continue
        seen.add(key); total += 1
        a, b = bool(fv.cannot_say_no(x["falsifier_code"])), bool(widened(x["falsifier_code"]))
        shipped += a; wide += b
        if b and not a:
            examples.append((rep.parent.name, i, x.get("falsifier_verdict"), x.get("status")))
k = wide - shipped
lo, hi = proportion_confint(k, total, method="wilson")
print(f"tests: {total}; shipped check sends back {shipped}; widened {wide}; "
      f"only the widened: {k} = {k/total:.4f}, Wilson [{lo:.4f}, {hi:.4f}]")
for e in examples[:12]:
    print("  ", *e)
if k:
    print("FALSIFIED: the branch form inside main() or under the main guard counts as proof")
