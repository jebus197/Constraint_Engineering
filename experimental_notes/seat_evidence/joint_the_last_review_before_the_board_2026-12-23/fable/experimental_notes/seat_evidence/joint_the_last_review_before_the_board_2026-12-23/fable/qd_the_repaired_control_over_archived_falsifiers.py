# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 94e5cdc1a4c62172969d4daab844ce21ce3983540dfe2000c0b55dc58ff66122
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D. What share of a healthy run's findings would the REPAIRED falsifier control
stamp as a mechanical fault?

Takes every finding of an ARCHIVED simulated run that carries both a falsifier and a corrected
copy, and puts it through today's `run_discrimination_control` against the target as it is
now. Only the outcome NO_DISCRIMINATION sets `mechanical_fault` (reference_runner_v3.py,
`_apply_discrimination_control`), and the stop MECHANICALLY_BROKEN needs at least 6 findings
with at least half of them stamped.

It reads the archived registry (falsifier, corrected copy) and the target. It reads no key and
no answer file, changes nothing in the project, and writes 1 line a finding to OUT.

    python3 -B qd_the_repaired_control_over_archived_falsifiers.py RUN_FOLDER TARGET OUT [LIMIT]
"""
import json
import os
import pathlib
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[4]
run, target, out = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
limit = int(sys.argv[4]) if sys.argv[4:] else 10 ** 6
for k in [k for k in os.environ if k.endswith("_API_KEY")]:
    del os.environ[k]
os.chdir(REPO)
sys.dont_write_bytecode = True
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R  # noqa: E402
from live_dispatch_policy import install_paid_tripwire  # noqa: E402

install_paid_tripwire()
entries = json.loads((run / "runner_state.json").read_text(encoding="utf-8"))["registry"]["entries"]
both = {k: e for k, e in sorted(entries.items())
        if (e.get("corrected_copy") or "").strip() and (e.get("falsifier_code") or "").strip()}
done = set()
if out.exists():
    done = {json.loads(x)["id"] for x in out.read_text().splitlines() if x.strip()}
print(f"{run.name}: {len(entries)} findings, {len(both)} with a falsifier and a corrected copy, "
      f"{len(done)} already measured", flush=True)
n = 0
for cid, e in both.items():
    if cid in done:
        continue
    if n >= limit:
        break
    n += 1
    t0 = time.time()
    try:
        rec = R.run_discrimination_control(e, repo_root=str(REPO), target_rel=target, timeout=30)
    except Exception as exc:                                        # noqa: BLE001
        rec = {"outcome": "CONTROL_CRASHED", "detail": f"{type(exc).__name__}: {exc}"}
    row = {"id": cid, "outcome": rec["outcome"], "baseline": rec.get("baseline_verdict"),
           "corrected": rec.get("corrected_verdict"), "intercepted": rec.get("intercepted"),
           "archived_outcome": (e.get("discrimination") or {}).get("outcome"),
           "archived_falsifier_verdict": e.get("falsifier_verdict"),
           "seconds": round(time.time() - t0, 1), "detail": (rec.get("detail") or "")[:160]}
    with out.open("a") as fh:
        fh.write(json.dumps(row) + "\n")
    print(f"  {cid} {row['outcome']:32s} baseline={row['baseline']} corrected={row['corrected']} "
          f"({row['seconds']} s; archived: {row['archived_outcome']})", flush=True)
print("DONE", flush=True)
