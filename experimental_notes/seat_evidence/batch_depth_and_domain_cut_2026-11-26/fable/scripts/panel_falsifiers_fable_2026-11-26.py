# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_depth_and_domain_cut_2026-11-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 32fb067045caff4360dabf354d26aab047cad6ddb4d38f064d7dd9a07c6ac35c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Falsifiers for 2 defects the fable seat REPORTS but does not repair (2026-11-26).

Each prints FALSIFIED when the defect is present and exits 1; exits 0 otherwise.
Instrument: a Wilson interval on each proportion, computed on 2 routes
(statsmodels and the closed form in SymPy).

F1. THE CUT DOES NOT FOLLOW THE RUN'S DOMAIN. Every product call to
    `critical_cut` passes the default domain at import, and `is_critical` has no
    product caller, so a run started with `--domain biology` or `--domain
    statistics` is gated at the software cut.
F2. NOTHING WRITES `parent:`. No live marker carries the field and no product
    caller passes `parent=` to `set_marker`, so `DEPTH_LIMIT` can escalate nothing.
"""
from __future__ import annotations
import ast, pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "scripts"))


def wilson(k, n):
    import sympy as sp
    from statsmodels.stats.proportion import proportion_confint
    z = sp.Float("1.959963984540054"); p = sp.Rational(k, n)
    den = 1 + z**2 / n
    mid = (p + z**2 / (2 * n)) / den
    half = z * sp.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    a = (max(0.0, float(mid - half)), min(1.0, float(mid + half)))
    b = proportion_confint(k, n, 0.05, "wilson")
    assert max(abs(a[0] - b[0]), abs(a[1] - b[1])) < 1e-9, (a, b)
    return a


def product_files():
    for root in ("bench", "scripts", "hooks"):
        for p in (REPO / root).rglob("*.py"):
            s = str(p)
            if any(x in s for x in ("/tests/", "/logs/", "sandbox_harvest",
                                    "seat_evidence", "_2026-")):
                continue
            yield p


def main() -> int:
    bad = 0
    # ---- F1
    cut_calls, nondefault, is_crit_calls = 0, 0, 0
    for p in product_files():
        if p.name == "ordinal_gate.py":
            continue
        try:
            tree = ast.parse(p.read_text(errors="replace"))
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                name = getattr(n.func, "id", getattr(n.func, "attr", ""))
                if name == "critical_cut":
                    cut_calls += 1
                    a = n.args[0] if n.args else None
                    if not (isinstance(a, ast.Name)
                            and a.id in ("DEFAULT_SEVERITY_DOMAIN", "_domain")):
                        nondefault += 1
                if name == "is_critical" and n.args and len(n.args) == 2:
                    is_crit_calls += 1
    import importlib
    ev = importlib.import_module("bench.evidence")
    from bench.ordinal_gate import critical_cut
    lo, hi = wilson(nondefault, cut_calls)
    print(f"F1 product calls to critical_cut: {cut_calls}; passing a run's own "
          f"domain: {nondefault} = Wilson 95% [{lo:.4f}, {hi:.4f}]")
    print(f"F1 product calls to ordinal_gate.is_critical: {is_crit_calls}")
    print(f"F1 biology cut {critical_cut('biology')[0]}, statistics cut "
          f"{critical_cut('statistics')[0]}, yet LEDGER_CRITICAL_SEVERITY is "
          f"{ev.LEDGER_CRITICAL_SEVERITY} whatever --domain is")
    if cut_calls and nondefault == 0 and is_crit_calls == 0:
        print("FALSIFIED F1: the live gate is the software cut in every domain")
        bad = 1
    # ---- F2
    import task_list_markers as t
    es = t.parse_entries(t.LIST)
    k = sum(1 for e in es if e.parent)
    lo, hi = wilson(k, len(es))
    writers = 0
    for p in product_files():
        if p.name == "task_list_markers.py":
            continue
        try:
            tree = ast.parse(p.read_text(errors="replace"))
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            if (isinstance(n, ast.Call)
                    and getattr(n.func, "id", getattr(n.func, "attr", "")) == "set_marker"
                    and any(kw.arg == "parent" for kw in n.keywords)):
                writers += 1
    print(f"F2 markers carrying parent: {k} of {len(es)} = Wilson 95% "
          f"[{lo:.4f}, {hi:.4f}]; product callers passing parent=: {writers}; "
          f"escalations now: {len(t.depth_escalations())}")
    if k == 0 and writers == 0:
        print("FALSIFIED F2: DEPTH_LIMIT can escalate nothing, the field is never written")
        bad = 1
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
