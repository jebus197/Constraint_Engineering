"""A FAILED module load must leave `sys.modules` exactly as it found it.

Guards the repair of 2026-11-24 to `scripts/build_decisions_file_2026-11-07.py:_load`.

★ WHY THIS EXISTS, AND IT COST A 53-MINUTE COMMIT BOARD.

`_load(path, name)` registers `name` in `sys.modules` BEFORE calling
`exec_module`, which is necessary: dataclasses and any self-reference during
execution need the module findable. It did not undo that when execution FAILED.

`entry_states(root)` calls it with `root / "scripts" / "task_list_markers.py"`.
`bench/tests/test_his_copy_carries_the_entrys_status_2026-11-21.py::
test_an_unreadable_task_list_costs_a_flag_and_not_the_file` passes a `tmp_path`,
where that file does not exist. So the load registered an EMPTY, NEVER-EXECUTED
module under the REAL name `task_list_markers` and then raised, and
`entry_states` swallowed the exception and returned {} -- correct behaviour, and
what made the pollution silent.

**333 guards later**, `scripts/the_decisions_closed_on_both_nets_2026-11-23.py:
entries` does a bare `import task_list_markers`, gets the cached shell, and
raises `AttributeError: module 'task_list_markers' has no attribute
'parse_entries'`. Once a name is in `sys.modules`, `sys.path` is irrelevant, so
inserting the real `scripts` directory first does not help.

MEASURED: it passed in isolation and inside a 93-guard ladder, and failed on 2
full boards. Reproduced on 13 targets at 1 failed / 206 passed, and green at
207 passed after the repair.

WHAT IS PINNED HERE is the invariant, not the symptom: after a failed load the
module table is byte-for-byte what it was, whether the name was absent or already
held a good module. A test naming only `task_list_markers` would pass while the
same defect bit any other module.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
GEN = ROOT / "scripts" / "build_decisions_file_2026-11-07.py"


@pytest.fixture(scope="module")
def mod():
    if not GEN.is_file():
        pytest.fail(f"the generator is missing: {GEN}")
    spec = importlib.util.spec_from_file_location("bdf_load_guard", GEN)
    m = importlib.util.module_from_spec(spec)
    sys.modules["bdf_load_guard"] = m
    spec.loader.exec_module(m)
    return m


class TestAFailedLoadRestoresTheModuleTable:
    def test_an_absent_file_leaves_the_name_unregistered(self, mod, tmp_path):
        name = "_guard_probe_absent_2026_11_24"
        assert name not in sys.modules, "the probe name must start clean"
        with pytest.raises(BaseException):
            mod._load(tmp_path / "scripts" / "nothing_here.py", name)
        assert name not in sys.modules, (
            f"a failed load left {name!r} registered. That shell has 0 attributes, "
            f"so every later importer of that name gets an AttributeError instead "
            f"of the real module -- the defect of 2026-11-24.")

    def test_a_previously_loaded_module_is_RESTORED_not_dropped(self, mod, tmp_path):
        """A bare pop would leave a good module ABSENT where it had been present,
        which is a different failure with the same cause."""
        name = "_guard_probe_present_2026_11_24"
        sentinel = types.ModuleType(name)
        sentinel.parse_entries = lambda: ["the real one"]
        sys.modules[name] = sentinel
        try:
            with pytest.raises(BaseException):
                mod._load(tmp_path / "scripts" / "nothing_here.py", name)
            assert sys.modules.get(name) is sentinel, (
                "the previously loaded module was not restored; a failed load must "
                "leave the table as it found it, not merely remove its own entry")
            assert hasattr(sys.modules[name], "parse_entries")
        finally:
            sys.modules.pop(name, None)

    def test_the_real_module_name_survives_a_bad_root(self, mod, tmp_path):
        """The concrete case, end to end: `entry_states` on a root with no task
        list must not disturb an already-loaded `task_list_markers`."""
        sys.path.insert(0, str(ROOT / "scripts"))
        import task_list_markers                       # noqa: PLC0415
        assert hasattr(task_list_markers, "parse_entries"), (
            "the real module does not expose parse_entries, so this test cannot "
            "witness the defect")
        before = sys.modules.get("task_list_markers")
        assert mod.entry_states(tmp_path) == {}, (
            "a root with no task list must cost a flag and not the file")
        after = sys.modules.get("task_list_markers")
        assert after is before, (
            "entry_states on a bad root replaced the cached task_list_markers")
        assert hasattr(after, "parse_entries"), (
            "the cached task_list_markers lost parse_entries, which is exactly the "
            "AttributeError that refused 2 commit boards on 2026-11-24")

    def test_a_successful_load_still_works(self, mod, tmp_path):
        """ANTI-VACUITY. A `_load` that always raised would pass every test above."""
        name = "_guard_probe_good_2026_11_24"
        f = tmp_path / "good_module.py"
        f.write_text("VALUE = 41 + 1\n", encoding="utf-8")
        try:
            m = mod._load(f, name)
            assert m.VALUE == 42
            assert sys.modules.get(name) is m, (
                "a successful load must leave its module registered; that is what "
                "the pre-registration is for")
        finally:
            sys.modules.pop(name, None)

    def test_a_module_that_calls_sys_exit_is_also_cleaned_up(self, mod, tmp_path):
        """★ WHY `except BaseException` AND NOT `except Exception`. `SystemExit`
        and `KeyboardInterrupt` do NOT inherit from `Exception`, so a narrower
        clause lets exactly those 2 leave the shell behind -- and a module body
        calling `sys.exit()` at import time is an ordinary thing for a script to
        do. Found by mutation: narrowing the clause to `Exception` left this
        guard green until this case was added."""
        name = "_guard_probe_sysexit_2026_11_24"
        f = tmp_path / "exiting_module.py"
        f.write_text("import sys\nsys.exit(3)\n", encoding="utf-8")
        assert name not in sys.modules
        with pytest.raises(SystemExit):
            mod._load(f, name)
        assert name not in sys.modules, (
            "a module that called sys.exit() during import left its shell "
            "registered; SystemExit does not inherit from Exception, so the "
            "cleanup clause must be `except BaseException`")

    def test_a_module_that_raises_midway_is_also_cleaned_up(self, mod, tmp_path):
        """The absent-file case is the one that bit, but a module whose body raises
        leaves the same shell -- and that one is PARTIALLY executed, so it has
        some attributes and not others, which is harder to notice."""
        name = "_guard_probe_raises_2026_11_24"
        f = tmp_path / "raises_module.py"
        f.write_text("EARLY = 1\nraise RuntimeError('boom')\nLATE = 2\n",
                     encoding="utf-8")
        assert name not in sys.modules
        with pytest.raises(RuntimeError):
            mod._load(f, name)
        assert name not in sys.modules, (
            "a module whose body raised partway left a half-executed shell "
            "registered: it would answer for EARLY and raise AttributeError for "
            "LATE, which reads as a missing feature rather than a failed import")
