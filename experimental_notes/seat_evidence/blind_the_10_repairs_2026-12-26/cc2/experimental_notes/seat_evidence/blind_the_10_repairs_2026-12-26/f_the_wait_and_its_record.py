# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: eb4c8fd8101d425aa006d9cb289a0ec39119dcad7bbf89b093de25f55416770b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question F(a), with a made-up orchestrator: the real `wait_for_the_orchestrator`, in a scratch
run folder whose `orchestrator/run.pid` names this process, as `conduct` writes it.
Cases: a word on the last round (returns at once); a HOLD as the last word with no loop left to
end the run (returns after its limit, i.e. closes against the HOLD); a HOLD followed by GO ON;
and a record with 1 damaged line, as a writer killed mid-row leaves it. Prints FALSIFIED if the
damaged record raises out of the wait: the call site in run_experiment is not guarded, so the
close (and the report) would be lost, on every leg that is carried on."""
import os, sys, json, time, tempfile, pathlib
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as rr
said = []
rr._log = lambda m: said.append(m)
def folder_with(lines):
    f = pathlib.Path(tempfile.mkdtemp(prefix="cc2_orch_"))
    (f / "orchestrator").mkdir()
    (f / "orchestrator" / "run.pid").write_text(f"{os.getpid()} Sat Dec 26 17:00:00 2026")
    (f / "orchestrator" / "decisions.jsonl").write_text("".join(l + "\n" for l in lines))
    return f
row = lambda turn, happened, decision: json.dumps({"turn": turn, "happened": happened, "decision": decision})
cases = {
    "a word on round 5": [row(1, "New: round_05.json.", "GO ON")],
    "HOLD last, nobody ends the run": [row(1, "New: round_05.json.", "HOLD")],
    "HOLD then GO ON": [row(1, "New: round_05.json.", "HOLD"), row(2, "The run has been carried on", "GO ON")],
    "1 damaged line": [row(1, "New: round_04.json.", "GO ON")[:30] + row(2, "New: round_05.json.", "GO ON")],
}
crashed = False
for name, lines in cases.items():
    said.clear(); t0 = time.monotonic()
    try:
        rr.wait_for_the_orchestrator(folder_with(lines), 5, at_most_s=1.0, look_s=0.1)
        out = "returned"
    except Exception as exc:
        out = f"RAISED {type(exc).__name__}: {str(exc)[:60]}"; crashed |= name == "1 damaged line"
    print(f"{name}: {out} after {time.monotonic() - t0:.1f} s; last log: {said[-1][:90] if said else '-'}")
if crashed:
    print("FALSIFIED: a damaged record of the orchestrator raises out of the wait and loses the close")
