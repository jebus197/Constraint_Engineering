# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 85db11f0f7a207f60b286f8b37481a19776ebb2c63aed3e610ebc2273f18719d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q1, seat cc2. Attack the line ` READ ...: critical, filed in these W rounds at places already
named, so not counted` with the REAL `_check_hardened_convergence`, `_location_keyed_critical_series`
and `FindingRegistry` of the runner as it stands in this copy.

Part 1, random registries: whenever the gate closes counted by place, is every critical entry that the
count by entry would have counted in the closing window named, and is nothing else named?
Part 2, the 4 shapes the brief names: severity raised in the closing rounds, merged, reopened,
withdrawn (REFUTED).
Prints FALSIFIED on the first close that passes over an unnamed critical counted by entry in the window.
"""
import os, random, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench")]
import bench.reference_runner_v3 as R

SYMS = ["alpha_fn", "beta_fn", "gamma_fn", "delta_fn"]
CUT = R.CRITICAL_SEVERITY_THRESHOLD
cfg = R.RunnerConfig()
print(f"threshold {CUT}; theta {cfg.gamma_alt_threshold}; K {cfg.gamma_alt_consecutive_zero_crit}; "
      f"min_cumulative {cfg.gamma_crit_min_cumulative}; earliest {cfg.gamma_alt_earliest_round}")


def reg_of(rows):
    reg = R.FindingRegistry()
    reg.entries = {}
    for i, (r, sym, sev, status) in enumerate(rows):
        cid = f"C{i:04d}"
        reg.entries[cid] = {"canonical_id": cid, "open_since_round": r, "status": status,
                            "severity": sev, "falsifier_verdict": "CONFIRMED",
                            "description": (f"`{sym}()` " if sym else "") + "the bound is reversed"}
    return reg


def gate(reg, rnd):
    place = R._location_keyed_critical_series(reg, rnd, SYMS)
    ok, why, tel = R._check_hardened_convergence(rnd, reg, cfg, quiet_series=place)
    entry = R._settled_novelty_series(reg, rnd)[1]
    return ok, why, tel, place, entry


def in_window_by_entry(reg, rnd, W):
    return sorted(c for c, e in reg.entries.items()
                  if e.get("open_since_round") is not None
                  and rnd - W + 1 <= e["open_since_round"] <= rnd
                  and e.get("status") not in R._NON_NOVEL_TERMINAL_STATUSES
                  and (e.get("severity") or 0.0) >= CUT)


rng = random.Random(20261227)
closes = passed_over = bad = 0
for trial in range(4000):
    rnd = rng.randint(3, 12)
    rows = []
    for _ in range(rng.randint(1, 30)):
        r = rng.randint(0, rnd)
        rows.append((r, rng.choice(SYMS + [None]), rng.choice([0.3, 0.6, 0.69, 0.7, 0.8, 0.95]),
                     rng.choice(["CONFIRMED", "CLOSED", "OPEN", "MERGED", "REFUTED", "DUPLICATE"])))
    reg = reg_of(rows)
    ok, why, tel, place, entry = gate(reg, rnd)
    if not ok:
        continue
    closes += 1
    W = 3
    want = in_window_by_entry(reg, rnd, W)
    named = tel.get("critical_not_counted", [])
    passed_over += bool(want)
    if set(want) != set(named) or (want and " READ " not in why):
        bad += 1
        print("FALSIFIED: close at", rnd, "named", named, "but the window holds by entry", want, "|", why[:160])
        break
print(f"part 1: {closes} closes by place of 4000 random runs; {passed_over} of them passed over criticals "
      f"counted by entry; mismatches between what was named and what was passed over: {bad}")

# Part 2: the 4 shapes, each a run that closes at round 8 with W = 3 (window 6, 7, 8).
base = [(0, "alpha_fn", 0.9, "CONFIRMED"), (0, "beta_fn", 0.9, "CONFIRMED"), (1, "gamma_fn", 0.9, "CONFIRMED"),
        (2, None, 0.3, "CONFIRMED"), (5, None, 0.3, "CONFIRMED")]
shapes = {
    "severity raised in the window, filed in it at a NEW place": base + [(7, "delta_fn", 0.95, "CONFIRMED")],
    "severity raised in the window, filed in it at an old place": base + [(7, "alpha_fn", 0.95, "CONFIRMED")],
    "filed at round 3 at a new place, raised to critical in round 7": base + [(3, "delta_fn", 0.95, "CONFIRMED")],
    "filed in the window at a new place, then merged": base + [(7, "delta_fn", 0.95, "MERGED")],
    "filed in the window at a new place, then withdrawn": base + [(7, "delta_fn", 0.95, "REFUTED")],
    "reopened in the window, open_since kept at round 1": base + [(1, "delta_fn", 0.95, "OPEN")],
}
for name, rows in shapes.items():
    reg = reg_of(rows)
    ok, why, tel, place, entry = gate(reg, 8)
    print(f"  {name}: closes={ok}; by place {place[-3:]}, by entry {entry[-3:]}; "
          f"named {tel.get('critical_not_counted')}; READ in reason: {' READ ' in why}")
