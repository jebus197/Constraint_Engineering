#!/usr/bin/env python3
"""How many swept scripts disable `answer_help`'s refusal, and how many replace it?

THE FIGURE THIS REPLACES WAS MINE AND IT WAS WRONG BY A FACTOR OF ABOUT 18.
Ticket `pf:a0cedaa7b781` stated that 125 mutation harnesses were the hazard,
because `bench/tests/test_operational_scripts.py` globs every script in
`scripts/` and 2 of its predicates EXECUTE each one. That is true of the
execution and false of the hazard: a script with an `ArgumentParser` has
`argparse` reject the bogus flag for it, and a script that leaves
`answer_help`'s own refusal ON exits 2 before its body runs. The hazard is the
intersection -- refusal OFF and no parser to take over the duty.

Run it with no arguments. Every proportion is reported with a Wilson and a
Clopper-Pearson interval, each computed on 2 independent routes.
"""
from __future__ import annotations

import ast
import pathlib
import re
import subprocess
import sys

import mpmath as mp
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
BOGUS = "--this-flag-does-not-exist"


def _answer_help_names(tree) -> set:
    """Every LOCAL name bound to `_cli_help.answer_help` in this module.

    ★ THE ALIAS GAP, found by the `fable` seat 2026-12-07. The repository
    imports the helper under an alias at about 39 sites -- `_answer_help` in
    `scripts/stamp_output_hash_2026-10-12.py`, `_ah` in
    `scripts/stamp_the_brief_artefacts_2026-11-06.py` -- so a detector keyed on
    the bare name `answer_help` is blind to real call sites. Both copies of this
    predicate were blind to them, which is the point below.
    """
    import ast
    names = {"answer_help"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name == "answer_help" and a.asname:
                    names.add(a.asname)
        elif isinstance(node, ast.Assign):
            #: a rebinding such as `_ah = answer_help`
            if (isinstance(node.value, ast.Name) and node.value.id in names):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        names.add(t.id)
    return names


def disables_the_refusal(src: str) -> bool:
    """Does this source disable `answer_help`'s unrecognised-argument refusal?

    ★ THE SINGLE DEFINITION. `bench/tests/test_a_disabled_refusal_needs_a_replacement_2026-12-07.py`
    IMPORTS this function rather than carrying a copy. Measured 2026-12-07,
    before the consolidation: the 2 copies DISAGREED on 4 of 11 constructed
    cases -- `=0`, `=None`, `**{...}` and a 4th positional argument were caught
    by the guard's copy and missed by this one, so this producer could report
    0 holes while a hole existed. That is the shape `scripts/suite_record.py`'s
    own gate docstring names: "2 copies of a rule drift, and a drifted gate is
    worse than no gate: it reads as protection that is not there."

    ★ BY PARSE TREE, NEVER BY SUBSTRING. The 2026-12-07 repair writes the
    literal `takes_no_arguments=False` into a CORRECTING COMMENT in the very
    file it fixes, so a text scan reports the fixed file as defective for ever.
    `a substring is not a call`.

    ★ ANYTHING OTHER THAN THE LITERAL `True` DISABLES. `=0`, `=None`, a bound
    variable and a computed expression all reach `if takes_no_arguments and
    args:` as falsy or unknown, so only an explicit `True` is provably safe.
    A 4th POSITIONAL argument is the same parameter by position, and `**kwargs`
    may carry it invisibly -- both are treated as disabling, which is the
    direction that over-reports rather than the one that misses.
    """
    import ast
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return False
    names = _answer_help_names(tree)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        called = (getattr(node.func, "id", None)
                  or getattr(node.func, "attr", None))
        if called not in names:
            continue
        #: ★ `*args` MAY CARRY IT INVISIBLY, exactly as `**kwargs` may. A
        #: starred call such as `answer_help(*a)` can supply the 4th positional
        #: without naming it, so it is treated as disabling -- the direction
        #: that over-reports rather than the one that misses. One of the 10
        #: spellings the `fable` seat found, and the 1 my first consolidation
        #: still missed; its guard caught that by execution.
        if any(isinstance(a, ast.Starred) for a in node.args):
            return True
        #: the parameter is 4th: (doc, path, argv, takes_no_arguments)
        if len(node.args) >= 4:
            a = node.args[3]
            if not (isinstance(a, ast.Constant) and a.value is True):
                return True
        for kw in node.keywords:
            if kw.arg is None:
                return True                      # **kwargs may carry it
            if kw.arg == "takes_no_arguments":
                if not (isinstance(kw.value, ast.Constant)
                        and kw.value.value is True):
                    return True
    return False


def _ci(k: int, n: int) -> dict:
    w1 = proportion_confint(k, n, method="wilson")
    c1 = proportion_confint(k, n, method="beta")
    z = float(stats.norm.ppf(0.975))
    p = k / n
    d = 1 + z * z / n
    ctr = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    w2 = (max(0.0, ctr - h), min(1.0, ctr + h))
    mp.mp.dps = 40
    lo2 = 0.0 if k == 0 else float(mp.findroot(
        lambda x: mp.betainc(k, n - k + 1, 0, x, regularized=True) - 0.025,
        (1e-14, min(1 - 1e-14, p + 1e-9)), solver="bisect"))
    hi2 = 1.0 if k == n else float(mp.findroot(
        lambda x: mp.betainc(k + 1, n - k, 0, x, regularized=True) - 0.975,
        (max(1e-14, p - 1e-9), 1 - 1e-14), solver="bisect"))
    return {"p": p, "wilson": w1, "wilson_2": w2, "cp": c1, "cp_2": (lo2, hi2),
            "agree": max(abs(w1[0] - w2[0]), abs(w1[1] - w2[1]),
                         abs(c1[0] - lo2), abs(c1[1] - hi2))}


def _report(label: str, k: int, n: int) -> None:
    r = _ci(k, n)
    print(f"\n{label}: {k} of {n} = {r['p']:.6f}")
    print(f"  Wilson          statsmodels [{r['wilson'][0]:.6f}, "
          f"{r['wilson'][1]:.6f}]  closed-form [{r['wilson_2'][0]:.6f}, "
          f"{r['wilson_2'][1]:.6f}]")
    print(f"  Clopper-Pearson statsmodels [{r['cp'][0]:.6f}, {r['cp'][1]:.6f}]"
          f"  mpmath      [{r['cp_2'][0]:.6f}, {r['cp_2'][1]:.6f}]")
    print(f"  2 routes agree to {r['agree']:.3e}")


def main() -> int:
    swept = sorted(p for p in SCRIPTS.glob("*.py")
                   if p.name != "generate_topology.py")
    disabled, no_parser, writes = [], [], []
    for p in swept:
        src = p.read_text(encoding="utf-8", errors="replace")
        if not disables_the_refusal(src):
            continue
        disabled.append(p)
        if "ArgumentParser" not in src:
            no_parser.append(p)
        if re.search(r"\.write_text\(|shutil\.copy|os\.replace\(", src):
            writes.append(p)

    print(f"SWEPT SCRIPTS (the guard's own population)      {len(swept)}")
    print(f"DISABLE answer_help's refusal                   {len(disabled)}")
    print(f"  ... and carry NO ArgumentParser               {len(no_parser)}")
    print(f"  ... and write live source                     {len(writes)}")

    #: Which of them REPLACE the refusal they switched off? Decided by
    #: EXECUTION, never by reading: exit 2 AND the output names the argument.
    #: Both halves derived from the subjects -- `rc != 0` alone admits an
    #: unrelated failure, which is how mutation M2 survived the first version
    #: of the guard.
    replaced, unreplaced = [], []
    for p in no_parser:
        proc = subprocess.run([sys.executable, str(p), BOGUS],
                              capture_output=True, text=True, timeout=180,
                              cwd=str(REPO))
        blob = (proc.stdout or "") + (proc.stderr or "")
        named = (BOGUS in blob or "unrecognis" in blob.lower()
                 or "unrecogniz" in blob.lower())
        (replaced if (proc.returncode == 2 and named) else unreplaced).append(
            (p.name, proc.returncode, named))

    print("\nOF THOSE, MEASURED BY EXECUTION:")
    for name, rc, named in sorted(replaced):
        print(f"  REPLACED   rc={rc} names={named}  {name}")
    for name, rc, named in sorted(unreplaced):
        print(f"  ★ HOLE     rc={rc} names={named}  {name}")

    if disabled:
        _report("OF THE DISABLING CALLERS, THOSE WITH NO PARSER",
                len(no_parser), len(disabled))
    _report("OF ALL SWEPT SCRIPTS, THE DISABLING CALLERS",
            len(disabled), len(swept))
    if no_parser:
        _report("OF THE NO-PARSER CALLERS, THOSE THAT REPLACE THE REFUSAL",
                len(replaced), len(no_parser))

    print(f"\nVERDICT: {len(unreplaced)} script(s) disable the refusal and do "
          f"not replace it.")
    return 0 if not unreplaced else 1


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help           # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
