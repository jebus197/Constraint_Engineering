# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 83083f35ad8de41339a6e97f8148afdc03cbe2457483a221c4763ddfe8f06f06
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does `CDSFL_CHUNK_START=auto` skip files that never ran when the resuming
run uses a different CDSFL_CHUNK from the run that paused?

The fail log's rows carry a chunk INDEX. An index names files only together
with the chunk size it was counted at. The runner's own peak advice ("use
CDSFL_CHUNK=<n> instead") and its low-headroom refusal ("lower CDSFL_CHUNK")
both tell the operator to change the size between runs.

PRODUCER: the real runner module, imported at CDSFL_CHUNK=6, writes the run
marker through its own `faillog()`; 1 row is appended in the writer's format
(`f"chunk {idx:3d}  {line}"`, chunked_suite line 819 -- retyped here, the only
retyped part). CONSUMER: a 2nd process imports the real runner at CDSFL_CHUNK=12
with CDSFL_CHUNK_START=auto and reports the START it resolved.

Prints FALSIFIED and exits 1 if the resumed run would begin AFTER the first
file whose outcome is not a known pass. Exits 0 otherwise.
"""
import os, subprocess, sys, tempfile, pathlib
HERE = pathlib.Path(__file__).resolve().parent
RUNNER = HERE / "chunked_suite_2026-11-30.py"
LOAD = ("import importlib.util as u,sys;s=u.spec_from_file_location('r',sys.argv[1]);"
        "m=u.module_from_spec(s);s.loader.exec_module(m);")

def run(code, **env):
    e = {**os.environ, **{k: str(v) for k, v in env.items()}}
    e.pop("CDSFL_CHUNK_FILES", None)
    r = subprocess.run([sys.executable, "-c", LOAD + code, str(RUNNER)],
                       capture_output=True, text=True, env=e)
    if r.returncode:
        sys.exit("harness error, not a verdict:\n" + r.stderr)
    return r.stdout.strip()

bad = []
for old, new, failed_chunk in ((6, 12, 9), (12, 9, 9), (12, 12, 9), (4, 12, 2)):
    with tempfile.TemporaryDirectory() as d:
        run(f"f=m.faillog();f.write('chunk {failed_chunk:3d}  FAILED bench/tests/test_x.py::test_y - boom\\n');f.flush()",
            CDSFL_CHUNK=old, CDSFL_CHUNK_START=1, CDSFL_CHUNK_LOGDIR=d)
        start = int(run("print(m.START)", CDSFL_CHUNK=new, CDSFL_CHUNK_START="auto",
                        CDSFL_CHUNK_LOGDIR=d))
    first_unverified = old * (failed_chunk - 1)      # 0-based file index
    first_run = new * (start - 1)
    skipped = max(0, first_run - first_unverified)
    print(f"paused at chunk {failed_chunk} of size {old}; resumed at size {new}: "
          f"START={start}, first file run {first_run}, first unverified file "
          f"{first_unverified}, files skipped {skipped}")
    if skipped:
        bad.append((old, new, skipped))
if bad:
    print(f"FALSIFIED: a resume skipped files that never passed: {bad}")
    sys.exit(1)
print("clean")
