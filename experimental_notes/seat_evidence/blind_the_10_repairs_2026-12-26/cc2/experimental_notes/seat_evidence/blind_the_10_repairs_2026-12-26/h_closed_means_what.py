# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e410008df5862071dca75e78f166da35fa2d9d333753837009610a6e3957bfb4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question H(d): CLOSED is registered as "A proposed fix was applied to a scratch copy and the
falsifier stopped firing" (FINDING_STATUS_VOCABULARY), and the directive (§7.1, item 2) tells every
reviewer that a CLOSED finding's fix "has been applied ... and the verification pipeline has
confirmed correctness". Part 1 runs the real `_update_finding_statuses` on a finding with a confirmed
test and NO repair. Part 2 counts archived CLOSED entries by what stands behind them, each finding
once per run (reports, as tests_that_can_only_confirm.py reads them)."""
import os, sys, json, pathlib, tempfile, collections
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as rr
from statsmodels.stats.proportion import proportion_confint
reg = rr.FindingRegistry()
reg.entries["C0001"] = {"canonical_id": "C0001", "status": "CONFIRMED", "verdicts": [], "severity": 0.8,
    "description": "d", "proposed_fix": "", "falsifier_code": "assert False, 'the defect'",
    "falsifier_verdict": "CONFIRMED", "verified": True, "source_model": "SIM-A",
    "last_status_change_round": 0, "occasions": []}
rr._update_finding_statuses(reg, 1, None)
e = reg.entries["C0001"]
print("1. a confirmed test, no repair at all ->", e["status"], "| evidence:", e.get("status_evidence"),
      "| mechanism:", e.get("status_mechanism"))
print("   the registered meaning of CLOSED:", rr.FINDING_STATUS_VOCABULARY["CLOSED"]["meaning"])
c = collections.Counter(); runs = set()
for rep in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    reg2 = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for cid, x in reg2.items() if isinstance(reg2, dict) else []:
        if not isinstance(x, dict) or x.get("status") != "CLOSED":
            continue
        c["closed"] += 1
        cured = any((x.get(k) or {}).get("outcome") == "FIX_CURES_ITS_OWN_FALSIFIER"
                    for k in ("fix_efficacy", "close_time_fix_efficacy") if isinstance(x.get(k), dict)) \
            or x.get("close_time_fix_efficacy") == "FIX_CURES_ITS_OWN_FALSIFIER"
        c["cured"] += cured
        c["no repair"] += not (x.get("proposed_fix") or "").strip()
        if not cured:
            runs.add(rep.parent.name)
n = c["closed"]
for k in ("no repair", "cured"):
    lo, hi = proportion_confint(c[k], n, method="wilson")
    print(f"2. archived CLOSED: {n}; {k}: {c[k]} = {c[k]/n:.4f}, Wilson [{lo:.4f}, {hi:.4f}]")
print("   runs with a CLOSED entry whose repair was never shown to cure:", len(runs))
if e["status"] == "CLOSED" and not e.get("proposed_fix"):
    print("FALSIFIED: CLOSED is written where no repair was applied, against its registered meaning")
