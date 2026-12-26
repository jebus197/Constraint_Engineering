#!/usr/bin/env python3
"""THE 2026-11-29 BATCH, EVERY FIGURE RE-COMPUTED FROM THE LIVE TREE.

`measured-rate-travels-with-its-script`: a number that exists only as prose in a
note, a brief or a commit message is a claim ABOUT evidence, not evidence. Every
figure this batch quotes to the founder or to a panel seat is printed here.

★ IT READS THE WORKING TREE, DELIBERATELY. The batch is uncommitted, so a
producer resolving `git show HEAD:...` would measure the tree as it was BEFORE
the work and report figures that contradict the brief. `scripts/panel_brief_validate.py`
executes a declared figure's script with `cwd=REPO` against the files as they
stand, so a working-tree producer is exactly what a declaration needs.

★ EVERY PROPORTION CARRIES AN INTERVAL ON 2 INDEPENDENT ROUTES, and the routes
are chosen for INDEPENDENCE rather than for count: `statsmodels.proportion_confint`
and a hand-written closed form for Wilson; `scipy.stats.beta.ppf` and an mpmath
exact-tail solve for Clopper-Pearson. `statsmodels` and `scipy` resolve to the
same verifier for an ordinary statistical test, which is why the second route of
each pair is written out rather than called.

HYPOTHESIS: every figure the 2026-11-29 batch states reproduces from this tree.
FALSIFIED BY: any figure here that disagrees with the brief or the report.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

import numpy as np  # noqa: E402
from mpmath import mp, mpf  # noqa: E402
from scipy import stats  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

mp.dps = 40


def _wilson_closed(k: int, n: int, z: float = 1.959963984540054):
    """Wilson, written out. INDEPENDENT ROUTE, not a second call to the same code."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return ((c - h) / d, (c + h) / d)


def _cp_mpmath(k: int, n: int, alpha: float = 0.05):
    """Clopper-Pearson from the EXACT BINOMIAL TAILS, solved in mpmath.

    `mpmath.betainc` has failed to converge at these parameters in this project
    before, so the tails are summed and bisected instead.
    """
    if n == 0:
        return (0.0, 0.0)

    def upper_tail(p):      # P(X >= k)
        return sum(mp.binomial(n, i) * mpf(p) ** i * (1 - mpf(p)) ** (n - i)
                   for i in range(k, n + 1))

    def lower_tail(p):      # P(X <= k)
        return sum(mp.binomial(n, i) * mpf(p) ** i * (1 - mpf(p)) ** (n - i)
                   for i in range(0, k + 1))

    def bisect(f, target, lo, hi):
        for _ in range(200):
            mid = (lo + hi) / 2
            if f(mid) < target:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)

    low = 0.0 if k == 0 else bisect(upper_tail, mpf(alpha) / 2, mpf(0), mpf(1))
    high = 1.0 if k == n else bisect(
        lambda p: 1 - lower_tail(p), 1 - mpf(alpha) / 2, mpf(0), mpf(1))
    return (low, high)


def prop(label: str, k: int, n: int) -> None:
    if n == 0:
        print(f"  {label}: 0 of 0 -- no denominator, no interval")
        return
    pt_np = float(np.float64(k) / np.float64(n))
    pt_mp = float(mpf(k) / mpf(n))
    w_sm = proportion_confint(k, n, method="wilson")
    w_cf = _wilson_closed(k, n)
    cp_sp = proportion_confint(k, n, method="beta")
    cp_mp = _cp_mpmath(k, n)
    print(f"  {label}: {k} of {n} = {pt_np:.6f}  "
          f"(mpmath {pt_mp:.6f}, |diff| {abs(pt_np - pt_mp):.3e})")
    print(f"      Wilson  statsmodels [{w_sm[0]:.6f}, {w_sm[1]:.6f}]  "
          f"closed form [{w_cf[0]:.6f}, {w_cf[1]:.6f}]  "
          f"agree {max(abs(w_sm[0]-w_cf[0]), abs(w_sm[1]-w_cf[1])):.3e}")
    print(f"      C-P     scipy/beta  [{cp_sp[0]:.6f}, {cp_sp[1]:.6f}]  "
          f"mpmath tails [{cp_mp[0]:.6f}, {cp_mp[1]:.6f}]  "
          f"agree {max(abs(cp_sp[0]-cp_mp[0]), abs(cp_sp[1]-cp_mp[1])):.3e}")
    assert max(abs(w_sm[0]-w_cf[0]), abs(w_sm[1]-w_cf[1])) < 1e-9, "Wilson routes disagree"
    assert max(abs(cp_sp[0]-cp_mp[0]), abs(cp_sp[1]-cp_mp[1])) < 1e-6, "C-P routes disagree"


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, m)
    if str(REPO / "scripts") not in sys.path:
        sys.path.insert(0, str(REPO / "scripts"))
    spec.loader.exec_module(m)
    return m


def main() -> int:
    print("THE 2026-11-29 BATCH, EVERY FIGURE RE-COMPUTED\n")

    # ── 1. THE ON-PATH SET, THE PARTITION AND THE STOPPING RULE ───────────
    from bench.on_path import survey, partition, offspring_mean_scoped
    s = survey()
    on, off = partition()
    print("1. THE ON-PATH SET, FROM THE 1 PREDICATE")
    print(f"  open entries                         : {s.open_entries}")
    print(f"  ON-PATH UNION                        : {len(s.entries)} {list(s.entries)}")
    print(f"  task-list surface                    : {len(s.from_task_list)} {list(s.from_task_list)}")
    print(f"  ticket surface                       : {len(s.from_tickets)} {list(s.from_tickets)}")
    print(f"  OVERLAP                              : {len(s.overlap)} {list(s.overlap)}")
    print(f"  the 2 surfaces agree                 : {s.surfaces_agree}")
    print(f"  open tickets blocking B20            : {len(s.tickets)}")
    print(f"  blocking tickets NO entry can reach  : {len(s.unreachable)}")
    print(f"  open tickets with NO severity        : {len(s.untriaged)}")
    prop("ON-PATH SHARE", len(s.entries), s.open_entries)
    prop("BLOCKING TICKETS UNREACHABLE FROM ANY ENTRY", len(s.unreachable), len(s.tickets))
    print(f"  PARTITION: panel now {len(on)}, to the experiment {len(off)}, "
          f"sum {len(on) + len(off)} == open {s.open_entries}: "
          f"{len(on) + len(off) == s.open_entries}")
    print(f"  STOPPING RULE SATISFIED              : {s.terminated()}")

    # ── 2. THE TERMINATION ARITHMETIC ─────────────────────────────────────
    M_UNSCOPED = 1.201201   # from does_the_goal_scoped_stop_actually_terminate_2026-11-26.py
    m_on = offspring_mean_scoped(M_UNSCOPED)
    print("\n2. THE TERMINATION ARITHMETIC (Galton-Watson)")
    print(f"  unscoped offspring mean m            : {M_UNSCOPED:.6f}  -> m > 1, never empties")
    #: ★ THE LABEL NO LONGER CALLS THIS THE SCOPED MEAN, corrected 2026-11-30
    #: on the `cc2` seat's finding in the joint round, confirmed by execution.
    #: It read `SCOPED offspring mean m_on = m*share`, which ASSERTS the very
    #: equation both free seats refuted: the scoped mean is the unscoped mean
    #: times P(child on-path | parent on-path), a conditional offspring
    #: probability, while `share` is a stock ratio. Naming the product `m_on`
    #: made the refuted step read as a definition, so a reader could re-quote
    #: it as the scoped mean despite the "NOT a proof" line underneath.
    print(f"  m times the stock SHARE (a REFUTED proxy, NOT the scoped mean"
          f") : {m_on:.6f}")
    print(f"  that refuted proxy is below 1 (which proves NOTHING): "
          f"{m_on < 1.0}")
    print( "    ★ this product omits q and the policy biases it downward;")
    print( "      see section 7 for the quantity that decides it")
    #: The share would have to exceed 1/m for scoping to fail. 2 routes.
    thresh_np = float(np.float64(1.0) / np.float64(M_UNSCOPED))
    thresh_mp = float(1 / mpf(M_UNSCOPED))
    print(f"  the share would have to exceed 1/m   : {thresh_np:.6f} "
          f"(mpmath {thresh_mp:.6f}, |diff| {abs(thresh_np-thresh_mp):.3e})")
    print(f"  headroom (threshold - actual share)  : {thresh_np - s.share:.6f}")

    #: ★ z3 AND SymPy ON THE TERMINATION CLAIM, because it is the batch's
    #: central assertion and a float comparison is 1 tool. The question is not
    #: "is 0.121641 < 1" -- it is whether ANY admissible (m, share) pair in the
    #: measured ranges reaches 1. z3 answers that; SymPy gives the boundary in
    #: closed form so the 2 can be compared.
    import sympy as sp
    import z3
    w_lo, w_hi = proportion_confint(len(s.entries), s.open_entries, method="wilson")
    M_LO, M_HI = 1.189189, 1.213213      # the producer's own interval on m
    zm, zs = z3.Reals("m share")
    solver = z3.Solver()
    solver.add(zm >= M_LO, zm <= M_HI, zs >= w_lo, zs <= w_hi, zm * zs >= 1)
    verdict = solver.check()
    sym_m, sym_s = sp.symbols("m s", positive=True)
    boundary = sp.solve(sp.Eq(sym_m * sym_s, 1), sym_s)[0]
    at_max = float(boundary.subs(sym_m, sp.Rational(str(M_HI))))
    print(f"  z3: any (m, share) in [{M_LO}, {M_HI}] x [{w_lo:.6f}, {w_hi:.6f}]")
    print(f"      with m*share >= 1 ?              : {verdict}")
    print(f"  SymPy: the boundary share = 1/m, at m = {M_HI} that is {at_max:.6f}")
    print(f"      the Wilson UPPER bound {w_hi:.6f} is below it: {w_hi < at_max}")
    assert str(verdict) == "unsat", (
        "z3 found an admissible pair reaching 1, so scoping does not terminate "
        "across the measured range and entry B274 is reopened")

    # ── 3. THE DEPTH LIMIT, AND WHY IT HAS NEVER FIRED ────────────────────
    tlm = _load("scripts/task_list_markers.py", "_tlm_figs")
    ents = tlm.parse_entries()
    with_parent = [e for e in ents if (e.parent or "")]
    beyond = [e.ident for e in ents if tlm.beyond_depth_limit(e.ident, _entries=ents)]
    print("\n3. THE 2ND TERMINATION MECHANISM: THE DEPTH LIMIT, AND IT IS VACUOUS")
    print(f"  DEPTH_LIMIT                          : {tlm.DEPTH_LIMIT}")
    print(f"  entries                              : {len(ents)}")
    print(f"  entries carrying a parent            : {len(with_parent)}")
    print(f"  entries BEYOND the limit             : {len(beyond)}")
    print(f"  depth_escalations()                  : {len(tlm.depth_escalations())}")
    prop("ENTRIES AT DEPTH 0", len(ents) - len(with_parent), len(ents))
    print("  SO: a live mechanism, wired into check() on every board and every")
    print("  turn, guarded and mutation-tested, that has decided NOTHING.")

    # ── 4. THE BURNDOWN ───────────────────────────────────────────────────
    import re
    doc = (REPO / "experimental_notes/His_Verdicts_Drilldown_2026-11-26.md").read_text()
    from bench.ticket_store import TicketStore, TERMINAL, REJECTED
    st = TicketStore()
    ROW = re.compile(r"^\|\s*(\d+)\s*\|.*?\|\s*`([a-z]{2,3}):([0-9a-f]{12})`\s*\|", re.M)
    second = doc.index("## His actions of 26 November")
    rows = ROW.findall(doc[doc.index("## Summary"):second]) + ROW.findall(doc[second:])
    SETTLED = set(TERMINAL) | {REJECTED}
    statuses = [st.get(h).status for _n, _k, h in rows]
    done = sum(1 for x in statuses if x in SETTLED)
    print("\n4. HIS BURNDOWN LIST")
    prop("SETTLED", done, len(rows))
    b20 = [f"{k}:{h}" for _n, k, h in rows
           if st.get(h).status not in SETTLED and (st.get(h).blocks or "") == "B20"]
    print(f"  still OPEN                           : {len(rows) - done}")
    print(f"  of those, declaring they block B20   : {len(b20)} {b20}")

    # ── 5. THE RENDERER NO LONGER WRITES ON A BARE RUN ────────────────────
    import hashlib
    import subprocess
    one = REPO / "experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md"
    before = hashlib.sha256(one.read_bytes()).hexdigest()
    arch_before = sorted(p.name for p in
                         (REPO / "experimental_notes").glob("CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"))
    r = subprocess.run(
        [sys.executable, "scripts/render_the_task_list_as_one_line_each_2026-11-26.py"],
        cwd=REPO, capture_output=True, text=True, timeout=180)
    after = hashlib.sha256(one.read_bytes()).hexdigest()
    arch_after = sorted(p.name for p in
                        (REPO / "experimental_notes").glob("CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"))
    mutated = (0 if before == after else 1) + len(set(arch_after) - set(arch_before))
    print("\n5. ENTRY B285: THE BOARD'S OWN GUARD NO LONGER DIRTIES THE TREE")
    print(f"  bare run exit code                   : {r.returncode}")
    print(f"  tracked files MUTATED by a bare run  : {mutated}")
    print(f"  the run announced a staged path      : {'STAGE:' in r.stdout}")
    print(f"  the run reported a DRY RUN           : {'DRY RUN' in r.stdout}")

    # ── 6. THE MUTATION HARNESS IS APPLICABLE ─────────────────────────────
    mut = subprocess.run(
        [sys.executable, "scripts/the_render_write_split_mutations_2026-11-29.py",
         "--check-anchors"], cwd=REPO, capture_output=True, text=True, timeout=180)
    declared = sum(1 for ln in mut.stdout.splitlines() if " hit(s)  " in ln)
    #: ★ THE EXPECTED COUNT IS DERIVED FROM THE HARNESS, NOT TYPED.
    #: This line pinned 14 and the harness grew to 18 when the free panel's
    #: fixes were adopted, so this producer exited 1 and the panel-brief
    #: validator refused the brief -- which is the mechanism working, and also
    #: `derive_the_anchor_never_the_expectation`: an expectation typed beside
    #: the thing it measures becomes a lie the moment that thing grows. The
    #: harness's own MUTATIONS table is the definition.
    harness = _load("scripts/the_render_write_split_mutations_2026-11-29.py",
                    "_mut_figs")
    expected = len(harness.MUTATIONS)
    print("\n6. THE BATCH'S MUTATION HARNESS")
    print(f"  mutations the harness DECLARES       : {expected}")
    print(f"  of those, anchors applicable 1:1     : {declared}")
    print(f"  anchor check exit code               : {mut.returncode}")

    #: ★ `m_on < 1.0` WAS AN ASSERTION OF THE REFUTED CLAIM AND IS REMOVED
    #: FROM THE VERDICT, 2026-11-29. Keeping it would pin the defect as
    #: current behaviour: it asserts that the stock-share product is below 1,
    #: which is true and proves nothing, and a guard asserting a refuted claim
    #: goes GREEN exactly when the claim is wrong. What is asserted instead is
    #: that the honest verdict is REPORTED -- UNMEASURED, SUBCRITICAL or
    #: NOT_SHOWN_SUBCRITICAL -- so a reader cannot mistake the estimate for a
    #: proof. `a_guard_can_pin_the_defect_as_current_behaviour`.
    from bench.on_path import observed_on_path_offspring
    offs = observed_on_path_offspring()
    print(f"\n7. THE QUANTITY THAT ACTUALLY DECIDES TERMINATION")
    print(f"  q measured from the parent field     : {offs.verdict}")
    print(f"  worked on-path parents / children    : {offs.parents} / {offs.children}")
    print(f"  ★ TERMINATION IS NOT PROVEN while that reads UNMEASURED.")
    print("\nVERDICT")
    ok = (offs.verdict in ("UNMEASURED", "SUBCRITICAL", "NOT_SHOWN_SUBCRITICAL")
          and mutated == 0 and declared == expected
          and mut.returncode == 0
          and len(on) + len(off) == s.open_entries)
    if ok:
        print("  THE HYPOTHESIS HOLDS: every figure reproduces from this tree.")
        return 0
    print("  FALSIFIED: at least 1 figure does not reproduce. See above.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
