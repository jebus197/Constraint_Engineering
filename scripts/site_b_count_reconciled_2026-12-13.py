# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'the_unreconciled_count_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 75e3ae0f64fab454bac78d839f4768703883c3d9a67e8de0cdcb22ab46ee62ed
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- round `the_unreconciled_count_and_item9_2026-12-13`,
# seat `cc2`. Measures; writes nothing. SITE B runs after the convergence verdict.
"""B143 / P3: why the brief counts 300 where `cc2` counted 38, from 1 run over 1 population.

THE 2 PREDICATES, over the 67 distinct archived registries that
`scripts/does_r1_move_the_live_blocker_set_2026-12-12.py:distinct_registries` returns:

  BRIEF   severity < CRITICAL_SEVERITY_THRESHOLD and rk_arithmetic_reproduces(e)
          -- a STATE predicate. It reads the archived entry and nothing about what
          happened to it.
  CC2     withdrawn_by_sweep and withdraw_reason and rk_arithmetic_reproduces(e)
          -- an EVENT predicate. `withdraw_reason` is written at exactly 1 site in
          the live tree: the success branch of the reasoned-withdrawal door in
          `bench/reference_runner_v3.py:_post_convergence_sweep`. That branch is
          SITE B. A refused attempt there is recorded as `computed_evidence` with
          kind `reasoned_withdrawal`.

THE QUESTION BEING ANSWERED: how many entries does SITE B release on this licence,
and how many of those does nothing name? This script checks every identity below and
exits 1 if any fails. It does not assert a figure it has not computed.

Run:  python3 scripts/site_b_count_reconciled_2026-12-13.py
"""
from __future__ import annotations

import ast
import collections
import hashlib
import importlib.util
import json
import math
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
RUNNER = REPO / "bench" / "reference_runner_v3.py"

FAILURES: list[str] = []


def check(ok: bool, what: str) -> bool:
    print(f"   [{'ok' if ok else 'FAIL'}] {what}")
    if not ok:
        FAILURES.append(what)
    return ok


def wilson(k: int, n: int) -> str:
    """Wilson 95%, on 2 routes: closed form and statsmodels; their gap is printed."""
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    lo, hi = (c - r) / d, (c + r) / d
    try:
        from statsmodels.stats.proportion import proportion_confint
        w = proportion_confint(k, n, method="wilson")
        return (f"{k}/{n} = {k / n:.6f}, Wilson [{w[0]:.6f}, {w[1]:.6f}] "
                f"(closed form agrees to {max(abs(w[0] - lo), abs(w[1] - hi)):.1e})")
    except Exception:                                          # pragma: no cover
        return f"{k}/{n} = {k / n:.6f}, Wilson [{lo:.6f}, {hi:.6f}] (1 route)"


def writers_of_withdraw_reason() -> list[str]:
    """Every live .py under bench/ (archives and tests excluded) that ASSIGNS x['withdraw_reason']."""
    out = []
    for fp in sorted((REPO / "bench").rglob("*.py")):
        rel = fp.relative_to(REPO).as_posix()
        if rel.startswith("bench/logs/") or "/tests/" in rel:
            continue
        try:
            tree = ast.parse(fp.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if (isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant)
                            and t.slice.value == "withdraw_reason"):
                        out.append(f"{rel}:{node.lineno}")
    return out


def licence_date_at_site_b() -> str:
    """The date the R_k conjunct entered SITE B, read from the live source comment."""
    m = re.search(r"AN UNPROVEN SEVERITY MAY NOT BUY A CLOSURE \((\d{4}-\d{2}-\d{2})",
                  RUNNER.read_text(encoding="utf-8"))
    return m.group(1).replace("-", "") if m else ""


def run_date(path: str) -> str:
    m = re.search(r"(20\d{6})T\d{6}Z", path)
    return m.group(1) if m else ""


def main() -> int:
    spec = importlib.util.spec_from_file_location(
        "r1_producer", REPO / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py")
    prod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prod)
    import bench.reference_runner_v3 as rr

    regs = prod.distinct_registries()
    # The same de-duplication, but keeping the whole runner_state so the sweep's own
    # persisted record (`post_convergence_sweep`) can be read beside each registry.
    seen, states = set(), []
    for fp in sorted((REPO / "bench" / "logs").glob("**/runner_state.json")):
        raw = fp.read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        try:
            d = json.loads(raw)
        except Exception:                                      # noqa: BLE001
            continue
        if ((d or {}).get("registry") or {}).get("entries"):
            states.append((fp, d))

    cut = rr.CRITICAL_SEVERITY_THRESHOLD
    print(f"0. population: {len(regs)} distinct registries; cut {cut}; "
          f"severity spec on: {rr._SEVERITY_SPEC['on']}")
    check(len(states) == len(regs) and all(fp.parent.name == n for (fp, _), (n, _) in
                                           zip(states, regs)),
          "the runner_state walk returns the producer's registries, in the producer's order")
    writers = writers_of_withdraw_reason()
    check(len(writers) == 1 and writers[0].startswith("bench/reference_runner_v3.py:"),
          f"`withdraw_reason` has exactly 1 live writer: {writers}")
    lic_from = licence_date_at_site_b()
    check(bool(lic_from), f"SITE B's licence conjunct is dated in the source: {lic_from}")

    rows = []
    for (fp, state), (name, reg_d) in zip(states, regs):
        reg = rr.FindingRegistry.__new__(rr.FindingRegistry)
        reg.__dict__.update(reg_d)
        site_a = set(reg.released_on_rk_proof())
        sweep = state.get("post_convergence_sweep")
        items = (sweep or {}).get("items", {}) if isinstance(sweep, dict) else {}
        for cid, e in reg_d["entries"].items():
            if not isinstance(e, dict):
                continue
            sev = rr.effective_severity(e)
            lic = bool(rr.rk_arithmetic_reproduces(e))
            rows.append(dict(
                run=name, path=fp.relative_to(REPO).as_posix(), cid=cid,
                status=str(e.get("status")), raw=float(e.get("severity") or 0.0), sev=sev,
                lic=lic, brief=sev < cut and lic, site_a=cid in site_a,
                fired=bool(e.get("withdrawn_by_sweep")) and bool(e.get("withdraw_reason")),
                tool_refuted_in_sweep=bool(e.get("withdrawn_by_sweep")) and not e.get("withdraw_reason"),
                refuted_in_round=bool(e.get("withdrawn_in_round")),
                verified=bool(e.get("verified")), fv=str(e.get("falsifier_verdict") or ""),
                item=(items.get(cid) or {}).get("disposition"),
                refused_attempt=any(isinstance(c, dict) and c.get("kind") == "reasoned_withdrawal"
                                    for c in (e.get("computed_evidence") or []))))

    brief = [r for r in rows if r["brief"]]
    a = [r for r in brief if r["site_a"]]
    fired = [r for r in rows if r["fired"]]
    cc2 = [r for r in fired if r["lic"]]
    print("\n1. BOTH FIGURES, REPRODUCED")
    check(sum(r["raw"] != r["sev"] for r in rows) == 0,
          "raw severity == effective severity on every entry, so SITE B's float and the brief's agree")
    check((len(brief), len(a), len(brief) - len(a)) == (311, 11, 300),
          f"BRIEF: {len(brief)} eligible, {len(a)} named by P3's reader, {len(brief) - len(a)} not")
    check(sum(r["site_a"] for r in rows) == len(a), "every SITE A id is inside the BRIEF set")
    check((len(fired), len(cc2)) == (50, 38),
          f"CC2: {len(fired)} SITE B withdrawals, {len(cc2)} carrying the licence, "
          f"in {len({r['path'] for r in cc2})} runs")
    check(all(r["raw"] < cut for r in fired), "all SITE B withdrawals are sub-critical, as the branch requires")
    check(all(r["brief"] for r in cc2), "CC2's set is a SUBSET of BRIEF's set")

    print("\n2. THE DECOMPOSITION. Every BRIEF entry is in exactly 1 of 3 cells")
    b_only = [r for r in cc2 if not r["site_a"]]
    both = [r for r in cc2 if r["site_a"]]
    never = [r for r in brief if not r["site_a"] and not r["fired"]]
    check(len(a) + len(b_only) + len(never) == len(brief),
          f"{len(brief)} = {len(a)} SITE A + {len(b_only)} SITE B only + {len(never)} released by NEITHER door")
    check(len(cc2) == len(b_only) + len(both),
          f"{len(cc2)} = {len(b_only)} SITE B only + {len(both)} at both sites: "
          f"{[(r['run'], r['cid'], r['status']) for r in both]}")
    st = collections.Counter(r["status"] for r in never)
    print(f"   the {len(never)} SITE B never released, by final status: {dict(st.most_common())}")
    closed = [r for r in never if r["status"] == "CLOSED"]
    print(f"     CLOSED: {sum(r['verified'] for r in closed)} of {len(closed)} carry verified=True; "
          f"falsifier verdicts {dict(collections.Counter(r['fv'] for r in closed).most_common())}")
    ref = [r for r in never if r["status"] == "REFUTED"]
    print(f"     REFUTED by another route: {len(ref)}; tool refutation inside the sweep "
          f"{sum(r['tool_refuted_in_sweep'] for r in ref)}, in-round {sum(r['refuted_in_round'] for r in ref)}, "
          f"falsifier verdict REFUTED {sum(r['fv'] == 'REFUTED' for r in ref)}")
    check(not any(r["fired"] for r in never), "0 of them carry `withdraw_reason`: SITE B did not release them")

    print("\n3. WAS THE LICENCE OPERATIVE WHEN SITE B FIRED?")
    pre = [r for r in fired if run_date(r["path"]) and run_date(r["path"]) < lic_from]
    post = [r for r in fired if run_date(r["path"]) >= lic_from]
    check(len(pre) + len(post) == len(fired), "every SITE B withdrawal has a run date")
    check(all(not r["lic"] for r in pre) and all(r["lic"] for r in post),
          f"before {lic_from}: {len(pre)} withdrawals, licensed {sum(r['lic'] for r in pre)}; "
          f"from {lic_from}: {len(post)}, licensed {sum(r['lic'] for r in post)}")
    if pre and post:
        print(f"   so the {len(fired) - len(cc2)} unlicensed withdrawals predate the conjunct "
              f"({min(run_date(r['path']) for r in pre)}..{max(run_date(r['path']) for r in pre)}), "
              f"and all {len(cc2)} licensed ones ran under it "
              f"({min(run_date(r['path']) for r in post)}..{max(run_date(r['path']) for r in post)})")

    print("\n4. DOES NOTHING NAME THEM?")
    named = [r for r in fired if r["item"] == "withdrawn"]
    check(len(named) == len(fired),
          f"{len(named)} of {len(fired)} SITE B withdrawals are named, per id, in the persisted "
          f"`post_convergence_sweep.items` with disposition 'withdrawn' (and by, reason)")
    print(f"   named by nothing: {len(cc2) - sum(r['item'] == 'withdrawn' for r in cc2)} of {len(cc2)}. "
          f"Named as resting on a model-asserted severity: 0 of {len(cc2)} -- the record says "
          f"'withdrawn', not why the door was open.")
    union = len(a) + len(b_only)
    print(f"   entries released on the licence at either site: {union}; P3's reader labels "
          f"{len(a)}; the rest: {wilson(len(b_only), union)}")
    refused = [r for r in rows if r["refused_attempt"]]
    print(f"   attempts ARE recorded: success -> `withdraw_reason` ({len(fired)}); refusal or in-round "
          f"record -> computed_evidence kind 'reasoned_withdrawal' ({len(refused)} entries)")

    print("\n5. VERDICTS")
    if len(brief) - len(a) != len(b_only):
        print(f"   FALSIFIED: 'SITE B releases {len(brief) - len(a)} entries on this licence that "
              f"nothing names'. The brief's predicate is a STATE (eligibility); SITE B releases "
              f"are EVENTS. It released {len(cc2)}, {len(b_only)} of them outside SITE A; the other "
              f"{len(never)} were never released by it ({len(closed)} are CLOSED with verified=True, "
              f"{sum(r['fv'] == 'CONFIRMED' for r in closed)} of them on a CONFIRMED falsifier verdict).")
    if len(named) == len(fired):
        print(f"   FALSIFIED (cc2's own sentence of the joint round): 'no reader names them'. The "
              f"sweep's persisted record names {len(named)} of {len(fired)}. What is missing is the "
              f"LABEL: none says the release rested on an unchecked severity.")
    print(f"\n{'ALL IDENTITIES HOLD' if not FAILURES else f'{len(FAILURES)} IDENTITY FAILURE(S)'}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
