# MATERIAL-IMPACT: DIRECTED -- his request of 2026-12-23: tests that stay valid and stop failing for the same cause
"""Run the chunk runner's own `main()` inside a test, with no test process started.

A test that reads the text of `scripts/chunked_suite_2026-11-30.py` learns that the runner
DESCRIBES a step. This one runs it. Only `run_files`, the function that starts a test
process, is replaced: every chunk reports what the test says it reports. Everything after
that is the runner's own, unless a test replaces a function by name to see that its answer
is used.

2 things are fixed because they are not the subject and would make a test depend on the
moment it runs: how much memory the machine has free, and the state of the project's files.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import shutil
import sys
import types

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"

GREEN = {"rc": 0, "out": "....\n4 passed in 0.01s\n", "peak_mib": 40.0,
         "watched_max_mib": 50.0, "breached": False, "timed_out": False}

#: The source state a driven run reads, unless the test passes `current_digest` itself.
SAME_FILES = "0123456789abcdef"

needs_vm_stat = pytest.mark.skipif(not shutil.which("vm_stat"),
                                   reason="main() derives its ceiling from vm_stat")


def drive(tmp_path, monkeypatch, *, reports=GREEN, start="1", only="", chunk=2, stop="1",
          prepare=None, **instead):
    """`main()` over 4 real test files. Returns its exit code, both outputs and the module.

    `reports` is what each chunk reports, or a function of the chunk's files that says so.
    `prepare(runner, files)` runs just before `main()`. `instead` replaces functions of the
    runner by name; `current_digest=None` leaves the runner's own.

    LOADED FRESH EACH TIME: the runner settles its position, chunk size and log folder when
    it is imported.
    """
    files = sorted(str(p.relative_to(REPO))
                   for p in (REPO / "bench" / "tests").glob("test_a*.py"))[:4]
    assert len(files) == 4
    listing = tmp_path / "files.txt"
    listing.write_text("\n".join(files) + "\n", encoding="utf-8")
    for name, value in (("LOGDIR", str(tmp_path)), ("FILES", str(listing)),
                        ("START", start), ("ONLY", only), ("STOP_ON_FAIL", stop)):
        monkeypatch.setenv(f"CDSFL_CHUNK_{name}", value)
    monkeypatch.setenv("CDSFL_CHUNK", str(chunk))
    monkeypatch.delenv("CDSFL_CHUNK_LIMIT", raising=False)

    spec = importlib.util.spec_from_file_location("driven_chunk_runner", RUNNER)
    runner = importlib.util.module_from_spec(spec)
    with monkeypatch.context() as m:
        m.setattr(sys, "argv", ["driven_chunk_runner"])
        spec.loader.exec_module(runner)
    if prepare:
        prepare(runner, files)
    instead = {"headroom_mib": lambda: 6000.0, "floor_fits_machine": lambda *_a: True,
               "current_digest": lambda: SAME_FILES,
               "run_files": lambda group, *_a: dict(
                   reports(group) if callable(reports) else reports), **instead}
    for name, stand_in in instead.items():
        assert hasattr(runner, name), f"the runner has no {name}"
        if stand_in is not None:
            monkeypatch.setattr(runner, name, stand_in)
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = runner.main()
    return types.SimpleNamespace(runner=runner, rc=rc, out=out.getvalue(), err=err.getvalue())
