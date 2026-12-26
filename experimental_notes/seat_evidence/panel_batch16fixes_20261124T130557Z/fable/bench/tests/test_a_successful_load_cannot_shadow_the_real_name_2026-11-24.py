# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16fixes_20261124T130557Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 57e3d0791dd5d57946070502a03c99dcc4d0fcdb214e4e333dd720556625225e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A SUCCESSFUL load of a root-specific file must not occupy the global name.

Companion to `test_a_failed_load_leaves_no_shell_2026-11-24.py`, and the half it
does not cover. The restore-on-failure repair to
`scripts/build_decisions_file_2026-11-07.py:_load` cleans `sys.modules` when
`exec_module` RAISES. A load that SUCCEEDS against a non-canonical root -- a
test passing a `tmp_path` that carries its own valid `task_list_markers.py` --
registered that stub under the REAL name, and every later bare
`import task_list_markers` received the stub instead of the repository module.
Demonstrated by execution against the staged repair on 2026-11-24, free panel
round `panel_batch16fixes`: the falsifier printed the stub's temporary path out
of `sys.modules["task_list_markers"].__file__`.

The repair under test here: `entry_states(root)` loads a NON-canonical root's
file under a name derived from the root's resolved path, and writes the global
name only for the canonical repository root. The invariant pinned is the same
one the sibling guard pins for failure, extended to success: after
`entry_states` on any non-canonical root, `sys.modules["task_list_markers"]`
is byte-for-byte what it was.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
GEN = ROOT / "scripts" / "build_decisions_file_2026-11-07.py"


@pytest.fixture(scope="module")
def mod():
    if not GEN.is_file():
        pytest.fail(f"the generator is missing: {GEN}")
    spec = importlib.util.spec_from_file_location("bdf_shadow_guard", GEN)
    m = importlib.util.module_from_spec(spec)
    sys.modules["bdf_shadow_guard"] = m
    spec.loader.exec_module(m)
    return m


def _stub_root(tmp_path: pathlib.Path, body: str) -> pathlib.Path:
    (tmp_path / "scripts").mkdir(parents=True, exist_ok=True)
    (tmp_path / "scripts" / "task_list_markers.py").write_text(body, encoding="utf-8")
    return tmp_path


class TestASuccessfulLoadCannotShadowTheRealName:
    def test_a_valid_stub_under_a_tmp_root_does_not_replace_the_real_module(
            self, mod, tmp_path):
        sys.path.insert(0, str(ROOT / "scripts"))
        import task_list_markers as real               # noqa: PLC0415
        assert hasattr(real, "parse_entries")
        before = sys.modules.get("task_list_markers")
        root = _stub_root(tmp_path, "def parse_entries():\n    return []\n")
        assert mod.entry_states(root) == {}, (
            "the stub's parse_entries returns [], so the states map must be empty")
        after = sys.modules.get("task_list_markers")
        assert after is before, (
            "a SUCCESSFUL entry_states on a non-canonical root replaced the real "
            "task_list_markers in sys.modules; restore-on-failure cannot see this "
            "because nothing raised -- the defect half the 2026-11-24 repair "
            "did not cover")
        assert hasattr(after, "parse_entries")

    def test_the_stub_is_still_actually_read(self, mod, tmp_path):
        """ANTI-VACUITY: the private-name route must still LOAD the root's file,
        not silently fall back to the repository's. A distinctive ident proves
        which file answered."""
        body = (
            "class _E:\n"
            "    ident = 'STUB-GUARD-2026-11-24'\n"
            "    state = 'OPEN'\n"
            "    status = 'TESTED'\n"
            "def parse_entries():\n"
            "    return [_E()]\n"
        )
        root = _stub_root(tmp_path, body)
        states = mod.entry_states(root)
        assert states == {"STUB-GUARD-2026-11-24": ("OPEN", "TESTED")}, (
            f"the non-canonical root's own file was not the one read: {states!r}")

    def test_the_canonical_root_still_uses_the_global_name(self, mod):
        """The additive half: the repository root's behaviour is unchanged, so
        the bare-import cache other callers rely on is still warmed."""
        states = mod.entry_states(ROOT)
        assert isinstance(states, dict) and states, (
            "entry_states on the canonical root returned nothing; the fix must "
            "not change the repository path")
        assert hasattr(sys.modules.get("task_list_markers"), "parse_entries")

    def test_two_different_roots_get_two_different_names(self, mod, tmp_path):
        """The collision the global name caused, pinned at its mechanism: roots
        differ, so their module names must differ."""
        a = _stub_root(tmp_path / "a", "def parse_entries():\n    return []\n")
        b = _stub_root(tmp_path / "b", "def parse_entries():\n    return []\n")
        before = set(sys.modules)
        assert mod.entry_states(a) == {}
        names_a = {n for n in set(sys.modules) - before
                   if n.startswith("_task_list_markers_")}
        assert mod.entry_states(b) == {}
        names_b = {n for n in set(sys.modules) - before - names_a
                   if n.startswith("_task_list_markers_")}
        assert names_a and names_b and names_a.isdisjoint(names_b), (
            f"two roots produced overlapping module names: {names_a} {names_b}")
