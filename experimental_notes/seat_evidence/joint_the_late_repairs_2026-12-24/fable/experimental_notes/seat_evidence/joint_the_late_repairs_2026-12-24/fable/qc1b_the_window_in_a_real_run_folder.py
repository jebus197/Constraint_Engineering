# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 56a2c4a62a2f2eef0d9b9d0e637d4dc40f334f693427ed574f1ee258e64600e8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""How long the watch's first write (ended, no verdict) stands in a REAL archived run folder.
usage: python3 -B qc1b_...py <REPO> <archived run folder> [times]
The folder is copied to a temporary place; the real watchdog is started on an ended process.
"""
import json, pathlib, shutil, statistics, subprocess, sys, tempfile, time
REPO, SRC = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
TIMES = int(sys.argv[3]) if len(sys.argv) > 3 else 5
WATCH = REPO / "scripts/cy_watchdog_2026-10-02.py"
stood, missed, verdicts = [], 0, set()
for _ in range(TIMES):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="qc1b_")) / "run"
    shutil.copytree(SRC, tmp)
    (tmp / "cy_pulse.json").unlink(missing_ok=True)
    (tmp / "console.log").touch()
    dead = subprocess.Popen([sys.executable, "-c", "pass"]); dead.wait()
    watch = subprocess.Popen([sys.executable, "-B", str(WATCH), "--log", str(tmp / "console.log"),
                              "--pid", str(dead.pid), "--outcome-dir", str(tmp), "--interval", "1"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    first_at = second_at = None
    until = time.monotonic() + 30
    while time.monotonic() < until and second_at is None:
        try:
            p = json.loads((tmp / "cy_pulse.json").read_text())
        except (OSError, ValueError):
            continue
        if p.get("ended") and not p.get("verdict") and first_at is None:
            first_at = time.monotonic()
        if p.get("ended") and p.get("verdict"):
            second_at = time.monotonic(); verdicts.add(p["verdict"])
    watch.wait(timeout=30)
    if first_at is None:
        missed += 1
    else:
        stood.append(1000 * (second_at - first_at))
    shutil.rmtree(tmp.parent, ignore_errors=True)
print(f"folder: {SRC.name}, {sum(1 for _ in SRC.iterdir())} files; the watch's last word: {sorted(verdicts)}")
print(f"write 1 caught {len(stood)} of {TIMES} times; it stood (ms): {[round(s, 2) for s in stood]}")
if stood:
    m = statistics.median(stood)
    print(f"median {m:.2f} ms, longest {max(stood):.2f} ms; the actuator looks once a second, so the "
          f"chance that its look falls between the 2 writes is about {m / 1000:.5f} (median) "
          f"to {max(stood) / 1000:.5f} (longest) for each end of a run")
