# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5f3d2044b0a7dba2e142d2c3c2d101b6a51dad4e608515b147613eadc2986cd9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(b): which findings take the 10 trials of a round in `_update_finding_statuses` (RR)?
`fix_efficacy.probe` is replaced by a stub that records whom it was asked for and copies nothing.
12 REFUTED findings filed first, each with a repair and a test, then 1 CONFIRMED one filed last.
Prints the order of the trials and whether the proven one was tried in that round."""
import os, sys, pathlib, types, io, contextlib
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import reference_runner_v3 as R
    import fix_efficacy
asked = []
fix_efficacy.probe = lambda f, rel, repo_root=None, timeout=20: (
    asked.append(f["proposed_fix"][-5:]) or types.SimpleNamespace(outcome="FIX_CURES_ITS_OWN_FALSIFIER", detail=""))
reg = R.FindingRegistry()
for i in range(13):
    cid = reg.register(R.Finding(finding_id=f"F{i:03d}", model_id="CC2", round_idx=0, flaw_class=1,
                                 severity=0.5, abstraction_index=0.3, description=f"fault number {i} of a kind {i * 7}",
                                 verified=False, origin_type="model", proposed_fix=f"<<<< SEARCH m.py\na\n====\nb\n>>>> #{i:03d}"), "CC2")
    e = reg.entries[cid]
    e.update(status="REFUTED" if i < 12 else "CONFIRMED", falsifier_code="assert False",
             falsifier_verdict="REFUTED" if i < 12 else "CONFIRMED", proposed_fix=f"<<<< SEARCH m.py\na\n====\nb\n>>>> #{i:03d}",
             target_file="bench/reference_runner_v3.py")
cfg = R.RunnerConfig()
cfg.test_article = "bench/reference_runner_v3.py"
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    try:
        R._update_finding_statuses(reg, 3, cfg=cfg)
    except Exception as exc:  # the status pass may want more of cfg; the trial loop is what is read
        print("status pass stopped:", type(exc).__name__, exc, file=sys.__stdout__)
print("trials in this round, in order:", asked)
proven = [c for c, e in reg.entries.items() if e.get("falsifier_verdict") == "CONFIRMED"][0]
print(f"the proven finding {proven} tried this round: {bool(reg.entries[proven].get('fix_efficacy_attempted'))}")
