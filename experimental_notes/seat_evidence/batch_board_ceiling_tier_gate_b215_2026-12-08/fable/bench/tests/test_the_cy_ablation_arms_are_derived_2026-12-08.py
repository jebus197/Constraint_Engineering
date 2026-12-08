# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_board_ceiling_tier_gate_b215_2026-12-08', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3b0dd06948e59c318939de07098f7faca10f92cdee6415d197871ef0447fa357
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Executes `scripts/the_cy_key_ablation_derives_its_arms_2026-12-08.py`.

NOT ON THE COMMIT BOARD, deliberately: `bench/board_budget.py` holds the board
at its ceiling, so this runs in the full suite. It uses `--no-generate`, which
spawns nothing, so it is safe beside a live run.
"""
import importlib.util
import json
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "the_cy_key_ablation_derives_its_arms_2026-12-08.py"


def _mod():
    spec = importlib.util.spec_from_file_location("cy_ablation", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _json():
    r = subprocess.run([sys.executable, str(SCRIPT), "--no-generate", "--json"],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return json.loads(r.stdout)


def test_every_single_mechanism_ablation_disagrees_with_the_shipped_arm():
    d = _json()
    assert len(d["rows"]) == 9, sorted(d["rows"])
    vac = [x["pair"] for x in d["differential"] if x["vacuous"]]
    assert not vac, f"vacuous ablation(s): {vac}"


def test_no_lattice_arm_passes_s6_or_s7_and_start_times_close_s6_only():
    rows = _json()["rows"]
    lattice = [k for k in rows if not k.startswith("RETIRED")]
    assert not [k for k in lattice if rows[k]["S6"]["pass"]]
    assert not [k for k in lattice if rows[k]["S7"]["pass"]]
    assert rows["overlap+idle+ceiling SHIPPED"]["S6T"]["pass"]


def test_an_arm_the_gate_does_not_read_is_refused_not_scored(tmp_path):
    """The drift check: a gate whose `decide` ignores the ceiling binds nothing."""
    src = (REPO / "hooks" / "cy_monitor_gate.py").read_text(encoding="utf-8")
    needle = "refuse = used <= MAX_REFUSALS and total <= MAX_REFUSALS_PER_SESSION"
    assert src.count(needle) == 1
    drifted = tmp_path / "cy_monitor_gate.py"
    drifted.write_text(src.replace(needle, "refuse = used <= MAX_REFUSALS"),
                       encoding="utf-8")
    m = _mod()
    m.GATE = drifted
    g = m.load_gate(tmp_path / "state.json")
    assert "`decide` does not read `MAX_REFUSALS_PER_SESSION`" in m.bind(g)
    m.GATE = REPO / "hooks" / "cy_monitor_gate.py"
    assert m.bind(m.load_gate(tmp_path / "state2.json")) == []
