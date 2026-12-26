# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_depth_and_domain_cut_2026-11-26_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d99f9b3f148ca9fca96dc861c4d2b4a6235639669c3cfb4252b24336152e682a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Guard (cc2, joint round 2026-11-26): `domain_cut_enforced` must be settable
by a real run, not only by a test double. Red before the field and flag existed."""
import dataclasses, subprocess, sys
import bench.reference_runner_v3 as r


def test_runner_config_has_the_field_default_off():
    f = {x.name: x for x in dataclasses.fields(r.RunnerConfig)}
    assert "domain_cut_enforced" in f and f["domain_cut_enforced"].default is False


def test_a_real_config_can_enforce_and_the_record_follows():
    try:
        off = r.wire_module_mirrors(r.RunnerConfig(domain="chemistry"))
        assert off["critical_cut_live"] == 0.7 and off["critical_cut_enforced"] is False
        on = r.wire_module_mirrors(r.RunnerConfig(domain="chemistry", domain_cut_enforced=True))
        assert on["critical_cut_live"] == 0.8 and r.CRITICAL_SEVERITY_THRESHOLD == 0.8
    finally:
        r.wire_module_mirrors(r.RunnerConfig())


def test_the_launcher_exposes_the_flag():
    out = subprocess.run([sys.executable, "bench/tools/run_simulated_experiment.py", "--help"],
                         capture_output=True, text=True).stdout
    assert "--domain-cut-enforced" in out
