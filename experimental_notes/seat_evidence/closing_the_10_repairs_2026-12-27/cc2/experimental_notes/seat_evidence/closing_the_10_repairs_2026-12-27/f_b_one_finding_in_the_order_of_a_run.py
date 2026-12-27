# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e58e4c5759b3e955cb56e0e2f62f9aa54d0591cbede99bb7c98799477d2f558a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question F(b): 1 finding through the changed functions in the order of a run, in a small root of
its own. Its own test is broken; routing asks another writer, who sends a test that reads the
target; its repair is tried, judged, tried again; the list for a person is written. Prints the
state after each step. Adapted from the falsifier of seat `fable`, joint round of 2026-12-26."""
import contextlib, io, os, pathlib, sys, tempfile
from unittest import mock
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import bench.reference_runner_v3 as R  # noqa: E402
import bench.tests.test_disc_failure_routing as T  # noqa: E402

ROUTED = ("Here is my final falsifier:\n```python\nimport pkg.spec as s\n"
          "assert s.clearance_mm() != 0.29, 'FALSIFIED: the retracted value 0.29 stands'\n```\n")
REPAIR = ("<<<< SEARCH pkg/spec.py\n    return 0.29\n==== REPLACE\n    return 0.31\n>>>>")


def dispatch(mc, prompt, system, enable_tools=True):
    return ROUTED, None


root = pathlib.Path(tempfile.mkdtemp(prefix="opus_play_"))
(root / "pkg").mkdir()
(root / "pkg" / "__init__.py").write_text("")
(root / "pkg" / "spec.py").write_text(T.DEFECTIVE)
reg = R.FindingRegistry()
cid = reg.register(R.Finding(
    finding_id="SIM_F001", model_id="SIM", round_idx=0, flaw_class=1, severity=0.8,
    abstraction_index=0.5, description="the stated clearance is the retracted value",
    proposed_fix=REPAIR), "SIM")
e = reg.entries[cid]
# Its own test is broken in the way of C0012: it fires on the corrected copy as well.
e.update(falsifier_code=T.NON_DISCRIMINATING_FALSIFIER, corrected_copy=T.CORRECTED)
if "--strong" in sys.argv:
    ROUTED = T.STRONG_REPLY            # the routed test of the routing tests: it fires everywhere
cfg = R.RunnerConfig(test_article=T.TARGET_REL, falsifier_gate_enabled=True, routing_enabled=True,
                     discrimination_control_blocks=True)
carry = {}
with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
    baseline = R._capture_baseline(T.DEFECTIVE, source_path=T.TARGET_REL)


def show(step):
    fe = (e.get("fix_efficacy") or {}).get("outcome")
    sk = (e.get("sk_result") or {}).get("tristate")
    print(f"{step:<34} status={e['status']:<10} verdict={e.get('falsifier_verdict')!s:<9} "
          f"test={'own' if e.get('falsifier_code') == T.NON_DISCRIMINATING_FALSIFIER else 'routed'} "
          f"trial={fe} sk={sk} credited={bool(e.get('sk_credited'))} R1={carry.get(1)}")


for rnd in (1, 2, 3, 4):
    out = io.StringIO()
    with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out), \
            mock.patch.object(R, "dispatch_to_model", dispatch), \
            mock.patch.object(R, "REPO_ROOT", root):        # the trial copies this root: a small one
        R._update_finding_statuses(reg, rnd, cfg=cfg)
        R.apply_falsifier_verdicts(reg, rnd, cfg=cfg, repo_root=str(root))
        R._apply_routing(reg, rnd, T._exp_config(), cfg=cfg, repo_root=str(root))
        reg.auto_resolve_contested(rnd)
        reg.escalate_stale_contested(rnd, max_contested_rounds=cfg.max_contested_rounds)
        R._evaluate_sk_for_findings(reg, T.DEFECTIVE, T.TARGET_REL, baseline=baseline, round_idx=rnd, rk_carry=carry)
    show(f"round {rnd}")
rows = R.findings_for_a_person(reg)
print("list for a person:", [(r["finding"], r["message"][:110]) for r in rows])
