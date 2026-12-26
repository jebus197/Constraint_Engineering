# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 66c02699208abda3bc31e1b2d0bf52d44366ad20f6479d72829af1ec90586635
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Attack on "102 of 1,138 tests are built so": tests of the archive that the form does NOT count and that cannot say no either.
The form's own functions are taken from the evidence script by its syntax tree (not retyped). It changes nothing.
usage: form_attack.py [--show N]"""
import ast, collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in HERE.parents if (p / "bench/logs" / NAME).is_dir())
sys.path.insert(0, str(ROOT))
from bench.falsifier_verify import _only_availability, _read_verdict  # noqa: E402
SRC = (ROOT / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/tests_that_can_only_confirm.py").read_text()
ns = {"ast": ast, "re": re, "_only_availability": _only_availability}
for node in ast.parse(SRC).body:
    if (isinstance(node, ast.FunctionDef) and node.name in ("says_word", "only_confirms")) or \
       (isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("WORD", "SURROUNDINGS", "ABSENT")):
        exec(compile(ast.Module([node], []), "evidence", "exec"), ns)
says_word, only_confirms, WORD = ns["says_word"], ns["only_confirms"], ns["WORD"]


def ends_early(tree):
    """Anything that can end the test before its last line with no verdict or with the verdict no: the form's own 2 rules."""
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n):
            return True
        if isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit")):
            return True
    return False


def prints_word(node):
    return any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print" and
               any(isinstance(c, ast.Constant) and isinstance(c.value, str) and WORD.search(c.value) for c in ast.walk(n))
               for n in ast.walk(node))


def asserts(node):
    return any(isinstance(n, ast.Assert) or (isinstance(n, ast.Raise) and "AssertionError" in ast.unparse(n)) for n in ast.walk(node))


def kind(code):
    """Why a test that the form does not count cannot say no either, or None."""
    if only_confirms(code):
        return "COUNTED"
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I) or ends_early(tree):
        return None                                  # the form's own exclusions are kept: such a test may have a way to say no
    if any(says_word(n) for n in tree.body):
        return "A: the word is printed at the outer level under no condition, and no assertion stands before it"
    for n in ast.walk(tree):
        if isinstance(n, ast.If) and n.orelse:
            a, b = ast.Module(n.body, []), ast.Module(n.orelse, [])
            if (prints_word(a) and asserts(b) and not prints_word(b)) or (prints_word(b) and asserts(a) and not prints_word(a)):
                if n in tree.body:
                    return "B: an if at the outer level: 1 branch prints the word, the other fails an assertion"
    return None


seen, total, out = set(), 0, collections.defaultdict(list)
for rep in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    register = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in register.items() if isinstance(register, dict) else []:
        if not isinstance(x, dict) or not (x.get("falsifier_code") or "").strip():
            continue
        key = (x["falsifier_code"], x.get("description"))
        if key in seen:
            continue
        seen.add(key); total += 1
        k = kind(x["falsifier_code"])
        if k:
            out[k[:1]].append((rep.parent.name, i, x, k))
print("tests in the archive, the same finding with the same test once:", total)
for k, v in sorted(out.items()):
    print(f"{k}: {len(v)} | {v[0][3]} | verdicts {dict(collections.Counter(str(x.get('falsifier_verdict')) for _, _, x, _ in v))}"
          f" | in the orchestrator run: {[i for r, i, _, _ in v if r == NAME]}")
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
for k in ("A", "B"):
    for r, i, x, _ in out.get(k, [])[:show]:
        print(f"\n===== {k} {r} {i} verdict {x.get('falsifier_verdict')} severity {x.get('severity')}\n{x['falsifier_code'][:1500]}")

if "--run" in sys.argv:                                # each uncounted test once more, on a copy of the project as it is today
    import os, subprocess
    COPY = pathlib.Path(sys.argv[sys.argv.index("--run") + 1]).resolve()
    P = "/Users/georgejackson/Developer_Projects/Constraint_Engineering"
    os.environ["CDSFL_SHADOW_LOG_DIR"] = str(COPY / "scratch")
    from bench import falsifier_verify as fv
    print("\nthe checker's reader on the 2 ends of form B: word printed ->", _read_verdict("FALSIFIED\n", "", 0),
          "| 'AssertionError: Bug not present' ->", _read_verdict("", "Traceback\nAssertionError: Bug not present", 1))
    for k in ("A", "B"):
        for r, i, x, _ in out.get(k, []):
            code = x["falsifier_code"].replace(P, str(COPY))
            p = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, cwd=COPY, timeout=120,
                               env={**os.environ, "PYTHONPATH": str(COPY)})
            last = ((p.stderr.strip() if p.returncode else p.stdout.strip()).splitlines() or ["(nothing)"])[-1]
            print(f"{k} {r[:44]:44s} {i} then {x.get('falsifier_verdict'):9s} | today it ends with {last[:80]!r} | checker:",
                  fv.reverify_falsifier(code, repo_root=str(COPY), cwd=str(COPY)))
