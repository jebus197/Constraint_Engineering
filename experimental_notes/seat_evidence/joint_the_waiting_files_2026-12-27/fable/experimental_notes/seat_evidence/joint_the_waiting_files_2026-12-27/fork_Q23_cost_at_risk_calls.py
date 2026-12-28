# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 23c30721b72455e14a4534aae5e489b4a2eadbcffdf7158879fff60f0f48ee1e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23. The child-starting calls of archived falsifier sources whose program is NOT
Python or is built at run time, with what they are handed: the calls the above-a-closed-folder rule can
touch. A call is AT RISK when it hands the child a word for the project root, `bench`,
`experimental_notes` or `.`, or a shell string (`shell=True`, os.system, os.popen). STATIC."""
import ast, importlib.util, math, pathlib, re, sys, warnings
warnings.simplefilter("ignore")
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
def wilson(k, n, z=1.959963984540054):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))
STARTERS = {"run", "Popen", "call", "check_output", "check_call", "system", "popen", "getoutput", "getstatusoutput"}
PY = re.compile(r"sys\.executable|python", re.I)
ROOTISH = re.compile(r"""(?<![\w./])(?:REPO|ROOT|REPO_ROOT|repo|root|repo_root|BENCH|bench_dir)(?![\w/])|str\((?:REPO|ROOT|BENCH|repo|root)\)|['"]\.['"]|['"]bench/?['"]|['"]experimental_notes/?['"]""")
rows = list(producer.falsifier_sources()); n = len(rows)
risk, shell, seen = {}, {}, 0
for run, cid, src in rows:
    try: tree = ast.parse(src)
    except (SyntaxError, ValueError, RecursionError): continue
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in STARTERS
                and isinstance(node.func.value, ast.Name) and node.func.value.id in ("subprocess", "os", "sp", "s")):
            continue
        first = node.args[0] if node.args else None
        seg = (ast.get_source_segment(src, first) or "?") if first is not None else "?"
        is_shell = node.func.attr in ("system", "popen", "getoutput", "getstatusoutput") or any(
            k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value for k in node.keywords)
        head = seg.lstrip("[(").split(",")[0]
        if PY.search(head) and not is_shell and not re.search(r"""['"]-[IES]+['"]""", seg):
            continue                                  # a Python child: it carries the observer, the rule lets it be
        seen += 1
        args_only = seg[len(head):] if not is_shell else seg
        cwd = next((ast.get_source_segment(src, k.value) for k in node.keywords if k.arg == "cwd"), None)
        if is_shell: shell.setdefault((run, cid), []).append(seg[:90])
        if ROOTISH.search(args_only):
            risk.setdefault((run, cid), []).append((seg[:100].replace("\n", " "), cwd))
print(f"calls whose child is not Python, or a shell string, or built at run time: {seen}")
print(f"sources that start a SHELL STRING (shell=True, os.system, os.popen): {len(shell)} of {n}, Wilson [{wilson(len(shell), n)[0]:.4%}, {wilson(len(shell), n)[1]:.4%}]")
for (run, cid), v in shell.items(): print(f"   {run[:40]:40} {cid}: {v[0]}")
print(f"sources AT RISK (such a child is handed a word for the root, bench, experimental_notes or '.'): "
      f"{len(risk)} of {n}, Wilson [{wilson(len(risk), n)[0]:.4%}, {wilson(len(risk), n)[1]:.4%}]")
for (run, cid), v in risk.items():
    for seg, cwd in v[:2]: print(f"   {run[:40]:40} {cid}: {seg}  cwd={cwd}")
