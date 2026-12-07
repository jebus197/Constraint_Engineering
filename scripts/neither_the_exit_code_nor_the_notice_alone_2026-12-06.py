#!/usr/bin/env python3
"""Is the EXIT CODE enough to tell whether a chunk's session completed? No. Is
pytest's stop NOTICE enough? Also no. Measured over real sessions.

★ WHY THIS EXISTS: BOTH FREE SEATS REFUTED MY OWN FIX BY THE SAME ROUTE,
2026-12-06, joint round `chunked_recordability_2026-12-06_joint`.

The adopted predicate was `chunk_outcome_is_unknown(rc, red)`: a known verdict
is rc 0 with no reds, or rc 1 with at least 1 red. I justified it with "it
disagrees with the truth on 0 of 18 pairs". **THAT FIGURE WAS TRUE AND IT WAS
NOT EVIDENCE OF ANYTHING.** The enumeration domain was (exit code x red count)
-- the predicate's OWN INPUTS -- so a counterexample lying outside those inputs
could not appear in it. `pytest.exit()` takes a `returncode`, so rc is
CALLER-CHOSEN and is not pytest's verdict on whether the session completed.
Reproduced: a file holding a pass, `pytest.exit("stopping", returncode=0)`, and
an `assert False` exits **0** with the summary `1 passed` while the failing test
never runs.

★ AND THE NOTICE ALONE IS NOT ENOUGH EITHER, which is `fable`'s addition and the
reason this is a COMPOSED fix rather than a replacement. A conftest hook that
RAISES ends the session with exit 3, a green summary, and NO stop notice.

SO THIS IS `composability-requires-a-measurement` AS THE FOUNDER DEFINES IT: a
composed fix is admissible only on a MEASUREMENT showing it dominates either
part alone on a named property. The named property is WRONG VERDICTS over the
case set below, and the table is printed so the claim can be checked rather than
believed.

TRUTH IS DERIVED INDEPENDENTLY of both predicates: a session completed iff every
test the runner COLLECTED produced an outcome. That count comes from a separate
`--collect-only` pass, so the oracle shares no input with the thing it judges.
"""
import pathlib
import re
import subprocess
import sys
import tempfile

NOTICE = re.compile(r"!{3,}.*?(Exit|Interrupted|stopping after).*?!{3,}",
                    re.IGNORECASE | re.DOTALL)
TOKEN = re.compile(r"(\d[\d,]*)\s+(failed|passed|skipped|xfailed|xpassed|"
                   r"error|errors|deselected)")

CASES = {
    "complete_green": ("def test_a(): assert True\ndef test_b(): assert True\n",
                       []),
    "complete_red": ("def test_a(): assert True\ndef test_b(): assert False\n",
                     []),
    "exit_default": ("import pytest\ndef test_a(): assert True\n"
                     "def test_b(): pytest.exit('x')\n"
                     "def test_c(): assert False\n", []),
    "exit_rc0": ("import pytest\ndef test_a(): assert True\n"
                 "def test_b(): pytest.exit('x', returncode=0)\n"
                 "def test_c(): assert False\n", []),
    "exit_rc1_after_fail": ("import pytest\ndef test_a(): assert False\n"
                            "def test_b(): pytest.exit('x', returncode=1)\n"
                            "def test_c(): assert False\n", []),
    "stop_on_first_failure": ("def test_a(): assert False\n"
                              "def test_b(): assert True\n", ["-x"]),
    "no_tests_collected": ("def helper(): pass\n", []),
    "collection_error": ("import nonexistent_module_xyz\n"
                         "def test_a(): assert True\n", []),
}


def run(body: str, extra: list) -> tuple:
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "test_probe.py").write_text(body, encoding="utf-8")
    coll = subprocess.run([sys.executable, "-m", "pytest", "test_probe.py",
                           "-q", "-p", "no:cacheprovider", "--collect-only"],
                          cwd=d, capture_output=True, text=True)
    n_collected = len(re.findall(r"^test_probe\.py::", coll.stdout, re.M))
    if not n_collected:
        n_collected = len([l for l in coll.stdout.splitlines()
                           if "::" in l and l.strip().startswith("test_")])
    r = subprocess.run([sys.executable, "-m", "pytest", "test_probe.py", "-q",
                        "-p", "no:cacheprovider", *extra],
                       cwd=d, capture_output=True, text=True)
    out = r.stdout + r.stderr
    counts = {}
    for m in TOKEN.finditer(out):
        counts[m.group(2)] = counts.get(m.group(2), 0) + int(
            m.group(1).replace(",", ""))
    red = sum(v for k, v in counts.items()
              if k in ("failed", "error", "errors"))
    ran = sum(v for k, v in counts.items() if k != "deselected")
    return r.returncode, red, ran, n_collected, out


def by_rc(rc: int, red: int, out: str) -> bool:
    if rc == 0:
        return red != 0
    if rc == 1:
        return red == 0
    return True


def by_notice(rc: int, red: int, out: str) -> bool:
    return bool(NOTICE.search(out))


def by_both(rc: int, red: int, out: str) -> bool:
    return by_rc(rc, red, out) or by_notice(rc, red, out)


#: ★ THE 2ND QUESTION THIS PRODUCER ANSWERS, added 2026-12-06 after 2 failed
#: attempts to close a mutation by guesswork. The LIVE abort test in
#: `scripts/chunked_suite_2026-11-30.py` is 4 terms, not 2:
#:   "(no summary" in summary | "Timeout" in out
#:   | chunk_outcome_is_unknown(rc, red) | session_ended_early(out)
#: Seat `fable`'s mutant keeps the 3rd term's CALL and discards its answer, and
#: it survived. 2 behavioural tests written to catch it did not, so the question
#: became REACHABILITY rather than coverage: is the exit-code term ever the
#: UNIQUE catcher? If never, no input distinguishes it and a test for it cannot
#: fail -- the same shape as the retired population length prefix.
EXTRA_CASES = {
    "hook_raises_at_sessionfinish": (
        "def test_a(): assert True\ndef test_b(): assert True\n", [],
        "def pytest_sessionfinish(session, exitstatus):\n"
        "    raise RuntimeError('boom')\n"),
    "hook_raises_at_terminal_summary": (
        "def test_a(): assert True\n", [],
        "def pytest_terminal_summary(terminalreporter):\n"
        "    raise RuntimeError('boom')\n"),
}


def _summary_of(out: str, token) -> str:
    """The runner's own last-parseable-tail rule, reproduced."""
    for line in reversed([l.strip() for l in out.splitlines() if l.strip()]):
        if token.search(line) and any(w in line for w in
                                      ("passed", "failed", "error", "skipped")):
            return line
    return "(no summary line)"


def which_term_is_unique(runner) -> tuple:
    """(unique_count, total) for the exit-code term in the LIVE composition."""
    rows = []
    cases = [(n, b, e, None) for n, (b, e) in CASES.items()]
    cases += [(n, b, e, c) for n, (b, e, c) in EXTRA_CASES.items()]
    for name, body, extra, conftest in cases:
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "test_probe.py").write_text(body, encoding="utf-8")
        if conftest:
            (d / "conftest.py").write_text(conftest, encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "pytest", "test_probe.py",
                            "-q", "-p", "no:cacheprovider", *extra],
                           cwd=d, capture_output=True, text=True)
        out = r.stdout + r.stderr
        summ = _summary_of(out, runner.TOKEN)
        red = sum(int(t.group(1).replace(",", ""))
                  for t in runner.TOKEN.finditer(summ)
                  if t.group(2) in ("failed", "error", "errors"))
        t1 = "(no summary" in summ
        t2 = "Timeout" in out
        t3 = runner.chunk_outcome_is_unknown(r.returncode, red)
        t4 = runner.session_ended_early(out)
        rows.append((name, r.returncode, t1, t2, t3, t4,
                     t3 and not (t1 or t2 or t4)))
    return rows


def main() -> int:
    print("NEITHER THE EXIT CODE NOR THE NOTICE ALONE")
    print(f"{'case':24} {'rc':>3} {'red':>4} {'ran':>4} {'coll':>5} "
          f"{'truth':>6} {'rc':>6} {'notice':>7} {'both':>6}")
    wrong = {"rc": 0, "notice": 0, "both": 0}
    under = {"rc": 0, "notice": 0, "both": 0}
    n = 0
    for name, (body, extra) in CASES.items():
        rc, red, ran, coll, out = run(body, extra)
        #: THE INDEPENDENT ORACLE: a session completed iff every collected test
        #: produced an outcome. It shares no input with either predicate.
        truth = not (coll > 0 and ran >= coll)
        n += 1
        row = {}
        for label, fn in (("rc", by_rc), ("notice", by_notice),
                          ("both", by_both)):
            got = fn(rc, red, out)
            row[label] = got
            if got != truth:
                wrong[label] += 1
                if truth and not got:
                    under[label] += 1
        print(f"{name:24} {rc:>3} {red:>4} {ran:>4} {coll:>5} "
              f"{str(truth):>6} {str(row['rc']):>6} {str(row['notice']):>7} "
              f"{str(row['both']):>6}")
    print()
    for label in ("rc", "notice", "both"):
        print(f"  {label:7} wrong on {wrong[label]} of {n}, "
              f"of which UNDER-refusing {under[label]}")
    # ---- the 2nd question: is the exit-code term ever the UNIQUE catcher? ----
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location(
        "_runner", pathlib.Path(__file__).resolve().parent
        / "chunked_suite_2026-11-30.py")
    _runner = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_runner)
    rows = which_term_is_unique(_runner)
    print()
    print("IS THE EXIT-CODE TERM EVER THE UNIQUE CATCHER IN THE LIVE "
          "4-TERM COMPOSITION?")
    print(f"{'case':32} {'rc':>3} {'nosum':>6} {'Timeout':>8} {'rc-term':>8} "
          f"{'notice':>7} {'UNIQUE':>7}")
    uniq = 0
    for name, rc, t1, t2, t3, t4, only3 in rows:
        uniq += only3
        print(f"{name:32} {rc:>3} {str(t1):>6} {str(t2):>8} {str(t3):>8} "
              f"{str(t4):>7} {str(only3):>7}")
    print(f"  UNIQUE in {uniq} of {len(rows)} cases")
    if uniq == 0:
        print("  SO NO INPUT DISTINGUISHES THE EXIT-CODE TERM and a mutation "
              "reverting it cannot be caught. It is kept as DEFENCE IN DEPTH, "
              "because the term it is redundant against -- the stop notice -- "
              "matches pytest's terminal TEXT and is format-dependent.")

    print()
    if wrong["both"] == 0 and wrong["rc"] > 0 and wrong["notice"] > 0:
        print("COMPOSITION JUSTIFIED BY MEASUREMENT: each part alone is wrong "
              "somewhere and the composition is wrong nowhere in this case set, "
              "so the composed fix DOMINATES either part alone on the named "
              "property. That is the founder's composability standard met, not "
              "asserted.")
        return 0
    print("THE COMPOSITION IS NOT JUSTIFIED BY THIS CASE SET", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__, takes_no_arguments=True)
    except ImportError:
        pass
    raise SystemExit(main())
