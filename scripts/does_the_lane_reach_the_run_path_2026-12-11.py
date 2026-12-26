#!/usr/bin/env python3
"""7b: a quarantine candidate is admitted by REACH, and ranked by cost.

★ THE CRITERION IS THE FREE PANEL'S, NOT MINE, AND BOTH SEATS REJECTED COST
ALONE. Round `batch_7x_and_his_25_verdicts_2026-12-10_joint`, 2026-12-10:
  `cc2`: "Cost and value are independent axes. Selecting only on seconds will
  preferentially quarantine slow end-to-end validity checks" -- which it marked
  SPECULATIVE and unmeasured.
  `fable`: "Measured seconds is the right proxy for what quarantine buys and
  the wrong proxy for whether it is safe. Use cost to rank candidates and reach
  to admit them."

SO THE RULE IS: cost RANKS candidates; REACH ADMITS them. A guard whose imports
intersect the start or reporting path is NEVER quarantined, whatever it costs.

THIS IMPLEMENTS `fable`'s ROUTE, which is static and therefore cheap. `cc2`'s
route -- coverage.py with dynamic contexts per test file -- needs a
full-collection run to source it, so it cannot be built before that run exists.
Both are recorded; this is the half that can be executed today.

★ AND IT ANSWERS THE QUESTION `fable` SAID IT HAD NOT ANSWERED, VERBATIM: "I did
not run this over the 12 lane files, so whether any current entry fails it is
unmeasured. Their stated reasons already carry both halves ('485.26 s ...
bookkeeping'), but the second half is a judgement, not a measurement." That is
exactly the gap: every lane entry carries a measured COST and an UNMEASURED
reach judgement. This script measures the second half.

METHOD, and its limits are stated rather than discovered later:
  * the START set is the AST import closure of the start and reporting entry
    points, restricted to first-party modules under `bench/` and `scripts/`;
  * a candidate's REACH is the set of first-party modules it imports, closed
    the same way;
  * a candidate is ADMISSIBLE when that intersection is EMPTY.
  * LIMIT 1: a static closure cannot see a module reached only through
    `importlib` with a computed name, which this project uses heavily. So a
    reported empty intersection is a NECESSARY condition for admission and not
    a sufficient one, and the script says so in its own verdict line.
  * LIMIT 2: it measures MODULE reach, not LINE reach. `cc2`'s coverage route
    is the finer instrument and is not available yet.

Usage: python3 scripts/does_the_lane_reach_the_run_path_2026-12-11.py
"""
from __future__ import annotations

import ast
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]

#: The start and reporting path. `launcher_core` and `reference_runner_v3` are
#: where `validity_refusal()` is actually called -- verified 2026-12-10 at
#: launcher_core.py:380 and reference_runner_v3.py:23759.
ENTRY_POINTS = (
    "bench/launcher_core.py",
    "bench/reference_runner_v3.py",
    "bench/runner_core.py",
    "bench/evidence.py",
)

FIRST_PARTY_ROOTS = ("bench", "scripts")


def _module_path(dotted: str) -> pathlib.Path | None:
    parts = dotted.split(".")
    for root in FIRST_PARTY_ROOTS:
        cand = REPO.joinpath(root, *parts).with_suffix(".py")
        if cand.is_file():
            return cand
        cand2 = REPO.joinpath(*parts).with_suffix(".py")
        if cand2.is_file() and cand2.parts[len(REPO.parts)] in FIRST_PARTY_ROOTS:
            return cand2
    return None


def imports_of(path: pathlib.Path) -> set:
    """First-party modules this file reaches, BY AST, dotted AND by path.

    ★ THE FIRST VERSION SAW ONLY DOTTED IMPORTS AND WAS NEAR-VACUOUS ON ITS OWN
    POPULATION. Measured 2026-12-11 before this was fixed: 10 of the 12 lane
    files reported a first-party closure of 0 modules, so "0 of 12 reach the
    path" was guaranteed by construction rather than measured. The cause is the
    idiom this project actually uses -- `importlib.util.spec_from_file_location`
    with a path -- which emits no `Import` node at all.

    HOW WIDESPREAD: 11 of 12 lane files load by path, 0.916667, Wilson
    [0.646120, 0.985135], Clopper-Pearson [0.615204, 0.997892]; and 512 of 1016
    guards across the whole collection, 0.503937, Wilson [0.473236, 0.534608].
    A dotted-only closure is blind to half the collection.

    SO A STRING LITERAL THAT RESOLVES TO A FIRST-PARTY `.py` FILE COUNTS AS
    REACH, and is normalised to the dotted name so the 2 routes compose into 1
    closure. This is still a necessary-not-sufficient condition: a path built at
    runtime from pieces is invisible to any static reader.
    """
    out: set = set()
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, SyntaxError):
        return out
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out.add(a.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module)
            for a in node.names:
                out.add(f"{node.module}.{a.name}")
        #: the path-based route, which is the majority one here
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            v = node.value
            if not v.endswith(".py"):
                continue
            for root in FIRST_PARTY_ROOTS:
                if not (v.startswith(root + "/") or f"/{root}/" in v):
                    continue
                i = v.find(root + "/")
                rel = v[i:]
                if (REPO / rel).is_file():
                    out.add(rel[:-3].replace("/", "."))
                break
    return {d for d in out if d.split(".")[0] in FIRST_PARTY_ROOTS}


def closure(seeds, depth: int = 6) -> set:
    """Transitive first-party module closure, bounded so it always terminates."""
    seen: set = set()
    frontier = set()
    for s in seeds:
        p = REPO / s if isinstance(s, str) else s
        if p.is_file():
            frontier |= imports_of(p)
    for _ in range(depth):
        new = set()
        for d in frontier:
            if d in seen:
                continue
            seen.add(d)
            mp = _module_path(d)
            if mp is not None:
                new |= imports_of(mp)
        if not new - seen:
            break
        frontier = new - seen
    return seen


#: ★ THE KNOWN-ANSWER CONTROL, AND IT IS RUN EVERY TIME RATHER THAN ASSERTED
#: ONCE. A detector that admits every candidate is indistinguishable from a
#: detector that works, so the script measures its OWN sensitivity on guards
#: that plainly do reach the run path and prints it beside the verdict. This is
#: `validate an instrument against a known answer` made part of the instrument.
CONTROL_GUARDS = (
    "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py",
    "bench/tests/test_b20s_status_instrument_measures_2026-11-04.py",
    "bench/tests/test_two_sided_gate.py",
    "bench/tests/test_severity_composition_key_property_2026-11-06.py",
    "bench/tests/test_the_apply_back_gate_has_a_baseline_2026-11-02.py",
)


def sensitivity(start: set) -> tuple:
    """(detected, total) over CONTROL_GUARDS. Measured, never assumed."""
    present = [c for c in CONTROL_GUARDS if (REPO / c).is_file()]
    hit = sum(1 for c in present if closure([c], depth=4) & start)
    return hit, len(present)

def main() -> int:
    sys.path.insert(0, str(REPO))
    from bench.board_budget import QUARANTINE                      # noqa: PLC0415

    start = closure(ENTRY_POINTS)
    print(f"THE START AND REPORTING CLOSURE: {len(start)} first-party module(s) "
          f"from {len(ENTRY_POINTS)} entry point(s)")
    for e in ENTRY_POINTS:
        print(f"    {e}  ->  {len(imports_of(REPO / e))} direct first-party import(s)")

    print(f"\nTHE LANE: {len(QUARANTINE)} file(s). "
          f"cost RANKS, reach ADMITS.\n")
    rows = []
    for rel in QUARANTINE:
        p = REPO / rel
        reach = closure([rel], depth=4) if p.is_file() else set()
        inter = sorted(reach & start)
        rows.append((rel, len(reach), inter))

    admissible = [r for r in rows if not r[2]]
    blocked = [r for r in rows if r[2]]
    for rel, n, inter in sorted(rows, key=lambda r: (bool(r[2]), r[0])):
        tag = "ADMISSIBLE" if not inter else "REACHES THE PATH"
        print(f"  [{tag:17s}] {pathlib.Path(rel).name}")
        print(f"       first-party closure {n:3d} module(s); intersection "
              f"{len(inter)}" + (f" -> {inter[:4]}" if inter else ""))

    n = len(rows)
    k = len(blocked)
    print(f"\n{'=' * 72}")
    print(f"LANE ENTRIES THAT REACH THE START OR REPORTING PATH: {k} of {n}")
    if n:
        import numpy as np
        from scipy.stats import norm
        from statsmodels.stats.proportion import proportion_confint
        z = float(norm.ppf(0.975)); ph = k / n; d = 1 + z * z / n
        lo = (ph + z * z / (2 * n)
              - z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))) / d
        hi = (ph + z * z / (2 * n)
              + z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))) / d
        sl, su = proportion_confint(k, n, method="wilson")
        cl, cu = proportion_confint(k, n, method="beta")
        print(f"  = {ph:.6f}  Wilson [{lo:.6f}, {hi:.6f}] / [{sl:.6f}, {su:.6f}] "
              f"agree to {max(abs(lo - sl), abs(hi - su)):.3e}")
        print(f"              Clopper-Pearson [{cl:.6f}, {cu:.6f}]")
    hit, tot = sensitivity(start)
    print(f"\nTHE DETECTOR'S OWN SENSITIVITY, measured on {tot} guard(s) that "
          f"plainly reach the run path: {hit} of {tot} detected")
    if tot:
        import numpy as np
        from scipy.stats import norm
        from statsmodels.stats.proportion import proportion_confint
        z = float(norm.ppf(0.975)); ph = hit / tot; dd = 1 + z * z / tot
        lo2 = (ph + z * z / (2 * tot)
               - z * np.sqrt(ph * (1 - ph) / tot + z * z / (4 * tot * tot))) / dd
        hi2 = (ph + z * z / (2 * tot)
               + z * np.sqrt(ph * (1 - ph) / tot + z * z / (4 * tot * tot))) / dd
        s2 = proportion_confint(hit, tot, method="wilson")
        c2 = proportion_confint(hit, tot, method="beta")
        print(f"  = {ph:.6f}  Wilson [{lo2:.6f}, {hi2:.6f}] / "
              f"[{s2[0]:.6f}, {s2[1]:.6f}] agree to "
              f"{max(abs(lo2-s2[0]), abs(hi2-s2[1])):.3e}")
        print(f"              Clopper-Pearson [{c2[0]:.6f}, {c2[1]:.6f}]")
        print(f"  ★ SO AN EMPTY INTERSECTION IS WEAK EVIDENCE, NOT PROOF: at a "
              f"sensitivity of {ph:.4f} the detector misses reaches it cannot see "
              f"statically. The {tot - hit} undetected control(s) build their "
              f"module path at runtime rather than as a literal.")
    if not hit:
        print("  ★★ THE DETECTOR DETECTED NOTHING ON ITS OWN CONTROL. Its lane "
              "verdict is VACUOUS and must not be used.")
    print(f"\n! AN EMPTY INTERSECTION IS NECESSARY FOR ADMISSION, NOT SUFFICIENT.")
    print(f"  A static closure cannot see a module reached only through")
    print(f"  `importlib` with a computed name, which this project uses heavily.")
    print(f"  It also measures MODULE reach, not LINE reach; `cc2`'s coverage")
    print(f"  route is the finer instrument and needs a full-collection run.")
    verdict = (f"{k} lane entr(ies) must COME BACK onto the board" if blocked else
               "every lane entry is admissible on this necessary condition")
    print(f"\nVERDICT: {verdict}")
    #: a vacuous detector is a FAILURE, not a clean bill of health
    return 0 if (not blocked and hit) else 1


if __name__ == "__main__":
    raise SystemExit(main())
