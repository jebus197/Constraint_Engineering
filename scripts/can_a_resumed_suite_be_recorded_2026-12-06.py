#!/usr/bin/env python3
"""How much does PER-CHUNK staleness buy over SAME-DIGEST stitching?

His order, 2026-12-06: *"No we don't resume from chunk 1. That is clearly
nonsensical! It defeats the purpose of chunking to begin with, which is that we
shouldn't have to keep resuming the full board, or the suite from the start
after every failed chunk."*

THE DESIGN QUESTION THIS DECIDES. A stitched run is sound without judgement when
every chunk ran against the SAME source digest. When the source CHANGED between
chunks, a stitched record needs a staleness rule, and the only diff-derived rule
available cannot see a guard that builds its own subject set at RUNTIME -- such a
guard holds no literal path, so no diff can select it. The project's own policy
forbids calling a diff-derived ladder a board substitute.

So: if nearly every chunk holds at least 1 runtime-derived guard, a per-chunk
staleness rule buys almost nothing once the source has changed, and the honest
design is same-digest stitching plus a NAMED stale set. If few chunks do, the
rule is worth building.

AST, NOT SUBSTRING. `a substring is not a call` is a recorded lesson of this
project: a name can appear in a comment, a docstring or a string literal without
anything calling it. Only a Call node counts here.
"""
import ast
import math
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
CHUNK = 6
DERIVERS = {"glob", "rglob", "iterdir", "walk", "scandir", "listdir"}


def derives_at_runtime(path: pathlib.Path) -> bool:
    """True when the file CALLS a population-building function."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return True            # fail closed: unparseable means unknown
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        name = (fn.attr if isinstance(fn, ast.Attribute)
                else fn.id if isinstance(fn, ast.Name) else "")
        if name in DERIVERS:
            return True
    return False


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def main() -> int:
    files = sorted((REPO / "bench" / "tests").glob("test_*.py"))
    if not files:
        print("REFUSING: 0 test files found", file=sys.stderr)
        return 2
    flags = [derives_at_runtime(p) for p in files]
    chunks = [flags[i:i + CHUNK] for i in range(0, len(flags), CHUNK)]
    dirty = sum(1 for c in chunks if any(c))
    n_files, n_derive, n_chunks = len(files), sum(flags), len(chunks)

    lo, hi = wilson(dirty, n_chunks)
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo2, hi2 = proportion_confint(dirty, n_chunks, method="wilson")
        agree = max(abs(lo - lo2), abs(hi - hi2))
    except ImportError:
        agree = float("nan")

    print(f"test files                     : {n_files}")
    print(f"files that DERIVE at runtime   : {n_derive} = {n_derive/n_files:.6f}")
    print(f"chunks of {CHUNK}                    : {n_chunks}")
    print(f"chunks holding >=1 such guard  : {dirty} = {dirty/n_chunks:.6f}")
    print(f"  Wilson 95%                   : [{lo:.6f}, {hi:.6f}]"
          f"  2 routes agree to {agree:.3e}")
    print(f"chunks a diff CAN clear        : {n_chunks - dirty}"
          f" = {(n_chunks - dirty)/n_chunks:.6f}")
    print()
    print("VERDICT: after a SOURCE CHANGE, per-chunk staleness can spare "
          f"{n_chunks - dirty} of {n_chunks} chunks. Same-digest stitching "
          "needs no judgement at all and spares every chunk.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(__file__.rsplit("/", 1)[0]))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__, takes_no_arguments=True)
    except ImportError:
        pass
    raise SystemExit(main())
