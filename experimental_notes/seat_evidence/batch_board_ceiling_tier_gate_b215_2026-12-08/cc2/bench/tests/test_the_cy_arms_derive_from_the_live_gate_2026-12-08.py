# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_board_ceiling_tier_gate_b215_2026-12-08', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e885459624e97a8577d3b1ae973705db52778e20267668c90ad0278d4fe8f2ef
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B215's producer is REACHED: arms from the live gate, shape B discriminates.

Pins `scripts/the_cy_key_arms_from_the_live_gate_2026-12-08.py`. Without this
file the producer is an addition nothing reaches.
"""
import importlib.util
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[2]
P = REPO / "scripts" / "the_cy_key_arms_from_the_live_gate_2026-12-08.py"


def _m():
    spec = importlib.util.spec_from_file_location("cy_arms", P)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_shipped_pareto_dominates_every_subset_arm():
    rows = _m().scored()
    shipped = rows.pop("overlap+idle+ceiling")
    for lab, r in rows.items():
        assert all(shipped[k] >= r[k] for k in r) and shipped != r, lab


def test_idle_signal_earns_its_place_only_through_s6b():
    rows = _m().scored()
    a, b = rows["overlap+ceiling"], rows["overlap+idle+ceiling"]
    assert [k for k in a if a[k] != b[k]] == ["S6b"]


def test_s6_is_failed_by_every_arm_and_stays_disclosed():
    assert not any(r["S6"] for r in _m().scored().values())


def test_shape_b_makes_the_retired_and_shipped_keys_disagree():
    m = _m()
    seen = m.observe_shape("B", 0.05, 30)
    d = m.differential(seen)
    assert d["RETIRED pid-set key"][0] > 0 and d["SHIPPED key"][0] == 0, d
    seen_a = m.observe_shape("A", 0.05, 15)
    da = m.differential(seen_a)
    assert da["RETIRED pid-set key"][0] == 0 == da["SHIPPED key"][0], da
