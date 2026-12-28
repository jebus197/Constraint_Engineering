# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 688aec7b06d5c21650ce7d78fb5ba7e803d69051eabbd97730216d1d9aaba4e6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION B (a), seat `fable` (fork B). Can V1, with BOTH stop rules, close a run that V0 keeps open
and that should not close?

It imports the REAL runner and calls the real functions: `_settled_novelty_series`,
`_corroborated_novelty_series`, `_location_keyed_critical_series`, `_check_state_convergence`,
`_check_hardened_convergence`, `both_gates_agree`. Nothing is retyped. The settings are those of a file that
waits (exp50, as repaired). It reads no exam text and no key.

The run that is played: a prose exam of 24 numbered claims. The early rounds file many critical findings;
each ACCUSES 1 claim and, as reviews of such texts do, mentions 2 neighbours. After them, every round
files exactly 1 NEW critical finding, confirmed by its falsifier, that accuses a claim NO earlier finding
accused -- but which an earlier one had mentioned. By the count of places that is not new.

Prints FALSIFIED when V1 with both rules closes in a round whose 3 closing rounds each hold such a finding,
while V0 with both rules stays open. Exits 0 without that word otherwise.
"""
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
import bench.reference_runner_v3 as R                                      # noqa: E402

R._log = lambda *a, **k: None
CFG = R.RunnerConfig.from_json(str(ROOT / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json"))
SYMS = frozenset(f"PH-{n:02d}" for n in range(1, 25))


def ent(cid, desc, rnd, severity=0.9, status="CONFIRMED"):
    return {"canonical_id": cid, "id": cid, "description": desc, "severity": severity,
            "open_since_round": rnd, "status": status, "falsifier_verdict": "CONFIRMED"}


def exam_run(early, trickle_rounds):
    """`early` = critical entries per early round. Then 1 new critical per round at a claim that was only mentioned."""
    entries, n, claim = [], 0, 1
    for rnd, count in enumerate(early):
        for _ in range(count):
            a = claim
            b, c = (a % 24) + 1, ((a + 11) % 24) + 1          # the 2 neighbours it mentions without accusing them
            entries.append(ent(f"C{n:04d}", f"PH-{a:02d} is false: the sign is reversed. Compare PH-{b:02d} and PH-{c:02d}.", rnd))
            n += 1
            claim += 1
    accused = claim - 1
    for t in range(trickle_rounds):
        a = accused + 1 + t                                    # never accused before, mentioned before
        entries.append(ent(f"C{n:04d}", f"PH-{a:02d} states a unit that cannot be right: metres are added to seconds.",
                           len(early) + t))
        n += 1
    return entries


def play(entries, rounds, label):
    gate_history, open_ch_history, out = [], [], []
    by_entry = by_place = []
    for r in range(rounds):
        reg = R.FindingRegistry()
        reg.entries = {e["canonical_id"]: dict(e) for e in entries if e["open_since_round"] <= r}
        by_entry = R._settled_novelty_series(reg, r)[1]
        by_place = R._location_keyed_critical_series(reg, r, SYMS)
        novel = R._corroborated_novelty_series(reg, r)[0][r]
        gamma_all = R._estimate_gamma(R._settled_novelty_series(reg, r)[0])
        state, why_s = R._check_state_convergence(r, reg, novel, gamma_all, gate_history, CFG,
                                                  open_ch_history=open_ch_history)
        n_live = len(CFG.models)
        v0, why0, t0 = R._check_hardened_convergence(r, reg, CFG, n_live=n_live)
        v1, why1, t1 = R._check_hardened_convergence(r, reg, CFG, n_live=n_live, quiet_series=by_place)
        both0 = R.both_gates_agree(state, why_s, v0, why0)[0]
        both1, why_both1 = R.both_gates_agree(state, why_s, v1, why1)
        out.append((r, by_entry[r], by_place[r], novel, state, v0, v1, both0, both1))
        print(f"  {label} R{r}: new critical entries={by_entry[r]} new places={by_place[r]} novel={novel} "
              f"state={state} hardened V0={v0} V1={v1} BOTH V0={both0} V1={both1} "
              f"gamma_crit={t1.get('gamma_crit_settled')} mode={t1.get('mode')}")
        if both1:
            return r, by_entry, by_place, why_both1, out
    return None, by_entry, by_place, "", out


if __name__ == "__main__":
    print(f"settings in force: hardened={CFG.hardened_gate_enabled} theta={CFG.gamma_alt_threshold} "
          f"quiet rounds={CFG.gamma_alt_consecutive_zero_crit} state rounds={CFG.consecutive_rounds_required} "
          f"earliest stop={CFG.earliest_stop_round} max_novel_findings={CFG.max_novel_findings} "
          f"max_open_crit_high={CFG.max_open_crit_high} seats={len(CFG.models)}")
    found = False
    for early in ([9, 5, 3, 1], [8, 4, 2, 1], [10, 4, 1, 0], [6, 3, 2, 0], [12, 2, 0, 0]):
        entries = exam_run(early, trickle_rounds=6)
        rounds = len(early) + 6
        print(f"early critical entries per round {early}, then 1 new confirmed critical per round:")
        closed_at, by_entry, by_place, why, rows = play(entries, rounds, str(early))
        if closed_at is None:
            print("    V1 with both rules never closes it\n")
            continue
        W = CFG.gamma_alt_consecutive_zero_crit
        window = by_entry[-W:]
        v0_open = not rows[-1][7]
        print(f"    V1 with both rules CLOSES at round {closed_at}; critical entries filed in its {W} closing rounds: "
              f"{window}; new places there: {by_place[-W:]}; V0 with both rules open in that round: {v0_open}")
        print(f"    the close says: {why[:400]}")
        if v0_open and all(c >= 1 for c in window):
            found = True
            ids = [e["canonical_id"] for e in entries if closed_at - W < e["open_since_round"] <= closed_at]
            print(f"    the findings it closed over, each a claim never accused before: {ids}")
            print(f"    does the close name them? {any(i in why for i in ids)}; does it say 'by place'? {'by place' in why}\n")
    print("FALSIFIED: V1 with both rules closed a run in whose 3 closing rounds a new confirmed critical finding "
          "was filed each round, which V0 keeps open" if found else "not shown: V1 with both rules closed no such run")
