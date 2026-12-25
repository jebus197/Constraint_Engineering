# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 20b5d2c99fa20a1bf2d4e9221002e6b72088ed0238321d9e751de3662f8afb4b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""What a notice with EXIT CODE 0 does to critical findings on the falsifier ladder (`_apply_routing`),
which does not ask for substance. The REAL ladder and the REAL shim; only `subprocess.run` is replaced.
usage: python3 -B qa_b_a_notice_on_the_falsifier_ladder.py [exit code, default 0]   (asks no model)"""
import contextlib, io, pathlib, subprocess, sys, tempfile, types
ROOT = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tools")]
CODE = int(sys.argv[1]) if len(sys.argv) > 1 else 0
NOTICE = "You've hit your session limit · resets 3am (Europe/London)"
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import sim_dispatch_shim as S
R = S.R
S.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, CODE, stdout=NOTICE, stderr="")
R.dispatch_to_model = S.make_shim(model="opus", timeout=60)
SEATS = ["CC2-SIM", "Codex-SIM", "ChatGPT-SIM", "Gemini-SIM", "Fable-SIM", "DeepSeek-SIM"]
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "pkg").mkdir(); (tmp / "pkg/__init__.py").write_text(""); (tmp / "pkg/spec.py").write_text("VALUE = 1\n")
reg = R.FindingRegistry()
for n in (1, 2, 3):
    cid = f"C000{n}"
    reg.entries[cid] = {"canonical_id": cid, "severity": 0.9, "description": f"critical defect {n}",
                        "falsifier_code": "", "status": "OPEN", "verdicts": [], "source_model": "CC2-SIM",
                        "source_aliases": [f"F00{n}"], "open_since_round": 0, "last_status_change_round": 0,
                        "escalated": True, "falsifier_verdict": "UNTOOLABLE"}
    reg._alias_map[f"CC2-SIM:F00{n}"] = cid
cfg = R.RunnerConfig(test_article="pkg/spec.py", routing_enabled=True, falsifier_gate_enabled=True)
cfg.models = list(SEATS)
roster = types.SimpleNamespace(models=[types.SimpleNamespace(label=s, timeout=10, api="sim") for s in SEATS])
said = io.StringIO()
with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
    R._apply_routing(reg, 4, roster, cfg=cfg, repo_root=str(tmp))
print(f"the Claude program prints {NOTICE!r} with exit code {CODE} on every call")
print(f"calls made: {len(S.calls())}, of them recorded as failed: {sum(c['failed'] for c in S.calls())}")
for cid, e in reg.entries.items():
    print(f"  {cid}: status={e.get('status')} irreducible_escalation={e.get('irreducible_escalation')} "
          f"routing_deferred={e.get('routing_deferred')} error_routed={e.get('error_routed')} "
          f"history={[(h.get('rung') or h.get('model'), h.get('outcome') or h.get('result')) for h in e.get('routing_history') or []][:6]}")
queue = reg.irreducible_queue_count()
try:
    blocking = reg.unverified_critical_count(4)
except TypeError:
    blocking = reg.unverified_critical_count()
alarm = R.build_irreducible_queue_alarm(reg, cfg, 4) if hasattr(R, "build_irreducible_queue_alarm") else "n/a"
print(f"irreducible queue: {queue} (alarm if > {cfg.max_irreducible_queue}); critical findings that block convergence: {blocking}")
print("alarm built:", bool(alarm) if alarm != "n/a" else alarm)
log = said.getvalue()
print("log lines on the ladder:", [l.strip()[:150] for l in log.splitlines() if "ladder" in l or "exhausted" in l or "HIL" in l][:6])
if CODE == 0 and queue > cfg.max_irreducible_queue:
    print("FALSIFIED: 3 notices with exit code 0 were taken for 3 writers that were reached and wrote no test; "
          "the findings are queued as beyond any test and the alarm would HALT the run")
elif CODE == 0 and queue:
    print("FALSIFIED: notices with exit code 0 moved findings into the queue")
else:
    print("NOT FALSIFIED: the notices left the findings where they were")
