# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cfd2ca065386beea1037287f0bfd688d06bd66a14b5d489c19ad458c881ddd6c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: cc2's finding 3 run again. 2 processes, 1 session each, 150 stops back to back on 1 state file of
their own: what count is left for each? Once with the gate as it stands (written whole) and once with a copy
that writes the state the old way (`write_text`, which empties the file first). Never the live state.
Run: python3 -B <this file>"""
import json, os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
src = (REPO / "hooks" / "cy_monitor_gate.py").read_text(encoding="utf-8")
WHOLE = """        part = sp.with_name(f".{sp.name}.{os.getpid()}.part")
        part.write_text(json.dumps(st), encoding="utf-8")
        os.replace(part, sp)
"""
assert src.count(WHOLE) == 1
CHILD = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("g", sys.argv[1]); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
for i in range(150):
    g.decide({"session_id": sys.argv[2]}, [], [], ["pid:" + sys.argv[2] + str(i)])
"""
for name, text in (("written whole (as it stands)", src),
                   ("the old way (write_text)", src.replace(WHOLE, '        sp.write_text(json.dumps(st), encoding="utf-8")\n'))):
    left = []
    for trial in range(3):
        own = pathlib.Path(tempfile.mkdtemp(prefix="fable_two_"))
        gate = own / "gate.py"
        gate.write_text(text.replace("pathlib.Path.home()", f"pathlib.Path({str(own)!r})"), encoding="utf-8")
        env = dict(os.environ, CDSFL_CY_STATE=str(own / "state.json"), CDSFL_CY_NO_PGREP="1", CDSFL_CY_PARKED=str(own / "P"))
        procs = [subprocess.Popen([sys.executable, "-B", "-c", CHILD, str(gate), s], env=env) for s in ("A", "B")]
        [p.wait() for p in procs]
        book = json.loads((own / "state.json").read_text()).get("by_session", {})
        left.append(tuple(book.get(s, {}).get("total", 0) for s in ("A", "B")))
    print(f"{name}: counts left for A and B after 150 stops each, 3 trials: {left}")
