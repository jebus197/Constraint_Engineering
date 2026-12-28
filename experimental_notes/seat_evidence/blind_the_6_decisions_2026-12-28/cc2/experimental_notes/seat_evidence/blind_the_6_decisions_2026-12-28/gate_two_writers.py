# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: af1314c915ba9cefc3262d0d7950570b23ea1348e95d5320928e7b8d9b5f01c1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2: 2 processes stop in a tight loop as 2 sessions on 1 scratch state file (never his live
one). Back-to-back stops are the adversarial case; real Stop events are seconds apart."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
if len(sys.argv) == 3:                                   # child
    spec = importlib.util.spec_from_file_location("g", pathlib.Path(__file__).resolve().parents[3] / "hooks/cy_monitor_gate.py")
    g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    assert g.state_path() == pathlib.Path(os.environ["CDSFL_CY_STATE"])
    for i in range(int(sys.argv[2])):
        g.decide({"session_id": sys.argv[1]}, [], [], ["4242"])
    sys.exit(0)
d = pathlib.Path(tempfile.mkdtemp(prefix="cc2_race_")); env = dict(os.environ, CDSFL_CY_STATE=str(d / "s.json"), CDSFL_CY_NO_PGREP="1")
N = 150
ps = [subprocess.Popen([sys.executable, "-B", __file__, s, str(N)], env=env) for s in ("A", "B")]
[p.wait() for p in ps]
book = json.loads((d / "s.json").read_text())["by_session"]
print({s: r.get("total") for s, r in book.items()}, f"of {N} each; (an entry named '' is made by the 1st stop on an empty file, and is no trace of a race)")
