# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_depth_and_domain_cut_2026-11-26_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 42d184f46b3adb4374e9a8b3256d36927f44f9c2ed1ff666866a293c9ae13087
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""FALSIFIER, joint round `batch_depth_and_domain_cut_2026-11-26_joint`, `fable`.

Two claims about `cfg.domain_cut_enforced`, each decided by execution.

A. NOTHING CAN SET IT. It is read with `getattr(cfg, ..., False)` and is not a
   field of `RunnerConfig`, so no CLI flag or JSON config reaches it.
B. IF IT WERE SET, THE GATE SPLITS. The runner's threshold moves to the
   domain's cut while `bench.evidence.LEDGER_CRITICAL_SEVERITY` and
   `bench.convergence_location`'s default `critical_threshold` stay at the
   import-time software cut, and the runner calls
   `hierarchical_novelty_series` without passing a threshold.

Prints FALSIFIED and exits 1 while either holds; exits 0 when both are repaired.
"""
import dataclasses
import inspect
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import bench.convergence_location as CL          # noqa: E402
import bench.evidence as E                       # noqa: E402
import bench.reference_runner_v3 as R            # noqa: E402


class _Cfg:
    domain = "chemistry"
    severity_spec_enabled = False
    domain_cut_enforced = True


bad = 0
fields = {f.name for f in dataclasses.fields(R.RunnerConfig)}
if "domain_cut_enforced" not in fields:
    print("FALSIFIED A: RunnerConfig has no field 'domain_cut_enforced'; the "
          "enforcing branch of wire_module_mirrors is reached by tests only")
    bad += 1
try:
    R.wire_module_mirrors(_Cfg())
    runner = R.CRITICAL_SEVERITY_THRESHOLD
    ledger = E.LEDGER_CRITICAL_SEVERITY
    conv = inspect.signature(
        CL.hierarchical_novelty_series).parameters["critical_threshold"].default
    print(f"enforced chemistry run: runner={runner} evidence={ledger} "
          f"convergence_location default={conv}")
    if not (runner == ledger == conv):
        print("FALSIFIED B: with enforcement on, 1 run gates CRITICAL at "
              f"{sorted({runner, ledger, conv})} in different modules")
        bad += 1
finally:
    _Cfg.domain_cut_enforced = False
    _Cfg.domain = "software"
    R.wire_module_mirrors(_Cfg())
sys.exit(1 if bad else 0)
