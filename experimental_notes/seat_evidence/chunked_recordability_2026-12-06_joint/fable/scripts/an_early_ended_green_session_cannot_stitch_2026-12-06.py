# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'chunked_recordability_2026-12-06_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8762cfdb18e109fe7519a515a7b8a3569ec5db6e7eff06aed1fb310a8565efec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Can a sweep be declared COMPLETE when a chunk's session ended early at rc 0?

Drives the REAL `main()` of `scripts/chunked_suite_2026-11-30.py` over a
2-file scratch population, 1 chunk per leg, and reads the ledger it wrote.
3 sessions that end before their failing test runs, each under 3 arms:

  as shipped         both operands of main()'s abort test live
  notice disabled    `session_ended_early` forced False  (the form adopted
                     before the joint round)
  exit code disabled `chunk_outcome_is_unknown` forced False

Prints `FALSIFIED` and exits 1 if the AS-SHIPPED arm emits
`CDSFL_PARTIAL_RUN=0` for any of them. The 2 disabled arms are the measurement
that each operand is needed: a disabled arm that still refuses everything
would mean that operand adds nothing.

`group_rss_mib` is replaced by a constant 0.0, because a confined panel
sandbox may not execute `ps`; nothing else in the runner is altered. Writes
only to its own temporary directory. Takes no arguments.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PASS_FAIL = "def test_p(): assert True\n{mid}def test_f(): assert False\n"
CASES = {
    "pytest.exit(returncode=0)": (
        "import pytest\n" + PASS_FAIL.format(
            mid="def test_x(): pytest.exit('stop', returncode=0)\n"), None),
    "pytest.exit() default, rc 2": (
        "import pytest\n" + PASS_FAIL.format(
            mid="def test_x(): pytest.exit('stop')\n"), None),
    "plugin hook raises, rc 3": (
        PASS_FAIL.format(mid="def test_x(): assert True\n"),
        "def pytest_runtest_logreport(report):\n"
        "    if report.nodeid.endswith('test_x') and report.when == 'call':\n"
        "        raise RuntimeError('boom')\n"),
}
ARMS = ("as shipped", "notice disabled", "exit code disabled")


def _leg(which: str, d: pathlib.Path, arm: str) -> str:
    for k in [k for k in os.environ if k.startswith("CDSFL_CHUNK")]:
        del os.environ[k]
    os.environ.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_ONLY": which,
                       "CDSFL_CHUNK_FILES": str(d / "pop.txt"),
                       "CDSFL_CHUNK_LOGDIR": str(d),
                       "CDSFL_CHUNK_STOP_ON_FAIL": "0"})
    spec = importlib.util.spec_from_file_location(
        f"runner_{which}", HERE / "chunked_suite_2026-11-30.py")
    mod = importlib.util.module_from_spec(spec)
    saved, sys.argv = sys.argv[:], ["runner"]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            spec.loader.exec_module(mod)
            mod.group_rss_mib = lambda _pgid: 0.0
            if arm == "notice disabled":
                mod.session_ended_early = lambda _out: False
            if arm == "exit code disabled":
                mod.chunk_outcome_is_unknown = lambda _rc, _red: False
            mod.main()
    finally:
        sys.argv = saved
    text = buf.getvalue()
    for name in ("suite_chunked_v2.log",):
        f = d / name
        if f.is_file():
            text += f.read_text(encoding="utf-8", errors="replace")
    return text


def main() -> int:
    shipped_green = 0
    with tempfile.TemporaryDirectory(prefix="cdsfl_early_") as tmp:
        for ci, (case, (body, conftest)) in enumerate(CASES.items()):
            for ai, arm in enumerate(ARMS):
                d = pathlib.Path(tmp) / f"c{ci}a{ai}"
                d.mkdir()
                (d / "test_zz_early.py").write_text(body, encoding="utf-8")
                (d / "test_zz_green.py").write_text(
                    "def test_g(): assert True\n", encoding="utf-8")
                if conftest:
                    (d / "conftest.py").write_text(conftest, encoding="utf-8")
                (d / "pop.txt").write_text(
                    f"{d / 'test_zz_early.py'}\n{d / 'test_zz_green.py'}\n",
                    encoding="utf-8")
                out = ""
                for which in ("1", "2"):
                    out = _leg(which, d, arm)
                led = d / "suite_chunked_coverage.jsonl"
                rows = ([json.loads(l) for l in
                         led.read_text(encoding="utf-8").splitlines()
                         if l.strip()] if led.is_file() else [])
                unk = [r.get("unknown") for r in rows if r.get("index") == 1]
                complete = "CDSFL_PARTIAL_RUN=0" in out
                print(f"{case:30s} | {arm:18s} | chunk 1 unknown="
                      f"{unk[-1] if unk else 'NO ROW'!s:6s} | declared "
                      f"{'COMPLETE' if complete else 'partial'}")
                if arm == "as shipped" and (complete or not rows):
                    shipped_green += 1
    if shipped_green:
        print(f"FALSIFIED: {shipped_green} sweep(s) declared COMPLETE (or "
              f"wrote no ledger) although a failing test never ran")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
