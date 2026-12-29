# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f6e3bdb1ddd569f32f8e956098cd802f8a92b05fffbaf6af97af1a71181412c5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E: a severity that nobody stated, in the real closing sweep and in the gate that runs the ladder's test. Only the reviewer is a stand-in."""
import os, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import bench.reference_runner_v3 as rr, runner_core as core
said = []; rr._log = core._log = said.append
cfg = rr.RunnerConfig.from_json(str(ROOT / "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json")); rr.wire_module_mirrors(cfg)
scratch = pathlib.Path(tempfile.mkdtemp(dir="/tmp")); text = scratch / "ZZ-01-REF-01.md"
text.write_text("ZZ-01: The three beams of 4.5 kg each load the frame with 14.5 kg.\n"); cfg.test_article = str(text); cfg.post_convergence_sweep_rounds = 1
rr._register_falsifier_target(cfg, str(ROOT))
def test(level, fails):
    return (f'text = open({str(text)!r}).read()\nprint("SEVERITY_AS_IT_STANDS: {level}")\nprint("SEVERITY_IF_RIGHT: 0.1 (1 no effect)")\n'
            f'assert ("14.5 kg" in text) != {fails}, "the text says 14.5 kg"\n')
def finding(line):
    f = core.parse_findings("Opus", 0, f"FINDING_ID: F001\n{line}FLAW_CLASS: 2\nABSTRACTION_INDEX: 0.2\nDESCRIPTION: ZZ-01 says 14.5 kg, 3 x 4.5 kg is 13.5 kg.\nPROPOSED_FIX: say 13.5 kg\nVERIFIED: TRUE\n")[0]
    reg = rr.FindingRegistry(); return reg, reg.register(f, "Opus")
show = lambda e: f"severity {e['severity']:.3g}{'' if e.get('severity_stated', True) else ' (none stated)'}, test {e.get('falsifier_verdict')}, {e['status']}, {(e.get('severity_worked_out') or {}).get('state')}"
rr._declared_models = lambda *a, **k: ["stand-in"]
for title, line in (("none stated", ""), ("stated 0.2", "SEVERITY: 0.2 (2-3 very minor to minor)\n"), ("stated 0.9", "SEVERITY: 0.9 (9-10 safety or regulatory)\n")):
    for what, code in (("its test shows the fault, mild", test("0.2 (2-3 very minor to minor)", True)), ("its test shows the fault, grave", test("0.9 (9-10 safety or regulatory)", True)),
                       ("its test shows no fault", test("0.2 (2-3 very minor to minor)", False))):
        reg, cid = finding(line)
        rr.dispatch_to_model = lambda mc, *a, **k: (f"FALSIFIER: {cid}\n```python\n{code}```\n", 0.1)
        rr._post_convergence_sweep(reg, None, cfg, 2, repo_root=str(ROOT), logs_dir=scratch)
        sweep = show(reg.entries[cid])
        reg, cid = finding(line); e = reg.entries[cid]; e["falsifier_code"] = code; e["resolved_by_routing"] = "Codex"      # as the ladder leaves it
        rr.apply_falsifier_verdicts(reg, 1, cfg=cfg, repo_root=str(ROOT))
        print(f"{title:12} {what:32} sweep: {sweep:78} ladder+gate: {show(e)}")
