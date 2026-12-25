# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 16ec742d81ebe44679d4d9b1cf483cce27555f717dd3f05249e7c6e479322da3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C, the HOLD in bench/tools/cy_actuator_2026-11-03.py:classify.

The HOLD fires on `pulse["verdict"]`. The watch (scripts/cy_watchdog_2026-10-02.py:main) writes
the pulse TWICE when it sees the run end: first inside its loop with ended=True and NO verdict,
then, after `read_outcome`, with the verdict. The actuator's `settled_pulse` returns the first
pulse it reads that says `ended`. Read between the 2 writes, a halted run is classified from a
pulse without a verdict.

Part 1 (deterministic, the real `classify`): the pulse of write 1, for a halted run.
Part 2 (measured, the real watchdog as a process): how long write 1 stands before write 2.

usage: python3 -B qc1_...py <REPO> [<actuator file>]     prints FALSIFIED iff the first write
of a halted run is classified DONE with the words "its watch agrees".
"""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, time

REPO = pathlib.Path(sys.argv[1]).resolve()
ACT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "bench/tools/cy_actuator_2026-11-03.py"
WATCH = REPO / "scripts/cy_watchdog_2026-10-02.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = load(ACT, "act")
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qc1_"))
(tmp / "console.log").write_text("round 0\n")
(tmp / "completion_signal.json").write_text(json.dumps(
    {"status": "INCOMPLETE", "reason": "HALTED_IRREDUCIBLE_QUEUE_ALARM: 3 > 2"}))
dead = subprocess.Popen([sys.executable, "-c", "pass"]); dead.wait()

# the real watch, on a process that has ended, looking once a second
watch = subprocess.Popen([sys.executable, "-B", str(WATCH), "--log", str(tmp / "console.log"),
                          "--pid", str(dead.pid), "--outcome-dir", str(tmp), "--interval", "1"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
pulse_file = tmp / "cy_pulse.json"
seen_first, first_at, second_at, first = None, None, None, None
until = time.monotonic() + 30
while time.monotonic() < until and second_at is None:
    try:
        p = json.loads(pulse_file.read_text())
    except (OSError, ValueError):
        continue
    if p.get("ended") and not p.get("verdict") and first_at is None:
        first_at, first = time.monotonic(), p
    if p.get("ended") and p.get("verdict"):
        second_at, last = time.monotonic(), p
watch.wait(timeout=30)

print("the watch's last pulse      :", {k: last.get(k) for k in ("ended", "verdict", "detail")})
if first is None:
    print("write 1 was not caught by this reader in this run; part 1 uses the pulse the loop writes")
    first = {**last, "verdict": None, "detail": ""}
else:
    print(f"write 1 stood for            : {1000 * (second_at - first_at):.2f} ms before write 2")
print("the pulse of write 1         :", {k: first.get(k) for k in ("ended", "verdict", "detail")})
for name, pulse in (("write 1 (ended, no verdict)", first), ("write 2 (the last word)", last)):
    row = A.classify(0, pulse)
    print(f"{name:28s} -> {row['decision']}: {row['reason'][:110]}")
row = A.classify(0, first)
if row["decision"] == "DONE" and "agrees" in row["reason"]:
    print("FALSIFIED: read between the watch's 2 writes, a run the alarm halted is recorded as "
          "DONE, 'the run completed and its watch agrees'")
else:
    print("NOT FALSIFIED: the first write of a halted run is not recorded as DONE and agreed")
