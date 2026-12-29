"""A6: the Python-only code tools are bypassed on a prose target.

THE DEFECT
----------
Five B-Cell specialist verifiers take a file PATH and hand it to a tool that
assumes the path is Python source: mypy, ruff, bandit, dis, crosshair. The
router at `_specialist_b_cell_dispatch` passed `finding.target_file` straight
through with no check on what kind of file it was.

Handed a markdown document none of the five refuse. Three of them ANSWER, and
answer definitively. Measured on this machine, 2026-08-01, and re-measured by
the first three tests below with the guard disabled:

    ruff      declines the non-.py path, exits 0, prints "All checks passed!"
              -> the wrapper counts that line as a violation
              -> CONFIRMED, confidence 0.80
    bandit    cannot parse it, files that under "errors", returns results=[]
              and exits 0 -> SEC_CLEAN -> REJECTED, confidence 0.75
    mypy      parses the prose as source, reports "Leading zeros in decimal
              integer literals" -> TYPE_ERROR -> CONFIRMED, confidence 0.85
    dis       SyntaxError -> UNCERTAIN
    crosshair ModuleNotFoundError -> UNCERTAIN

So on every prose target, every code-quality and every type finding was
silently CONFIRMED by a tool that never read the file, and every security
finding was REJECTED by a tool that returned an empty result set because it
could not parse it. None of that appears anywhere as an error. It appears as
verification.

A SECOND DEFECT, FOUND HERE AND LEFT ALONE
------------------------------------------
The ruff reading above is not really about prose. `_verify_lint_check` treats
every non-blank line of ruff's stdout as a violation, and ruff prints "All
checks passed!" on success — so the wrapper returns CONFIRMED at 0.80 for a
CLEAN Python file as well, and its LINT_CLEAN branch is unreachable. That is
a live defect on the cs_software domain, which is in LIVE_SPECIALIST_DOMAINS
and routes code_structural to lint_check. It is out of scope for A6 and is
reported, not changed here: altering a verifier's verdict on the Python path
is a change to the experiments that already converged.

THE FIX
-------
The target-type check happens BEFORE the tool is invoked, in code, at two
levels — the router and each verifier — and reports NOT_APPLICABLE: a verdict
string that is neither a pass nor a fail, carries zero confidence, and
contributes zero weight to every consensus path in the module.

Not in a config file. The launcher has silently dropped config keys six
times, and a dropped target-type declaration would put mypy straight back on
the markdown.

WHAT THESE TESTS PIN
--------------------
  * the defect is real (guard disabled -> the three false verdicts reappear);
  * with the guard, all five report NOT_APPLICABLE and do not run;
  * the router bypasses them and says so, without disturbing the non-file
    tools or the Python path;
  * NOT_APPLICABLE cannot become a rejection or a confirmation downstream;
  * a file tool added to the manifest in future without a guard fails a test.
"""
from __future__ import annotations

import inspect
import json
import re
import subprocess
import sys
import types
from pathlib import Path

import pytest

_root = Path(__file__).resolve().parents[2]
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

import bench.checked_calculation as cc  # noqa: E402
import bench.immune_agents as ia  # noqa: E402
from bench.dm._types import Finding  # noqa: E402
from bench.immune_agents import (  # noqa: E402
    NOT_APPLICABLE_VERDICT,
    CellType,
    ClaimType,
    TriagedFinding,
    _PYTHON_ONLY_FILE_TOOLS,
    _specialist_b_cell_dispatch,
    _verify_bytecode_analysis,
    _verify_lint_check,
    _verify_security_scan,
    _verify_symbolic_execution,
    _verify_type_check,
    helper_t_cell_synthesize,
    helper_t_v2,
)

# The shape of an Exp 48-53 target: claims in prose, code in fences. The
# "032" is not decoration — it is the token that makes mypy report a syntax
# error, which is what the wrapper reads as a confirmed type finding.
DOC = """# Reference SW-21-REF-04

**ZC-01.** Offsets are 032 and 0100 in the table; the retry budget is 3.

```python
import subprocess

def run(cmd):
    return subprocess.call(cmd, shell=True)
```
"""

CLAIM = "the retry budget is 3 attempts, not 4"


@pytest.fixture
def prose(tmp_path):
    p = tmp_path / "SW-21-REF-04.md"
    p.write_text(DOC, encoding="utf-8")
    return str(p)


@pytest.fixture
def pysrc(tmp_path):
    p = tmp_path / "target.py"
    p.write_text("def f(a: int) -> int:\n    return a + 1\n", encoding="utf-8")
    return str(p)


def _finding(fid="C0031", target_file="", desc=CLAIM) -> Finding:
    return Finding(
        finding_id=fid, model_id="CC2", round_idx=0, flaw_class=2,
        severity=0.8, abstraction_index=0.5, description=desc,
        target_file=target_file,
    )


def _triaged(target_file, claim_type=ClaimType.CODE_STRUCTURAL, fid="C0031"):
    return TriagedFinding(
        finding=_finding(fid=fid, target_file=target_file),
        claim_type=claim_type,
        extracted_claim=CLAIM,
    )


@pytest.fixture
def guard_disabled(monkeypatch):
    """Reverts A6 in-process, to re-measure what it prevents."""
    monkeypatch.setattr(ia, "is_python_target", lambda _p: True)


# ═══════════════════════════════════════════════════════════════════════════
# 1. The defect is real — the same tests, with the guard reverted
# ═══════════════════════════════════════════════════════════════════════════


class TestTheDefectIsReal:
    """Each of these FAILS to be alarming only because the guard is off.

    If one of them ever stops reproducing, the tool's own behaviour changed
    and the corresponding claim in the source comments is stale — fix the
    comment, do not delete the guard.
    """

    def test_without_the_guard_ruff_decides_a_finding_it_never_read(
            self, prose, guard_disabled):
        """RE-MEASURED 2026-08-01 23:15, exactly as this test instructed.

        It originally asserted CONFIRMED, and named the mechanism: ruff declines
        the .md path and prints "All checks passed!", and the wrapper counted
        that success line as a violation. It carried its own instruction — "if
        this stops holding, _verify_lint_check's stdout parsing was fixed and
        this test should be re-measured, not deleted". The B3 repair
        (immune_agents.py, 2026-08-01) fixed exactly that parsing, so the
        direction has moved: rc==0 now reads as clean, and the verdict is
        REJECTED rather than CONFIRMED.

        That is not a smaller defect, only a differently-signed one. Before, a
        tool that never opened the document voted to CONFIRM the finding and
        inflated its severity. Now it votes to DISMISS it. The property this
        test exists to pin is unchanged and is the one that matters: with the
        A6 guard removed, a tool that did not read the document still returns a
        DEFINITIVE verdict on it, at high confidence.

        The guard is what prevents both signs. It is on in every real run; this
        test removes it deliberately to measure what it is worth.
        """
        v = _verify_lint_check(CLAIM, prose)
        assert v.verdict in ("CONFIRMED", "REJECTED"), (
            "the defect is a DEFINITIVE verdict from a tool that never read the "
            f"document — either sign. Got {v.verdict}: {v.evidence[:200]}")
        assert v.verdict != "UNCERTAIN", (
            "UNCERTAIN would mean the wrapper had noticed it learned nothing; "
            "it has not, and that is the point of the guard")
        assert v.confidence >= 0.7, (
            "and it is not hedged — it is asserted at high confidence")
        assert "LINT_CLEAN" in v.evidence, (
            "post-B3 the verdict is built from ruff's rc==0, which on a .md "
            "path means 'I found no Python files to check', not 'this document "
            "is clean'. If this stops holding, re-measure again — do not "
            "delete the guard")

    def test_without_the_guard_bandit_rejects_a_finding_it_never_read(
            self, prose, guard_disabled):
        v = _verify_security_scan(CLAIM, prose)
        assert v.verdict == "REJECTED", (
            "expected the measured defect: bandit returns results=[] on a file "
            f"it cannot parse. Got {v.verdict}: {v.evidence[:200]}")
        assert v.confidence >= 0.7

    def test_without_the_guard_mypy_confirms_a_finding_from_a_paragraph(
            self, prose, guard_disabled):
        v = _verify_type_check(CLAIM, prose)
        assert v.verdict == "CONFIRMED", (
            "expected the measured defect: mypy parses prose as source and "
            f"reports a syntax error. Got {v.verdict}: {v.evidence[:200]}")
        assert "Leading zeros" in v.evidence or "syntax" in v.evidence.lower()


# ═══════════════════════════════════════════════════════════════════════════
# 2. With the guard: bypassed, and said out loud
# ═══════════════════════════════════════════════════════════════════════════


_FILE_VERIFIERS = [
    ("mypy", _verify_type_check),
    ("ruff", _verify_lint_check),
    ("bandit", _verify_security_scan),
    ("dis", _verify_bytecode_analysis),
    ("crosshair", _verify_symbolic_execution),
]


class TestEachVerifierBypasses:

    @pytest.mark.parametrize("tool,fn", _FILE_VERIFIERS,
                             ids=[t for t, _ in _FILE_VERIFIERS])
    def test_verdict_is_not_applicable(self, tool, fn, prose):
        v = fn(CLAIM, prose)
        assert v.verdict == NOT_APPLICABLE_VERDICT, (
            f"{tool} must report NOT_APPLICABLE on a prose target, not "
            f"{v.verdict}")

    @pytest.mark.parametrize("tool,fn", _FILE_VERIFIERS,
                             ids=[t for t, _ in _FILE_VERIFIERS])
    def test_it_is_neither_a_pass_nor_a_fail(self, tool, fn, prose):
        v = fn(CLAIM, prose)
        assert v.verdict not in ("CONFIRMED", "REJECTED", "DUPLICATE"), (
            f"{tool} produced a decision about a file it cannot read")
        assert v.confidence == 0.0

    @pytest.mark.parametrize("tool,fn", _FILE_VERIFIERS,
                             ids=[t for t, _ in _FILE_VERIFIERS])
    def test_the_tool_did_not_run(self, tool, fn, prose):
        """Bypassed, not invoked-and-second-guessed. crosshair alone costs
        seconds per call; on a 300-finding round that is the whole budget."""
        v = fn(CLAIM, prose)
        assert v.elapsed_s == 0.0
        assert "not_applicable" in v.tool_used

    @pytest.mark.parametrize("tool,fn", _FILE_VERIFIERS,
                             ids=[t for t, _ in _FILE_VERIFIERS])
    def test_it_names_the_target_and_the_reason(self, tool, fn, prose):
        v = fn(CLAIM, prose)
        assert "SW-21-REF-04.md" in v.evidence
        assert "not a Python source file" in v.evidence

    def test_a_missing_path_still_reads_as_uncertain_not_not_applicable(self):
        """Deliberate boundary. 'No target was supplied' is a different
        statement from 'the target is the wrong kind', and the existing
        UNCERTAIN reading of the first one is truthful."""
        v = _verify_lint_check(CLAIM, "")
        assert v.verdict == "UNCERTAIN"
        assert "no valid file_path" in v.evidence

    @pytest.mark.parametrize("tool,fn", _FILE_VERIFIERS,
                             ids=[t for t, _ in _FILE_VERIFIERS])
    def test_a_python_target_is_untouched(self, tool, fn, pysrc):
        v = fn(CLAIM, pysrc)
        assert v.verdict != NOT_APPLICABLE_VERDICT, (
            f"{tool} must still run on real Python — this change must be "
            "invisible to the code experiments")


# ═══════════════════════════════════════════════════════════════════════════
# 3. The router — where A6 is actually specified
# ═══════════════════════════════════════════════════════════════════════════


_CFG_FILE_TOOLS = {
    "immune": {
        "verification_tools": {
            "code_structural": ["type_checker", "lint_check"],
            "code_behavioral": ["security_scan", "symbolic_execution"],
        },
    },
}


class TestRouterBypassesOnProse:

    def test_no_definitive_verdict_survives_a_prose_target(self, prose):
        verdicts = _specialist_b_cell_dispatch([_triaged(prose)], _CFG_FILE_TOOLS)
        assert verdicts, "the bypass must be reported, not swallowed"
        for v in verdicts:
            assert v.verdict == NOT_APPLICABLE_VERDICT, (
                f"router let {v.tool_used} decide on a prose target: "
                f"{v.verdict}")

    def test_every_configured_file_tool_is_accounted_for(self, prose):
        verdicts = _specialist_b_cell_dispatch([_triaged(prose)], _CFG_FILE_TOOLS)
        tools = {v.tool_used for v in verdicts}
        assert tools == {"mypy:not_applicable", "ruff:not_applicable"}, (
            "each bypassed tool gets its own record, so the report shows what "
            f"was not done. Got {tools}")

    def test_the_records_carry_the_finding_id(self, prose):
        verdicts = _specialist_b_cell_dispatch([_triaged(prose)], _CFG_FILE_TOOLS)
        assert all(v.finding_id == "C0031" for v in verdicts)
        assert all(v.cell_type == CellType.B_CELL for v in verdicts)

    def test_a_python_target_still_gets_its_tools_run(self, pysrc):
        verdicts = _specialist_b_cell_dispatch([_triaged(pysrc)], _CFG_FILE_TOOLS)
        assert verdicts
        assert not any(v.verdict == NOT_APPLICABLE_VERDICT for v in verdicts), (
            "the Python path must be untouched by A6")

    def test_non_file_tools_are_unaffected_by_a_prose_target(self, prose):
        """sympy does not read the target file, so a .md target is irrelevant
        to it. Bypassing on target type must not disable the tools that can
        still decide a prose claim — those are the ones Exp 48 and 49
        converged on."""
        tf = TriagedFinding(
            finding=_finding(fid="M1", target_file=prose, desc="sqrt(4) = 3"),
            claim_type=ClaimType.MATHEMATICAL,
            extracted_claim="sqrt(4) = 3",
        )
        cfg = {"immune": {"verification_tools": {"mathematical": ["sympy"]}}}
        verdicts = _specialist_b_cell_dispatch([tf], cfg)
        assert verdicts
        assert verdicts[0].verdict in ("CONFIRMED", "REJECTED", "UNCERTAIN")
        assert verdicts[0].verdict != NOT_APPLICABLE_VERDICT

    def test_a_substantive_verdict_still_comes_first(self, prose):
        """Existing callers read verdicts[0]. A bypass record must not
        displace the tool that actually looked."""
        cfg = {"immune": {"verification_tools": {
            "mathematical": ["sympy", "type_checker"]}}}
        tf = TriagedFinding(
            finding=_finding(fid="M2", target_file=prose, desc="2 + 2 = 4"),
            claim_type=ClaimType.MATHEMATICAL,
            extracted_claim="2 + 2 = 4",
        )
        verdicts = _specialist_b_cell_dispatch([tf], cfg)
        assert verdicts[0].verdict != NOT_APPLICABLE_VERDICT


# ═══════════════════════════════════════════════════════════════════════════
# 4. NOT_APPLICABLE cannot turn into a decision downstream
# ═══════════════════════════════════════════════════════════════════════════


class TestItCannotBecomeAVerdict:

    def test_helper_t_v1_leaves_such_a_finding_uncertain(self, prose):
        tf = _triaged(prose)
        verdicts = _specialist_b_cell_dispatch([tf], _CFG_FILE_TOOLS)
        final, conf = helper_t_cell_synthesize([tf], verdicts)
        assert final["C0031"] == "UNCERTAIN", (
            "a finding whose only verdicts are 'the tool could not read this' "
            f"must stay undecided, got {final['C0031']}")
        assert conf["C0031"] == 0.0

    def test_helper_t_v2_leaves_such_a_finding_uncertain(self, prose):
        tf = _triaged(prose)
        verdicts = _specialist_b_cell_dispatch([tf], _CFG_FILE_TOOLS)
        final, _ = helper_t_v2([tf], verdicts)
        assert final["C0031"] == "UNCERTAIN"

    def test_it_cannot_outweigh_a_tool_that_did_look(self, prose):
        """Zero confidence, so a real reading always wins the aggregation."""
        tf = _triaged(prose)
        na = _specialist_b_cell_dispatch([tf], _CFG_FILE_TOOLS)
        real = ia.CellVerdict(
            cell_type=CellType.CYTOTOXIC_T, finding_id="C0031", verdict="CONFIRMED",
            confidence=0.8, evidence="falsifier: computed value differs",
            tool_used="falsifier", elapsed_s=1.0,
        )
        final, _ = helper_t_cell_synthesize([tf], na + [real])
        assert final["C0031"] == "CONFIRMED"


# ═══════════════════════════════════════════════════════════════════════════
# 5. A future file tool cannot be added without a guard
# ═══════════════════════════════════════════════════════════════════════════


class TestTheGuardCoversTheWholeManifest:

    def test_every_file_based_tool_is_listed_as_python_only(self):
        manifest = ia._load_tool_manifest()
        assert manifest, "tool manifest must load"
        needs_file = {n for n, e in manifest.items() if e.get("needs_file")}
        missing = needs_file - set(_PYTHON_ONLY_FILE_TOOLS)
        assert not missing, (
            f"file-based tools absent from _PYTHON_ONLY_FILE_TOOLS: {missing}. "
            "Every tool that takes a path must declare whether it can read "
            "anything other than Python.")

    def test_every_file_based_verifier_checks_the_target_type(self):
        manifest = ia._load_tool_manifest()
        unguarded = []
        for name, entry in manifest.items():
            if not entry.get("needs_file"):
                continue
            fn = getattr(ia, entry["verifier"], None)
            assert fn is not None, f"{name}: verifier {entry['verifier']} missing"
            if "is_python_target" not in inspect.getsource(fn):
                unguarded.append(f"{name} -> {entry['verifier']}")
        assert not unguarded, (
            "file-based verifiers with no target-type guard: "
            f"{unguarded}. The router guard alone is not enough — these are "
            "called directly elsewhere.")

    def test_the_router_guards_before_it_dispatches(self, prose, monkeypatch):
        """The file-based verifier is NEVER CALLED on a prose target.

        CONVERTED FROM A SOURCE-TEXT ASSERTION, 2026-10-31. It used to locate
        `if entry.get("needs_file"):` and `v = verifier_fn(tf.extracted_claim,
        target_file)` in the router's own source and assert `is_python_target`
        sat between them. That is a positional check over text, and when the
        invocation was extracted into a helper on 2026-10-31 the literal
        vanished and the test raised `ValueError: substring not found` -- it
        punished a refactor without the guarded property having changed at all.

        The INTENT is preserved verbatim from the original assertion message:
        "the tool is never invoked on a target it cannot read". That is a
        behavioural claim, so it is now measured behaviourally -- the verifier
        is replaced by a recorder and the dispatch is run. This is strictly
        stronger than the text check: it would also catch a guard that sat in
        the right place and did not work.
        """
        calls = []

        def _recording_type_check(claim, file_path=""):
            calls.append((claim, file_path))
            raise AssertionError(
                "mypy's verifier was invoked on a prose target: the router "
                "guard did not bypass it")

        monkeypatch.setattr(ia, "_verify_type_check", _recording_type_check)
        cfg = {"immune": {"verification_tools": {
            "mathematical": ["type_checker"]}}}
        tf = TriagedFinding(
            finding=_finding(fid="G1", target_file=prose, desc="2 + 2 = 4"),
            claim_type=ClaimType.MATHEMATICAL,
            extracted_claim="2 + 2 = 4",
        )
        verdicts = _specialist_b_cell_dispatch([tf], cfg)
        assert calls == [], f"the verifier was called {len(calls)} time(s)"
        assert any(v.verdict == NOT_APPLICABLE_VERDICT for v in verdicts), (
            "the bypass must be RECORDED, not silently skipped: "
            f"{[v.verdict for v in verdicts]}")

    def test_a_python_target_still_reaches_the_verifier(self, tmp_path,
                                                        monkeypatch):
        """ANTI-VACUITY CONTROL for the test above.

        A router that bypassed EVERYTHING would pass that test trivially. This
        asserts the guard is selective: on a real Python target the verifier is
        reached.
        """
        calls = []

        def _recording_type_check(claim, file_path=""):
            calls.append((claim, file_path))
            return ia.CellVerdict(
                cell_type=ia.CellType.B_CELL, finding_id="",
                verdict="UNCERTAIN", confidence=0.0, evidence="recorded",
                tool_used="mypy", elapsed_s=0.0)

        py = tmp_path / "SW-21-REF-04.py"
        py.write_text("x = 1\n", encoding="utf-8")
        monkeypatch.setattr(ia, "_verify_type_check", _recording_type_check)
        cfg = {"immune": {"verification_tools": {
            "mathematical": ["type_checker"]}}}
        tf = TriagedFinding(
            finding=_finding(fid="G2", target_file=str(py), desc="2 + 2 = 4"),
            claim_type=ClaimType.MATHEMATICAL,
            extracted_claim="2 + 2 = 4",
        )
        _specialist_b_cell_dispatch([tf], cfg)
        assert len(calls) == 1, (
            "the verifier was NOT reached on a Python target, so the bypass "
            "test above could pass vacuously")


# ═══════════════════════════════════════════════════════════════════════════
# On a prose target the specialist calculates (2026-12-28)
# ═══════════════════════════════════════════════════════════════════════════

RACK = """# Notes on a rack

**TP-01.** The rack carries 12 modules of 4.5 kg, so its load is 58 kg.

**TP-02.** Half of it, 6 modules of 4.5 kg, weighs 27 kg.

**TP-03.** The stored energy, 2.0 bar times 3.0 L, is 600 W.

**TP-04.** The weighings 4.1, 4.4 and 4.9 scatter with a standard deviation of 0.33.

**TP-05.** The lamp is lit whenever the pump runs. The lamp is lit, so the pump runs.
"""
LOAD = "The rack carries 12 modules of 4.5 kg, so its load is 58 kg."
HALF = "Half of it, 6 modules of 4.5 kg, weighs 27 kg."


def _check(accused, says, should, *names):
    return {"accused": accused, "names": list(names), "text_says": says, "should_say": should}


#: what is accused and by which 2 comparisons, what the finding says, the verdict, and words that its evidence holds
CALCULATED = {
    "a wrong product": (_check(LOAD, '12*Q("4.5 kg") == Q("58 kg")', '12*Q("4.5 kg") == Q("54 kg")'),
                        "12 times 4.5 kg is 54 kg", "CONFIRMED", "does not hold"),
    "a right one": (_check(HALF, '6*Q("4.5 kg") == Q("27 kg")', '6*Q("4.5 kg") == Q("31 kg")'),
                    "it weighs 31 kg", "REJECTED", "holds"),
    "a wrong unit": (_check("The stored energy, 2.0 bar times 3.0 L, is 600 W.", 'Q("2.0 bar")*Q("3.0 L") == Q("600 W")',
                            'Q("2.0 bar")*Q("3.0 L") == Q("600 J")'), "an energy: 600 J", "CONFIRMED", ""),
    "statistics": (_check("The weighings 4.1, 4.4 and 4.9 scatter with a standard deviation of 0.33.", "sd(d) == 0.33",
                          "sd(d) == 0.40", ["d", "[4.1, 4.4, 4.9]"]), "of a sample: 0.40", "CONFIRMED", "0.40"),
    "a conclusion": (_check("The lamp is lit, so the pump runs.", 'always("pump", given=["implies(pump, lamp)", "lamp"])',
                            'possible("not pump", given=["implies(pump, lamp)", "lamp"])'),
                     "it does not follow", "CONFIRMED", ""),
    "a number nobody wrote": (_check(LOAD, '12*Q("4.5 kg") == Q("61.5 kg")', '12*Q("4.5 kg") == Q("54 kg")'),
                              "it is 54 kg", "UNCERTAIN", "61.5 in `text_says` stands nowhere in the text"),
    "nothing computed": (_check(LOAD, 'Q("58 kg") == Q("58 kg")', 'Q("58 kg") == Q("54 kg")'), "it is 54 kg",
                         "UNCERTAIN", "nothing is computed"),
    "something with itself": (_check(LOAD, '12*Q("4.5 kg") == Q("58 kg")', '12*Q("4.5 kg") == 12*Q("4.5 kg")'), "it is not 58 kg",
                              "UNCERTAIN", "compared with itself"),
    "a sentence that is not there": (_check(LOAD.replace("58", "54"), '12*Q("4.5 kg") == Q("58 kg")',
                                            '12*Q("4.5 kg") == Q("54 kg")'), "54 kg", "UNCERTAIN", "was not found"),
    "the number of another sentence": (_check(HALF, '12*Q("4.5 kg") == Q("58 kg")', '12*Q("4.5 kg") == Q("54 kg")'),
                                       "54 kg", "UNCERTAIN", "does not state the number"),
    "both hold": (_check(HALF, '6*Q("4.5 kg") == Q("27 kg")', 'Q("27 kg")/Q("4.5 kg") == 6'), "6 modules", "UNCERTAIN",
                  "holds"),
    "a program": (_check(LOAD, '__import__("os").getcwd() == 58', '12*Q("4.5 kg") == Q("54 kg")'), "54 kg",
                  "UNCERTAIN", "not computed"),
}


class TestOnAProseTargetTheSpecialistCalculates:
    """The tools above read a finding's prose as a formula: in the exams of July they turned down 23 of 65 proven
    findings and told none of them from its correction. Now a model writes 2 comparisons and the harness computes."""

    @pytest.mark.parametrize("case", CALCULATED)
    def test_the_harness_decides_by_2_comparisons(self, case):
        check, finding, verdict, words = CALCULATED[case]
        got = cc.judge(check, RACK, finding)
        assert got["verdict"] == verdict and words in got["evidence"], got

    #: A wrong sentence, what is right, and the 2 comparisons. The right values are known without the calculator.
    KNOWN = [
        ("The spread of 2, 4, 4, 4, 5, 5, 7 and 9 is 2.00.", "it is 2.14, with n-1",
         "sd([2, 4, 4, 4, 5, 5, 7, 9]) == 2.00", "sd([2, 4, 4, 4, 5, 5, 7, 9]) == 2.14"),
        ("A closed gas at 2.00 bar and 20 degC reaches 4.00 bar at 40 degC.", "it reaches 2.14 bar",
         'Q("2.00 bar") * Q("40 degC") / Q("20 degC") == Q("4.00 bar")',
         'Q("2.00 bar") * Q("40 degC") / Q("20 degC") == Q("2.14 bar")'),
        ("A bath of 20.0 degC that warms by 15.0 K then has 45.0 degC.", "it has 35.0 degC",
         'Q("20.0 degC") + Q("15.0 K") == Q("45.0 degC")', 'Q("20.0 degC") + Q("15.0 K") == Q("35.0 degC")'),
        ("A force of 3 N over a time of 2 s is an energy, in J.", "it is an impulse, in kg*m/s",
         'same_kind(Q("3 N") * Q("2 s"), Q("J"))', 'same_kind(Q("3 N") * Q("2 s"), Q("kg*m/s"))'),
        ("The 2 loads, 100 N and 200 N, are nearly equal.", "1 is 2 times the other",
         'about(Q("100 N"), Q("200 N"))', 'Q("200 N") == 2 * Q("100 N")'),
        ("The molar mass of C6H12O6 is 190.2 g/mol.", "it is 180.2 g/mol",
         'molar_mass("C6H12O6") == Q("190.2 g/mol")', 'molar_mass("C6H12O6") == Q("180.2 g/mol")'),
        ("The sequence ATGGCCTAAGGG is read as MAG.", "it ends at the stop: MA",
         'translate("ATGGCCTAAGGG") == "MAG"', 'translate("ATGGCCTAAGGG") == "MA"'),
        ("Of 10 samples 8 passed, 0.800 with a Wilson interval from 0.552 to 0.943.", "it begins at 0.490",
         "ci_share(8, 10) == (0.552, 0.943)", "ci_share(8, 10) == (0.490, 0.943)"),
        ("With 9 degrees of freedom the 0.975 quantile of t is 1.960.", "it is 2.262",
         "t_quantile(0.975, 9) == 1.960", "t_quantile(0.975, 9) == 2.262"),
    ]

    def test_the_calculator_knows_what_is_known(self):
        """1 row for each kind of function. With the tolerance of `about`, the comparison of units or the stop
        codon broken, every test passed (seat `cc2`, 2026-12-29)."""
        text = "\n\n".join(wrong for wrong, *_ in self.KNOWN)
        got = cc.judge_all([{"finding_text": right, "accused": wrong, "names": [], "text_says": says,
                             "should_say": should} for wrong, right, says, should in self.KNOWN], text)
        assert [g["verdict"] for g in got] == ["CONFIRMED"] * len(self.KNOWN), got

    def test_a_calculation_that_does_not_end_costs_only_itself(self, monkeypatch):
        check = {**CALCULATED["a wrong product"][0], "finding_text": "54 kg"}
        done = cc.judge_all([check], RACK)
        late = cc.judge_all([check], RACK, seconds=0.01)
        assert [d["verdict"] for d in done + late] == ["CONFIRMED", "UNCERTAIN"], (done, late)
        assert "did not end in time" in late[0]["evidence"]
        real, asked, silent = cc.subprocess.run, [], 1

        def run(command, **kw):
            asked.append(len(json.loads(kw["input"])["checks"]))
            if len(asked) > silent:
                return real(command, **kw)
            raise cc.subprocess.TimeoutExpired(command, 1, output=(json.dumps(done[0]) + "\n").encode())
        monkeypatch.setattr(cc.subprocess, "run", run)
        got = cc.judge_all([check] * 4, RACK)          # the 2nd falls silent, and the 2 behind it are calculated
        assert ([g["verdict"] for g in got], asked) == (["CONFIRMED", "UNCERTAIN", "CONFIRMED", "CONFIRMED"], [4, 2])
        asked, silent = [], 9
        got = cc.judge_all([check] * 8, RACK)          # 3 that never end are enough
        assert asked == [8, 6, 4] and [g["evidence"][:40] for g in got[6:]] == ["not computed: 3 calculations before it di"[:40]] * 2, got

    def test_1_unusable_check_does_not_cost_the_others(self, tmp_path, monkeypatch):
        """"names" in another form than the one asked for ended the program that calculates, and every finding of the round
        stood as not calculated. And a text as the place of a limit was carried out as a program (seat `cc2`, 2026-12-29)."""
        right = {**CALCULATED["a wrong product"][0], "finding_text": "54 kg"}
        monkeypatch.setenv("MADE_UP_FILE", str(tmp_path / "ran"))      # a number in the formula would be refused by itself
        a_program = {**right, "text_says": """limit("x", "x", "__import__('os').system('touch $MADE_UP_FILE')") == Q("58 kg")"""}
        for odd, verdict in (({**right, "names": {"a": "[4.5, 4.7]"}}, "CONFIRMED"), ({**right, "names": [{"a": 1}]}, "UNCERTAIN"),
                             ({**right, "names": 7}, "UNCERTAIN"), (a_program, "UNCERTAIN")):
            got = cc.judge_all([odd, right], RACK)
            assert [g["verdict"] for g in got] == [verdict, "CONFIRMED"], (odd, got)
        assert not (tmp_path / "ran").exists()

    def test_what_cannot_be_used_is_asked_for_once_more(self):
        asked = []

        def ask(question):
            asked.append(question)
            check = CALCULATED["a wrong product" if len(asked) == 2 else "a sentence that is not there"][0]
            return "Here they are:\n```json\n" + json.dumps([{"finding": "F1", **check}]) + "\n```"
        got = cc.verdicts([{"finding": "F1", "finding_text": "it is 54 kg"},
                           {"finding": "F2", "finding_text": "a source is missing"}], RACK, ask)
        assert len(asked) == 2 and "F1: " in asked[1] and "copied from the text word for word" in asked[1]
        assert got["F1"]["verdict"] == "CONFIRMED" and "54 kg" in got["F1"]["check"]["should_say"], got
        assert got["F2"]["verdict"] == "UNCERTAIN" and "no comparison was written for it" in got["F2"]["evidence"], got
        nothing = cc.verdicts([{"finding": "F1", "finding_text": "it is 54 kg"}], RACK, lambda question: "")
        assert nothing["F1"]["evidence"] == cc.NO_ANSWER, nothing

    @pytest.mark.parametrize("again, verdict", [
        (CALCULATED["a right one"][0], "REJECTED"),
        (_check(HALF, '6*Q("4.5 kg") == Q("27 kg")', '2*6*Q("4.5 kg") == Q("54 kg")'), "UNCERTAIN"),
        ({"accused": "", "names": [], "text_says": "", "should_say": "", "why_not": "a matter of words"}, "UNCERTAIN"),
        (None, "UNCERTAIN")])
    def test_a_finding_is_turned_down_only_after_a_2nd_look(self, again, verdict):
        """2 of July's 65 proven findings were turned down at the 1st try, 1 of them because the comparison left out
        the finding's own factor. The 27 wrong findings of 2 made-up texts were still turned down after the 2nd look."""
        asked = []

        def ask(question):
            asked.append(question)
            check = CALCULATED["a right one"][0] if len(asked) == 1 else again
            return json.dumps([{"finding": "F1", **check}]) if check else ""
        got = cc.verdicts([{"finding": "F1", "finding_text": "both halves weigh 54 kg, not 31 kg"}], RACK, ask)["F1"]
        assert len(asked) == 2 and "so the finding would be turned down" in asked[1], asked[1:]
        assert "could not be used" not in asked[1]
        assert got["verdict"] == verdict and (again or got["evidence"] == cc.NO_ANSWER), got

    def test_many_findings_go_out_in_parts(self):
        sizes = []
        got = cc.verdicts([{"finding": f"F{n}", "finding_text": "w"} for n in range(45)], RACK,
                          lambda question: sizes.append(question.count("### F")) or "[]")
        assert sizes == [20, 20, 20, 20, 5, 5] and len(got) == 45, sizes

    def _round(self, monkeypatch, path, findings, **more):
        """1 round of the cells; what a model would be asked is answered here, and the investigators are left out."""
        rows = [{"finding": "F1", **CALCULATED["a wrong product"][0]}, {"finding": "F2", **CALCULATED["a right one"][0]},
                {"finding": "F3", "accused": "", "names": [], "text_says": "", "should_say": "", "why_not": "a source"}]
        said = []
        monkeypatch.setattr(ia, "_get_claude_cli", lambda: "claude")
        monkeypatch.setattr(ia, "_ask_claude", lambda prompt, *a, **k: said.append(prompt) or subprocess.CompletedProcess(
            [], 0, json.dumps(rows) if "You turn findings" in prompt else "LOGICAL\n0.90", ""))
        monkeypatch.setattr(ia, "b_cell_verify", lambda triaged: said.append("THE OLD TOOL") or [])
        return said, ia.run_immune_pipeline(findings, [], [str(path)], ct_enabled=False, ct_timeout=5, domain="physics",
                                            **more)

    def test_a_whole_round_on_a_prose_target(self, monkeypatch, tmp_path):
        """Every verdict is the calculation's, on a list of known false alarms that would have turned F1 down too, and
        what was calculated stands beside it. No type checker judges the repair of a sentence."""
        text = tmp_path / "rack.md"
        text.write_text(RACK, encoding="utf-8")
        monkeypatch.setattr(ia, "_verify_type_check", lambda *a: pytest.fail("a type checker was asked about prose"))
        findings = [_finding("F1", str(text), "TP-01: 12 times 4.5 kg is 54 kg, not 58 kg"),
                    _finding("F2", str(text), "TP-02 is wrong: 6 modules weigh 31 kg"),
                    _finding("F3", str(text), "TP-05 names no source for the behaviour of the lamp")]
        said, got = self._round(monkeypatch, text, findings, false_positive_db=[
            {"pattern": re.compile("54 kg"), "source": "made up", "expected_model": ""}])
        assert "THE OLD TOOL" not in said and got.tool_usage["checked_calculation"] == 3
        assert got.final_verdicts == {"F1": "CONFIRMED", "F2": "REJECTED", "F3": "UNCERTAIN"}, got.final_verdicts
        kept = {fid: next(v.check for v in cells if v.tool_used == "checked_calculation")
                for fid, cells in got.cell_verdicts.items()}
        assert "58 kg" in kept["F1"]["text_says"] and kept["F3"] == {"why_not": "a source"}, kept
        assert [f.finding_id for f in got.filtered_findings if f.verified] == ["F1"]

    def test_the_questions_of_a_round_share_1_limit(self, monkeypatch, tmp_path):
        """What has no answer by then is reported as not calculated and can be asked for after the run; past the limit of
        the whole stage nothing would tell of it. "The standing policy of the project has always been to run with the
        highest model version on the highest reasoning level we can get." (the founder, 2026-07-31)"""
        text, asked, now = tmp_path / "rack.md", [], [0.0]
        text.write_text(RACK, encoding="utf-8")

        def ask(prompt, timeout, *options, alone):
            asked.append((timeout, options[:4]))
            if timeout < 1700:
                raise subprocess.TimeoutExpired("claude", timeout)
            now[0] += 1700
            return subprocess.CompletedProcess([], 0, "[]", "")
        monkeypatch.setattr(ia, "_get_claude_cli", lambda: "claude")
        monkeypatch.setattr(ia, "_ask_claude", ask)
        monkeypatch.setattr(ia, "time", types.SimpleNamespace(monotonic=lambda: now[0]))
        said = ia.specialist_calculations([_triaged("rack.md", fid=f"F{n}") for n in range(25)], text)
        assert [seconds for seconds, _ in asked] == [1800.0, 1600.0, 1600.0, 1600.0], asked
        assert {options for _, options in asked} == {("--model", "opus", "--effort", "max")}
        assert len(said) == 25 and {v.evidence for v in said} == {cc.NO_ANSWER}, said[:2]

    def test_a_python_target_keeps_the_older_tools(self, monkeypatch, pysrc):
        said, got = self._round(monkeypatch, pysrc, [_finding("F1", pysrc)])
        assert "THE OLD TOOL" in said and "checked_calculation" not in got.tool_usage

    def test_2_findings_on_different_claims_are_no_repeats(self):
        """By their words alone 9 of the 60 repeats that the cells saw in the exams of July were on another claim."""
        words = "the value stated in {} does not follow from the numbers printed beside it, worked out again"
        first, other, again = (_triaged("rack.md", fid=fid) for fid in ("F1", "F2", "F3"))
        for tf, claim in ((first, "TP-01"), (other, "TP-02"), (again, "TP-01")):
            object.__setattr__(tf.finding, "description", words.format(claim))
        _, said = ia.nk_cell_v2([first, other, again], [])
        assert [v.finding_id for v in said if v.verdict == "DUPLICATE"] == ["F3"], said

    @pytest.mark.parametrize("decide, verdict", [(True, "REJECTED"), (False, "UNCERTAIN")])
    def test_a_pattern_and_a_late_round_only_note_on_prose(self, decide, verdict):
        """Both times the list of known false alarms ever turned a finding down, the finding had been proven."""
        late = _triaged("rack.md", fid="F2")
        for name, value in (("round_idx", 6), ("severity", 0.97), ("description", "the load of TP-01 is wrong")):
            object.__setattr__(late.finding, name, value)
        _, said = ia.nk_cell_v2([_triaged("rack.md", fid="F1"), late], [], patterns_decide=decide, false_positive_db=[
            {"pattern": re.compile("retry budget"), "source": "made up", "expected_model": ""}])
        assert {v.finding_id: v.verdict for v in said} == {"F1": verdict, "F2": verdict}, said
