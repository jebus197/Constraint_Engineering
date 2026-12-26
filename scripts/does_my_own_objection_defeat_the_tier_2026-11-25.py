#!/usr/bin/env python3
"""P-PASS ON MY OWN 2026-11-23 OBJECTION: does it also kill a tier selected by
SUBPROCESS-SPAWNING rather than by path matching?

★ WHAT I ARGUED ON 2026-11-23, and it is sound for what it addressed:
`experimental_notes/Board_Policy_The_Answer_2026-11-23.md` measured 68 of 332
board guards deriving their subject set at RUNTIME through glob/rglob/iterdir/
os.walk, so a DIFF-DERIVED ladder holds no literal path for them and cannot
select them. A live board confirmed it: 4 refusing guards, all runtime-deriving,
0 selectable by any staged path.

★ WHY THAT DOES NOT SETTLE THIS. That objection is about a ladder keyed on
PATHS. The predicate derived today is keyed on a STRUCTURAL property of the test
file -- does it launch a child process -- read off the abstract syntax tree. A
guard that globs at runtime is perfectly visible to an AST.

HYPOTHESIS: the 2 predicates are ORTHOGONAL. Most runtime-globbing guards do NOT
spawn, so they stay in the cheap tier and my own objection does not reach them.

FALSIFIED BY: finding the runtime-globbing guards are MOSTLY spawners, in which
case moving spawners to the slow tier also moves the guards my own measurement
said a cheap tier cannot select -- and the cheap tier loses exactly the class the
board exists to catch.
"""
from __future__ import annotations
import ast, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
guards = [l.strip() for l in
          re.search(r'^GUARDS="(.*?)"', (ROOT/"hooks/pre-commit").read_text(),
                    re.S|re.M).group(1).splitlines() if l.strip()]

LAUNCH = {"subprocess.run","subprocess.check_output","subprocess.Popen",
          "subprocess.call","subprocess.check_call","sp.run","sp.Popen",
          "runpy.run_path","runpy.run_module","os.system"}
WALK = {"glob","rglob","iterdir","walk","scandir"}

def props(p: pathlib.Path):
    try: tree = ast.parse(p.read_text(errors="replace"))
    except Exception: return (False, False)
    spawn = walk = False
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call): continue
        f = n.func
        nm = ""
        if isinstance(f, ast.Attribute):
            b = f.value
            if isinstance(b, ast.Name): nm = f"{b.id}.{f.attr}"
            elif isinstance(b, ast.Attribute) and isinstance(b.value, ast.Name):
                nm = f"{b.value.id}.{b.attr}.{f.attr}"
            else: nm = f".{f.attr}"
            if f.attr in WALK: walk = True
        elif isinstance(f, ast.Name):
            nm = f.id
            if f.id in WALK: walk = True
        if nm in LAUNCH: spawn = True
    return (spawn, walk)

tab = {g: props(ROOT/g) for g in guards}
n   = len(tab)
sp  = sum(1 for v in tab.values() if v[0])
wk  = sum(1 for v in tab.values() if v[1])
both= sum(1 for v in tab.values() if v[0] and v[1])
wk_only = wk - both

from statsmodels.stats.proportion import proportion_confint
from scipy.stats import fisher_exact, beta as sbeta
import numpy as np

def iv(k, m, lab):
    lw,hw = proportion_confint(k,m,0.05,'wilson'); lc,hc = proportion_confint(k,m,0.05,'beta')
    ls = 0.0 if k==0 else float(sbeta.ppf(0.025,k,m-k+1))
    hs = 1.0 if k==m else float(sbeta.ppf(0.975,k+1,m-k))
    print(f"  {lab:46s} {k:4d} of {m:4d} = {k/m:.6f}")
    print(f"      Wilson [{lw:.6f}, {hw:.6f}]  C-P [{lc:.6f}, {hc:.6f}] "
          f"(2 routes agree {max(abs(lc-ls),abs(hc-hs)):.2e})")

print(f"THE BOARD'S {n} GUARDS, ON 2 INDEPENDENT STRUCTURAL PREDICATES")
print()
iv(sp, n, "SPAWN a child process (today's predicate)")
iv(wk, n, "DERIVE their population at runtime (my 2026-11-23 objection)")
iv(both, n, "BOTH")
print()
print(f"  runtime-deriving but NOT spawning: {wk_only} "
      f"= {wk_only/n:.6f} of all guards, {wk_only/wk:.6f} of the runtime-deriving set")
print()
# --- are the 2 properties associated? 2x2 Fisher, 2 routes
a = both; b = sp-both; c = wk-both; d = n-sp-wk+both
odds, p_f = fisher_exact([[a,b],[c,d]])
print(f"  2x2 TABLE  spawn&walk={a}  spawn-only={b}  walk-only={c}  neither={d}")
print(f"  Fisher exact p = {p_f:.6f}, odds ratio = {odds:.6f}   (scipy)")
from scipy.stats import chi2_contingency
import sys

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
chi2, p_c, dof, exp = chi2_contingency([[a,b],[c,d]], correction=True)
print(f"  chi-square with Yates: p = {p_c:.6f}   (2nd route, same data)")
print()
print("VERDICT")
if wk_only/wk > 0.5:
    print(f"  THE HYPOTHESIS HOLDS. {wk_only} of {wk} runtime-deriving guards do NOT")
    print( "  spawn, so they STAY in the cheap tier. My 2026-11-23 objection was")
    print( "  about a PATH-KEYED ladder and does not reach an AST-keyed split.")
    print( "  The 2 predicates are not substitutes and they are not rivals.")
else:
    print(f"  THE HYPOTHESIS IS REFUTED: {both} of {wk} runtime-deriving guards spawn,")
    print( "  so an AST-keyed split would move the very class a cheap tier cannot")
    print( "  otherwise select. My own objection DOES reach this proposal.")
print()
print("★ WHAT THIS STILL DOES NOT ESTABLISH, and it is the measurement owed next:")
print(f"  the WALL-CLOCK of the {n-sp} non-spawning guards. The durations log prints")
print("  only the slowest 25, so the cheap tier's actual cost is NOT measured and")
print("  must not be quoted. One timed run of that subset settles it, and that run")
print("  is by construction the cheap one.")
