# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_gate_is_the_blocker_2026-12-10', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 75ddf97134d0031fb487e93e7a4ac25e0df2700e47cc27d97991ecd257453774
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The gate's memory watchdog reads COMMITMENT, and its ceiling cannot fall
below known-healthy demand.

Every memory figure here is checked against a CONSTRUCTED answer: a child is
told how many MiB to hold, so the truth is known before any instrument is read.
Round `batch_the_gate_is_the_blocker_2026-12-10`, `fable` seat.
"""
import ast
import importlib.util
import os
import pathlib
import signal
import subprocess
import sys
import textwrap
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
HOLD = 100  # MiB each child holds

pytestmark = pytest.mark.skipif(sys.platform != "darwin",
                                reason="ri_phys_footprint is a Darwin ledger")


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("chunked_suite_fp", RUNNER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_CHILD = textwrap.dedent("""
    import mmap, os, sys, time
    mode, n, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    if mode == "anon":
        hold = [os.urandom(1 << 20) for _ in range(n)]
    elif mode == "shared":
        f = open(path, "rb"); m = mmap.mmap(f.fileno(), 0, prot=mmap.PROT_READ)
        s = sum(m[i] for i in range(0, len(m), 4096))
    print("ready", flush=True); time.sleep(300)
""")
_LEADER = textwrap.dedent("""
    import subprocess, sys, time
    ps = [subprocess.Popen([sys.executable, "-c", sys.argv[1], *sys.argv[2:5]],
                           stdout=subprocess.PIPE) for _ in range(int(sys.argv[5]))]
    [p.stdout.readline() for p in ps]
    print("all", flush=True); time.sleep(300)
""")


def _group_footprint(mod, mode, k, n, path):
    lead = subprocess.Popen([sys.executable, "-c", _LEADER, _CHILD, mode, str(n),
                             str(path), str(k)],
                            stdout=subprocess.PIPE, start_new_session=True)
    try:
        lead.stdout.readline()
        time.sleep(0.5)
        return mod.group_footprint_mib(os.getpgid(lead.pid))
    finally:
        os.killpg(os.getpgid(lead.pid), signal.SIGKILL)
        lead.wait()


class TestTheInstrumentMeetsAConstructedAnswer:
    def test_private_memory_held_by_children_is_counted_in_full(self, mod, tmp_path):
        """2 children hold 100 MiB each more than 2 bare children: truth 200."""
        bare = _group_footprint(mod, "anon", 2, 0, tmp_path)
        held = _group_footprint(mod, "anon", 2, HOLD, tmp_path)
        assert bare is not None and held is not None, "no instrument on Darwin"
        got = held - bare
        assert abs(got - 2 * HOLD) <= 0.10 * 2 * HOLD, (
            f"children hold {2 * HOLD} MiB of private memory and the group "
            f"footprint moved by {got:.1f} MiB")

    def test_one_file_mapped_by_every_child_is_not_charged_per_child(self, mod, tmp_path):
        """3 children map the SAME 100 MiB file: truth per child is 0, not 100."""
        f = tmp_path / "shared.bin"
        f.write_bytes(os.urandom(HOLD << 20))
        bare = _group_footprint(mod, "anon", 3, 0, f)
        shared = _group_footprint(mod, "shared", 3, HOLD, f)
        assert abs(shared - bare) <= 0.10 * HOLD, (
            f"a shared read-only mapping moved the group footprint by "
            f"{shared - bare:.1f} MiB; it is being charged to its mappers")

    def test_no_instrument_is_none_and_not_zero(self, mod):
        """A group that does not exist must not read as a group using 0 MiB."""
        assert mod.group_footprint_mib(2 ** 30) is None


class TestTheWatchdogDecidesOnIt:
    def _run(self, mod, tmp_path, cap):
        t = tmp_path / "test_child_holds.py"
        t.write_text(textwrap.dedent(f"""
            import subprocess, sys
            def test_a_child_holds_memory():
                subprocess.run([sys.executable, "-c",
                    "import os,time; h=[os.urandom(1<<20) for _ in range({3 * HOLD})]; time.sleep(4)"],
                    check=True)
        """))
        return mod.run_files([str(t)], cap, 120.0)

    def test_run_files_names_the_instrument_it_decided_on(self, mod, tmp_path):
        res = self._run(mod, tmp_path, 100000.0)
        assert res["instrument"] == "ri_phys_footprint", res.get("instrument")
        assert res["watched_max_mib"] >= 0.9 * 3 * HOLD, (
            f"a child held {3 * HOLD} MiB and the watchdog's maximum was "
            f"{res['watched_max_mib']:.1f} MiB: it is blind to that child")

    def test_a_child_over_the_ceiling_is_killed(self, mod, tmp_path):
        res = self._run(mod, tmp_path, 2.0 * HOLD)
        assert res["breached"], (
            f"a child held {3 * HOLD} MiB against a {2 * HOLD} MiB ceiling and "
            f"was not killed; watched {res['watched_max_mib']:.1f} MiB")


class TestTheCeilingHasAFloor:
    def test_a_low_snapshot_cannot_lower_the_ceiling_below_the_floor(self, mod):
        # 806.9 MiB is pass 12's derived ceiling, the one that refused a commit
        assert mod.gate_ceiling(806.9, 2075.0) == 2075.0
        assert mod.gate_ceiling(3000.0, 2075.0) == 3000.0

    def test_the_floor_clears_the_heaviest_measured_healthy_file(self, mod):
        assert mod.GATE_CEILING_FLOOR_MIB >= mod.MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB

    def test_his_reserve_is_checked_on_the_stable_base(self, mod):
        assert mod.floor_fits_machine(8192.0, 1700.0, 2075.0)
        assert not mod.floor_fits_machine(8192.0, 8192.0 - 2075.0 - 430.0, 2075.0)

    def test_main_reaches_the_floor_and_the_reserve_check(self):
        """An addition nothing reaches is not additive: `main` must call both."""
        tree = ast.parse(RUNNER.read_text())
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        called = {n.func.id for n in ast.walk(main)
                  if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        assert {"gate_ceiling", "floor_fits_machine"} <= called, called
