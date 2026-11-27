"""The 4 defects the free `fable` seat found in the batch of 2026-11-26.

Round `batch_depth_and_domain_cut_2026-11-26`. The seat was dispatched on W1 to
W5 and returned, besides its verdicts on those, 4 defects the brief never named.
Each was reproduced by execution here before any repair was adopted, 2 were
found WORSE than reported, and 1 was PARTLY REFUTED -- which is why the test for
it asserts the message rather than the parse.

WHAT EACH ASSERTION DEFENDS, and the figure that made it worth defending:

* D3, the attribution declaration was case-insensitive. `re.I` meant any line
  opening with the word "Attribution" opted a file into the convention -- and
  Wolfram's terms REQUIRE exactly such a line, which this project writes beside
  every Wolfram-derived value. The seat measured 1 of 388 spoken files declared
  by accident; re-measured over a wider corpus at 4 of 767 = 0.005215, Wilson
  95% [0.002030, 0.013332] and Clopper-Pearson [0.001423, 0.013299], each on 2
  routes agreeing to 1.73e-18. 3 of those 4 are panel FULL_RECORD transcripts,
  which may not be edited to escape a rule. Producer:
  `scripts/the_attribution_flag_declared_files_by_accident_2026-11-26.py`.
  THE BOUNDS ABOVE REPLACE A TYPED PAIR THAT WAS WRONG IN THE 4TH DECIMAL --
  [0.002036, 0.013295] was written from memory before the producer existed, which
  is exactly why `measured-rate-travels-with-its-script` binds. The 4 genuine
  declarations all use the capitalised form and sit outside this corpus (they are
  spoken files on the Desktop), so dropping the flag loses none of them.

* D6a, `is_critical` decided on inputs it cannot decide. Reported for NaN;
  found worse on execution, because `inf` and `2.0` both returned **True**, so a
  severity above the scale was silently CRITICAL. NaN is the sharper case: every
  comparison against NaN is False, so a missing measurement rendered as "not
  critical" -- the None-read-as-False conflation that function's own docstring
  forbids, present in its last line.

* D5, the reader audit printed a verdict from a failed enumeration. In a non-git
  sandbox `git ls-files` returned 128, the loop ran 0 times, and the script
  printed "0 of 0 = nan" with a VERDICT and exit 0. "Nothing reads the list" is
  the strongest claim that script can make, and its own breakage delivered it.

* D6c, PARTLY REFUTED. The seat reported that a marker with its optional fields
  out of order loses the whole marker. True of the PARSE and false of the
  SILENCE: `check()` already reported the entry and exited 1, so the commit
  board would refuse it. The strict pattern is therefore KEPT --
  `test_the_check_catches_a_misordered_marker` pins that strictness on purpose
  and order-independence would retire a guard written to hold this hole shut.
  What was wrong is the diagnosis: "has no marker" sends a reader after an
  absent line when the line is present and misordered.
"""
import importlib
import importlib.util
import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def lint():
    sp = importlib.util.spec_from_file_location(
        "nvl_fable", REPO / "scripts" / "note_vagueness_lint.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["nvl_fable"] = m
    sp.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def tlm():
    sp = importlib.util.spec_from_file_location(
        "tlm_fable", REPO / "scripts" / "task_list_markers.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["tlm_fable"] = m
    sp.loader.exec_module(m)
    return m


# --------------------------------------------------------------------------- D3

def test_the_attribution_declaration_is_case_sensitive(lint):
    assert not (lint.ATTRIBUTION_DECLARATION.flags & re.I), (
        "re.I is back, so any line opening with the word 'Attribution' opts a "
        "file into the convention -- including the one Wolfram's terms require")


def test_a_wolfram_attribution_line_does_not_declare(lint):
    """THE DISCRIMINATING CASE. This exact sentence is a licence obligation this
    project writes, so it must not double as an opt-in."""
    wolfram = "Attribution: computed with Wolfram Language, local Wolfram Engine."
    assert not lint.ATTRIBUTION_DECLARATION.search(wolfram), wolfram
    assert lint.ATTRIBUTION_DECLARATION.search(
        "ATTRIBUTION. His comments open with a hash, mine with an asterisk."), (
        "the genuine capitalised declaration must still be recognised")


def test_the_founder_response_reader_shares_the_repaired_pattern():
    """The seat's sharpest point: the lint's pattern is loaded by the reader of
    HIS annotations, so an accidental declaration changed how his words parse."""
    sp = importlib.util.spec_from_file_location(
        "rfr_fable", REPO / "scripts" / "read_founder_responses_2026-10-11.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["rfr_fable"] = m
    sp.loader.exec_module(m)
    assert hasattr(m, "declares_attribution")
    assert m.declares_attribution(
        "Attribution: computed with Wolfram Language.") is False
    assert m.declares_attribution(
        "ATTRIBUTION. His comments open with a hash.") is True


# -------------------------------------------------------------------------- D6a

@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf"),
                                 -1.0, 2.0, 100.0, None, "x"])
def test_an_undecidable_severity_returns_none_not_a_boolean(bad):
    og = importlib.import_module("bench.ordinal_gate")
    verdict, why = og.is_critical(bad, "software")
    assert verdict is None, (
        f"is_critical({bad!r}) returned {verdict!r}; None is not False and a "
        f"severity that is not a number in [0, 1] cannot be decided")
    assert why


def test_nan_is_diagnosed_as_nan_not_merely_as_out_of_range():
    """★ FOUND BY THE REVERSION HARNESS. Removing the NaN branch left every
    assertion GREEN, because `0.0 <= nan <= 1.0` is already False and the range
    check returns None anyway. So the NaN branch is REDUNDANT for the verdict
    and load-bearing only for the DIAGNOSIS -- and the diagnosis is the point,
    because a NaN severity is a MISSING MEASUREMENT while an out-of-range one is
    a measurement on the wrong scale, and those need different repairs. The
    message is therefore what this asserts, which is what makes the branch
    reachable by a test at all."""
    og = importlib.import_module("bench.ordinal_gate")
    _v, why_nan = og.is_critical(float("nan"), "software")
    assert "NaN" in why_nan, why_nan
    assert "missing measurement" in why_nan.lower(), why_nan

    _v, why_range = og.is_critical(2.0, "software")
    assert "outside [0, 1]" in why_range, why_range
    assert why_range != why_nan, (
        "the 2 causes must be distinguishable, or the NaN branch earns nothing")


def test_the_attribution_declaration_paragraph_is_not_itself_accused(lint, tmp_path):
    """★ ALSO FOUND BY THE REVERSION HARNESS: the self-exemption had no test,
    so reverting it stayed green. A paragraph that STATES the convention cannot
    carry the marker it defines -- opening it with `* ` would assert the rule in
    the act of explaining it, and a first-time reader has not yet been told what
    the symbol means. The checker accused that paragraph in the first file ever
    written under the convention."""
    declaration = (
        "ATTRIBUTION. Every paragraph here opens with an asterisk and a space, "
        "marking it as written by the orchestrator model. Any paragraph opening "
        "with a hash symbol is a comment by the project founder.")

    #: THE PATH MUST LOOK LIKE A DELIVERED SPOKEN FILE OR THIS IS VACUOUS. A
    #: bare `tmp_path` is not under `experimental_notes/` and does not end in
    #: `_tts`, so `_is_tts` is False and `unattributed_paragraphs` returns [] for
    #: ANY content. 2 tests in the sibling guard passed that way before the
    #: offender case exposed them, and the first draft of THIS test repeated it.
    d = tmp_path / "CDSFL_tts"
    d.mkdir(exist_ok=True)

    f = d / "Spoken_Probe_2026-11-26.txt"
    f.write_text(chr(10).join([
        "A PROBE FILE", "",
        declaration, "",
        "* A properly marked paragraph of prose that should not be accused.",
        "",
    ]), encoding="utf-8")
    assert lint._is_tts(f), "precondition: the linter must see this as spoken"
    assert lint.declares_attribution(f.read_text()), (
        "precondition: the file must DECLARE, or the rule does not apply at all")
    found = lint.unattributed_paragraphs(f)
    assert found == [], f"the declaration or a marked paragraph was accused: {found}"

    bad = d / "Spoken_Probe_Bad_2026-11-26.txt"
    bad.write_text(chr(10).join([
        "A PROBE FILE", "",
        declaration, "",
        "This paragraph carries no marker at all and must be accused.",
        "",
    ]), encoding="utf-8")
    found = lint.unattributed_paragraphs(bad)
    assert len(found) == 1, (
        f"the exemption must not excuse an unmarked paragraph: {found}")
    assert "UNATTRIBUTED" in found[0][1]


def test_a_valid_severity_still_decides():
    """PRECONDITION. If everything returned None the test above would be vacuous."""
    og = importlib.import_module("bench.ordinal_gate")
    assert og.is_critical(0.70, "software")[0] is True
    assert og.is_critical(0.69, "software")[0] is False
    assert og.is_critical(0.0, "software")[0] is False
    assert og.is_critical(1.0, "software")[0] is True


# --------------------------------------------------------------------------- D5

def _load_audit(name):
    """Import the audit producer with a CLEAN argv.

    It validates `sys.argv` at import through `scripts/_cli_help.py` and refuses
    unrecognised arguments -- correctly, since that refusal is itself a project
    rule. Under pytest `sys.argv` carries pytest's own arguments, so importing it
    raised SystemExit(2) and the 2 refusal tests failed for a reason that had
    nothing to do with what they test. The argv is restored afterwards.
    """
    sp = importlib.util.spec_from_file_location(
        name, REPO / "scripts" / "audit_the_task_list_readers_2026-11-26.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    saved_argv, saved_path = sys.argv[:], sys.path[:]
    sys.argv = [str(REPO / "scripts" / "audit_the_task_list_readers_2026-11-26.py")]
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        sp.loader.exec_module(m)
    finally:
        sys.argv = saved_argv
        sys.path[:] = saved_path
    return m


def test_the_reader_audit_refuses_an_unknown_population(tmp_path):
    """A failed enumeration must not be reported as an empty one."""
    m = _load_audit("aud_fable")
    assert not (tmp_path / ".git").exists(), "precondition: not a git tree"
    m.REPO = tmp_path
    with pytest.raises(SystemExit) as exc:
        m.callers()
    assert "UNKNOWN rather than empty" in str(exc.value), str(exc.value)


def test_the_reader_audit_refuses_a_zero_denominator(monkeypatch):
    m = _load_audit("aud_fable2")
    monkeypatch.setattr(m, "callers", lambda: {})
    with pytest.raises(SystemExit) as exc:
        m.main()
    assert "0 live files" in str(exc.value), str(exc.value)


def test_the_reader_audit_still_reports_on_the_real_tree():
    """PRECONDITION for both refusals: the real run must not refuse."""
    r = subprocess.run(
        [sys.executable,
         str(REPO / "scripts" / "audit_the_task_list_readers_2026-11-26.py")],
        cwd=REPO, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-400:]
    assert "READERS THAT TOUCH THE PROSE BODY" in r.stdout
    assert "nan" not in r.stdout.lower(), r.stdout[-300:]


# -------------------------------------------------------------------------- D6c

def test_a_misordered_marker_is_diagnosed_as_misordered(tlm, tmp_path):
    """PARTLY REFUTED FINDING. The parse does lose the marker; the REPORT must
    say which repair is needed, and it said the wrong one."""
    p = tmp_path / "list.md"
    p.write_text(
        "**Z9. A probe entry whose parent field sits out of order.**\n"
        "<!-- task: Z9 | state: OPEN | status: LIVE | parent: B1 | "
        "evidence: x.py -->\n", encoding="utf-8")
    code, problems = tlm.check(p)
    assert code == 1, "the loss must still be caught -- it was never silent"
    assert len(problems) >= 1
    joined = " ".join(problems)
    assert "HAS a marker line that the parser cannot read" in joined, joined
    assert "ORDER-SENSITIVE" in joined, joined
    assert "has no marker" not in joined, (
        "the old message sent the reader after an absent line")


def test_a_genuinely_absent_marker_still_says_so(tlm, tmp_path):
    """THE DISCRIMINATING HALF. Both messages must exist, or the fix has merely
    renamed one case to the other."""
    p = tmp_path / "list.md"
    p.write_text("**Z8. A probe entry with genuinely no marker.**\n\nprose\n",
                 encoding="utf-8")
    _code, problems = tlm.check(p)
    joined = " ".join(problems)
    assert "has no marker" in joined, joined
    assert "ORDER-SENSITIVE" not in joined, joined


def test_the_strict_pattern_is_KEPT_because_a_guard_pins_it(tlm):
    """The finding was partly refuted, so the pattern must NOT have been
    loosened. `test_the_check_catches_a_misordered_marker` depends on this."""
    good = ("<!-- task: Z9 | state: DONE | status: COMMITTED | "
            "evidence: x.py | ruled: 2026-10-29 -->")
    bad = ("<!-- task: Z9 | state: DONE | status: COMMITTED | "
           "ruled: 2026-10-29 | evidence: x.py -->")
    assert tlm.MARKER.match(good)
    assert not tlm.MARKER.match(bad), (
        "the pattern was loosened; that retires a guard written to keep the "
        "silent-invisibility hole shut, and the finding did not warrant it")
