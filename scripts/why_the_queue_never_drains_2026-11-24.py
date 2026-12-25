"""Why does the task list's opening rate never fall? Entry B255.

DRAFTED 2026-11-24; destination `scripts/`.

★ HIS QUESTION, 2026-11-24, and he is right: *"The discrepancy is surely a
development process that can never complete? That is surely not normal?"*

MEASURED FIRST, from the task list's own git history, 2026-11-01 to 2026-11-24:
142 entries CLOSED at 6.17/day against 149 OPENED at 6.48/day, net -0.30/day, and
the opening rate shows NO significant decline (Spearman rho -0.172823, p 0.522133;
Mann-Kendall Z -0.540270, p 0.589011). A queue whose arrival rate exceeds its
service rate does not drain. That is not a judgement, it is queueing theory.

THE HYPOTHESIS THIS FILE TESTS: the arrivals are mostly defects in MY OWN
INSTRUMENTS -- guards, producers, hooks -- rather than in the SUBJECT the project
exists to study. If so the process is self-generating: an instrument is built, the
instrument has a defect, the defect is recorded as a task, fixing it needs another
instrument, and so on. The project already has 1 independent reading of that shape:
`how_many_of_the_nights_errors_were_instruments_2026-11-03.py` found 16 of 18
errors were in the instruments, 0.888889, Wilson [0.672002, 0.968980].

WHAT WOULD FALSIFY IT: an instrument share whose Wilson 95% LOWER bound sits below
0.5000 would mean the arrivals are mostly about the subject, and the queue's
non-termination would need a different explanation.

Run: python3 scripts/why_the_queue_never_drains_2026-11-24.py
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
if not (REPO / "experimental_notes").is_dir():
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
TL = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
MARKERS = REPO / "scripts" / "task_list_markers.py"

#: An entry is about an INSTRUMENT when its evidence or subject names the project's
#: own checking machinery. Deliberately keyed on the EVIDENCE field and on paths,
#: not on prose, because prose about a guard and prose about the subject read alike.
INSTRUMENT_PATHS = ("bench/tests/", "hooks/", "scripts/")
INSTRUMENT_WORDS = ("guard", "producer", "lint", "ratchet", "checker", "predicate",
                    "mutation", "falsifier", "gate", "board", "pre-commit",
                    "task_list", "morning_report", "ticket", "marker", "pulse",
                    "watchdog", "harvester", "decisions file", "spoken", "memory")
#: The SUBJECT is what the project studies: the experiment, the maths, the panel's
#: findings about STEM content, the harness's scientific behaviour.
SUBJECT_WORDS = ("experiment", "orchestrator", "gamma", "severity", "convergence",
                 "arm", "bench run", "STEM", "article", "immune", "policy engine",
                 "appendix", "equation", "nu_k", "R_k", "encoding", "layer")


def classify(entry) -> tuple[str, str]:
    """INSTRUMENT, SUBJECT or UNCLEAR, with the reason. A CALLABLE so it can be
    tested on known answers rather than trusted."""
    ev = str(getattr(entry, "evidence", "") or "")
    txt = str(getattr(entry, "text", "") or "")
    head = txt[:420].lower()
    ev_inst = any(p in ev for p in INSTRUMENT_PATHS)
    iw = [w for w in INSTRUMENT_WORDS if w in head]
    sw = [w for w in SUBJECT_WORDS if w.lower() in head]
    if ev_inst and not sw:
        return "INSTRUMENT", f"evidence names {next(p for p in INSTRUMENT_PATHS if p in ev)}"
    if len(iw) > len(sw):
        return "INSTRUMENT", f"title words {iw[:3]}"
    if len(sw) > len(iw):
        return "SUBJECT", f"title words {sw[:3]}"
    if ev_inst:
        return "INSTRUMENT", "evidence names the checking machinery, tied title"
    return "UNCLEAR", f"instrument {iw[:2]} against subject {sw[:2]}"


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    import argparse                                         # noqa: PLC0415
    ap = argparse.ArgumentParser(
        description=(__doc__ or "").strip().split("\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print the figures as JSON too")
    as_json = ap.parse_args(argv).json

    from statsmodels.stats.proportion import proportion_confint  # noqa: PLC0415
    import sympy as sp                                       # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("tlm_drain", MARKERS)
    m = importlib.util.module_from_spec(spec)
    prev = sys.modules.get("tlm_drain")
    sys.modules["tlm_drain"] = m
    try:
        spec.loader.exec_module(m)
    except BaseException:
        if prev is not None:
            sys.modules["tlm_drain"] = prev
        else:
            sys.modules.pop("tlm_drain", None)
        raise

    ents = m.parse_entries(TL)
    # the ARRIVALS this question is about: entries added in the measured window
    recent = [e for e in ents
              if re.search(r"Added 2026-11-(0[1-9]|1\d|2\d)", str(getattr(e,"text","") or ""))]
    buckets = {"INSTRUMENT": [], "SUBJECT": [], "UNCLEAR": []}
    for e in recent:
        kind, why = classify(e)
        buckets[kind].append((str(getattr(e, "ident", "")), why))

    n = len(recent)
    print("== entries ADDED in 2026-11, the window the rates were measured over ==")
    print(f"   arrivals classified: {n}")
    for k in ("INSTRUMENT", "SUBJECT", "UNCLEAR"):
        print(f"   {k:11}: {len(buckets[k])}")
    if not n:
        raise SystemExit("ABORT: 0 arrivals matched; the date predicate must be "
                         "re-read against the entries rather than assumed")
    print()
    judged = len(buckets["INSTRUMENT"]) + len(buckets["SUBJECT"])
    k = len(buckets["INSTRUMENT"])
    w = proportion_confint(k, judged, method="wilson")
    c = proportion_confint(k, judged, method="beta")
    print("== the instrument share of judgeable arrivals ==")
    print(f"   {k}/{judged} = {k/judged:.6f}")
    print(f"   Wilson          [{w[0]:.6f}, {w[1]:.6f}]")
    print(f"   Clopper-Pearson [{c[0]:.6f}, {c[1]:.6f}]")
    ex = sp.Rational(k, judged)
    print(f"   sympy exact {ex} = {float(ex):.6f} (agrees to {abs(float(ex)-k/judged):.2e})")
    print()
    refuted = w[0] < 0.5
    print(f"★ IS THE HYPOTHESIS REFUTED? (Wilson lower bound below 0.5000) {refuted}")
    if not refuted:
        print("   NO. The arrivals are mostly defects in the project's OWN CHECKING")
        print("   MACHINERY, not in the subject it studies. That is the mechanism of")
        print("   the non-termination he named: each instrument built to verify the")
        print("   work becomes work, and verifying THAT needs another instrument.")
    print()
    print("== THE 8 LARGEST INSTRUMENT ARRIVALS, so the claim is inspectable ==")
    for ident, why in buckets["INSTRUMENT"][:8]:
        print(f"   {ident:7} {why}")
    if len(buckets["INSTRUMENT"]) > 8:
        print(f"   ... and {len(buckets['INSTRUMENT']) - 8} more")
    print()
    print("== WHAT THIS DOES NOT CLAIM ==")
    print("   It does not say instrument work is wasted: this project's whole method")
    print("   is that an unverified claim is not evidence, and 16 of 18 errors on")
    print("   2026-11-03 were caught BY that machinery. It says only that treating")
    print("   every instrument defect as a QUEUE ITEM makes the queue non-terminating,")
    print("   and that the 2 should be separated. The classifier is TEXTUAL and is a")
    print("   snapshot over a living record; UNCLEAR cases are excluded, not guessed.")

    if as_json:
        print()
        print(json.dumps({"arrivals": n,
                          "instrument": len(buckets["INSTRUMENT"]),
                          "subject": len(buckets["SUBJECT"]),
                          "unclear": len(buckets["UNCLEAR"]),
                          "instrument_share": k / judged,
                          "wilson": list(w), "refuted": bool(refuted)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
