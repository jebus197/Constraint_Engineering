# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16fixes_20261124T130557Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a2151737e1ee8159e34e407278a4872f7c1fb296937c9566f627234a2c4af2fe
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A SUCCESSFUL load from a non-repository root must not take the global name.

Written 2026-11-24 by the `fable` panel seat, guarding the extension of that
date's `_load` repair in `scripts/build_decisions_file_2026-11-07.py`.

★ WHAT THE COMMITTED REPAIR COVERS, AND WHAT IT DOES NOT.

The repair made a FAILED `_load` restore `sys.modules` to exactly what it found,
and `test_a_failed_load_leaves_no_shell_2026-11-24.py` pins that on 6 cases. All
6 are FAILURE cases. The SUCCESS path was left as it was, and it carries the
same defect by a different route: `entry_states(root)` loads
`root/scripts/task_list_markers.py` under the GLOBAL name `task_list_markers`,
so a root that is not the repository and DOES hold that file loads cleanly and
REPLACES the real module. No cleanup clause runs, because nothing failed.

MEASURED BEFORE THE FIX, by execution and not by reading: with a tmp root
holding `def parse_entries(): return []` plus `IMPOSTOR = True`,
`entry_states(tmp)` returned `{}` and `sys.modules['task_list_markers']` was
then the tmp file -- `IMPOSTOR` present, `__file__` under `/var/folders/.../`.
A later bare `import task_list_markers` answered with the impostor. The return
value is `{}` either way, which is what makes it silent: an empty parse and a
failed parse are indistinguishable at the call site.

THE CONSEQUENCE IS THE ONE ALREADY PRICED AT 53 MINUTES. `scripts/the_decisions_
closed_on_both_nets_2026-11-23.py:entries` does a bare `import
task_list_markers`. Against the absent-file route it got an empty shell and an
`AttributeError`; against this route it gets a module that ANSWERS, with the
wrong entries. That is worse than the crash, because it has no symptom.

WHAT IS PINNED is the invariant and both of its sides: a non-repository root
never touches the global name, and the repository root still does -- so the
production path is unchanged and the fix is additive rather than a redirection.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
GEN = ROOT / "scripts" / "build_decisions_file_2026-11-07.py"
GLOBAL_NAME = "task_list_markers"


@pytest.fixture(scope="module")
def mod():
    if not GEN.is_file():
        pytest.fail(f"the generator is missing: {GEN}")
    spec = importlib.util.spec_from_file_location("bdf_rootscope_guard", GEN)
    m = importlib.util.module_from_spec(spec)
    sys.modules["bdf_rootscope_guard"] = m
    spec.loader.exec_module(m)
    return m


def _impostor_root(tmp_path: pathlib.Path) -> pathlib.Path:
    """A root whose task list parser LOADS CLEANLY and is the wrong one."""
    (tmp_path / "scripts").mkdir(parents=True, exist_ok=True)
    (tmp_path / "scripts" / "task_list_markers.py").write_text(
        "IMPOSTOR = True\n\n\ndef parse_entries():\n    return []\n",
        encoding="utf-8")
    return tmp_path


class TestASuccessfulLoadFromAForeignRootLeavesTheGlobalNameAlone:
    def test_the_real_module_is_not_replaced(self, mod, tmp_path):
        sys.path.insert(0, str(ROOT / "scripts"))
        import task_list_markers as real                  # noqa: PLC0415
        assert hasattr(real, "parse_entries"), (
            "the real module does not expose parse_entries, so this test cannot "
            "witness the defect")
        before = sys.modules.get(GLOBAL_NAME)

        assert mod.entry_states(_impostor_root(tmp_path)) == {}, (
            "the impostor parser returns [], so entry_states must return {}; if "
            "it did not, this test is no longer exercising the silent case")

        after = sys.modules.get(GLOBAL_NAME)
        assert after is before, (
            f"a SUCCESSFUL load from a foreign root replaced "
            f"sys.modules[{GLOBAL_NAME!r}]. Its __file__ is now "
            f"{getattr(after, '__file__', None)!r}. Every later bare importer in "
            f"the same pytest process reads the wrong task list and does not "
            f"crash -- the 2026-11-24 board failure without its symptom.")
        assert not hasattr(after, "IMPOSTOR"), (
            "the cached task_list_markers carries the foreign root's attributes")

    def test_a_later_bare_import_still_gets_the_repository_file(self, mod, tmp_path):
        """The failure is only ever observed by a LATER importer, so import again."""
        sys.path.insert(0, str(ROOT / "scripts"))
        mod.entry_states(_impostor_root(tmp_path))
        import task_list_markers as after                 # noqa: PLC0415
        assert not hasattr(after, "IMPOSTOR"), (
            "a bare `import task_list_markers` after entry_states(foreign_root) "
            "resolved to the foreign file")
        assert pathlib.Path(after.__file__).resolve() == (
            ROOT / "scripts" / "task_list_markers.py").resolve(), (
            f"the cached module is {after.__file__}, not the repository's")

    def test_the_repository_root_STILL_uses_the_global_name(self, mod):
        """★ ANTI-REDIRECTION. Scoping EVERY root would be a removal dressed as a
        fix: the production path must be unchanged, so the default root keeps the
        global name and the foreign-root scoping is purely additional."""
        sys.modules.pop(GLOBAL_NAME, None)
        assert mod.entry_states() != {}, (
            "the repository's own task list no longer parses, so this guard is "
            "measuring a broken default rather than the naming rule")
        assert GLOBAL_NAME in sys.modules, (
            "entry_states() on the repository root stopped registering the global "
            "name; the fix was supposed to scope FOREIGN roots only")

    def test_two_different_foreign_roots_do_not_collide(self, mod, tmp_path):
        """ANTI-VACUITY for the digest: distinct roots must get distinct names, or
        the second foreign root silently reads the first one's module."""
        a = _impostor_root(tmp_path / "a")
        b = tmp_path / "b"
        (b / "scripts").mkdir(parents=True)
        (b / "scripts" / "task_list_markers.py").write_text(
            "OTHER = True\n\n\ndef parse_entries():\n    return []\n",
            encoding="utf-8")
        before = set(sys.modules)
        mod.entry_states(a)
        mod.entry_states(b)
        fresh = [n for n in set(sys.modules) - before if n.startswith(GLOBAL_NAME)]
        assert len(fresh) == 2, (
            f"2 distinct foreign roots produced {len(fresh)} module name(s): "
            f"{sorted(fresh)}. A shared name means the 2nd root reads the 1st "
            f"root's parser.")
        for n in fresh:
            sys.modules.pop(n, None)
