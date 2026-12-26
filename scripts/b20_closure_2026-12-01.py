"""B20's REAL dependency closure, by AST imports -- not a text proxy. 2026-12-01.

The earlier figure (643 of 1003 name a B20 module) was a SUBSTRING SEARCH and I
labelled it an upper bound. This computes the transitive import closure from
B20's actual entry points, then asks which guards import anything in it.
"""
import ast
import pathlib
import re
import numpy as np
import mpmath as mp
from scipy import stats


def main(argv: list | None = None) -> int:

    REPO = pathlib.Path(".")
    ENTRIES = [
        "bench/tools/run_simulated_resumable_2026-11-08.py",   # the arm's launcher
        "bench/tools/cy_actuator_2026-11-03.py",               # the actuator
        "bench/reference_runner_v3.py",                        # the runner
        "bench/runner_core.py",                                # the test article
        "bench/dm/_types.py",                                  # the context file
    ]

    def module_candidates(name: str):
        """Possible on-disk paths for a dotted or bare module name."""
        parts = name.split(".")
        for base in ("", "bench/", "scripts/", "bench/tools/", "bench/dm/"):
            yield REPO / (base + "/".join(parts) + ".py")
            yield REPO / (base + "/".join(parts) + "/__init__.py")

    def imports_of(path: pathlib.Path):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            return set()
        out = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    out.add(a.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                out.add(node.module)
        return out

    # ---- transitive closure -------------------------------------------------
    closure, frontier = set(), [REPO / e for e in ENTRIES]
    while frontier:
        p = frontier.pop()
        rp = str(p).lstrip("./")
        if rp in closure or not p.is_file():
            continue
        closure.add(rp)
        for name in imports_of(p):
            for cand in module_candidates(name):
                if cand.is_file():
                    c = str(cand).lstrip("./")
                    if c not in closure:
                        frontier.append(cand)

    print(f"B20 ENTRY POINTS            {len(ENTRIES)}")
    print(f"TRANSITIVE IMPORT CLOSURE   {len(closure)} source files")
    stems = {pathlib.Path(c).stem for c in closure}
    print(f"  distinct module stems     {len(stems)}")

    # ---- which guards touch the closure? ------------------------------------
    TESTS = sorted((REPO/"bench"/"tests").glob("test_*.py"))
    on, off = [], []
    for t in TESTS:
        names = imports_of(t)
        txt = t.read_text(encoding="utf-8", errors="replace")
        # a guard reaches the closure if it IMPORTS a closure module, or loads one
        # by path (spec_from_file_location is the project's dominant idiom)
        hit = any(n.split(".")[-1] in stems for n in names)
        if not hit:
            hit = any(re.search(r"[\"']([^\"']*/)?" + re.escape(s) + r"\.py[\"']", txt)
                      for s in stems)
        (on if hit else off).append(t.name)

    n = len(TESTS)
    k = len(on)
    z = stats.norm.ppf(0.975)
    p = k/n
    d = 1+z*z/n
    c = (p+z*z/(2*n))/d
    h = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    cp = (float(stats.beta.ppf(0.025, k, n-k+1)), float(stats.beta.ppf(0.975, k+1, n-k)))
    k_np = int(np.sum([1 for _ in on]))
    k_mp = int(mp.mpf(len(on)))
    assert k_np == k_mp == k
    print(f"\nGUARDS REACHING THE CLOSURE {k} of {n} = {p:.6f}")
    print(f"  Wilson          [{max(0,c-h):.6f}, {min(1,c+h):.6f}]")
    print(f"  Clopper-Pearson [{cp[0]:.6f}, {cp[1]:.6f}]")
    print(f"GUARDS NOT REACHING IT      {n-k} = {(n-k)/n:.6f}")

    # ---- THE DECISIVE QUESTION: are tonight's 41 failures inside it? --------
    FAILING = ["test_operational_scripts.py",
               "test_recovery_marker_2026-09-08.py",
               "test_the_morning_report_is_generated_2026-10-12.py",
               "test_task_list_burndown_2026-09-11.py",
               "test_source_text_and_neighbour_audit_2026-09-11.py",
               "test_precommit_gate_cost_2026-09-10.py",
               "test_orphan_citation_era_2026-09-17.py",
               "test_every_versioned_hook_is_the_live_one_2026-10-03.py",
               "test_the_risked_guards_come_from_the_diff_2026-11-22.py",
               "test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py",
               "test_the_ticket_gate_states_2026-10-24.py"]
    print("\n★ TONIGHT'S FAILING GUARD FILES, against the closure")
    inside = [f for f in FAILING if f in on]
    outside = [f for f in FAILING if f in off]
    for f in FAILING:
        where = "INSIDE  B20 closure" if f in on else ("outside B20 closure" if f in off
                 else "NOT FOUND in bench/tests")
        print(f"  {where}   {f}")
    print(f"\n  inside  {len(inside)} of {len(FAILING)}")
    print(f"  outside {len(outside)} of {len(FAILING)}")
    if FAILING:
        kk, nn = len(inside), len(FAILING)
        pz = kk/nn
        dd = 1+z*z/nn
        cc = (pz+z*z/(2*nn))/dd
        hh = z*np.sqrt(pz*(1-pz)/nn+z*z/(4*nn*nn))/dd
        print(f"  share inside {pz:.6f}, Wilson [{max(0,cc-hh):.6f}, {min(1,cc+hh):.6f}]")
    print("\n★ LIMIT, STATED: an import closure is still a PROXY for 'can affect B20'.")
    print("  A guard outside it cannot reach B20's code by import, which is the")
    print("  strongest negative statement available without running coverage. It does")
    print("  NOT prove a guard inside it actually exercises B20 behaviour.")

    return 0


if __name__ == "__main__":
    #: ★ `answer_help` INSIDE `__main__`, NOT AT MODULE LEVEL. At module level it
    #: reads sys.argv AT IMPORT, so importing this file from anywhere whose argv
    #: carries extra tokens exits 2 before the importer runs a line -- under
    #: pytest that is always, and it cost 23 fixture errors in
    #: bench/tests/test_cy_is_mechanical_2026-12-01.py on 2026-12-01. The work
    #: also lives in `main()` so `--help` never pays for the measurement, which
    #: is his standing rule that a help request must cost neither money nor
    #: minutes.
    import sys as _sys
    _sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help                       # noqa: PLC0415
    answer_help(__doc__, __file__)
    raise SystemExit(main())
