# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: aae0021bcf705e7baa387f763fa001bbc54f50c257b6c415b64d8a42e80daaaa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(b): which test files notice the small faults that the 2 proposals' checks on a repair
missed on bench/runner_core.py? Measured WITHOUT pytest (the brief forbids it): each test
file's functions are called directly by call_test_functions.py, in a copy made like B20's.

The faults are the author's own, chosen by the author's own code: `faults()` is executed
from experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py (its text up to
its first top-level statement that runs anything), with the same N=14 and the same spread.
NOTICED means: the file could not be imported, or at least 1 of its tests FAILED. The
harness reports a test needing a fixture it cannot supply as UNRUN, never as a pass, so
a direct call can only under-count what pytest would notice.

    python3 -B <this> COPY OUT.jsonl FIRST LAST
"""
import json, pathlib, re, subprocess, sys, time
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = (REPO / "experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py").read_text()
ns = {}; exec(SRC[: SRC.index("SEV = ")], ns); faults = ns["faults"]
COPY = pathlib.Path(sys.argv[1]).resolve(); OUT = pathlib.Path(sys.argv[2]); first, last = int(sys.argv[3]), int(sys.argv[4])
assert not (COPY / ".git").exists(), "COPY holds a .git: this program overwrites files"
FILES = {   # file -> extra harness args (a leading ! leaves a test out, like --deselect)
    "test_finding_id_structural_validation.py": [], "test_falsifier_fence_truncation.py": [],
    "test_falsifier_described_block_2026-09-09.py": [], "test_descriptions_are_not_silently_cut_2026-08-31.py": [],
    "test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py": [],
    "test_field_envelope_2026-10-04.py": ["!TestTheArchiveIsUnchanged"],
    "test_the_runner_core_lookups_announce_2026-10-29.py": [],
    "test_exp43_fixes.py": [], "test_deepseek_header_adapter.py": [], "test_intake_parser_is_studied_2026-09-10.py": [],
    "test_the_constraint_class_has_a_writer_2026-11-11.py": [], "test_merge_integrity.py": [],
    "test_fix_application_contract.py": [], "test_exp29_integration.py": [],
}
target = COPY / "bench/runner_core.py"; src = target.read_text()
fs = faults(src); n = 14; step = max(1, len(fs) // n); fs = [("EMPTY FILE", "")] + fs[step // 2::step][:n]
print(len(faults(src)), "possible,", len(fs), "tried", flush=True)
try:
    for i, (label, text) in enumerate(fs):
        if not first <= i <= last:
            continue
        target.write_text(text); row = {"i": i, "fault": label, "noticed_by": [], "secs": {}}
        for f, extra in FILES.items():
            t0 = time.time()
            try:
                p = subprocess.run([sys.executable, "-B", str(HERE / "call_test_functions.py"), f"bench/tests/{f}", *extra],
                                   cwd=COPY, capture_output=True, text=True, timeout=120)
                m = re.search(r"'FAIL': (\d+)", p.stdout.strip().splitlines()[-1] if p.stdout.strip() else "")
                hit = p.returncode != 0 or not m or int(m.group(1)) > 0
            except subprocess.TimeoutExpired:
                hit = True
            row["secs"][f] = round(time.time() - t0, 1)
            if hit:
                row["noticed_by"].append(f)
        with OUT.open("a") as o:
            o.write(json.dumps(row) + "\n")
        print(i, label[:50].replace("\n", " "), "->", len(row["noticed_by"]), "files", flush=True)
finally:
    target.write_text(src)
assert target.read_text() == src
