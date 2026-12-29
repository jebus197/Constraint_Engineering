"""In-loop wiring tests for _apply_routing (gated, mocked dispatch).

Pins the runner-side wiring (not the module logic, which test_routing covers):
gated-off is a no-op; a strong-writer CONFIRMED resolves an escalated critical and
clears the HIL; a duplicate of an already-CONFIRMED finding short-circuits before
any dispatch.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import bench.reference_runner_v3 as rr
from bench.dm._types import Finding


def _escalated_registry():
    reg = rr.FindingRegistry()
    cid = reg.register(
        Finding(finding_id="f1", model_id="DeepSeek", round_idx=0, flaw_class=2,
                severity=0.9, abstraction_index=0.5,
                description="compose mutates the HARD situation packet in place",
                falsifier_code=""),
        "DeepSeek")
    e = reg.entries[cid]
    e["escalated"] = True            # the gate escalated it to HIL
    e["status"] = "UNCONFIRMED"
    e["source_model"] = "DeepSeek"
    return reg, cid


class _MC:
    def __init__(self, label):
        self.label = label


def _exp_config():
    return type("EC", (), {"models": [_MC("CC2"), _MC("Codex"), _MC("DeepSeek")]})()


def test_gated_off_is_noop():
    reg, cid = _escalated_registry()
    cfg = rr.RunnerConfig(falsifier_gate_enabled=True, routing_enabled=False)
    rr._apply_routing(reg, 1, _exp_config(), cfg=cfg, repo_root=".")
    assert reg.entries[cid]["status"] == "UNCONFIRMED"
    assert reg.entries[cid]["escalated"] is True


def test_strong_writer_resolves_and_clears_hil(monkeypatch):
    reg, cid = _escalated_registry()
    # CC2 (first rung) returns a realistic falsifier (imports the real module) the
    # runner's reverify CONFIRMS (raises). The extractor requires an `import`.
    monkeypatch.setattr(
        rr, "dispatch_to_model",
        lambda mc, p, s, enable_tools=False: (
            "```python\nimport bench.cdsfl_registry.composer  # noqa\n"
            "raise AssertionError('demonstrated defect')\n```", 0.1))
    cfg = rr.RunnerConfig(falsifier_gate_enabled=True, routing_enabled=True)
    rr._apply_routing(reg, 1, _exp_config(), cfg=cfg, repo_root=".")
    e = reg.entries[cid]
    assert e["status"] == "CONFIRMED"
    assert e["falsifier_verdict"] == "CONFIRMED"
    assert e.get("verified") is True
    assert e["escalated"] is False
    assert e["resolved_by_routing"] == "Codex"  # first rung (best falsifier-writer)


def test_every_answer_of_the_ladder_is_kept(monkeypatch, tmp_path):
    """They were kept nowhere until 2026-12-28, so nobody could read why such a test was written as
    it was (pf:4fa4de06d0f3). Here the 1st reviewer has none, and the 2nd shows the fault."""
    reg, cid = _escalated_registry()
    says = {"Codex": "I cannot show it.", "CC2": (
        "It holds for 0 too.\n```python\nimport os\nraise AssertionError('demonstrated defect')\n```")}
    monkeypatch.setattr(rr, "dispatch_to_model", lambda mc, q, s, enable_tools=False: (says[mc.label], 0.1))
    kept, save = [], rr.save_output
    monkeypatch.setattr(rr, "save_output", lambda *a, **k: kept.append(save(*a, **k)) or kept[-1])
    cfg = rr.RunnerConfig(falsifier_gate_enabled=True, routing_enabled=True)
    rr._apply_routing(reg, 3, _exp_config(), cfg=cfg, repo_root=".", logs_dir=tmp_path)
    answers = [json.loads(f.read_text()) for f in kept]
    assert [(a["model_label"], a["response"]) for a in answers] == list(says.items())
    assert all("compose mutates the HARD situation packet" in a["metadata"]["question"] for a in answers)
    entry = reg.entries[cid]
    assert (entry["resolved_by_routing"], entry["falsifier_answer_file"]) == ("CC2", kept[1].name)
    #: r3_*.json are the answers of round 3 itself, and are counted by that name
    assert [f.name.rsplit("_", 1)[0] for f in kept] == [f"ladder_r3_{cid}_codex", f"ladder_r3_{cid}_cc2"]


def test_an_answer_that_cannot_be_written_down_ends_no_run(monkeypatch, tmp_path):
    reg, cid = _escalated_registry()
    monkeypatch.setattr(rr, "dispatch_to_model", lambda mc, q, s, enable_tools=False: (
        "```python\nimport os\nraise AssertionError('demonstrated defect')\n```", 0.1))
    said = []
    monkeypatch.setattr(rr, "_log", said.append)
    (no_folder := tmp_path / "run").write_text("a file stands in the folder's place")
    cfg = rr.RunnerConfig(falsifier_gate_enabled=True, routing_enabled=True)
    rr._apply_routing(reg, 3, _exp_config(), cfg=cfg, repo_root=".", logs_dir=no_folder)
    assert reg.entries[cid]["status"] == "CONFIRMED" and "falsifier_answer_file" not in reg.entries[cid]
    assert any("was not written down" in line for line in said), said


def test_the_name_of_an_answer_goes_with_its_test(monkeypatch):
    """A test handed in later, that proves or refutes the finding, does not stand in the ladder's answer."""
    import bench.falsifier_verify as fv
    for says, severity in (("CONFIRMED", 0.9), ("REFUTED", 0.4)):
        reg, cid = _escalated_registry()
        entry = reg.entries[cid]
        entry.update(severity=severity, falsifier_answer_file="ladder_r1_C0001_cc2_x.json")
        monkeypatch.setattr(fv, "reverify_falsifier", lambda code, repo_root=None: says)
        rr.record_in_round_falsifier_reattachments(
            reg, {"Codex": f"FALSIFIER: {cid}\n```python\nassert False\n```"}, 2)
        assert entry["falsifier_verdict"] == says
        assert "falsifier_answer_file" not in entry, says


def test_the_ladders_answers_of_a_round_that_was_cut_off_are_put_aside_too(tmp_path):
    """That round is run again, and its unused answers would stand beside the new ones."""
    used, unused = ["r0_cc2_x.json", "ladder_r0_C0001_codex_x.json"], ["r1_cc2_x.json", "ladder_r1_C0001_codex_x.json"]
    for name in used + unused:
        (tmp_path / name).write_text("{}")
    brain = SimpleNamespace(logs_dir=tmp_path, state=SimpleNamespace(current_round=1),
                            load_checkpoint=lambda keep_rounds: None)
    assert rr._keep_only_judged_rounds(brain, {"completed_round": 0}) == 1
    assert all((tmp_path / name).exists() for name in used)
    assert all((tmp_path / "round_01_cut_off" / name).exists() for name in unused)
    assert not any((tmp_path / name).exists() for name in unused)


def test_dedup_short_circuits_before_dispatch(monkeypatch):
    reg, cid = _escalated_registry()
    twin = reg.register(
        Finding(finding_id="f2", model_id="Codex", round_idx=0, flaw_class=2,
                severity=0.9, abstraction_index=0.5,
                description="compose mutates the HARD situation packet in place",
                falsifier_code="x"),
        "Codex")
    reg.entries[twin]["falsifier_verdict"] = "CONFIRMED"
    reg.entries[twin]["status"] = "CONFIRMED"
    dispatched = []
    monkeypatch.setattr(rr, "dispatch_to_model",
                        lambda *a, **k: dispatched.append(1) or ("", 0.0))
    cfg = rr.RunnerConfig(falsifier_gate_enabled=True, routing_enabled=True)
    rr._apply_routing(reg, 1, _exp_config(), cfg=cfg, repo_root=".")
    e = reg.entries[cid]
    # BEHAVIOUR CHANGED 2026-08-19/21 on the founder's ruling: "There will be no
    # voting in CDSFL... truth should always be deterministic and be decided via
    # tools."
    #
    # This path decided DUPLICATE on `confirmed_duplicate()` - bare word-overlap
    # Jaccard at threshold 0.85 (bench/routing.py:76). A similarity score is not a
    # tool verdict, and a merge REMOVES the finding from the convergence gate, so
    # a score above a threshold could delete a critical from the calculation.
    #
    # It was not dormant, contrary to commit 3c96d29. The configs do not set
    # `routing_enabled`; they set the legacy alias `take_up_slack_enabled: true`,
    # which BOTH loaders map (launcher_core.py:216-217,
    # reference_runner_v3.py:822-823). It is live in all 13 forward configs, and
    # `resolved_by_routing` appears 82 times across exp44-49. Found by a CC2
    # review, 2026-08-21; the same alias trap had already been written down on
    # 2026-08-12 with the note "record the alias so the next audit does not repeat
    # tonight's false alarm". It was repeated nine days later.
    #
    # The merge is now WITHHELD: the candidate and the reason are recorded, and
    # the finding survives to be judged on its own merits.
    assert e["status"] != "MERGED", "a similarity score must not write MERGED"
    assert e.get("routing_duplicate_of") == twin, "the candidate is still recorded"
    assert e.get("merge_candidate_of") == twin
    assert "not a tool verdict" in e.get("merge_blocked_reason", "")
    assert dispatched == []  # dedup caught it before any model dispatch


def test_legacy_config_key_alias_on_runner_from_dict():
    """Regression (adversarial-pass finding, 2026-07-12): the runner's OWN --config path
    RunnerConfig.from_dict must honour the legacy take_up_slack_enabled key -> routing_enabled,
    exactly like launcher_core.build_runner_config_from_dict. Without this, launching Exp 43 via
    the runner CLI (rather than launch_exp42.py) would silently run with routing OFF, diverging
    from the Exp 42 landmark. Uses the real Exp 43 config (still carries the legacy key)."""
    import json
    import pathlib
    cfg = json.loads(pathlib.Path(
        "bench/exp43_configs/43_macrophage_locationkey_live.json").read_text())
    assert cfg.get("take_up_slack_enabled") is True and "routing_enabled" not in cfg
    assert rr.RunnerConfig.from_dict(cfg).routing_enabled is True   # alias honoured
    # explicit new key wins if both are present
    assert rr.RunnerConfig.from_dict(
        {**cfg, "routing_enabled": False}).routing_enabled is False
