# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0823ba0ff8f7d18787af79a12fdc41aa6a9c0ff9608ce7c8f26e71d290fdc245
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C: `hil_paused_at` in bench/reference_runner_v3.py:run_experiment (my own repair of
the last round, as it was taken). It reads the pause records `<name>_hil_r*.json`. A pause
BETWEEN PHASES of a split (burst) run writes `<name>_hil_phase_<n>.json` and exits 42 as well.

The block is not a function, so its REAL lines are cut out of the runner's own text (from the
comment that opens it to `# Save report`) and executed on a made-up run folder. Nothing is retyped.

usage: python3 -B qc4_...py <runner file>
Prints FALSIFIED iff a run folder that holds a phase pause record is reported as "NO PAUSE".
"""
import json, pathlib, sys, tempfile, textwrap, types
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
start = src.index("    # ★ WHETHER THIS RUN EVER STOPPED FOR A PERSON")
block = textwrap.dedent(src[start:src.index("    # Save report", start)])
writes = [ln.strip() for ln in src.splitlines() if "_hil_" in ln and "logs_dir /" in ln]
print("the runner writes a pause record in", len(writes), "places:")
for w in writes:
    print("   ", w)
out = {}
for kind, name in (("a pause after a round", "played_hil_r01.json"),
                   ("a pause between phases", "played_hil_phase_0.json")):
    logs_dir = pathlib.Path(tempfile.mkdtemp(prefix="qc4_"))
    (logs_dir / name).write_text(json.dumps({"hil_paused_at_round": 1, "hil_clause": "PLANTED",
                                             "hil_paused_at_phase": "phase_0"}))
    space = {"json": json, "logs_dir": logs_dir, "result": {}, "carried_on_at": [2],
             "cfg": types.SimpleNamespace(experiment_name="played", hil_review=True)}
    exec(block, space)
    out[kind] = space["result"]["hil_paused_at"]["reading"]
    print(f"{kind:24s} ({name}): {out[kind][:60]}")
print("FALSIFIED: a run that paused between phases and was carried on closes with a report that "
      "says NO PAUSE and 'NO TEST'" if out["a pause between phases"].startswith("NO PAUSE")
      else "NOT FALSIFIED: a pause between phases is reported")
