# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dea341b4e0bfc40e9f3babe1f314c086d8adbea804e7bee8372bee4b5d97d369
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Shared by the qd_*.py falsifiers of seat `fable` (fork for question D), 2026-12-24.

NO pytest IS STARTED. A test module is imported by its path and its functions are called
directly; `pytest` is imported only as a library, for `MonkeyPatch` and the skip exception.

The report generator, `scripts/morning_report_build_2026-10-12.py`, is run IN THIS PROCESS on
the made-up task list of `bench/tests/_planted_decisions.py`, with authored detail for exactly
the entries of that list. A break is a textual replacement applied to the program's source
before it is executed, with `__file__` left at the real path so that it still finds the
project: a temporary copy of the program, held in memory, never written over the real one.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import pathlib
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[4]
TESTS = REPO / "bench" / "tests"
BUILD = REPO / "scripts" / "morning_report_build_2026-10-12.py"
SURFACES = REPO / "scripts" / "do_the_two_decision_surfaces_agree_2026-11-01.py"
REAL_DETAIL = REPO / "experimental_notes" / "data" / "morning_report_decisions.json"

os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")       # what bench/tests/conftest.py sets
for _name in ("GIT_INDEX_FILE", "GIT_PREFIX", "GIT_DIR", "GIT_WORK_TREE"):
    os.environ.pop(_name, None)
sys.dont_write_bytecode = True
for _p in (str(TESTS), str(REPO / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def load(path: pathlib.Path, name: str, edit=None) -> types.ModuleType:
    """Execute the program at `path` as module `name`. `edit(source) -> source` is the break."""
    src = pathlib.Path(path).read_text(encoding="utf-8")
    if edit is not None:
        changed = edit(src)
        assert changed != src, "the break changed nothing, so nothing was broken"
        src = changed
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(src, str(path), "exec"), mod.__dict__)     # noqa: S102 -- the project's own program
    return mod


def test_module(filename: str) -> types.ModuleType:
    """A test file of the project, imported by path. Nothing in it runs until it is called."""
    path = TESTS / filename
    spec = importlib.util.spec_from_file_location("qd_" + path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def made_up_project(folder: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    """The made-up task list, and authored detail for exactly its live entries.

    Returns (task list, detail file). B9001 to B9003 carry the planted detail, with a
    `spoken_heading`; B9004 to B9006 get a row with none, so that only the 3 that ask him
    something are `authored` in the sense of the two-surfaces guard.
    """
    import _planted_decisions as planted                       # noqa: PLC0415
    tasklist = planted.task_list(folder)
    real = json.loads(REAL_DETAIL.read_text(encoding="utf-8"))
    rows = {f"task:{i}": dict(d) for i, d in planted.DETAIL.items()}
    for code, _state, _status, _more, title, text in planted.ENTRIES[3:6]:
        rows[f"task:{code}"] = {"ident": code, "title": f"{code}. {title}", "what": text,
                                "why": text, "evidence_line": "Planted, so it has no producer.",
                                "options": ["**Leave it.** This is the recommendation."],
                                "recommendation_standards": "Simplest sufficient."}
    #: the study defects are read from STUDY_IN_FLIGHT.json whatever the task list is
    rows.update({k: v for k, v in real.items()
                 if not k.startswith(("task:", "_")) and isinstance(v, dict)})
    detail = folder / "experimental_notes" / "data" / "morning_report_decisions.json"
    detail.parent.mkdir(parents=True, exist_ok=True)
    detail.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return tasklist, detail


def generate(tasklist: pathlib.Path, detail: pathlib.Path, edit=None, patch=None
             ) -> tuple[int, str, types.ModuleType]:
    """The generator's own `main()`, in this process, on that list and that detail.

    Returns (exit code, the written report as it prints it, the module).
    """
    os.environ["CDSFL_TASK_LIST"] = str(tasklist)
    for name in [n for n in sys.modules
                 if n in ("task_list_markers", "decide_probe", "tlm_report", "burndown")]:
        del sys.modules[name]
    mod = load(BUILD, "qd_generator", edit)
    mod.DETAIL = detail
    real_ticket = mod.ticket_id
    mod.ticket_id = lambda ident: (f"{int(ident[1:]):012x}" if str(ident).startswith("B9")
                                   else real_ticket(ident))
    if patch:
        patch(mod)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = mod.main(["the report's program"])
    return rc, out.getvalue(), mod


def section_1(md: str) -> list[str]:
    """The codes under "Decisions that need you", by the surfaces program's own reader."""
    surfaces = load(SURFACES, "qd_surfaces")
    return [ident for ident, _ in surfaces.decisions_in(md, {})]
