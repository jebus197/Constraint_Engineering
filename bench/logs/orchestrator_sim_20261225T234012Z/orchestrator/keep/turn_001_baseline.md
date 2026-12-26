# Orchestrator-SIM baseline, turn 1 (2026-12-25 23:42 UTC) — measured, not assumed
- Runner pid 59404, watch pid 59609; both alive. Round 0 dispatched 23:41:10; 6 `claude -p` seats alive
  (3 x claude-opus-4-8, 1 x opus, 2 x fable) = console "MIXED LADDER" line.
- Seat timeout 900 s (bench/tools/sim_dispatch_shim.py:292); watch stall 1200 s. Round 0 replies due by ~23:56.
- Target: pristine == logs/working/_memory.py == panel copy == ~/CDSFL_review_targets/<run>/_memory.py (cmp, all 3).
  20,605 bytes / 20,563 chars. Panel copy is mode 644 (writable) -> re-cmp panel copy vs pristine each turn.
- S_k baseline "ruff=1" = 1 violation (F401 unused `dataclasses.field`, _memory.py:43), reproduced on a private copy
  with `ruff check --no-cache --isolated`. NEVER run ruff inside the run folder (it tries to write .ruff_cache there).
- KNOWN MISMATCH (not harmful so far): console "Seat identity: 6 seats, 1 distinct models". Cause:
  bench/tools/run_simulated_experiment.py:835 builds every seat as model_id="sim", api="sim", so
  reference_runner_v3.py:20165 maps all 6 to "sim@sim". Only consumer of the count: auto_resolve_contested,
  reference_runner_v3.py:5206-5210 (`challenges >= 3` distinct models) -> can NEVER fire in this run.
  A CONTESTED finding can then leave only by a CONFIRM, a tool verdict, or the D2 path (5135-5145: UNCONFIRMED + HIL flag).
  Watch: do CONTESTED findings pile up and block convergence?
