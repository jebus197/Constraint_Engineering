# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cb17e4e7a34b6fbdc37b14df32fe498e33d52b0333c93748bd27215bb00023a7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Exact replacements: the control is asked of the test that routing brings (RR), and its test
in bench/tests/test_disc_failure_routing.py. Each old text must occur exactly 1 time."""
import pathlib
import shutil

REPO = pathlib.Path(__file__).resolve().parents[3]
SHADOW = pathlib.Path("/tmp/fable_joint_shadow")


def swap(rel, old, new, keep):
    p = REPO / rel
    t = p.read_text(encoding="utf-8")
    assert t.count(old) == 1, (rel, t.count(old))
    if not (SHADOW / keep).exists():
        shutil.copy(p, SHADOW / keep)
    p.write_text(t.replace(old, new), encoding="utf-8")


swap("bench/reference_runner_v3.py",
     '''            e["mechanical_fault"] = False
            registry.resolve(cid, "CONFIRMED", round_idx)
            tally["resolved"] += 1
''',
     '''            e["mechanical_fault"] = False
            registry.resolve(cid, "CONFIRMED", round_idx)
            # THE CONTROL IS ASKED OF THE NEW TEST HERE (seat `fable`, joint round of
            # 2026-12-26), because nothing asks it later: the falsifier gate has passed for
            # this round, the statuses of the next round close the finding first, and the gate
            # passes a CLOSED finding by. What the control said of the old test is dropped
            # above, so all 6 findings of the replayed run whose test another writer wrote
            # ended CLOSED with no word of the control and no row for a person. Presence-gated
            # as at the gate: without a corrected copy nothing is run.
            _apply_discrimination_control(
                cid, e, registry, round_idx, cfg=cfg, repo_root=repo_root)
            tally["resolved"] += 1
''', "reference_runner_v3.before_routing.py")

swap("bench/tests/test_disc_failure_routing.py",
     '''        e = reg.entries["C0001"]
        assert "demonstrated by the stronger writer" in e["falsifier_code"]
        assert NON_DISCRIMINATING_FALSIFIER.strip() not in e["falsifier_code"]
''',
     '''        e = reg.entries["C0001"]
        assert "demonstrated by the stronger writer" in e["falsifier_code"]
        assert NON_DISCRIMINATING_FALSIFIER.strip() not in e["falsifier_code"]

    def test_the_control_is_asked_of_the_test_that_routing_brings(self, mini_repo):
        """Nothing asks it later: the statuses of the next round close the finding before the
        gate returns to it, and the gate passes a CLOSED finding by. 6 of 6 such findings of
        the replayed run ended with no word of the control (joint round of 2026-12-26)."""
        reg = FindingRegistry()
        reg.entries["C0001"] = _entry(severity=0.5)
        cfg = RunnerConfig(test_article=TARGET_REL, falsifier_gate_enabled=True,
                           routing_enabled=True)
        apply_falsifier_verdicts(reg, 3, cfg=cfg, repo_root=str(mini_repo))
        assert reg.entries["C0001"]["discrimination"]["outcome"] == rr.DISC_FAILED
        with mock.patch.object(rr, "dispatch_to_model",
                               lambda *a, **k: (STRONG_REPLY, None)):
            _apply_routing(reg, 3, _exp_config(), cfg=cfg, repo_root=str(mini_repo))
        e = reg.entries["C0001"]
        assert e["resolved_by_routing"] == "Codex" and e["status"] == "CONFIRMED"
        # The test of the stronger writer never reads the target, and that is what is said.
        assert (e.get("discrimination") or {}).get("outcome") == rr.DISC_NOT_INTERCEPTED
        assert e["discrimination_indeterminate"] is True
        assert e["falsifier_verdict"] == "CONFIRMED" and not e["mechanical_fault"]
''', "test_disc_failure_routing.before.py")
print("applied")
