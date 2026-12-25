# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'the_unreconciled_count_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5d880924a56f0f0d204fc8d7dbd49a7461d423008ed4e8857c9ff7edb894798b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: UNINTERPRETABLE -- round `the_unreconciled_count_and_item9_2026-12-13`,
# seat `fable`. SITE B, the reasoned-withdrawal branch of `_post_convergence_sweep`.
"""FALSIFIER: SITE B retires a TOOL-CONFIRMED finding on a model's prose, and logs it as a tool's act.

THE CLAIM. The reasoned-withdrawal branch of `bench/reference_runner_v3.py:
_post_convergence_sweep` checks 3 things before it retires a finding: the status is not
in `SWEEP_TERMINAL_STATUSES`, the severity is below the cut, and the R_k arithmetic
reproduces. It does NOT check whether a tool has already CONFIRMED the finding, and
CONFIRMED is not in that terminal set. So 1 line of model prose -- `WITHDRAW Cnnnn:
reason` -- moves a finding whose falsifier RAN AND DEMONSTRATED THE DEFECT to REFUTED,
and `registry.resolve` records the transition with `adjudicator="tool"`, its default,
although no tool ran at that door.

HOW IT IS DRIVEN. The REAL `_post_convergence_sweep`, with the same 3 external edges
stubbed that `bench/tests/test_sweep_report_matches_the_sweep_2026-09-17.py` stubs:
`dispatch_to_model` (no model is called), `_declared_models` (1 stub seat) and
`reverify_falsifier` (no subprocess). Nothing else is replaced.

  CASE 1  a CONFIRMED, verified finding with a CONFIRMED falsifier verdict; the stub
          seat replies with a WITHDRAW line only.
  CASE 2  an OPEN finding; the SAME reply carries a falsifier the tool CONFIRMS and a
          WITHDRAW line for the same id. Branch (a) guards on `cid in _handled`;
          branch (b) does not.
  CONTROL the CASE 1 entry WITHOUT a reproducing R_k proof. The door must refuse, or
          this falsifier is not reading the door it claims to read.

AND THE ARCHIVE, so the constructed case cannot be dismissed as unreachable: every
distinct archived registry is scanned for an entry carrying `withdraw_reason` beside
`falsifier_verdict == "CONFIRMED"`. THE ARCHIVE IS REPORTED AND DOES NOT DECIDE THE
VERDICT: it is history, and no repair to the door can change what an archived run
recorded, so a falsifier that failed on it would stay red for ever and say nothing
about the code.

Raises AssertionError (and prints FALSIFIED) if and only if the door still does it.
Run from the repository root:
    python3 scripts/panel_falsifiers/a_tool_confirmed_finding_is_withdrawn_on_prose_2026-12-13.py
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[2]
for _p in (str(REPO), str(REPO / "bench")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bench.falsifier_verify as fv            # noqa: E402
import bench.reference_runner_v3 as rr         # noqa: E402

PROOF = {"status": "PASS", "model_rk": 0.4, "recomputed_rk": 0.4, "delta": 0.0, "round": 1}
WITHDRAW = "WITHDRAW C0001: on reflection this is intended behaviour, not a defect\n"
FALSIFIER = "FALSIFIER: C0001\n```python\nassert False\n```\n"


def _sweep(entry: dict, reply: str, verdict: str = "CONFIRMED"):
    reg = rr.FindingRegistry()
    reg.entries["C0001"] = dict(entry)
    cfg = types.SimpleNamespace(post_convergence_sweep_rounds=1,
                                test_article="bench/reference_runner_v3.py")
    saved = (rr.dispatch_to_model, rr._declared_models, fv.reverify_falsifier)
    rr.dispatch_to_model = lambda mc, prompt, system, enable_tools=True: (reply, 0.0)
    rr._declared_models = lambda e, c: [types.SimpleNamespace(label="STUB")]
    fv.reverify_falsifier = lambda code, repo_root=None: verdict
    try:
        stats = rr._post_convergence_sweep(reg, {}, cfg, round_idx=5, repo_root=REPO)
    finally:
        rr.dispatch_to_model, rr._declared_models, fv.reverify_falsifier = saved
    return reg.entries["C0001"], stats


def main() -> int:
    sub = rr.CRITICAL_SEVERITY_THRESHOLD - 0.05
    confirmed = {"canonical_id": "C0001", "status": "CONFIRMED", "severity": sub,
                 "source_model": "X", "verified": True, "falsifier_verdict": "CONFIRMED",
                 "falsifier_code": "assert False", "severity_proof": dict(PROOF)}
    hits = []

    # CONTROL: the same entry with NO reproducing proof must be refused at the door.
    e, stats = _sweep({k: v for k, v in confirmed.items() if k != "severity_proof"}, WITHDRAW)
    control_ok = e["status"] == "CONFIRMED" and stats["withdrawn"] == 0
    print(f"CONTROL  no R_k proof: status {e['status']}, withdrawn {stats['withdrawn']}, "
          f"computed_evidence {stats.get('computed_evidence')}  -> door refuses: {control_ok}")
    assert control_ok, ("the control did not behave: this falsifier is not reading the "
                        "door it claims to read, so nothing below may be used")

    # CASE 1: tool-CONFIRMED, then 1 line of prose.
    e, stats = _sweep(confirmed, WITHDRAW)
    last = (e.get("status_log") or [{}])[-1]
    print(f"CASE 1   tool-CONFIRMED + WITHDRAW line: status {e['status']}, "
          f"falsifier_verdict {e.get('falsifier_verdict')}, verified {e.get('verified')}, "
          f"withdrawn {stats['withdrawn']}, transition {last.get('from')}->{last.get('to')} "
          f"adjudicator {last.get('adjudicator')!r}")
    if e["status"] == "REFUTED":
        hits.append("CASE 1: a finding a tool CONFIRMED was retired to REFUTED on model prose"
                    + (", and the transition is logged adjudicator='tool'"
                       if last.get("adjudicator") == "tool" else ""))

    # CASE 2: cleared by a tool and withdrawn by prose inside 1 reply.
    opened = {"canonical_id": "C0001", "status": "OPEN", "severity": sub,
              "source_model": "X", "severity_proof": dict(PROOF)}
    e, stats = _sweep(opened, FALSIFIER + WITHDRAW)
    print(f"CASE 2   falsifier CONFIRMED + WITHDRAW in 1 reply: status {e['status']}, "
          f"cleared {stats['cleared']}, withdrawn {stats['withdrawn']}, "
          f"resolved_by_sweep {e.get('resolved_by_sweep')!r}, "
          f"withdrawn_by_sweep {e.get('withdrawn_by_sweep')!r}")
    if stats["cleared"] and stats["withdrawn"] and e["status"] == "REFUTED":
        hits.append("CASE 2: 1 finding was counted cleared AND withdrawn, and ends REFUTED")

    # THE ARCHIVE: has the door ever done this?
    spec = importlib.util.spec_from_file_location(
        "r1_producer", REPO / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    regs = p.distinct_registries()
    prose = [(n, c, x) for n, r in regs for c, x in r["entries"].items()
             if isinstance(x, dict) and x.get("withdrawn_by_sweep") and x.get("withdraw_reason")]
    over = [(n, c, x) for n, c, x in prose
            if (x.get("falsifier_verdict") or "").upper() == "CONFIRMED"]
    licensed = [t for t in prose if rr.rk_arithmetic_reproduces(t[2])]
    print(f"ARCHIVE  {len(regs)} registries: {len(prose)} prose withdrawals, {len(licensed)} "
          f"on the R_k licence; carrying falsifier_verdict CONFIRMED: {len(over)}")
    for n, c, x in over:
        log = [(s.get("from"), s.get("to"), s.get("adjudicator")) for s in x.get("status_log") or []]
        print(f"         {n[:50]} {c}: status {x.get('status')}, verified {x.get('verified')}, "
              f"severity {x.get('severity')}, by {x.get('withdrawn_by_sweep')}")
        print(f"           status_log {log}")
    if over:
        k, n_ = len(over), len(licensed)
        print(f"         {k}/{n_} = {k / n_:.6f}  {p.wilson_and_cp(k, n_)}")
        print("         (history: reported as evidence the path is REACHED; it does not "
              "enter the verdict below)")

    for h in hits:
        print(f"FALSIFIED -- {h}")
    assert not hits, f"{len(hits)} demonstration(s) of the defect; see FALSIFIED lines above"
    print("clean: the door did not retire a tool-confirmed finding")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
