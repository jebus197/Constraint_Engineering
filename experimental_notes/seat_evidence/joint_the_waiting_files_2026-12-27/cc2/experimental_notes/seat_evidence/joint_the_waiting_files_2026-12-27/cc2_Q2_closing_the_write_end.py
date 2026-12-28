# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 923119385eb941f1137132a7dc29d2f8ddc0b4586c17ef3f599df15b2d6e95b7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q2, seat cc2: can closing the parent's write end (bench/runner_core.py, dispatch_to_model) lose a good
answer, on any start method, with a slow or a very long one?

Plays the REAL `dispatch_to_model` under fork, spawn (macOS default, the one his runs use: no
set_start_method anywhere in runner_core, the runner or the orchestrator) and forkserver. Only
`_dispatch_worker` is replaced, by importable stand-ins (cc2_Q2_standins.py), so nothing is dispatched.
Prints FALSIFIED if a good answer is lost or a case hangs past its deadline.
"""
import functools, multiprocessing as mp, os, sys, threading, time
print = functools.partial(print, flush=True)
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [HERE, REPO, os.path.join(REPO, "bench")]


def run_with_deadline(fn, deadline_s):
    box = {}
    def go():
        t0 = time.monotonic()
        try:
            box["ok"] = fn()
        except BaseException as e:                     # noqa: BLE001
            box["err"] = e
        box["s"] = time.monotonic() - t0
    t = threading.Thread(target=go, daemon=True); t.start(); t.join(deadline_s)
    if t.is_alive():
        return "HUNG", None, None
    return ("ok", box["ok"], box["s"]) if "ok" in box else ("err", box["err"], box["s"])


def main(method):
    mp.set_start_method(method, force=True)
    import runner_core as RC
    import cc2_Q2_standins as S
    from experiment_11_orchestrator import ModelConfig
    MC = ModelConfig(label="StandIn", model_id="stand-in", api="openrouter", role="participant",
                     system_prompt_path=None, timeout=30)
    bad = []
    def case(name, worker, limit, deadline, want):
        RC._dispatch_worker = worker
        kind, val, s = run_with_deadline(lambda: RC.dispatch_to_model(MC, "p", "c", wall_clock_limit=limit), deadline)
        shown = (f"{len(val[0]):,} chars" if kind == "ok" else
                 f"{type(val).__name__}: {str(val)[:70]}" if kind == "err" else "")
        print(f"  [{method}] {name}: {kind} {shown} {'' if s is None else f'{s:.2f}s'}")
        if kind != want or (want == "ok" and len(val[0]) != S.BIG):
            bad.append(name)
    case("slow (3 s) and long (20,000,000 chars)", S.slow_and_long, 30, 60, "ok")
    case("long answer still being written when the 6 s limit passes", S.answers_at_the_limit, 6, 60, "ok")
    case("dies without an answer", S.dies, 20, 30, "err")
    case("killed while writing", S.killed_mid_write, 6, 20, "err")
    case("never answers (limit 3 s)", S.never_answers, 3, 20, "err")
    return bad


if __name__ == "__main__":
    lost = {}
    for m in ("spawn", "forkserver", "fork"):
        lost[m] = main(m)
    if any(lost.values()):
        print("FALSIFIED:", {m: v for m, v in lost.items() if v})
    else:
        print("NOT FALSIFIED: no good answer lost and no hang, under spawn, forkserver and fork")
    os._exit(0)
