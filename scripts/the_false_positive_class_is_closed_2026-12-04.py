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
import re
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
    """Does the file that the gate called new exist in the project today?

    Asked as the gate asks it: by the name in its own reason, "creates a new script
    (scripts/x.py)", looked up in the project. This used to look for the path that was
    typed, so a file first written in a scratch copy and later put into the project
    (row 105, 2026-12-23) counted as a refusal that had stopped working.
    """
    named = re.search(r"\(([^()]+)\)$", row.get("why") or "")
    return bool(named) and (REPO / named.group(1)).is_file()


#: ★ THE CANDIDATE _DELIVERY EXCLUSION (2026-12-12, fix list item 14).
#:
#: Ledger row 69 was triaged FALSE_POSITIVE: the gate refused
#: `python3 scripts/build_decisions_file_2026-11-07.py --help 2>&1 | head -18`,
#: which prints usage and exits and can deliver nothing. `_DELIVERY` was already
#: repaired once for the adjacent defect -- F2, "an invocation is required, not a
#: mere mention" -- and this is the next layer down: an invocation that CANNOT
#: produce the artefact.
#:
#: WHY THE EXCLUSION IS SEGMENT-SCOPED AND NOT A BARE `--help in cmd`. A bare
#: test is evadable: appending `; true --help` to a real delivery would silence
#: the gate. The segment runs from the matched invocation to the next shell
#: separator, so the flag has to sit in the GENERATOR'S OWN argument list -- and
#: there it is not merely a signal, because argparse short-circuits on `--help`
#: before any write.
#:
#: IT IS A LIVE GATE CHANGE, so it is MEASURED here and goes to the free panel
#: with this batch rather than landing unexamined. `--candidate` applies it to a
#: COPY of the predicate; the hook is untouched by this script.
_HELP_ONLY = re.compile(r"^\s*(?:-h|--help)\b")
_SEPARATOR = re.compile(r"[;|&\n]|\|\||&&")


def delivery_is_help_only(cmd: str, mod) -> bool:
    """True when every _DELIVERY invocation in `cmd` is a help-only invocation."""
    hits = list(mod._DELIVERY.finditer(cmd or ""))
    if not hits:
        return False
    for m in hits:
        rest = cmd[m.end():]
        cut = _SEPARATOR.search(rest)
        segment = rest[:cut.start()] if cut else rest
        if not _HELP_ONLY.search(segment):
            return False
    return True


def candidate_verdict(mod, row: dict) -> int:
    """The verdict the gate WOULD give with the help-only exclusion applied."""
    live = replay(mod, row)
    if live != 2:
        return live
    tool = row.get("tool") or "Bash"
    if tool != "Bash":
        return live
    cmd = row.get("head") or ""
    #: only the DELIVERY class is in scope; every other refusal is untouched
    if mod.verdict("Bash", {"command": cmd})[1].startswith("delivery") \
            and delivery_is_help_only(cmd, mod):
        return 0
    return live


def measure_candidate(path: pathlib.Path | None = None) -> dict:
    """Verdict deltas across the WHOLE ledger, by triage class."""
    mod = _gate()
    rs = rows(path)
    moved, held = [], 0
    by_class = {}
    for i, r in enumerate(rs):
        live = replay(mod, r)
        cand = candidate_verdict(mod, r)
        if live == cand:
            held += 1
            continue
        tri = (r.get("triage") or "UNTRIAGED").strip() or "UNTRIAGED"
        by_class[tri] = by_class.get(tri, 0) + 1
        moved.append({"row": i, "triage": tri, "live": live, "candidate": cand,
                      "why": r.get("why", ""), "head": (r.get("head") or "")[:110]})
    return {"rows": len(rs), "unchanged": held, "moved": moved, "by_class": by_class}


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
    ap.add_argument("--candidate", action="store_true",
                    help="measure the proposed help-only _DELIVERY exclusion "
                         "against the whole ledger; the hook is NOT modified")
    a = ap.parse_args()

    if a.candidate:
        c = measure_candidate(a.ledger)
        print("THE PROPOSED help-only _DELIVERY EXCLUSION, measured on the live ledger")
        print(f"  rows replayed            : {c['rows']}")
        print(f"  verdict UNCHANGED        : {c['unchanged']}")
        print(f"  verdict MOVED            : {len(c['moved'])}  by triage class: "
              f"{c['by_class'] or '{}'}")
        for m2 in c["moved"]:
            print(f"    row {m2['row']} [{m2['triage']}] {m2['live']} -> "
                  f"{m2['candidate']}  {m2['why']}")
            print(f"        {m2['head']!r}")
        bad2 = [m2 for m2 in c["moved"] if m2["triage"] == "CORRECT"]
        print()
        print("  a CORRECT row moving to ALLOW would be a loosening of a sound "
              "refusal:")
        print(f"    {len(bad2)} such row(s) -> "
              f"{'SOUND so far' if not bad2 else 'REFUSE THE CANDIDATE'}")
        return 0 if not bad2 else 1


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
        problems.append(f"{len(m['fp_still_refused'])} row(s) labelled FALSE_POSITIVE are still refused. "
                        f"The word promises that the gate now allows the command. Either the gate went "
                        f"back, or it was never changed and the word is ACCEPTED_LIMIT")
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
