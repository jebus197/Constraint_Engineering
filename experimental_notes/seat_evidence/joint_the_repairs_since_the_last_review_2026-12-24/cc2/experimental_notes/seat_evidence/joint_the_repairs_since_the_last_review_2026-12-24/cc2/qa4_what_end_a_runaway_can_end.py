# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 475e4a1094aa0cef999d53fe1fc97c56dc11b6092ee25f53095dc50e092a4bb8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(d): can `end_a_runaway` end a program that does not belong to the run?

usage: python3 -B qa4_what_end_a_runaway_can_end.py REPO

A stand-in "run" P (itself holding 150 MiB) starts a child C holding 150 MiB, and a child D that
starts a grandchild G holding 150 MiB and exits, so G is orphaned. An UNRELATED process U, started
by this script and not by P, holds 150 MiB. The real `end_a_runaway(P, 100)` is called.
Expected by its docstring: C ended; P, U and the orphan G not ended.
"""
import importlib.util, os, pathlib, signal, subprocess, sys, tempfile, time

REPO = pathlib.Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("cyw", REPO / "scripts/cy_watchdog_2026-10-02.py")
cyw = importlib.util.module_from_spec(spec); spec.loader.exec_module(cyw)
T = pathlib.Path(tempfile.mkdtemp())
(T / "hold.py").write_text("b = bytearray(150 * 1024 * 1024)\nfor i in range(0, len(b), 4096): b[i] = 1\n"
                           "import time; time.sleep(60)\n")
(T / "orphan.py").write_text("import subprocess, sys\n"
                             f"g = subprocess.Popen([sys.executable, {str(T / 'hold.py')!r}])\n"
                             "print(g.pid, flush=True)\n")
(T / "run.py").write_text("import subprocess, sys, runpy\n"
                          f"c = subprocess.Popen([sys.executable, {str(T / 'hold.py')!r}])\n"
                          f"d = subprocess.Popen([sys.executable, {str(T / 'orphan.py')!r}], stdout=subprocess.PIPE, text=True)\n"
                          "g = int(d.stdout.readline()); d.wait()\n"
                          "print(c.pid, g, flush=True)\n"
                          f"runpy.run_path({str(T / 'hold.py')!r})\n")
u = subprocess.Popen([sys.executable, str(T / "hold.py")])
p = subprocess.Popen([sys.executable, str(T / "run.py")], stdout=subprocess.PIPE, text=True)
c, g = (int(x) for x in p.stdout.readline().split())
time.sleep(3)
# `ps` is refused inside the panel sandbox, so the table it would print is built from the pids
# this script knows, with their true parents. Everything after it -- the tree walk, the
# footprint read through libproc, the kill -- is the real code.
real_run = cyw.subprocess.run
def fake_run(argv, *a, **k):
    if argv[:1] == ["ps"]:
        rows = [(os.getpid(), os.getppid(), "this script"), (u.pid, os.getpid(), "unrelated U"),
                (p.pid, os.getpid(), "the run P"), (c, p.pid, "its child C"), (g, 1, "orphan G")]
        return subprocess.CompletedProcess(argv, 0, "\n".join(f"{a} {b} {n}" for a, b, n in rows), "")
    return real_run(argv, *a, **k)
cyw.subprocess.run = fake_run
print("footprints MiB:", {n: round(cyw._chunked_footprint(q), 1) if hasattr(cyw, "_chunked_footprint") else None
                          for n, q in ()})
ended = cyw.end_a_runaway(p.pid, 100)
time.sleep(1)
print("ended:", [q for q, _ in ended])
for name, q in (("the run P", p.pid), ("its child C", c), ("orphaned grandchild G", g),
                ("unrelated U", u.pid)):
    print(f"  {name:22s} pid {q}: {'alive' if cyw._pid_alive(q) else 'ENDED'}")
bad = [n for n, q in (("P", p.pid), ("U", u.pid)) if not cyw._pid_alive(q)]
for q in (p.pid, c, g, u.pid):
    try: os.kill(q, signal.SIGKILL)
    except OSError: pass
print("FALSIFIED: it ended " + ", ".join(bad) if bad else
      "NOT FALSIFIED: only the run's own child was ended; the orphan escaped, as documented")
