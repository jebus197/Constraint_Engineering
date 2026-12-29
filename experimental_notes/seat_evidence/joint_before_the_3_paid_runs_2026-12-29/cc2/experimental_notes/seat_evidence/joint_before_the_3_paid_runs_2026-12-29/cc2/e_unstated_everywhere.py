# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d7606907a1927e411ce6888d3b16f7e23552f0351626418f67e8943c1ee804d0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E. A severity that nobody stated, at every place that reads one: filed, gate, saved and loaded, tested, tested again, calibrated, report."""
import json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import bench.reference_runner_v3 as rr
import runner_core as core
CONFIG = [ROOT / "bench" / f for f in ("exp53_configs/53_control_zero_restart_2026-12-27.json", "exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json", "exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json")]
said = []
core._log = rr._log = lambda s: said.append(s.strip())
def test(as_it_stands, if_right, fails=True):
    return ("\nFALSIFIER:\n```python\nx = 4.5 * 3\n"
            f'print("SEVERITY_AS_IT_STANDS: {as_it_stands}")\nprint("SEVERITY_IF_RIGHT: {if_right}")\n'
            f'assert x == {"14.5" if fails else "13.5"}, "the text says 14.5"\n```\n')
for path in CONFIG:
    cfg = rr.RunnerConfig.from_json(str(path)); rr.wire_module_mirrors(cfg)
    dom = rr._SEVERITY_SCALE["domain"]; cut = rr.CRITICAL_SEVERITY_THRESHOLD
    from bench.ordinal_gate import level_codes, written
    levels = [written(l) for l in level_codes(dom)]
    mild, grave = levels[1], levels[-1]
    print(f"== {path.name}: scale of {dom}, cut {cut:.4g}; mild {mild!r}, grave {grave!r}")
    heads = {"stated mild": f"SEVERITY: {mild}\n", "stated grave": f"SEVERITY: {grave}\n", "no line": "", "words of no level": "SEVERITY: quite bad\n",
             "empty line": "SEVERITY:\n", "0.99 of another scale": "SEVERITY: Grade 9 (own scale)\n"}
    for title, line in heads.items():
        reply = (f"FINDING_ID: F001\n{line}FLAW_CLASS: 2\nABSTRACTION_INDEX: 0.2\nDESCRIPTION: ZZ-01 says 14.5 kg where 3 x 4.5 kg is 13.5 kg.\n"
                 f"PROPOSED_FIX: say 13.5 kg\nVERIFIED: TRUE\n" + test(mild, levels[0]))
        f = core.parse_findings("Opus", 0, reply)[0]
        reg = rr.FindingRegistry(); cid = reg.register(f, "Opus"); e = reg.entries[cid]
        row = [f"filed {e['severity']:.3g}{'' if e.get('severity_stated', True) else ' (none stated)'}", f"blocks {bool(reg.blocking_entry_ids(1))}"]
        reg = rr.FindingRegistry.from_dict(json.loads(json.dumps(reg.to_dict()))); e = reg.entries[cid]
        row.append(f"loaded {e['severity']:.3g}{'' if e.get('severity_stated', True) else ' (none stated)'}")
        for _ in "12":
            v = rr._run_test(e, e["falsifier_code"], repo_root=str(ROOT))
            row.append(f"{v} -> {e['severity']:.3g} {e['severity_worked_out']['state']}")
        # a grave one that is calibrated must stay so when its test is run again
        e2 = dict(e, severity=0.9, severity_filed=0.9); e2.pop("severity_calibrated", None)
        rr._calibrate_finding_severity(e2, 0.5, 2); a = e2["severity"]; rr._run_test(e2, e["falsifier_code"], repo_root=str(ROOT))
        row.append(f"calibrated {a:.3g}, tested again {e2['severity']:.3g}")
        print(f"   {title:22} " + " | ".join(row))
    # prose without a field: no severity is stated either
    f = core.parse_findings("Opus", 0, "The sum in ZZ-01 is wrong. 3 beams of 4.5 kg weigh 13.5 kg, and the text prints 14.5 kg, so the frame is loaded with 1 kg less than it says.")[0]
    reg = rr.FindingRegistry(); cid = reg.register(f, "Opus"); e = reg.entries[cid]
    print(f"   prose without fields    filed {e['severity']:.3g} stated={e.get('severity_stated', True)} | blocks {reg.blocking_entry_ids(1)}")
