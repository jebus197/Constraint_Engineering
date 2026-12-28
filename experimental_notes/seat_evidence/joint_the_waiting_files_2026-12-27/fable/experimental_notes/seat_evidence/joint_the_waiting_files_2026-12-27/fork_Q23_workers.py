# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e898f6fae666f576b241dc3eabe8259cfdd826a51f70d94b7ce647e41321439f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Stand-in dispatch workers for fork_Q23_waiting_loop.py. Module-level, so that the start methods
spawn and forkserver can hand them to the child by name. Each takes the arguments of the real
`runner_core._dispatch_worker`. Nothing is asked of any model."""
import os, pickle, signal, struct, subprocess, time


def _whole(result_queue, payload):
    """The complete message, written by this process itself and not by the queue's helper thread:
    when this returns, every byte has left this process."""
    result_queue._writer.send_bytes(pickle.dumps(payload))


def big(mc, prompt, cdsfl, result_queue, *a):
    result_queue.put(("ok", "A" * 50_000_000))


def exits_right_after_put(mc, prompt, cdsfl, result_queue, *a):
    result_queue.put(("ok", "B" * 300_000))


def killed_after_a_complete_long_answer(mc, prompt, cdsfl, result_queue, *a):
    _whole(result_queue, ("ok", "C" * 300_000))
    os.kill(os.getpid(), signal.SIGKILL)


def killed_after_a_complete_short_answer(mc, prompt, cdsfl, result_queue, *a):
    _whole(result_queue, ("ok", "D" * 1_000))
    os.kill(os.getpid(), signal.SIGKILL)


def answers_just_before_the_limit(mc, prompt, cdsfl, result_queue, *a):
    time.sleep(float(prompt))
    result_queue.put(("ok", "E" * 200_000))


def two_halves_with_a_pause(mc, prompt, cdsfl, result_queue, *a):
    body = pickle.dumps(("ok", "F" * 400_000))
    fd = result_queue._writer.fileno()
    half = len(body) // 2
    data = struct.pack("!i", len(body)) + body[:half]
    while data:
        data = data[os.write(fd, data):]
    time.sleep(float(prompt))
    data = body[half:]
    while data:
        data = data[os.write(fd, data):]


def dies_silently(mc, prompt, cdsfl, result_queue, *a):
    os._exit(3)


def killed_mid_write(mc, prompt, cdsfl, result_queue, *a):
    os.write(result_queue._writer.fileno(), struct.pack("!i", 10_000_000) + b"x" * 1000)
    os.kill(os.getpid(), signal.SIGKILL)


def closes_its_end_and_lives(mc, prompt, cdsfl, result_queue, *a):
    result_queue._writer.close()
    time.sleep(float(prompt))


def an_error_answer(mc, prompt, cdsfl, result_queue, *a):
    result_queue.put(("error", ValueError("the stand-in's own error")))


def killed_mid_write_with_a_child_of_its_own(mc, prompt, cdsfl, result_queue, *a):
    """As a real worker has: a child program started through subprocess (the Claude program, a
    falsifier's interpreter). subprocess closes the inherited ends, so the child must not hold ours."""
    subprocess.Popen(["sleep", prompt])
    os.write(result_queue._writer.fileno(), struct.pack("!i", 10_000_000) + b"x" * 1000)
    os.kill(os.getpid(), signal.SIGKILL)


def killed_mid_write_with_an_os_system_child(mc, prompt, cdsfl, result_queue, *a):
    """A child started through os.system inherits every end that is inheritable."""
    os.system("sleep %s &" % prompt)
    os.write(result_queue._writer.fileno(), struct.pack("!i", 10_000_000) + b"x" * 1000)
    os.kill(os.getpid(), signal.SIGKILL)
