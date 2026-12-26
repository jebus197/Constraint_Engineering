# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_item12_and_the_bash_gate_2026-12-14', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0af727a38cabfadabebb70bbae0f9f6196bec6bfc7b02a9ef02c24866883f19c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. 1 edit, 2026-12-23: it answers --help.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-14, "the guard comes
# first"; panel brief `joint_item12_and_the_bash_gate_2026-12-14`, seat `fable`.
"""Is every clause of the 2026-12-14 payload repair in `hooks/bash_heavy_budget.py` reached?

Each mutant below removes or reverses 1 clause of the repair in a COPY written to
a temporary directory, imports the copy, and runs the hook's own `_self_check()`
matrix. A mutant that leaves the matrix green names a clause no arm reaches,
which this project counts as an addition that does nothing. The hook itself is
only read. Run from the repository root; starts no process and no test runner.
Exit 1 if any mutant survives.
"""
import importlib.util, pathlib, tempfile, io, contextlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _cli_help import answer_help
answer_help(__doc__, __file__, takes_no_arguments=True)
src = pathlib.Path("hooks/bash_heavy_budget.py").read_text(encoding="utf-8")
def load(body, name):
    d = pathlib.Path(tempfile.mkdtemp(prefix="bhbm_")); f = d / f"{name}.py"; f.write_text(body, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def once(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:60]); return s.replace(old, new)
M = {
 "M1 nothing executes a body (_executor returns '')": lambda s: once(s, "    stages = [consumer]\n", "    return ''\n    stages = [consumer]\n"),
 "M2 python programs never heavy": lambda s: once(s, "    import ast\n    try:\n        tree = ast.parse(source)", "    return False\n    import ast\n    try:\n        tree = ast.parse(source)"),
 "M3 stop check read over the RAW command again": lambda s: once(s, "    if _A_STOP.search(stripped):\n", "    if _A_STOP.search(cmd):\n"),
 "M4 remainder of the opening line dropped": lambda s: once(s, "        out.append(m.group(3))\n", "        out.append('')\n"),
 "M5 python -c program not read": lambda s: once(s, "    import shlex\n    try:\n", "    return None\n    import shlex\n    try:\n"),
 "M6 piped stage not considered": lambda s: once(s, "        stages.append(_segments(piped[1:])[0])\n", "        pass\n"),
 "M7 command substitution not removed": lambda s: once(s, "_REDIRECT.sub(\" \", _SUBSTITUTION.sub(\"\", stage))", "_REDIRECT.sub(\" \", stage)"),
 "M8 redirection not removed": lambda s: once(s, "_REDIRECT.sub(\" \", _SUBSTITUTION.sub(\"\", stage))", "_SUBSTITUTION.sub(\"\", stage)"),
 "M9 unparseable body permitted": lambda s: once(s, "        return _is_heavy_command(source, depth + 1)\n", "        return False\n"),
 "M10 pytest.main branch removed": lambda s: once(s, "            return True                       # `pytest.main(...)`, in-process\n", "            pass\n"),
 "M11 names not resolved": lambda s: once(s, "            vals = assigned.get(node.id)\n", "            vals = None\n"),
 "M12 sys.executable not mapped": lambda s: once(s, '            return "python3" if node.attr == "executable" else "X"\n', '            return "X"\n'),
 "M13 str.split() not read": lambda s: once(s, "            return lit(node.func.value, seen)\n", "            return 'X'\n"),
 "M14 shlex.split(arg) not read": lambda s: once(s, "            #: `shlex.split(\"...\")`\n            return lit(node.args[0], seen)\n", "            return 'X'\n"),
 "M15 BinOp + not read": lambda s: once(s, "            return lit(node.left, seen) + \" \" + lit(node.right, seen)\n", "            return 'X'\n"),
 "M16 starred not read": lambda s: once(s, "        if isinstance(node, ast.Starred):\n            return lit(node.value, seen)\n", ""),
 "M17 f-string not read": lambda s: once(s, "        if isinstance(node, ast.JoinedStr):\n", "        if False:\n"),
 "M20 wrappers not allowed before the interpreter": lambda s: once(s, '_WRAPPERS = (r"^\\s*(?:(?:env|nohup|time|exec|command|caffeinate|nice)(?:\\s+-\\S+)*\\s+"\n             r"|timeout\\s+\\S+\\s+|\\w+=\\S*\\s+)*")', '_WRAPPERS = r"^\\s*"'),
 "M21 shell programs never judged": lambda s: once(s, '            if executor == "shell" and _is_heavy_command(body, _depth + 1):\n                return True\n', ''),
 "M22 spawn name list emptied": lambda s: once(s, "        if name not in _SPAWN_NAMES or not node.args:\n", "        if True:\n"),
 "M23 quoted-mention reopened: every python body judged as shell lines": lambda s: once(s, '            if executor == "python" and _python_program_is_heavy(body, _depth):\n', '            if executor == "python" and (_python_program_is_heavy(body, _depth) or any(_HEAVY.search(l) for l in body.splitlines())):\n'),
 "M25 fd duplication not blanked before the consumer is cut": lambda s: once(s, '_FD_DUPLICATION.sub(" ", "".join(out)).replace("&>", ">")', '"".join(out)'),
 "M24 consumer ignored: every body judged as a shell program": lambda s: once(s, '            executor = _executor(consumer, rest)\n', '            executor = "shell"\n'),
}
red = 0
for name, fn in M.items():
    m = load(fn(src), "mutant")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = m._self_check()
    n_bad = buf.getvalue().count("MISSED") + buf.getvalue().count("FALSE POSITIVE")
    red += rc == 1
    print(f"{'RED ' if rc else 'SURVIVED'} ({n_bad:>2} arm(s)) {name}")
print(f"\n{red} of {len(M)} mutants turn the self-check red")
raise SystemExit(0 if red == len(M) else 1)
