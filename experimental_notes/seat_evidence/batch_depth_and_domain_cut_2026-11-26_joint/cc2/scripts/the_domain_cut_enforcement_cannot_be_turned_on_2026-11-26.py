# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_depth_and_domain_cut_2026-11-26_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7accc5ef9948fcf0d53e995725116d64b1fc009a646a7a93d3baecbd1357537d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER (cc2, joint round 2026-11-26): `domain_cut_enforced` has no producer.

Prints FALSIFIED and exits 1 if no product path can set enforcement on:
  A. RunnerConfig has no `domain_cut_enforced` field, and
  B. the runner's argparse accepts no flag that sets it.
Exits 0 if either path exists.
"""
import dataclasses, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bench.reference_runner_v3 as r

fields = {f.name for f in dataclasses.fields(r.RunnerConfig)}
has_field = "domain_cut_enforced" in fields
help_txt = subprocess.run([sys.executable, "-m", "bench.reference_runner_v3", "run", "--help"],
                          capture_output=True, text=True).stdout
has_flag = "domain-cut" in help_txt or "domain_cut" in help_txt
# what a real config does for a declared, diverging domain
cfg = r.RunnerConfig(**{k: v for k, v in {"domain": "chemistry"}.items() if k in fields}) \
    if "domain" in fields else None
out = r.wire_module_mirrors(cfg) if cfg is not None else {}
print(f"field={has_field} flag={has_flag} help_bytes={len(help_txt)} "
      f"chemistry: cut={out.get('critical_cut')} live={out.get('critical_cut_live')} "
      f"enforced={out.get('critical_cut_enforced')}")
if not has_field and not has_flag:
    print("FALSIFIED: enforcement is reachable only from a test double; "
          "no RunnerConfig field and no CLI flag can set domain_cut_enforced")
    sys.exit(1)
