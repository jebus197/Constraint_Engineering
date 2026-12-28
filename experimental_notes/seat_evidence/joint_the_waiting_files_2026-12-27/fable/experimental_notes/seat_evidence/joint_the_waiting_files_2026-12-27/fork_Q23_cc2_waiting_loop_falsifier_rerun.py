# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 21b329998123540be8d40d90782c39af811a6b9ec1a19caa268e9c1294cfb823
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 04e72dd65362d103e7a8840249ee5c8da6263a6569c384103499eb5c3574bdda
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""cc2, 2026-12-27. Plays the REAL `runner_core.dispatch_to_model` waiting loop against stand-in workers.

Cases: a long answer, the panel folder reaching the worker, a worker that dies without answering,
and a worker KILLED half-way through writing its answer (header and part of the body written, then
SIGKILL). Stand-ins replace `dispatch` / `_dispatch_worker` only; the parent's loop is the repository's.
Fork start method so the stand-ins reach the child. Prints FALSIFIED if the loop hangs on a killed writer.
"""
import multiprocessing as mp
import os
import signal
import struct
import sys
import tempfile
import threading
import time
import functools
print = functools.partial(print, flush=True)

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench")]
mp.set_start_method("fork", force=True)

import runner_core as RC                                     # noqa: E402
from experiment_11_orchestrator import ModelConfig, set_panel_cwd, get_panel_cwd   # noqa: E402

MC = ModelConfig(label="StandIn", model_id="stand-in", api="openrouter", role="participant",
                 system_prompt_path=None, timeout=30)


def run_with_deadline(fn, deadline_s):
    box = {}

    def go():
        t0 = time.monotonic()
        try:
            box["ok"] = fn()
        except BaseException as e:                         # noqa: BLE001
            box["err"] = e
        box["s"] = time.monotonic() - t0
    t = threading.Thread(target=go, daemon=True)
    t.start()
    t.join(deadline_s)
    if t.is_alive():
        return ("HUNG", None), None
    return (("ok", box["ok"]) if "ok" in box else ("err", box["err"])), box.get("s")


real_dispatch, real_worker = RC.dispatch, RC._dispatch_worker

RC.dispatch = lambda mc, p, c, enable_tools=True: "A" * 200_000
(kind, val), s = run_with_deadline(lambda: RC.dispatch_to_model(MC, "p", "c", wall_clock_limit=20), 30)
print("long answer:", kind, len(val[0]) if kind == "ok" else val, f"{s:.2f}s")

here = tempfile.mkdtemp(prefix="cc2_panel_")
RC.dispatch = lambda mc, p, c, enable_tools=True: f"cwd-in-worker={get_panel_cwd()}"


def in_a_seat_thread():          # the runner's pool thread sets its own value, as `_PANEL_CWD_FOR_WORKERS` does
    set_panel_cwd(here)
    return RC.dispatch_to_model(MC, "p", "c", wall_clock_limit=20) + (get_panel_cwd(),)
(kind, val), s = run_with_deadline(in_a_seat_thread, 30)
print("panel folder:", kind, val[0] if kind == "ok" else val, "| parent thread:", val[2] if kind == "ok" else "")


def dies(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    os._exit(3)
RC._dispatch_worker = dies
(kind, val), s = run_with_deadline(lambda: RC.dispatch_to_model(MC, "p", "c", wall_clock_limit=20), 30)
print("dies silently:", kind, type(val).__name__, str(val)[:80], f"{s:.2f}s")


def killed_mid_write(model_config, prompt, cdsfl_text, result_queue, *a, **k):
    fd = result_queue._writer.fileno()
    os.write(fd, struct.pack("!i", 10_000_000) + b"x" * 1000)   # header says 10 MB, 1 kB arrives
    os.kill(os.getpid(), signal.SIGKILL)
RC._dispatch_worker = killed_mid_write
(kind, val), s = run_with_deadline(lambda: RC.dispatch_to_model(MC, "p", "c", wall_clock_limit=6), 15)
print("killed mid-write:", kind, (type(val).__name__ + ": " + str(val)[:80]) if kind == "err" else "",
      f"{s:.2f}s" if s else "")
if kind == "HUNG":
    print("FALSIFIED: the waiting loop never returns when its worker is killed while writing "
          "(limit 6 s, waited 15 s)")
RC.dispatch, RC._dispatch_worker = real_dispatch, real_worker
sys.stdout.flush()
os._exit(0)
