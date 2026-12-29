# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4d3ff4ec3c0dc7353806df46ca5ee20ff0e102d64c3a696d1e6a03612a0e97ec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ecc09d4952a28ccebddf0473867e017e6edd8384c452b910588bb3d680b9672a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B: a finding that states no severity, and a test that works out a mild one."""
import sys, json; sys.path.insert(0, ".")
from types import SimpleNamespace as NS
from bench import reference_runner_v3 as rr
core = sys.modules["runner_core"]
cfg = json.load(open("bench/exp53_configs/53_control_zero_restart_2026-12-27.json"))
print({k: cfg.get(k) for k in ("domain", "severity_application", "domain_cut_enforced", "target_kind")})
name = next(n for n in dir(rr) if n.startswith("_apply_run") or n in ("apply_run_scale",)) if False else None
import inspect
src = inspect.getsource(rr); i = src.index("_SEVERITY_SPEC[\"on\"] = bool("); fn = src[:i].rsplit("\ndef ", 1)[1].split("(")[0]
print("setter:", fn)
getattr(rr, fn)(NS(**cfg))
print("cut", rr.CRITICAL_SEVERITY_THRESHOLD, rr._SEVERITY_SCALE)
CODE = '''FALSIFIER:
```python
x = 4.5*3
print("SEVERITY_AS_IT_STANDS: %s")
print("SEVERITY_IF_RIGHT: 0.1 (1 no effect)")
assert x == 14.5, "the text says 14.5"
```
'''
for sev in ("", "SEVERITY: minor\n", "SEVERITY: low\n", "SEVERITY: 0.2 (2-3 very minor to minor)\n"):
    reply = f"FINDING_ID: F001\n{sev}FLAW_CLASS: 2\nDESCRIPTION: ZZ-01 says 14.5 kg where 3 x 4.5 kg is 13.5 kg.\nPROPOSED_FIX: say 13.5 kg\n" + CODE % "0.2 (2-3 very minor to minor)"
    fs = core.parse_findings("Opus", 0, reply)
    f = fs[0]
    registry = rr.FindingRegistry(); entry = registry.entries[registry.register(f, "Opus")]
    v = rr._run_test(entry, f.falsifier_code if hasattr(f, "falsifier_code") else core.extract_falsifiers(reply)[1][0])
    print(repr(sev), "filed at", f.severity, "| its test:", v, "| now", entry["severity"], entry.get("severity_worked_out"))
