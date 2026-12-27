# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f2ef1615eedfe53ad238747326e7fc42b716bfd4de0cb25e183064b90df47cbe
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(e), the whole round: the same finding as in b_e_one_objection_to_a_proven_finding.py, but with
the step that follows in a run, `apply_falsifier_verdicts` (RR calls it right after the 3 others),
switched on and off. Its test is a real one that can say no and is run by the runner in a small
root of its own. Prints the status after each round and whether the finding ever closes.
Needs CDSFL_SHADOW_LOG_DIR."""
import contextlib
import io
import pathlib
import sys
import tempfile
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import reference_runner_v3 as R  # noqa: E402

root = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_root_"))
(root / "m.py").write_text("def f():\n    return 1\n")
TEST = ("import sys\nsys.path.insert(0, '.')\nimport m\n"
        "if m.f() != 2:\n    print('FALSIFIED: f gives', m.f())\n")
for gate, severity in ((False, 0.9), (True, 0.9), (True, 0.5)):
    reg = R.FindingRegistry()
    cid = reg.register(R.Finding(
        finding_id="S_F001", model_id="S", round_idx=0, flaw_class=1, severity=severity,
        abstraction_index=0.5, description="f gives 1 where 2 is promised"), "S")
    e = reg.entries[cid]
    e.update(falsifier_code=TEST, falsifier_verdict="CONFIRMED", verified=True)
    reg.resolve(cid, "CONFIRMED", 1, adjudicator="tool")
    reg.add_verdict(cid, "Gemini", "CHALLENGE", 2, evidence="a line read as an objection")
    cfg = types.SimpleNamespace(falsifier_gate_enabled=gate, discrimination_control_blocks=False,
                                test_article="m.py", exhausted_round_threshold=0, max_rounds=21,
                                max_contested_rounds=5, models=["S", "Gemini"], test_cmd=None)
    seen = []
    for rnd in range(2, 10):
        out = io.StringIO()
        with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out):
            R._update_finding_statuses(reg, rnd, cfg=cfg)
            mid = e["status"]
            if gate:    # the order of `run_experiment`: statuses, falsifier gate, contested handling
                R.apply_falsifier_verdicts(reg, rnd, cfg=cfg, repo_root=str(root))
            reg.auto_resolve_contested(rnd)
            reg.escalate_stale_contested(rnd, max_contested_rounds=5)
        seen.append(f"{mid[:4]}>{e['status'][:6]}/{reg.contested_count(rnd, subcritical_exclusion=gate)}")
    print(f"falsifier gate {'on ' if gate else 'off'}: rounds 2..9 (after the statuses > at the "
          f"end of the round / contested, as the state gate counts it): {' '.join(seen)}")
    print(f"   severity {severity}: ends {e['status']}; open criticals {reg.open_crit_high_count()}; "
          f"ever CLOSED: {any(h.get('to') == 'CLOSED' or h.get('status') == 'CLOSED' for h in e.get('status_log', []) or [])}; "
          f"test {e['falsifier_verdict']}; on the list for a person: {bool(R.findings_for_a_person(reg))}")
