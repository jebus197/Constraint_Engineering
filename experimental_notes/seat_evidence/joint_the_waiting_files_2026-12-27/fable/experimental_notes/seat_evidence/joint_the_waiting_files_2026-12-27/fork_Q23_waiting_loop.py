# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: addc6f3de6225b2c9c0a1becbc1088a862c4a16e45a500dcc8ffe961eac04993
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23, question Q2. Can closing the parent's own write end of the answer queue LOSE A
GOOD ANSWER? Plays the REAL waiting loop of `runner_core.dispatch_to_model` against stand-in workers
(fork_Q23_workers.py), under each start method given on the command line (fork, spawn, forkserver).
The real code names no start method, so it uses the platform's default, printed below.
`--keep-the-end` is the control: the parent keeps its write end, as before the repair of 2026-12-27.
Prints FALSIFIED and exits 1 iff a good answer is lost or a call outlives its deadline."""
import functools, multiprocessing as mp, os, sys, threading, time
print = functools.partial(print, flush=True)
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench"), HERE]


def main():
    import fork_Q23_workers as W
    import runner_core as RC
    from experiment_11_orchestrator import ModelConfig
    MC = ModelConfig(label="StandIn", model_id="stand-in", api="openrouter", role="participant",
                     system_prompt_path=None, timeout=30)
    keep = "--keep-the-end" in sys.argv
    methods = [m for m in sys.argv[1:] if not m.startswith("--")] or ["fork", "spawn", "forkserver"]
    print("default start method here:", mp.get_start_method(allow_none=False), "| python", sys.version.split()[0],
          "| control: the parent KEEPS its write end" if keep else "")
    if keep:
        real_queue = mp.Queue
        def kept(*a, **k):
            q = real_queue(*a, **k)
            q._writer.close = lambda: None       # the repair's close does nothing: the state before it
            return q
        mp.Queue = kept

    def play(worker, prompt="0", limit=20.0, deadline=40.0):
        RC._dispatch_worker = worker
        box = {}
        def go():
            t0 = time.monotonic()
            try:
                box["ok"] = RC.dispatch_to_model(MC, prompt, "c", wall_clock_limit=limit)
            except BaseException as e:                         # noqa: BLE001
                box["err"] = e
            box["s"] = time.monotonic() - t0
        t = threading.Thread(target=go, daemon=True); t.start(); t.join(deadline)
        if t.is_alive():
            return "HUNG", None, deadline
        if "ok" in box:
            return "answer", box["ok"][0], box["s"]
        return type(box["err"]).__name__, str(box["err"]), box["s"]

    # (worker, prompt, limit, deadline, what a sound loop returns)
    CASES = [
        (W.big, "0", 60, 90, ("answer", 50_000_000)),
        (W.exits_right_after_put, "0", 20, 40, ("answer", 300_000)),
        (W.killed_after_a_complete_long_answer, "0", 20, 40, ("answer", 300_000)),
        (W.killed_after_a_complete_short_answer, "0", 20, 40, ("answer", 1_000)),
        (W.answers_just_before_the_limit, "3.2", 4, 20, ("answer", 200_000)),
        (W.answers_just_before_the_limit, "6", 4, 20, ("TimeoutError", None)),
        (W.two_halves_with_a_pause, "3", 20, 40, ("answer", 400_000)),
        (W.two_halves_with_a_pause, "5", 3, 40, ("answer", 400_000)),
        (W.an_error_answer, "0", 20, 40, ("ValueError", None)),
        (W.dies_silently, "0", 20, 40, ("RuntimeError", None)),
        (W.killed_mid_write, "0", 6, 15, ("RuntimeError", None)),
        (W.killed_mid_write_with_a_child_of_its_own, "12", 6, 15, ("RuntimeError", None)),
        (W.killed_mid_write_with_an_os_system_child, "12", 6, 20, ("RuntimeError", None)),
        (W.closes_its_end_and_lives, "12", 8, 30, ("TimeoutError", None)),
    ]
    only = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--only=')]
    if only:                                  # --only=<part of a worker's name>
        CASES = [c for c in CASES if any(o in c[0].__name__ for o in only)]
    bad = []
    for method in methods:
        mp.set_start_method(method, force=True)
        good = 0
        for worker, prompt, limit, deadline, (want, size) in CASES:
            kind, val, s = play(worker, prompt, limit, deadline)
            got = (kind, len(val) if kind == "answer" else None)
            sound = got == (want, size)
            good += sound
            shown = f"{len(val):,} characters" if kind == "answer" else (val or "")[:95]
            print(f"  {method:10} {worker.__name__:42} prompt {prompt:>3} limit {limit:>2}s -> {kind}: {shown} [{s:.2f}s]"
                  f"{'' if sound else '   <-- NOT WHAT A SOUND LOOP RETURNS (' + want + ')'}")
            if not sound:
                bad.append((method, worker.__name__, kind))
        print(f"  {method}: {good} of {len(CASES)} as a sound loop returns")
    lost = [b for b in bad if b[1] in ("big", "exits_right_after_put", "killed_after_a_complete_long_answer",
                                        "killed_after_a_complete_short_answer", "answers_just_before_the_limit",
                                        "two_halves_with_a_pause")]
    hung = [b for b in bad if b[2] == "HUNG"]
    if lost:
        print("FALSIFIED: a good answer is lost:", lost)
    if hung:
        print("FALSIFIED: a call outlived its deadline:", hung)
    sys.stdout.flush()
    os._exit(1 if (lost or hung) else 0)


if __name__ == "__main__":
    main()
