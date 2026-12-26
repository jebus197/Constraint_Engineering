"""A producer that FAILED must report, and a reader must never call that a pass.

DRAFTED 2026-11-24; destination `bench/tests/`. Guards the 2 defects repaired by
`PATCH_the_crashed_producer_and_the_failopen_2026-11-24.py`, which are entries
B258 reporting a finding through an exit code and the fail-open found while
fixing it.

WHY IT EXISTS, MEASURED BEFORE A LINE OF THE FIX WAS WRITTEN.

`scripts/do_the_two_decision_surfaces_agree_2026-11-01.py` ran the report
generator with `check=True`. The generator exits 3 while 13 live items have no
authored detail, so the producer died with an unhandled `CalledProcessError`:
exit 1, 0 characters on standard output, 1,453 of traceback on standard error.

That mattered twice over, because `scripts/raise_an_entry_2026-11-02.py` reads
that producer at 2 separate places.

SURFACE 5 reads the last non-empty line of standard OUTPUT. A traceback goes to
standard ERROR, so the delivered record of a real and fully diagnosable failure
was the 6 characters `exit 1`.

SURFACE 7 reads the producer's TEXT, recovering entry codes with a pattern
anchored on an indented code followed by an arrow. It recovered 0 codes from the
traceback, and its branch for an absent code reported **PASS** with the stated
reason that the generator does not render the entry as a decision, so no
agreement is owed. The verdict was green and the reason was false. A positive
control recovers 2 of 2 codes from a healthy blob, so the 0 is attributable to
the crash rather than to a pattern that stopped matching.

These are 2 defects and not 1 composed fix. Fixing the crash makes the fail-open
rarer and does NOT fix it: any later failure of that producer turns surface 7
green again for every entry, silently.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
AGREE = ROOT / "scripts" / "do_the_two_decision_surfaces_agree_2026-11-01.py"
RAISE = ROOT / "scripts" / "raise_an_entry_2026-11-02.py"

#: Every exit code the producer DECLARES: 0 agree, 3 disagree, 4 the 2 tools
#: disagree, 5 could not determine. 1 is what an unhandled exception gives, and
#: it is the one value that must never appear.
DECLARED_CODES = {0, 3, 4, 5}


def _load(path: pathlib.Path, name: str):
    if not path.is_file():
        pytest.fail(f"the subject is missing: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return mod


def _fake_generator(root: pathlib.Path, body: str, code: int) -> None:
    """Write a stand-in report generator at the path the producer will run."""
    d = root / "scripts"
    d.mkdir(parents=True, exist_ok=True)
    (d / "morning_report_build_2026-10-12.py").write_text(
        "import sys\n"
        f"sys.stdout.write({body!r})\n"
        f"sys.exit({code})\n",
        encoding="utf-8")


HEALTHY = ("## 1. Decisions that need you\n\n"
           "### 1. B255 the master task list is a findings log\n\n"
           "## 2. Work done this session\n")


@pytest.fixture(scope="module")
def agree():
    return _load(AGREE, "agree_guard_2026_11_24")


@pytest.fixture(scope="module")
def raiser():
    return _load(RAISE, "raise_guard_2026_11_24")


class TestTheProducerReportsInsteadOfDying:
    def test_it_always_puts_a_verdict_on_stdout(self):
        """THE STATE-INDEPENDENT INVARIANT, and the one that fails before the fix.

        Whether or not detail is currently authored, the producer must exit with
        a code it declares and must put a readable verdict on STANDARD OUTPUT,
        because that is the stream surface 5 reads.
        """
        r = subprocess.run([sys.executable, str(AGREE)], cwd=str(ROOT),
                           capture_output=True, text=True, timeout=900)
        assert r.returncode != 1, (
            f"the producer exited 1, which is an unhandled exception and not one "
            f"of its declared verdicts {sorted(DECLARED_CODES)}.\n"
            f"stderr tail:\n{r.stderr[-700:]}")
        assert r.returncode in DECLARED_CODES, (
            f"undeclared exit {r.returncode}; stdout tail:\n{r.stdout[-500:]}")
        assert r.stdout.strip(), (
            "the producer wrote NOTHING to stdout. Surface 5 of raise_an_entry "
            "reads the last non-empty stdout line, so this leaves the record as "
            "the bare words `exit N`.")
        assert "VERDICT" in r.stdout, (
            f"no verdict section on stdout:\n{r.stdout[-600:]}")

    def test_derived_raises_a_typed_refusal_when_the_generator_refuses(
            self, agree, tmp_path, monkeypatch):
        _fake_generator(tmp_path, "NO AUTHORED DETAIL for a live item: task:B255\n"
                                  "NO AUTHORED DETAIL for a live item: task:B256\n", 3)
        monkeypatch.setattr(agree, "REPO", tmp_path)
        with pytest.raises(agree.GeneratorRefused) as e:
            agree.derived()
        assert e.value.code == 3, f"the generator's exit code was lost: {e.value.code}"
        assert len(e.value.missing) == 2, (
            f"the missing-detail lines are the generator's own stated reason and "
            f"must be carried to the reader; got {e.value.missing}")

    def test_derived_refuses_when_the_anchors_are_absent_at_exit_zero(
            self, agree, tmp_path, monkeypatch):
        """ANTI-VACUITY ON MY OWN ADDED CONDITION. Testing the exit code alone
        would miss a generator that exits 0 while renaming its own section
        headings, and the `.index` calls downstream would then raise ValueError.
        """
        _fake_generator(tmp_path, "a report with completely different headings\n", 0)
        monkeypatch.setattr(agree, "REPO", tmp_path)
        with pytest.raises(agree.GeneratorRefused) as e:
            agree.derived()
        assert e.value.code == 0, "the exit code was 0; the ANCHORS are what failed"
        assert e.value.anchors_ok is False, (
            "the refusal does not record that the anchors were the cause, so a "
            "reader cannot tell a refusing generator from a renamed one")

    def test_derived_succeeds_on_a_healthy_generator(
            self, agree, tmp_path, monkeypatch):
        """ANTI-VACUITY. A `derived()` rewritten to raise unconditionally would
        pass both tests above."""
        _fake_generator(tmp_path, HEALTHY, 0)
        d = tmp_path / "experimental_notes" / "data"
        d.mkdir(parents=True, exist_ok=True)
        detail = d / "morning_report_decisions.json"
        detail.write_text(json.dumps({}), encoding="utf-8")
        monkeypatch.setattr(agree, "REPO", tmp_path)
        monkeypatch.setattr(agree, "DETAIL", detail)
        got = agree.derived()
        assert [i for i, _ in got] == ["B255"], (
            f"a healthy report must yield its decision set; got {got}")


class TestSurfaceSevenCannotPassOnAFailedProducer:
    def test_a_failed_producer_is_reported_unreadable(self, raiser):
        msg = raiser._producer_unreadable(1)
        assert msg is not None, (
            "an exit of 1 was called readable, which is the fail-open: surface 7 "
            "then parses a traceback, finds 0 entry codes, and reports PASS")
        assert "1" in msg, f"the exit code is not named in the reason: {msg!r}"

    def test_a_clean_producer_is_readable(self, raiser):
        """ANTI-VACUITY. A helper that always returned a reason would pass the
        test above and would refuse every entry for ever."""
        assert raiser._producer_unreadable(0) is None, (
            "a clean producer was called unreadable, so surface 7 could never "
            "be satisfied by anything")

    def test_the_helper_is_wired_into_check(self):
        """IS IT REACHED? A structural question, so answered structurally -- but
        the DECISION it makes is tested by execution in the 2 tests above.
        `additive-standard`: an addition nothing calls is not additive.
        """
        tree = ast.parse(RAISE.read_text(encoding="utf-8"))
        check = next((n for n in tree.body
                      if isinstance(n, ast.FunctionDef) and n.name == "check"), None)
        assert check is not None, "check() is gone from raise_an_entry"
        calls = [n for n in ast.walk(check)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                 and n.func.id == "_producer_unreadable"]
        assert len(calls) == 1, (
            f"_producer_unreadable is called {len(calls)} time(s) inside check(); "
            f"exactly 1 is expected, at surface 7")

    def test_surface_seven_is_false_when_the_agreement_producer_fails(
            self, raiser, monkeypatch):
        """THE COMPOSITE INVARIANT, end to end. Only the agreement producer's
        invocation is made to fail; every other subprocess passes through to the
        real one, so the rest of `check` does its ordinary work.
        """
        real = subprocess.run

        def fake(cmd, *a, **kw):
            if any("do_the_two_decision_surfaces_agree" in str(c) for c in cmd):
                return subprocess.CompletedProcess(
                    cmd, 1, stdout="", stderr="Traceback (most recent call last):\n"
                                              "subprocess.CalledProcessError: 3\n")
            return real(cmd, *a, **kw)

        monkeypatch.setattr(subprocess, "run", fake)
        rows = raiser.check("B255")
        seven = [r for r in rows if r[0].startswith("7.")]
        assert len(seven) == 1, f"surface 7 did not report once: {[r[0] for r in rows]}"
        name, ok, why = seven[0]
        assert ok is False, (
            f"SURFACE 7 REPORTED PASS WHILE THE PRODUCER IT READS EXITED 1.\n"
            f"reason given: {why!r}\n"
            f"That is the fail-open of 2026-11-24: 0 entry codes parsed from a "
            f"traceback, read as nothing being owed.")
        assert "exited 1" in why, (
            f"the reason does not name the producer's failure: {why!r}")
