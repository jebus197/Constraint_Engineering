# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: be69b636010a5330772efd06debe90b4489602d41f702c29b00c2064d74a4627
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A: which keys of each waiting settings file reach RunnerConfig, and which are dropped.
Imports the REAL runner; cuts build_runner_config_from_dict out of launcher_core.py with ast
(importing launcher_core loads the paid keys)."""
import ast, dataclasses, glob, json, os, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR"), "set CDSFL_SHADOW_LOG_DIR first"
import bench.reference_runner_v3 as rr

src = open(os.path.join(REPO, "bench", "launcher_core.py"), encoding="utf-8").read()
cut = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "build_runner_config_from_dict")
ns = {"RunnerConfig": rr.RunnerConfig, "Any": __import__("typing").Any, "Path": __import__("pathlib").Path}
exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), ns)
build = ns["build_runner_config_from_dict"]

FILES = sorted(glob.glob(os.path.join(REPO, "bench/exp5[0126]_configs/*.json"))) + [
    os.path.join(REPO, "bench/exp53_configs/53_control_zero_restart_2026-12-27.json")]
fields = {f.name: f for f in dataclasses.fields(rr.RunnerConfig)}
args = types.SimpleNamespace(resume=False)
print("constants: REQUIRED_QUIET_RUN=%r HARDENED_GATE_DEFAULT=%r default gamma_alt_threshold=%r" % (
    rr.REQUIRED_QUIET_RUN, rr.HARDENED_GATE_DEFAULT, fields["gamma_alt_threshold"].default))
for f in FILES:
    raw = json.load(open(f, encoding="utf-8"))
    cfg = build(raw, args)
    dropped = sorted(k for k in raw if not k.startswith("_") and k not in fields)
    differ = sorted(k for k in raw if k in fields and getattr(cfg, k) != raw[k])
    print("\n" + os.path.relpath(f, REPO))
    print("   3 values in force: hardened=%r thr=%r quiet=%r | ok=%s" % (
        cfg.hardened_gate_enabled, cfg.gamma_alt_threshold, cfg.gamma_alt_consecutive_zero_crit,
        (cfg.hardened_gate_enabled, cfg.gamma_alt_threshold, cfg.gamma_alt_consecutive_zero_crit)
        == (rr.HARDENED_GATE_DEFAULT, fields["gamma_alt_threshold"].default, rr.REQUIRED_QUIET_RUN)))
    print("   keys that are no RunnerConfig field (not underscore):", dropped)
    print("   keys whose value in force differs from the file:", {k: (raw[k], getattr(cfg, k)) for k in differ})
    print("   routing_enabled in force:", cfg.routing_enabled, "| models_were_declared:", cfg.models_were_declared,
          "| target_kind:", getattr(cfg, "target_kind", "ABSENT"), "| test_cmd: %r" % (cfg.test_cmd,),
          "| panel_cwd: %r" % (cfg.panel_cwd,), "| fingerprint_scope:", cfg.fingerprint_scope)
    print("   rounds: max=%s ext=%s earliest_stop=%s consec=%s ga_earliest=%s tel_until=%s sweep=%s exhausted_thr=%s" % (
        cfg.max_rounds, cfg.extension_cap, cfg.earliest_stop_round, cfg.consecutive_rounds_required,
        cfg.gamma_alt_earliest_round, cfg.gamma_telemetry_only_until, cfg.post_convergence_sweep_rounds,
        getattr(cfg, "exhausted_round_threshold", "ABSENT")))
