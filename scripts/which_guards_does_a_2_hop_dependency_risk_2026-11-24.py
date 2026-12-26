"""The pre-board ladder is a 1-HOP predictor. This measures what it misses, and
what closing the gap would cost. Entry B253.

DRAFTED 2026-11-24; destination `scripts/`.

★ WHY IT EXISTS, AND IT IS THE RULE I HAD JUST INVOKED AGAINST MYSELF. Entry B252
records a free seat catching a catch rate quoted with no committed producer, which
`measured-rate-validates-with-its-script` forbids. Hours later I reported entry
B253's central figures -- 101 of 168 guards missed, break-evens of 1.168548 and
0.451221 -- from an inline block that existed nowhere. This file is that block,
committed, so the figures can be recomputed and can move.

THE MECHANISM, PROVEN BY EXECUTION. `scripts/which_guards_does_this_commit_risk_2026-11-22.py`
selects guards that NAME a changed file. A guard reaching its subject through a
producer it LOADS names only the producer:
`bench/tests/test_a_cited_path_must_exist_2026-10-30.py` loads
`scripts/a_cited_path_must_exist_2026-10-30.py` and names the master task list 0
times. So a 1-hop text predictor cannot see the dependency, and on 2026-11-24 a
111-guard ladder passed 2920 tests while 2 dead citations sat in the task list.

WHAT IT REPORTS, AND IT REFUSES THE OBVIOUS FIX. Closing the gap in full is
unaffordable: the break-even catch rate for all the missed guards exceeds 1.0, so
they cannot pay even catching every refusal. A cut restricted to producers naming
the master task list is reachable. That is `composability-requires-a-measurement`
returning a definite answer rather than a preference.

REACHABILITY IS NOT VIABILITY, which is this batch's own correction. No catch rate
for any cut here has been measured; the break-even is reported and no verdict on
whether it pays is.

Run: python3 scripts/which_guards_does_a_2_hop_dependency_risk_2026-11-24.py
     ... --paths-only           the narrow cut, 1 path per line, for pytest
     ... --subject <name>       restrict the 2nd hop to producers naming <name>
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
if not (REPO / "hooks" / "pre-commit").is_file():
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
GATE = REPO / "hooks" / "pre-commit"
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
DERIVER = REPO / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py"

#: Rows under this are indeterminate, not fast refusals. Same constant the cost
#: producers have used since commit fc0b2e60.
INTERRUPTED_UNDER_SECONDS = 120
#: The default 2nd-hop subject: the file this project edits on every batch.
DEFAULT_SUBJECT = "CDSFL_MASTER_TASK_LIST.md"


def gate_guards(repo: pathlib.Path = REPO) -> list[str]:
    """The gate's own GUARDS list, read from the hook rather than re-listed."""
    m = re.search(r'GUARDS="(.*?)"', GATE.read_text(), re.S)
    if not m:
        raise SystemExit(f"ABORT: no GUARDS block in {GATE}")
    return [ln.strip() for ln in m.group(1).splitlines() if ln.strip().endswith(".py")]


def staged(repo: pathlib.Path = REPO) -> list[str]:
    r = subprocess.run(["git", "diff", "--cached", "--name-only"],
                       cwd=str(repo), capture_output=True, text=True, timeout=120)
    return [ln for ln in r.stdout.splitlines() if ln.strip()]


def derived(repo: pathlib.Path = REPO) -> set[str]:
    """What the 1-hop deriver selects. IMPORTED BY INVOCATION, never re-implemented:
    a 2nd implementation of 'what the ladder runs' is how a producer and a consumer
    come to disagree while each is individually correct."""
    if not DERIVER.is_file():
        raise SystemExit(f"ABORT: the 1-hop deriver is missing: {DERIVER}")
    r = subprocess.run([sys.executable, str(DERIVER), "--paths-only"],
                       cwd=str(repo), capture_output=True, text=True, timeout=1800)
    if r.returncode == 3:
        #: ★ EXIT 3 IS A VERDICT, NOT A CRASH -- 2026-12-09. The ladder bound was
        #: wired into `--paths-only` that morning: over the bound it prints NOTHING
        #: to stdout, explains itself on stderr, and exits 3, which `hooks/pre-commit`
        #: reads as "run the FULL board instead of this subset". This consumer tested
        #: `returncode != 0` and so aborted on it, killing the producer before it
        #: printed either of the 2 cuts its own guard requires -- found by chunk 55
        #: of a live board with 120 files staged. The honest 1-hop selection when the
        #: ladder refuses is EVERY GUARD ON THE BOARD, because that is what the gate
        #: would actually run; it is not an empty set, which would silently report a
        #: 0-file ladder as though the deriver had selected nothing.
        return set(gate_guards(repo))
    if r.returncode != 0:
        raise SystemExit(f"ABORT: the deriver exited {r.returncode}\n{r.stderr[-700:]}")
    return {ln.strip() for ln in r.stdout.splitlines() if ln.strip().endswith(".py")}


def producers_named_by(guard: str, repo: pathlib.Path = REPO) -> set[str]:
    """Paths under scripts/, hooks/ or bench/ that a guard builds or names."""
    s = (repo / guard).read_text(errors="replace")
    out: set[str] = set()
    for m in re.finditer(r'"(scripts|hooks|bench)"\s*/\s*"([^"]+\.py)"', s):
        out.add(f"{m.group(1)}/{m.group(2)}")
    for m in re.finditer(r'(scripts|hooks)/([A-Za-z0-9_.-]+\.py)', s):
        out.add(f"{m.group(1)}/{m.group(2)}")
    return out


def two_hop(repo: pathlib.Path = REPO, subject: str | None = None):
    """(all 2-hop guards, those the 1-hop deriver misses).

    A guard is 2-hop on a file when a producer it names mentions that file and the
    guard itself does NOT. `subject` restricts the 2nd hop to one filename.
    """
    gate = gate_guards(repo)
    have = derived(repo)
    targets = [subject] if subject else staged(repo)
    names = {pathlib.Path(t).name for t in targets}
    allg, missed = [], []
    for g in gate:
        p = repo / g
        if not p.is_file():
            continue
        gs = p.read_text(errors="replace")
        if any(n in gs for n in names):
            continue                       # a DIRECT reader; 1 hop, not 2
        for prod in producers_named_by(g, repo):
            pp = repo / prod
            if not pp.is_file():
                continue
            ps = pp.read_text(errors="replace")
            if any(n in ps for n in names):
                allg.append(g)
                if g not in have:
                    missed.append(g)
                break
    return allg, missed


def board_economics(repo: pathlib.Path = REPO):
    """(refusal_rate, E[dur | refused], seconds-per-guard) from the gate's ledger.

    ★ E[dur | REFUSED], not E[dur]. Catching a refusal skips a board THAT WOULD
    HAVE REFUSED, so the saving is drawn from the refused distribution. A free seat
    caught that conflation on 2026-11-24; entry B249's amendment records it.
    """
    rows = [json.loads(ln) for ln in LEDGER.read_text().splitlines() if ln.strip()]
    det = [r for r in rows if r["seconds"] >= INTERRUPTED_UNDER_SECONDS]
    ref = [r["seconds"] for r in det if r["exit"] != 0]
    if not det or not ref:
        raise SystemExit("ABORT: the ledger holds no determinate refusal")
    import numpy as np                                      # noqa: PLC0415
    rate = len(ref) / len(det)
    # ★ SECONDS-PER-GUARD IS DERIVED FROM THE RECORDED PRE-BOARD RUN, NOT TYPED.
    # The first draft of this function hardcoded `1440.11 / 109` under a comment
    # claiming it came from a run -- a figure typed rather than read, which is the
    # defect entry B252 records a free seat catching in a sibling producer. It is
    # now parsed from `.cdsfl_tmp/preboard_evidence.json`, which stores both the
    # guard count and the run's own summary line.
    #
    # ITS HONEST LIMIT: the rate depends on WHICH guards ran. Ladder 9 measured
    # 1440.11 s over 109 guards = 13.2120 s each; the 39-guard cut measured
    # 340.17 s over 39 = 8.7223 s each. So this is 1 observation of a quantity
    # that varies with the subset, and no interval is attached to it.
    spg, spg_src = None, "absent"
    ev = REPO / ".cdsfl_tmp" / "preboard_evidence.json"
    if ev.is_file():
        try:
            d = json.loads(ev.read_text())
            m = re.search(r"in ([\d.]+)s", str(d.get("result", "")))
            g = int(d.get("guards") or 0)
            if m and g > 0:
                spg = float(m.group(1)) / g
                spg_src = f"{m.group(1)}s over {g} guard(s), from the recorded run"
        except Exception:                                   # noqa: BLE001
            spg = None
    if spg is None:
        raise SystemExit(
            "ABORT: no recorded pre-board run to derive seconds-per-guard from. "
            "Run a pre-board subset and record it with "
            "`scripts/the_preboard_evidence_matches_the_tree_2026-11-23.py "
            "--record --guards N --result '<summary>'`. A typed constant is not "
            "a measurement and this producer will not invent one.")
    return rate, float(np.mean(ref)), spg, len(ref), len(det), spg_src


def break_even(cost_s: float, board_s: float, refusal_rate: float) -> float:
    if board_s <= 0 or refusal_rate <= 0:
        raise ValueError("a non-positive denominator has no break-even")
    return cost_s / (board_s * refusal_rate)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    import argparse                                         # noqa: PLC0415
    ap = argparse.ArgumentParser(
        description=(__doc__ or "").strip().split("\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subject", help="the changed file to start from")
    ap.add_argument("--paths-only", action="store_true",
                    help="print the test files' paths and nothing else")
    a = ap.parse_args(argv)
    subject, narrow_only = a.subject, a.paths_only

    if narrow_only:
        _all_n, missed_n = two_hop(subject=subject or DEFAULT_SUBJECT)
        print("\n".join(missed_n))
        return 0

    import sympy as sp                                      # noqa: PLC0415
    from statsmodels.stats.proportion import proportion_confint  # noqa: PLC0415

    rate, mref, spg, nref, ndet, spg_src = board_economics()
    saving = rate * mref
    print("== the gate, the ledger and the 1-hop ladder ==")
    print(f"   GUARDS            : {len(gate_guards())}")
    print(f"   staged            : {len(staged())}")
    print(f"   refusal rate      : {rate:.6f} ({nref} of {ndet})")
    w = proportion_confint(nref, ndet, method="wilson")
    print(f"     Wilson          : [{w[0]:.6f}, {w[1]:.6f}]")
    print(f"   E[dur | refused]  : {mref:.6f} s = {mref/60:.2f} min")
    print(f"   seconds per guard : {spg:.4f}   ({spg_src})")
    print(f"   expected saving   : rate x E[dur|refused] = {saving:.2f} s")
    print()

    for label, subj in (("ALL staged files", None), (f"only {DEFAULT_SUBJECT}", DEFAULT_SUBJECT)):
        allg, missed = two_hop(subject=subj)
        print(f"== 2-hop on {label} ==")
        print(f"   2-hop guards      : {len(allg)}")
        print(f"   MISSED by the 1-hop ladder: {len(missed)}")
        if allg:
            k, n = len(missed), len(allg)
            ww = proportion_confint(k, n, method="wilson")
            cc = proportion_confint(k, n, method="beta")
            print(f"     {k}/{n} = {k/n:.6f}")
            print(f"     Wilson          [{ww[0]:.6f}, {ww[1]:.6f}]")
            print(f"     Clopper-Pearson [{cc[0]:.6f}, {cc[1]:.6f}]")
            ex = sp.Rational(k, n)
            print(f"     sympy exact {ex} = {float(ex):.6f} "
                  f"(agrees to {abs(float(ex)-k/n):.2e})")
        if missed:
            cost = spg * len(missed)
            be = break_even(cost, mref, rate)
            exr = (sp.Rational(str(round(cost, 6)))
                   / (sp.Rational(str(round(mref, 6))) * sp.Rational(nref, ndet)))
            print(f"   cost to run them  : {cost:.0f} s = {cost/60:.2f} min")
            print(f"   BREAK-EVEN catch rate: {be:.6f}  sympy {float(exr):.6f} "
                  f"(agrees to {abs(be-float(exr)):.2e})")
            print(f"   REACHABLE (below 1.0): {be < 1.0}"
                  + (f"   1 refusal in {1/be:.1f}" if be < 1.0 else
                     "   -> cannot pay even catching EVERY refusal"))
        print()

    print("== WHAT IS NOT CLAIMED ==")
    print("   REACHABILITY IS NOT VIABILITY. No catch rate for any cut above has")
    print("   been measured, so no verdict on whether one pays is given here. That")
    print("   is entry B249's amendment applied to this producer: substituting a")
    print("   weakly-estimated catch rate to license a verdict is the defect it")
    print("   corrects. The break-even needs no such estimate and is the figure to")
    print("   report. The seconds-per-guard figure is 1 measured pre-board run and")
    print("   carries no interval.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
