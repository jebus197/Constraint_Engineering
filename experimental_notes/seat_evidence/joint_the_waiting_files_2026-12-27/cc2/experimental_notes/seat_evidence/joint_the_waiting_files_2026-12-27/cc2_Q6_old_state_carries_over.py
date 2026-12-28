# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 414ce467f0ae3187ee247a93ee2b3ac224fbad14b17715d57c6e66690ba6c933
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q6, seat cc2: P-pass on my repair of `spend()`. A state file in the OLD 1-slot format (as the live
~/.claude/hooks/.cy_monitor_gate_state.json holds today) must carry its count over: n=59 for the same key
gives 60 and then 61 (the budget binds), and another session starts at 1 without touching it."""
import importlib.util, json, os, pathlib, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
d = pathlib.Path(tempfile.mkdtemp(prefix="cc2_q6m_"))
os.environ["CDSFL_CY_STATE"] = str(d / "state.json")
(d / "state.json").write_text(json.dumps({"key": "s|e0", "sess": "s", "n": 59, "total": 100, "act": ["pid:1"], "epoch": 0}))
spec = importlib.util.spec_from_file_location("g", REPO / "hooks/cy_monitor_gate.py")
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
got = [g.spend("s|e0"), g.spend("s|e0"), g.spend("t|e0"), g.spend("s|e0")]
st = json.loads((d / "state.json").read_text())
print("spend s, s, t, s ->", got, "| totals", {k: v["total"] for k, v in st["sessions"].items()}, "| act kept:", st.get("act"))
assert got == [60, 61, 1, 62] and st["sessions"]["s"]["total"] == 103 and st.get("act") == ["pid:1"], "FALSIFIED"
print("HOLDS: the old count carries over, and a 2nd session does not reset it")
