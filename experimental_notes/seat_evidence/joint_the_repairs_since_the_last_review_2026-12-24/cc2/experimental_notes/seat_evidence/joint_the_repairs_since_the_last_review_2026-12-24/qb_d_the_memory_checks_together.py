# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 52b4a07c00b6bb9e005a2a10083d47925724a7d296223615edbcc231fbd11559
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(d): would the 2 proposals' checks on a repair of bench/dm/_memory.py, run as 1 command,
notice more of the author's small faults than either alone? Measured WITHOUT pytest, by
call_test_functions.py, in a copy made like B20's; the faults are the author's own
(small_faults.py's `faults()`, N=14, the same spread). See qb_b_which_runner_core_tests_notice.py.

    python3 -B <this> COPY OUT.jsonl
"""
import json, pathlib, re, subprocess, sys, time
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = (REPO / "experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py").read_text()
ns = {}; exec(SRC[: SRC.index("SEV = ")], ns); faults = ns["faults"]
COPY = pathlib.Path(sys.argv[1]).resolve(); OUT = pathlib.Path(sys.argv[2])
assert not (COPY / ".git").exists(), "COPY holds a .git: this program overwrites files"
PARTS = {   # the parts of the 2 commands; a bare substring selects, a leading ! leaves out
    "cc2:TestImmuneMemory": ["test_dynamic_management.py", "TestImmuneMemory."],
    "both:consumption": ["test_immune_memory_consumption.py"],
    "cc2:TestItActuallyDetects": ["test_drift_detector_is_wired_2026-09-17.py", "TestItActuallyDetects."],
    "fable:evaluation": ["test_immune_memory_evaluation.py", "!TestCounterfactual"],
}
target = COPY / "bench/dm/_memory.py"; src = target.read_text()
fs = faults(src); n = 14; step = max(1, len(fs) // n); fs = [("UNCHANGED", src), ("EMPTY FILE", "")] + fs[step // 2::step][:n]
print(len(faults(src)), "possible,", len(fs) - 1, "tried, and the unchanged file first", flush=True)
try:
    for i, (label, text) in enumerate(fs):
        target.write_text(text); row = {"i": i, "fault": label, "noticed_by": [], "secs": {}, "tally": {}}
        for part, (f, *extra) in PARTS.items():
            t0 = time.time()
            try:
                p = subprocess.run([sys.executable, "-B", str(HERE / "call_test_functions.py"), f"bench/tests/{f}", *extra],
                                   cwd=COPY, capture_output=True, text=True, timeout=120)
                last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
                m = re.search(r"'FAIL': (\d+)", last); row["tally"][part] = last[last.find("{"):]
                hit = p.returncode != 0 or not m or int(m.group(1)) > 0
            except subprocess.TimeoutExpired:
                hit = True
            row["secs"][part] = round(time.time() - t0, 1)
            if hit:
                row["noticed_by"].append(part)
        with OUT.open("a") as o:
            o.write(json.dumps(row) + "\n")
        print(i, label[:40].replace("\n", " "), "->", row["noticed_by"], flush=True)
finally:
    target.write_text(src)
assert target.read_text() == src
