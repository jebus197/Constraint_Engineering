# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'chunked_recordability_2026-12-06_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 121515327a0ef3a60c255dbeecf822ed477ab59009910a5531711073b216ed97
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Is (exit code, red count) enough to know that a pytest session COMPLETED?

Runs 10 real pytest sessions in a scratch directory and derives the truth
INDEPENDENTLY of both checks under test: a session's outcome is unknown when it
printed no counted summary, or when the outcomes it counted are fewer than the
tests `--collect-only` lists. It then scores 3 predicates against that truth,
each OR-ed with the runner's pre-existing no-summary test, exactly as
`main()` composes them:

  rc      the real `chunk_outcome_is_unknown(rc, red)`
  notice  the real `session_ended_early(out)`
  both    the 2 together, which is what `main()` now evaluates

Imports the REAL runner. Prints `FALSIFIED` and exits 1 when the composed form
calls any incomplete session KNOWN. Writes nothing outside its own temporary
directory. Takes no arguments.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
RAN = ("passed", "failed", "error", "errors", "skipped", "xfailed", "xpassed")

CASES = {
    "green, complete": "def test_1(): pass\ndef test_2(): pass\n",
    "red, complete": "def test_1(): pass\ndef test_2(): assert False\n",
    "pytest.exit() default": (
        "import pytest\ndef test_1(): pass\n"
        "def test_2(): pytest.exit('x')\ndef test_3(): assert False\n"),
    "pytest.exit(returncode=0)": (
        "import pytest\ndef test_1(): pass\n"
        "def test_2(): pytest.exit('x', returncode=0)\n"
        "def test_3(): assert False\n"),
    "fail, then pytest.exit(returncode=1)": (
        "import pytest\ndef test_1(): assert False\n"
        "def test_2(): pytest.exit('x', returncode=1)\n"
        "def test_3(): assert False\n"),
    "session.shouldstop": (
        "def test_1(): pass\n"
        "def test_2(request): request.session.shouldstop = 'x'\n"
        "def test_3(): assert False\n"),
    "fail, then session.shouldfail": (
        "def test_1(): assert False\n"
        "def test_2(request): request.session.shouldfail = 'x'\n"
        "def test_3(): assert False\n"),
    "child SIGKILLed between tests": (
        "import os, signal\ndef test_1(): pass\n"
        "def test_2(): os.kill(os.getpid(), signal.SIGKILL)\n"
        "def test_3(): assert False\n"),
    "os._exit(0) between tests": (
        "import os\ndef test_1(): pass\n"
        "def test_2(): os._exit(0)\ndef test_3(): assert False\n"),
    "plugin hook raises (INTERNALERROR)": (
        "def test_1(): pass\ndef test_2(): pass\n"
        "def test_3(): assert False\n"),
}

#: A conftest written beside the 1 case that needs a failing plugin hook.
CONFTEST = {
    "plugin hook raises (INTERNALERROR)": (
        "def pytest_runtest_logreport(report):\n"
        "    if report.nodeid.endswith('test_2') and report.when == 'call':\n"
        "        raise RuntimeError('boom')\n"),
}


def _runner():
    spec = importlib.util.spec_from_file_location(
        "runner_probe", HERE / "chunked_suite_2026-11-30.py")
    mod = importlib.util.module_from_spec(spec)
    saved, sys.argv = sys.argv[:], ["runner_probe"]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = saved
    return mod


def main() -> int:
    r = _runner()
    wrong = {"rc": 0, "notice": 0, "both": 0}
    under = {"rc": 0, "notice": 0, "both": 0}
    with tempfile.TemporaryDirectory(prefix="cdsfl_rc_probe_") as tmp:
        for i, (name, body) in enumerate(CASES.items()):
            d = pathlib.Path(tmp) / f"case{i}"
            d.mkdir()
            (d / "test_case.py").write_text(body, encoding="utf-8")
            if name in CONFTEST:
                (d / "conftest.py").write_text(CONFTEST[name], encoding="utf-8")
            base = [sys.executable, "-m", "pytest", "-q", "--no-header",
                    "-p", "no:cacheprovider", "test_case.py"]
            col = subprocess.run(base + ["--collect-only"], cwd=d,
                                 capture_output=True, text=True)
            collected = sum("::" in ln for ln in col.stdout.splitlines())
            run = subprocess.run(base, cwd=d, capture_output=True, text=True)
            out = run.stdout + run.stderr
            summary = r.summarise(out)
            none = "(no summary" in summary or "Timeout" in out
            counts = {m.group(2): int(m.group(1).replace(",", ""))
                      for m in r.TOKEN.finditer(summary)}
            ran = sum(v for k, v in counts.items() if k in RAN)
            red = sum(v for k, v in counts.items()
                      if k in ("failed", "error", "errors"))
            truth = none or ran < collected
            got = {
                "rc": none or r.chunk_outcome_is_unknown(run.returncode, red),
                "notice": none or r.session_ended_early(out),
            }
            got["both"] = got["rc"] or got["notice"]
            for k, v in got.items():
                wrong[k] += v != truth
                under[k] += truth and not v
            print(f"{name:38s} rc={run.returncode:3d} collected={collected} "
                  f"ran={ran} red={red} truth_unknown={truth!s:5s} "
                  f"rc={got['rc']!s:5s} notice={got['notice']!s:5s} "
                  f"both={got['both']!s:5s}")
    n = len(CASES)
    for k in ("rc", "notice", "both"):
        print(f"{k:7s} wrong on {wrong[k]} of {n}, "
              f"of which UNDER-refusing {under[k]}")
    if under["both"]:
        print("FALSIFIED: main()'s composed test calls an incomplete session "
              "KNOWN")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
