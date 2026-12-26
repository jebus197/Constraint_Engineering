# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e3bcb48e3bb27fdf64e18c077b4e50e81795ec5ef87998880cc867a32bc45661
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B item 3, 2nd attack: shapes outside both forms that still print the word on every path -- a `finally`, or a
try whose body and every handler print it. Usage: python3 -B b_other_shapes.py REPO"""
import ast, contextlib, importlib.util, io, json, pathlib, re, sys
REPO = pathlib.Path(sys.argv[1]).resolve(); sys.path[:0] = [str(REPO), str(REPO / "bench")]; sys.argv = [sys.argv[0]]
spec = importlib.util.spec_from_file_location("E", REPO / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/tests_that_can_only_confirm.py")
E = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(E)
counted = {(x["falsifier_code"], x.get("description")) for _, _, x, _ in E.hits}
def prints_word(stmts): return any(E.says_word(s) for s in stmts)
seen, found = set(), []
for rep in sorted((REPO / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep): continue
    try: d = json.loads(rep.read_text(errors="replace"))
    except ValueError: continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in (reg.items() if isinstance(reg, dict) else []):
        code = (x.get("falsifier_code") or "") if isinstance(x, dict) else ""
        key = (code, x.get("description") if isinstance(x, dict) else None)
        if not code.strip() or key in seen or key in counted: continue
        seen.add(key)
        if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I): continue
        try: t = ast.parse(code)
        except (SyntaxError, ValueError): continue
        for s in t.body:
            if isinstance(s, ast.Try) and (prints_word(s.finalbody) or (s.handlers and prints_word(s.body + s.orelse)
                    and all(prints_word(h.body) for h in s.handlers))):
                found.append((rep.parent.name, i, x.get("falsifier_verdict")))
print("uncounted tests printing the word in a finally, or in the body and every handler:", len(found), found[:5])
