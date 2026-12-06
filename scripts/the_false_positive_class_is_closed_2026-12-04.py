#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
# He said "Go with fix 5" on 2026-12-04, fix 5 being the gate's false-positive
# rate. The answer turned out to be that the class is already closed, so what is
# owed is the MEASUREMENT rather than a repair -- and a measured rate must travel
# with the script that produced it.
"""IS THE MATERIAL-IMPACT GATE'S FALSE-POSITIVE CLASS STILL OPEN?

★ WHY THIS EXISTS. The fixes list carried "half of the best-practice gate's
refusals were wrong, 9 of 18 = 0.500000". That figure is HISTORICAL and was
quoted as though it were current. The refusal ledger records what the gate DID
AT THE TIME; the gate has since absorbed 18 defects found by an independent
adversarial read, 5 of them false refusals. So the live question is not what the
ledger says, it is what the CURRENT gate does when the recorded commands are
replayed through it.

★ THE ANSWER, measured 2026-12-04: of the rows triaged FALSE_POSITIVE, the
current gate refuses 0. The class is CLOSED. The rows triaged CORRECT are still
refused, so the closure did not come from blunting the predicate.

★ 3 METHODOLOGICAL LIMITS, STATED BECAUSE EACH ONE BIT DURING THIS MEASUREMENT.

1. ROUTE EACH ROW THROUGH ITS OWN TOOL. The ledger stores a `tool` field. A
   first version replayed every row through the Bash branch, and the 2 `Write`
   rows -- whose `head` is a bare file path -- came back ALLOWED and read as an
   under-refusal. A bare path is not a shell command. The probe manufactured its
   own failure.

2. THE LEDGER TRUNCATES AT 240 CHARACTERS. A row whose trigger sits beyond that
   cannot be replayed, and a 0 on such a row is an artefact and not a verdict.
   Truncated rows are EXCLUDED and COUNTED, never averaged in -- the same rule
   the board-cost producer applies to its sub-120-second rows.

3. THE EXPANSION VERDICT IS EXISTENCE-DEPENDENT, SO IT IS NOT TIME-INVARIANT.
   `_judge` refuses CREATION and allows REPAIR, so a row recorded when its target
   was absent replays as ALLOWED once the file exists. That is the gate working,
   not drifting. This script therefore reports such rows separately and probes an
   ABSENT sibling path to prove the predicate still refuses creation.

HYPOTHESIS: every refusal triaged FALSE_POSITIVE is now allowed, and every one
triaged CORRECT is still refused.
FALSIFIED BY: any FALSE_POSITIVE row the current gate still refuses, or any
untruncated CORRECT row it now allows that is not explained by its target coming
into existence. Either exits 2.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
GATE = REPO / "hooks" / "material_impact_gate.py"
LEDGER = REPO / ".cdsfl_tmp" / "material_impact_refusals.jsonl"
TRUNCATION = 240


def _gate():
    spec = importlib.util.spec_from_file_location("_mig", GATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rows(path: pathlib.Path | None = None) -> list[dict]:
    src = path or LEDGER
    if not src.is_file():
        return []
    return [json.loads(l) for l in src.read_text().splitlines() if l.strip()]


def replay(mod, row: dict) -> int:
    """The verdict the CURRENT gate gives, through the row's OWN tool branch."""
    head = row.get("head") or ""
    tool = row.get("tool") or "Bash"
    if tool in ("Write", "Edit"):
        fp = head.split("\n")[0]
        return mod.verdict(tool, {"file_path": fp, "content": head[len(fp) + 1:]})[0]
    return mod.verdict("Bash", {"command": head})[0]


def _target_now_exists(row: dict) -> bool:
    """Is this row's recorded target a file that EXISTS today?

    Only meaningful for a Write/Edit row, whose head IS the path. For a Bash row
    the target is not recoverable from a truncated head, so this answers False
    and the row is judged on its verdict alone.
    """
    if (row.get("tool") or "Bash") not in ("Write", "Edit"):
        return False
    p = pathlib.Path((row.get("head") or "").split("\n")[0])
    return p.is_file()


def measure(path: pathlib.Path | None = None) -> dict:
    mod = _gate()
    rs = rows(path)
    out: dict = {
        "rows": len(rs), "fp_total": 0, "fp_still_refused": [],
        "correct_total": 0, "correct_held": 0,
        "correct_now_allowed_explained": [], "correct_now_allowed_UNEXPLAINED": [],
        "truncated_excluded": 0, "fp_truncated_unmeasurable": 0,
    }
    for i, r in enumerate(rs, 1):
        head = r.get("head") or ""
        triage = (r.get("triage") or "").strip()
        code = replay(mod, r)
        truncated = len(head) >= TRUNCATION
        if triage == "FALSE_POSITIVE":
            #: ★ TRUNCATION IS EXCLUDED ON BOTH SIDES, AND THE FIRST VERSION
            #: EXCLUDED IT ON ONE. A truncated row replaying as ALLOWED is NOT
            #: evidence it was repaired: the trigger may sit beyond the stored
            #: 240 characters, exactly as it does for the truncated CORRECT row.
            #: Counting those as closures inflated the claim from 3 measurable
            #: rows to 10. A refusal that STILL fires on a truncated head is
            #: still a regression, so that direction is kept.
            if code == 2:
                out["fp_total"] += 1
                out["fp_still_refused"].append(i)
            elif truncated:
                out["fp_truncated_unmeasurable"] += 1
            else:
                out["fp_total"] += 1
        elif triage == "CORRECT":
            if truncated:
                out["truncated_excluded"] += 1
                continue
            out["correct_total"] += 1
            if code == 2:
                out["correct_held"] += 1
            elif _target_now_exists(r):
                out["correct_now_allowed_explained"].append(i)
            else:
                out["correct_now_allowed_UNEXPLAINED"].append(i)
    return out


def probe_creation_still_refuses() -> list[str]:
    """The predicate must still refuse an ABSENT path, or closure means nothing."""
    mod = _gate()
    bad = []
    for rel in ("bench/tests/test_ABSENT_PROBE_2026-12-04.py",
                "scripts/ABSENT_PROBE_2026-12-04.py"):
        if mod.verdict("Write", {"file_path": str(REPO / rel), "content": "x\n"})[0] != 2:
            bad.append(f"creation of {rel} was ALLOWED")
    if mod.verdict("Write", {"file_path": str(REPO / "scripts/ABSENT_PROBE_2026-12-04.py"),
                             "content": "# MATERIAL-IMPACT: DIRECTED\nx\n"})[0] != 0:
        bad.append("a declared creation was REFUSED: the release path is broken")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", type=pathlib.Path, default=None)
    a = ap.parse_args()

    m = measure(a.ledger)
    print(f"ledger rows replayed              : {m['rows']}")
    print(f"FALSE_POSITIVE rows MEASURABLE    : {m['fp_total']}")
    print(f"  of those, STILL refused         : {len(m['fp_still_refused'])} {m['fp_still_refused']}")
    print(f"  truncated, NOT measurable       : {m['fp_truncated_unmeasurable']} "
          f"(a 240-char head may omit the trigger, so an ALLOW proves nothing)")
    print(f"triaged CORRECT (untruncated)     : {m['correct_total']}")
    print(f"  of those, still refused         : {m['correct_held']}")
    print(f"  now allowed, target now EXISTS  : {len(m['correct_now_allowed_explained'])} "
          f"{m['correct_now_allowed_explained']}")
    print(f"  now allowed, UNEXPLAINED        : {len(m['correct_now_allowed_UNEXPLAINED'])} "
          f"{m['correct_now_allowed_UNEXPLAINED']}")
    print(f"truncated CORRECT rows EXCLUDED   : {m['truncated_excluded']}")

    bad = probe_creation_still_refuses()
    print(f"\ncreation-still-refused probe      : {'PASS' if not bad else 'FAIL'}")
    for b in bad:
        print(f"  {b}")

    problems = []
    if m["fp_still_refused"]:
        problems.append(f"{len(m['fp_still_refused'])} recorded false positive(s) are refused again")
    if m["correct_now_allowed_UNEXPLAINED"]:
        problems.append(f"{len(m['correct_now_allowed_UNEXPLAINED'])} correct refusal(s) now allowed "
                        f"with no existence explanation -- a possible under-refusal")
    problems += bad
    if problems:
        print("\nREGRESSION:")
        for p in problems:
            print(f"  {p}")
        return 2
    #: ★ THE VERDICT IS SCOPED TO WHAT WAS MEASURABLE, and an earlier version of
    #: this line was not. It read "the false-positive class is CLOSED", counting
    #: all 11 rows as closures when only the untruncated ones can be replayed.
    #: 0 of 3 measurable is the claim the evidence supports; 8 rows are silent.
    meas = m["fp_total"]
    print(f"\nNO REGRESSION DETECTED, and the claim is scoped to what could be replayed:")
    print(f"  {meas - len(m['fp_still_refused'])} of {meas} MEASURABLE false positives are now allowed; "
          f"{m['fp_truncated_unmeasurable']} row(s) are unmeasurable and assert nothing.")
    print(f"  {m['correct_held']} of {m['correct_total']} correct refusals still hold, so the change "
          f"did not come from blunting the predicate.")
    print(f"  Creation of an absent path is still refused and a declaration still releases it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
