# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 80b21938ed16895801d39625e4334234d4b0970c97219269aa90d7d3579bdb60
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fork Q1, seat `fable`. Is the READ list COMPLETE for what the count by place passed over?

Independent witness: a spy on `bench.convergence_location.finding_locations`. The real
`_location_keyed_critical_series` calls it for exactly the entries that pass its own filters, so the entries
the spy saw, opened in the closing window, are what the count looked at there; when that window counts 0,
every one of them was passed over. The spy's set is compared with the runner's `critical_not_counted` and with
the text of the close, over random registries drawn from the whole status vocabulary. Prints FALSIFIED on any
difference. Wilson interval by statsmodels.
"""
import os
import pathlib
import random
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
import bench.reference_runner_v3 as R                                       # noqa: E402
import bench.convergence_location as CL                                     # noqa: E402
from statsmodels.stats.proportion import proportion_confint                 # noqa: E402

R._log = lambda *a, **k: None
SYMS = [f"fn_{k}" for k in range(8)]
STATUSES = sorted(R.FINDING_STATUS_VOCABULARY)
SETTLED = ["CONFIRMED", "CLOSED"]
real_locations = CL.finding_locations
seen_by_the_count = []


def spy(desc, symbols):
    seen_by_the_count.append(desc)
    return real_locations(desc, symbols)


CL.finding_locations = spy
rng = random.Random(20261227)
cfg = R.RunnerConfig(experiment_name="t", models=["A"], test_article="t")
W = cfg.gamma_alt_consecutive_zero_crit
trials = quiet = closes = closes_with_read = wrong = 0
examples = []
for trial in range(3000):
    last = rng.randint(4, 9)
    reg = R.FindingRegistry()
    n = 0
    for rnd in range(last + 1):
        many = rng.choice([6, 4, 3]) if rnd < 2 else rng.choice([0, 0, 0, 1, 1, 2]) if rnd > last - W else rng.choice([0, 1, 2])
        for _ in range(many):
            cid = f"C{n:04d}"
            where = " and ".join(f"{s}()" for s in rng.sample(SYMS, rng.choice([0, 1, 1, 2])))
            verdicts = [{"model": "M", "verdict": rng.choice(["EXTEND", "EXTEND", "CONFIRM", "MERGE"]),
                         "round": rng.randint(rnd, last), "evidence": rng.choice(["", "also the edge case"])}
                        for _ in range(rng.choice([0, 0, 1, 2]))]
            reg.entries[cid] = {
                "canonical_id": cid, "id": cid, "description": f"a fault in {where or 'the text'} [{cid}]",
                "severity": rng.choice([0.5, 0.65, 0.7, 0.9, 0.9]), "open_since_round": rnd,
                "status": rng.choice(SETTLED) if rng.random() < 0.9 else rng.choice(STATUSES),
                "falsifier_verdict": "CONFIRMED", "verdicts": verdicts}
            n += 1
    del seen_by_the_count[:]
    by_place = R._location_keyed_critical_series(reg, last, SYMS)
    looked_at = set(seen_by_the_count)
    closed, why, rec = R._check_hardened_convergence(last, reg, cfg, n_live=1, quiet_series=by_place)
    trials += 1
    window = range(last - W + 1, last + 1)
    window_quiet = all(c == 0 for c in by_place[-W:])
    passed_over = sorted(c for c, e in reg.entries.items()
                         if e["description"] in looked_at and e["open_since_round"] in window) if window_quiet else []
    extended = sorted(c for c, e in reg.entries.items()
                      if e["description"] in looked_at and any(
                          v["verdict"] == "EXTEND" and v["round"] in window and v["evidence"] for v in e["verdicts"])
                      ) if window_quiet else []
    quiet += window_quiet
    ok = rec.get("critical_not_counted") == passed_over and rec.get("critical_extended_not_counted", extended) == extended
    if closed:
        closes += 1
        named = all(c in why for c in passed_over + extended)
        silent = ("READ" not in why) if not (passed_over or extended) else True
        closes_with_read += bool(passed_over or extended)
        ok = ok and named and silent
    if not ok:
        wrong += 1
        if len(examples) < 3:
            examples.append((trial, passed_over, rec.get("critical_not_counted"), extended,
                             rec.get("critical_extended_not_counted"), why[-200:]))
lo, hi = proportion_confint(wrong, trials, method="wilson")
print(f"{trials} random registries over {len(STATUSES)} statuses; closing window quiet by place in {quiet}; "
      f"closed by the gate in {closes}, of which {closes_with_read} had something to name")
print(f"differences between what the count passed over (spy) and what the runner lists and prints: {wrong} of {trials}, "
      f"Wilson [{lo:.4f}, {hi:.4f}]")
for e in examples:
    print("  ", e)
if wrong:
    print("FALSIFIED: the list is not what the count by place passed over")
