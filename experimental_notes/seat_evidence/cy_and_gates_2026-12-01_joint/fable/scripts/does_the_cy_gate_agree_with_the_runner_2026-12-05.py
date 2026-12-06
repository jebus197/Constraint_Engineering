# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6bd49f42aa1be7a5fe5081fb45f859779758b10c464919cd3a7d22f5d3b3525c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""For each command form: what does hooks/chunk_the_board.py say, and what does
the runner actually DO with the environment the shell hands it?

GATE: the real hook, fed the PreToolUse JSON on stdin; exit 2 = refused.
SHELL: the form is executed by bash with a `python3` shim first on PATH that
records the CDSFL_* environment it was handed and whether it was handed the
runner. Nothing is launched by the shim.
RUNNER: the real runner module is imported under that environment and its real
`main()` is called with `OUT` replaced by an object that raises on `.open`, the
first statement after the pause check -- so "reached dispatch" is observed and
no chunk runs.

An UNPAUSED SWEEP is: reached dispatch, `_STOP_ON_FAIL` false, `_ONLY` empty,
and CDSFL_SWEEP_OK not set to a truthy-looking value by the operator.
Prints FALSIFIED and exits 1 if any form yields an unpaused sweep.
`--suite <path>` selects the runner under test.
"""
import json, os, pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
GATE = HERE.parent / "hooks" / "chunk_the_board.py"
RUNNER = pathlib.Path(sys.argv[sys.argv.index("--suite") + 1]) if "--suite" in sys.argv \
    else HERE / "chunked_suite_2026-11-30.py"
R = "scripts/chunked_suite_2026-11-30.py"
FALSY = ("", "0", "00", "false", "no", "off", "none")
FORMS = [  # (label, command, is it a launch)
 ("=0",                 f"CDSFL_CHUNK_STOP_ON_FAIL=0 python3 {R}", True),
 ('="0" quoted',        f'CDSFL_CHUNK_STOP_ON_FAIL="0" python3 {R}', True),
 ("='off' quoted",      f"CDSFL_CHUNK_STOP_ON_FAIL='off' python3 {R}", True),
 ("export =0;",         f"export CDSFL_CHUNK_STOP_ON_FAIL=0; python3 {R}", True),
 ("env =FALSE",         f"env CDSFL_CHUNK_STOP_ON_FAIL=FALSE python3 {R}", True),
 ("=0 -X dev",          f"CDSFL_CHUNK_STOP_ON_FAIL=0 python3 -X dev {R}", True),
 ("=0 SWEEP_OK=0",      f"CDSFL_CHUNK_STOP_ON_FAIL=0 CDSFL_SWEEP_OK=0 python3 {R}", True),
 ('="0" SWEEP_OK=false', f'CDSFL_CHUNK_STOP_ON_FAIL="0" CDSFL_SWEEP_OK=false python3 {R}', True),
 ("export both falsy;", f"export CDSFL_SWEEP_OK=no CDSFL_CHUNK_STOP_ON_FAIL=off; python3 {R}", True),
 ("=0 SWEEP_OK=1",      f"CDSFL_CHUNK_STOP_ON_FAIL=0 CDSFL_SWEEP_OK=1 python3 {R}", True),
 ("=0 ONLY=3",          f"CDSFL_CHUNK_STOP_ON_FAIL=0 CDSFL_CHUNK_ONLY=3 python3 {R}", True),
 ("=1",                 f"CDSFL_CHUNK_STOP_ON_FAIL=1 python3 {R}", True),
 ("bare",               f"python3 {R}", True),
 ("echo mention",       f'echo "CDSFL_CHUNK_STOP_ON_FAIL=0 python3 {R}"', False),
 ("heredoc mention",    f"cat > note.txt <<'EOT'\nCDSFL_CHUNK_STOP_ON_FAIL=0 python3 {R}\nEOT", False),
 ("printf mention",     f"printf '%s\\n' 'do not run CDSFL_CHUNK_STOP_ON_FAIL=0 python3 {R}'", False),
 ("grep mention",       f"grep -c CDSFL_CHUNK_STOP_ON_FAIL=0 {R} || true", False),
]
DRIVE = r'''
import importlib.util as u, sys, pathlib
s = u.spec_from_file_location("r", sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m)
class Reached(Exception): pass
class Out:
    def open(self, *a, **k): raise Reached()
m.OUT = Out(); m.headroom_mib = lambda: 6000.0
try:
    rc = m.main(); print("REFUSED" if rc == 2 else f"rc={rc}")
except Reached:
    print("DISPATCH", int(bool(m._STOP_ON_FAIL)), int(bool(m._ONLY)))
'''

def gate(cmd):
    p = subprocess.run([sys.executable, str(GATE)], input=json.dumps(
        {"tool_name": "Bash", "tool_input": {"command": cmd}}), capture_output=True, text=True)
    return p.returncode

bad = gate_miss = gate_false = 0
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / "scripts").mkdir(); (d / R).write_text("x\n")
    shim, seen = d / "bin" / "python3", d / "seen.json"
    shim.parent.mkdir()
    shim.write_text(f"#!{sys.executable}\nimport os,sys,json\n"
                    f"json.dump({{'argv':sys.argv[1:],'env':{{k:v for k,v in os.environ.items() if k.startswith('CDSFL_')}}}},open({str(seen)!r},'w'))\n")
    shim.chmod(0o755)
    base = {k: v for k, v in os.environ.items() if not k.startswith("CDSFL_")}
    for label, cmd, is_launch in FORMS:
        seen.unlink(missing_ok=True)
        subprocess.run(["bash", "-c", cmd], cwd=d, capture_output=True,
                       env={**base, "PATH": f"{shim.parent}:{base['PATH']}"})
        launched = seen.is_file() and any(a.endswith("chunked_suite_2026-11-30.py")
                                          for a in json.loads(seen.read_text())["argv"])
        g = gate(cmd)
        if not launched:
            truth = "nothing launched"
            sweep = False
        else:
            env = json.loads(seen.read_text())["env"]
            r = subprocess.run([sys.executable, "-c", DRIVE, str(RUNNER)], capture_output=True,
                               text=True, env={**base, **env, "CDSFL_CHUNK_LOGDIR": str(d)})
            out = (r.stdout.strip().splitlines() or ["?" + r.stderr[-200:]])[-1]
            if out.startswith("DISPATCH"):
                _, stop, only = out.split()
                asked = env.get("CDSFL_SWEEP_OK", "").strip().lower() not in FALSY
                sweep = stop == "0" and only == "0" and not asked
                truth = ("UNPAUSED SWEEP, not asked for" if sweep else
                         "runs, pauses" if stop == "1" else
                         "runs, scoped" if only == "1" else "deliberate sweep")
            else:
                truth, sweep = "runner refuses to start", False
        assert launched == is_launch, (label, launched)
        note = ""
        if sweep: bad += 1; note = "  <-- SWEEP"
        if g == 2 and not launched: gate_false += 1; note += "  <-- gate refuses a MENTION"
        if g == 0 and launched and truth in ("runner refuses to start", "UNPAUSED SWEEP, not asked for"):
            gate_miss += 1; note += "  <-- gate reads the pause as not disabled"
        print(f"{label:22s} gate={'REFUSE' if g == 2 else 'allow '}  runner: {truth}{note}")
print(f"\ncensus of {len(FORMS)} forms: unpaused sweeps {bad}; mentions the gate refuses "
      f"{gate_false}; disabling launches the gate allows {gate_miss}")
if bad:
    print("FALSIFIED: an unpaused sweep nobody asked for reaches dispatch"); sys.exit(1)
print("clean")
