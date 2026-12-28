# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d90674ad2e53ff9de5c02638abd62d9b5d0a8572cb8c7c427b4026502471db97
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A, A(a): for each waiting file, the checks that decide whether its run can START and what is forced,
with the REAL functions and STAND-INS for every exam text (no exam text is opened: only the path string, a
scratch .md with the same suffix, and a scratch folder with the staged folder's mode 555)."""
import ast, glob, json, os, pathlib, stat, sys, tempfile, types
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
import bench.reference_runner_v3 as rr
import experiment_11_orchestrator as seats
from bench import panel_sandbox
src = (REPO / "bench/launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "build_runner_config_from_dict")
ns = {"RunnerConfig": rr.RunnerConfig, "Any": __import__("typing").Any}
exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), ns)
rr._log = lambda *a, **k: None

scratch = pathlib.Path(tempfile.mkdtemp(prefix="forkA_stage_"))
staged = scratch / "current"; staged.mkdir()
(staged / "STAND-IN-00.md").write_text("# Stand-in review document\n\n**Document ID:** STAND-IN-00\n\nClaim S-01: 2 + 2 = 4.\n")
os.chmod(staged / "STAND-IN-00.md", 0o444); os.chmod(staged, 0o555)          # as stage_targets.sh leaves it
own = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_paid_seat_"))               # as paid_start.prepared makes it
labels = {m.label for m in seats.load_default_config().models}
print("seats the orchestrator knows:", sorted(labels))
FILES = sorted(glob.glob(str(REPO / "bench/exp5[0126]_configs/*.json"))) + [
    str(REPO / "bench/exp53_configs/53_control_zero_restart_2026-12-27.json")]
rows = []
for f in FILES:
    raw = json.load(open(f, encoding="utf-8"))
    cfg = ns["build_runner_config_from_dict"](raw, types.SimpleNamespace(resume=False))
    try:
        kept = rr.repo_relative_target(cfg.test_article); accepted = "accepted, " + ("stays absolute" if os.path.isabs(kept) else "relative")
    except ValueError as e:
        accepted = "REFUSED: " + str(e)[:60]
    outside = os.path.isabs(cfg.test_article)
    stand_in = (staged / "STAND-IN-00.md") if outside else (REPO / cfg.test_article)
    kind, why = rr.resolve_target_kind(str(stand_in), stand_in.read_text(encoding="utf-8"), declared=(cfg.target_kind or None))
    refusals = rr.preflight_target_machinery(cfg, stand_in, kind)
    sk_forced_off = (kind != rr.TARGET_KIND_PYTHON and cfg.sk_enabled and not getattr(cfg, "sk_score_prose_listings", False))
    folder = str(staged) if cfg.panel_cwd else str(own)                        # what prepared() hands to the fence
    fence = seats._confine_seat_command(["/bin/echo"], folder)[1]
    start_ok = fence in (panel_sandbox.CONFINED, panel_sandbox.NO_CONFINEMENT)
    rows.append((os.path.basename(f), accepted, kind, bool(refusals), sk_forced_off, fence, start_ok, sorted(set(cfg.models) - labels)))
    print(f"{os.path.basename(f)[:44]:44s} target {accepted}; kind={kind} (declared {cfg.target_kind or 'nothing'}); refusals={refusals}; "
          f"sk typed {cfg.sk_enabled} -> forced off: {sk_forced_off}; fence: {fence[:38]}; unknown seats: {sorted(set(cfg.models) - labels)}")
print("\ncounted over the complete list of", len(rows), "files:")
print("  target string accepted:", sum(r[1].startswith("accepted") for r in rows), "| preflight refusals:", sum(r[3] for r in rows),
      "| fence accepted by paid_start's rule:", sum(r[6] for r in rows), "| files naming an unknown seat:", sum(bool(r[7]) for r in rows))
print("  S_k typed true and forced off by the runner (prose):", [r[0] for r in rows if r[4]])
print("  files left in the staged stand-in after the fence was built:", sorted(p.name for p in staged.iterdir()))
os.chmod(staged, 0o755)
