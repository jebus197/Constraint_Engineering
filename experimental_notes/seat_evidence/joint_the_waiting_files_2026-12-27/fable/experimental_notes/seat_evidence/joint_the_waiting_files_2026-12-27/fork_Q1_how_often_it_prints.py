# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6f05f5ffa238998f26ccda93d5c6a2dc179718a42bdfeb1c34ae72f5daebfb22
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fork Q1, seat `fable`. How often would the close print each READ clause? Counted over every archived
runner_state.json (a complete list), 2 ways:
  A. the runs whose completion_signal.json says CONVERGED: is there, in the last 3 judged rounds, an EXTEND
     (with text) on a critical entry that stands?  -> the new clause would have printed at that close.
  B. today's stricter rule (the real `_check_hardened_convergence`, default settings: theta 0.41, 3 quiet rounds)
     asked at the last judged round of every state with 4 or more rounds, once by entry and once with the count
     by place the run itself recorded (`location_crit_history`), where it recorded one. Only this 1 rule is
     asked, not the state rule, so B is an upper bound for closes by both rules.
No exam text and no key is read; the registry of each run is read."""
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
import bench.reference_runner_v3 as R                                       # noqa: E402

R._log = lambda *a, **k: None
NON_NOVEL, W, THR = R._NON_NOVEL_TERMINAL_STATUSES, 3, R.CRITICAL_SEVERITY_THRESHOLD
cfg = R.RunnerConfig(experiment_name="t", models=["A"], test_article="t")
states = conv = conv_ext = 0
asked = {"by entry": [0, 0, 0, 0], "by place": [0, 0, 0, 0]}      # asked, closed, place clause, EXTEND clause
conv_rows, b_rows = [], []
for f in sorted((ROOT / "bench/logs").glob("*/runner_state.json")):
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    raw = d.get("registry_before_the_close") or d.get("registry") or {}
    if not isinstance(raw.get("entries"), dict) or not raw["entries"]:
        continue
    last = d.get("completed_round")
    if last is None:
        last = len(d.get("novel_critical_history") or []) - 1
    if last is None or last < W:
        continue
    states += 1
    window = range(last - W + 1, last + 1)
    ext = sorted(c for c, e in raw["entries"].items() if e.get("status") not in NON_NOVEL and (e.get("severity") or 0) >= THR
                 and any(v.get("verdict") == "EXTEND" and v.get("round") in window and (v.get("evidence") or "").strip()
                         for v in e.get("verdicts") or []))
    status = None
    cs = f.parent / "completion_signal.json"
    if cs.is_file():
        try:
            status = json.loads(cs.read_text()).get("status")
        except Exception:
            status = None
    if status == "CONVERGED":
        conv += 1
        conv_ext += bool(ext)
        if ext:
            conv_rows.append((f.parent.name, last, ext))
    reg = R.FindingRegistry.from_dict(raw)
    place = d.get("location_crit_history")
    for how, quiet in (("by entry", None), ("by place", place if isinstance(place, list) and len(place) >= last + 1 else None)):
        if how == "by place" and quiet is None:
            continue
        try:
            closed, why, rec = R._check_hardened_convergence(last, reg, cfg, n_live=None, quiet_series=list(quiet[:last + 1]) if quiet else None)
        except Exception as exc:                                             # noqa: BLE001
            print(f"  {f.parent.name}: {how}: {type(exc).__name__}: {exc}")
            continue
        a = asked[how]
        a[0] += 1
        if closed:
            a[1] += 1
            a[2] += bool(rec.get("critical_not_counted"))
            a[3] += bool(rec.get("critical_extended_not_counted"))
            b_rows.append((f.parent.name, how, last, rec.get("critical_not_counted"), rec.get("critical_extended_not_counted")))
print(f"archived states with 4 or more judged rounds: {states} (complete list)")
print(f"A. recorded as CONVERGED: {conv}; with an EXTEND on a standing critical in their last {W} rounds: {conv_ext} of {conv}")
for r in conv_rows:
    print(f"     {r[0]}: closed at round {r[1]}, EXTENDED there: {r[2]}")
for how, (n, c, p, x) in asked.items():
    print(f"B. today's stricter rule alone, {how}: asked of {n} states, closes {c}; of those closes the clause "
          f"'at places already named' prints in {p}, the clause 'EXTENDED' in {x}")
for r in b_rows:
    if r[3] or r[4]:
        print(f"     {r[0]} ({r[1]}, round {r[2]}): at places already named {r[3]}; EXTENDED {r[4]}")
