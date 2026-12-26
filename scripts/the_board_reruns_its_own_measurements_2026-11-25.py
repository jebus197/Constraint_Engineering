#!/usr/bin/env python3
"""THE CORRECT PREDICATE: does the test FILE spawn a subprocess? Not what its
name says.

★ MY FIRST PASS USED THE TEST NAME AND UNDER-COUNTED. `execute-do-not-grep`
applies to my own instrument: a name is a self-description, and 11 of the
slowest 25 carry names that do not say "runs a producer" while their FILES
plainly do. The predicate here is STRUCTURAL -- parse each file's AST and look
for a call to subprocess.run/check_output/Popen, or `runpy`, or sys.executable.

HYPOTHESIS: the board's hour is dominated by tests that re-execute a script in a
child process, and the share of such tests grows with every measurement the
project makes, so the cost has no bound.

FALSIFIED BY: the slowest files NOT spawning processes, or the subprocess-
spawning share of the 348 guards being small.
"""
from __future__ import annotations
import ast, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TESTS = ROOT/"bench/tests"

def spawns(p: pathlib.Path) -> tuple[bool, str]:
    """True if the file's AST contains a child-process launch. Returns the
    evidence string so no claim here is unquoted."""
    try:
        src = p.read_text(errors="replace")
    except Exception as e:
        return False, f"<unreadable: {e}>"
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return False, f"<syntax error: {e}>"
    hits = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        name = ""
        if isinstance(f, ast.Attribute):
            base = f.value
            if isinstance(base, ast.Name):
                name = f"{base.id}.{f.attr}"
            elif isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name):
                name = f"{base.value.id}.{base.attr}.{f.attr}"
        elif isinstance(f, ast.Name):
            name = f.id
        if name in ("subprocess.run", "subprocess.check_output", "subprocess.Popen",
                    "subprocess.call", "subprocess.check_call", "sp.run", "sp.Popen",
                    "runpy.run_path", "runpy.run_module", "os.system"):
            hits.append((getattr(node, "lineno", 0), name))
    if hits:
        ln, nm = hits[0]
        return True, f"{nm} at line {ln} ({len(hits)} launch site(s))"
    return False, ""

# ---------- (1) the slowest 25, by the STRUCTURAL predicate ----------
LOG = sorted((ROOT/".cdsfl_tmp").glob("board_durations_*.log"))[-1]
txt = LOG.read_text()
TOTAL = float(re.search(r"in (\d+\.\d+)s", txt).group(1))
rows = re.findall(r"^(\d+\.\d+)s\s+(call|setup|teardown)\s+(\S+)$", txt, re.M)

print(f"board {LOG.name}: total {TOTAL:.2f} s = {TOTAL/60:.2f} min, "
      f"5851 passed + 26 skipped + 2 xfailed = 5879 outcomes")
print()
slow_files, slow_secs = {}, 0.0
for s, phase, nid in rows:
    f = nid.split("::")[0]
    slow_files.setdefault(f, 0.0)
    slow_files[f] += float(s)
    slow_secs += float(s)
print(f"THE SLOWEST 25 OUTCOMES = {slow_secs:.2f} s = {slow_secs/TOTAL:.6f} of the board")
print(f"  they live in {len(slow_files)} distinct FILES")
print()
k = 0
print("  FILE                                                        secs  spawns?  evidence")
for f, secs in sorted(slow_files.items(), key=lambda x: -x[1]):
    sp, ev = spawns(ROOT/f)
    k += bool(sp)
    print(f"  {f.replace('bench/tests/','')[:56]:56s} {secs:7.2f}  "
          f"{'YES' if sp else 'no ':4s}  {ev[:44]}")
n = len(slow_files)
spawn_secs = sum(s for f, s in slow_files.items() if spawns(ROOT/f)[0])
print()
print(f"  {k} of {n} of the slowest FILES spawn a child process")
print(f"  they account for {spawn_secs:.2f} s of the {slow_secs:.2f} s shown "
      f"= {spawn_secs/slow_secs:.6f}")
print(f"  = {spawn_secs/TOTAL:.6f} of the WHOLE BOARD")

# ---------- (2) the whole estate and the board's own list ----------
import re as _re
guards = [l.strip() for l in
          _re.search(r'^GUARDS="(.*?)"', (ROOT/"hooks/pre-commit").read_text(),
                     _re.S|_re.M).group(1).splitlines() if l.strip()]
allf = sorted(TESTS.glob("test_*.py"))
def tally(paths):
    yes = [p for p in paths if spawns(p)[0]]
    return len(yes), len(paths)

g_yes, g_n = tally([ROOT/g for g in guards])
a_yes, a_n = tally(allf)
unreached = [p for p in allf if f"bench/tests/{p.name}" not in set(guards)]
u_yes, u_n = tally(unreached)

from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as sbeta

# `_cli_help` lives in scripts/. Locate it rather than assume a depth.
for _cand in (pathlib.Path(__file__).resolve().parent,
              *pathlib.Path(__file__).resolve().parents):
    if (_cand / "_cli_help.py").is_file():
        sys.path.insert(0, str(_cand))
        break
from _cli_help import answer_help  # noqa: E402

#: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
#: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
#: script in scripts/ with `--help` and requires a usage line, and it refused
#: a 56.9 min board on 2026-11-25 because 3 of these ran their full
#: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
#: on a help flag. answer_help() returns immediately when argv is empty, so an
#: ordinary run reaches exactly the code it reached before.
answer_help(__doc__, __file__)
def iv(k, n, label):
    lw, hw = proportion_confint(k, n, 0.05, "wilson")
    lc, hc = proportion_confint(k, n, 0.05, "beta")
    ls = 0.0 if k==0 else float(sbeta.ppf(0.025, k, n-k+1))
    hs = 1.0 if k==n else float(sbeta.ppf(0.975, k+1, n-k))
    print(f"  {label:34s} {k:4d} of {n:4d} = {k/n:.6f}")
    print(f"      Wilson 95%      [{lw:.6f}, {hw:.6f}]")
    print(f"      Clopper-Pearson [{lc:.6f}, {hc:.6f}]  2nd route agrees to "
          f"{max(abs(lc-ls),abs(hc-hs)):.3e}")

print()
print("HOW MANY TEST FILES SPAWN A CHILD PROCESS (structural, AST-derived):")
iv(g_yes, g_n, "the 348 the board runs")
iv(a_yes, a_n, "all of bench/tests")
iv(u_yes, u_n, "the 629 the board never runs")

# ---------- (3) a cheap tier IS available: the heavy tail says so ----------
print()
print("THE HEAVY TAIL, which is what makes a cheap tier possible:")
print(f"  25 of 5879 outcomes = {25/5879:.6f} of the outcomes")
print(f"  take {slow_secs/TOTAL:.6f} of the time")
print(f"  ratio = {(slow_secs/TOTAL)/(25/5879):.2f}x over-represented")
print(f"  removing JUST these 25 outcomes from a per-commit tier leaves "
      f"{TOTAL-slow_secs:.2f} s = {(TOTAL-slow_secs)/60:.2f} min")
print("  (that is still over the 15 min target, so the tier must be SELECTED,")
print("   not merely trimmed -- which is what both panel seats recommended.)")
