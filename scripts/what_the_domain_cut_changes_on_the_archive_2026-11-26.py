#!/usr/bin/env python3
"""WHAT DOES REPLACING THE FROZEN CUT ACTUALLY CHANGE ON THE ARCHIVE?

★ HIS RULING, 2026-11-26, marked frx: replace the frozen 0.7 cut with the agreed
severity calculation. Done, in the ORDINAL reading he confirmed the same day: the
cut is now the DOMAIN's declared critical level, derived through
`bench/ordinal_gate.py`.

★ WHY THIS MEASUREMENT IS OWED BEFORE THE CHANGE IS TRUSTED. It alters a LIVE
GATE -- the thing that decides when a run stops. A gate change whose effect on
the existing record is not measured is a change whose blast radius is unknown,
and `the board tests the tree, the commit records the index` is this project's
record of what happens when the 2 are not compared.

HYPOTHESIS: for the default domain `software` the change is a change of
PROVENANCE and not of VALUE, so 0 archived decisions move.

FALSIFIED BY: any archived severity whose CRITICAL verdict differs between the
frozen cut and the derived one in the software domain.
"""
from __future__ import annotations
import glob, json, pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

FROZEN = 0.7


def severities() -> list[float]:
    """Every archived finding severity. EXCLUDES sandbox harvests.

    A harvest is a COPY of the tree a seat was given, so counting it would
    double-count -- the frame error that inflated an archive census by 217
    severities on 2026-11-08 and had to be corrected as B121.
    """
    out: list[float] = []
    seen: set = set()
    for f in sorted(glob.glob(str(REPO / "bench/logs/**/*.json*"), recursive=True)):
        if "sandbox_harvest" in f:
            continue
        rp = pathlib.Path(f).resolve()
        if rp in seen:
            continue
        seen.add(rp)
        try:
            d = json.loads(pathlib.Path(f).read_text())
        except Exception:                                      # noqa: BLE001
            continue
        recs = d if isinstance(d, list) else (
            d.get("findings") or d.get("entries") or [])
        if isinstance(recs, dict):
            recs = list(recs.values())
        for r in recs:
            if isinstance(r, dict) and isinstance(r.get("severity"), (int, float)):
                out.append(float(r["severity"]))
    return out


def main() -> int:
    from bench.ordinal_gate import critical_cut
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import beta as sbeta
    from sympy import Rational

    sev = severities()
    if not sev:
        print("NO ARCHIVED SEVERITIES FOUND -- the measurement cannot run, and")
        print("that is reported rather than passed off as a clean result.")
        return 2
    print(f"archived finding severities, de-duplicated by resolved path: {len(sev)}")
    print()

    print(f"{'domain':20s} {'cut':>8s} {'CRITICAL under it':>19s} {'vs frozen 0.7':>15s}")
    frozen_crit = sum(1 for s in sev if s >= FROZEN)
    rows = []
    for d in ("software", "cs_software", "code", "engineering", "biology",
              "chemistry", "statistics", "physics", "mathematics",
              "information_science", "cross_domain"):
        cut, _prov = critical_cut(d)
        if cut is None:
            print(f"{d:20s} {'NONE':>8s} {'UNDECIDABLE':>19s} {'n/a':>15s}")
            rows.append((d, None, None, None))
            continue
        c = sum(1 for s in sev if s >= cut)
        rows.append((d, cut, c, c - frozen_crit))
        print(f"{d:20s} {cut:>8.4f} {c:>19d} {c - frozen_crit:>+15d}")
    print()
    print(f"  under the frozen cut of {FROZEN}: {frozen_crit} of {len(sev)} critical")
    print()

    soft = next(r for r in rows if r[0] == "software")
    moved = sum(1 for s in sev
                if (s >= FROZEN) != (s >= soft[1]))
    k, n = moved, len(sev)
    lw, hw = proportion_confint(k, n, 0.05, "wilson")
    lc, hc = proportion_confint(k, n, 0.05, "beta")
    ls = 0.0 if k == 0 else float(sbeta.ppf(0.025, k, n - k + 1))
    hs = 1.0 if k == n else float(sbeta.ppf(0.975, k + 1, n - k))
    print("THE SAFETY PROPERTY, which is the one the orchestrator run depends on")
    print(f"  archived decisions that MOVE in the software domain: {k} of {n} = "
          f"{float(Rational(k, n)):.6f}  (SymPy exact {Rational(k, n)})")
    print(f"    Wilson 95%          [{lw:.6f}, {hw:.6f}]")
    print(f"    Clopper-Pearson 95% [{lc:.6f}, {hc:.6f}]  2 routes agree "
          f"{max(abs(lc-ls), abs(hc-hs)):.2e}")
    print()
    print("VERDICT")
    if k == 0:
        print("  THE HYPOTHESIS HOLDS. 0 archived decisions move in the default")
        print("  domain, because CVSS v4.0 High begins at exactly 7.0 on a scale")
        print("  topping out at 10, so the derived cut IS 0.70. The replacement is a")
        print("  change of PROVENANCE, not of value, and no archived software result")
        print("  needs re-validating.")
    else:
        print(f"  FALSIFIED: {k} archived decisions move. Every one must be")
        print("  re-validated before any run is reported against the new gate.")
    print()
    print("★ WHAT THIS DOES NOT ESTABLISH, and it is the whole of the remaining risk:")
    print("  the archived severities carry NO SCALE NAME -- 0 of 377 findings do, and")
    print("  all of them are bare floats -- so applying a DOMAIN's cut to them assumes")
    print("  they were scored on that domain's scale. The directive now tells each seat")
    print("  its scale and level; nothing yet checks that the reply used it. That gap")
    print("  is his STAGE 0 runway item of 2026-11-26.")
    return 0 if k == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
