# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f003807b45fc4b707a26613e8770d4f606e8ffa52b78d2a54c2c5d38ab707ce4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Stand-in workers for cc2_Q2_closing_the_write_end.py. Importable by a spawned child, so the
REAL `runner_core.dispatch_to_model` can be played under fork, spawn and forkserver. None of these
calls `dispatch`; nothing is asked of any model."""
import os, signal, struct, time

BIG = 20_000_000


def slow_and_long(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    time.sleep(3)
    result_queue.put(("ok", "A" * BIG))


def answers_at_the_limit(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    time.sleep(5.7)                      # limit is 6 s: the answer is still being written when it passes
    result_queue.put(("ok", "B" * BIG))


def dies(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    os._exit(3)


def killed_mid_write(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    fd = result_queue._writer.fileno()
    os.write(fd, struct.pack("!i", 10_000_000) + b"x" * 1000)
    os.kill(os.getpid(), signal.SIGKILL)


def never_answers(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    time.sleep(60)


def sibling(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    time.sleep(8)
    result_queue.put(("ok", "sibling"))
