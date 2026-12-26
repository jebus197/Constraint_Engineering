"""The verdict census and the reader must agree, and the agreement must be won the RIGHT way.

THE DEFECT THIS GUARDS, found 2026-11-04. `claim_a_naive_grep_is_blind_to_some_of_them`
counted annotations over files chosen by `is_a_response_file` -- the BROAD READABILITY
predicate -- while `annotations()` yields them from `is_one_of_his_annotated_responses`,
which is strictly narrower. `scripts/cdsfl_recover.py` quotes the census in the FIRST READ
banner, so every session was told the founder had written 1,953 '#' verdicts of which 1,688
were invisible to grep. He wrote 839, of which 583 are. 1,114 of 1,953 -- 0.570405, Wilson
[0.548333, 0.592199] -- was not his writing, 1,103 of it from an 11 MiB PNG wearing a `.md`
extension (780) and a `.zip` (323).

THERE ARE 2 WAYS TO MAKE THE 2 FIGURES AGREE AND ONLY 1 OF THEM IS CORRECT. Narrowing the
ANNOTATION counts to his files is the fix. Narrowing READABILITY would also make them agree,
and would be a regression: the broad predicate feeds `binaries_wearing_a_text_extension` and
`unreadable_but_annotated`, the module's gap detectors, so narrowing it makes an unparseable
file stop being reported as a gap. This file therefore asserts BOTH the agreement AND that
the readability denominator stayed wide, so a future repair cannot satisfy it the wrong way.

THE ANTI-VACUITY CASE IS SYNTHETIC ON PURPOSE. Asserting a non-zero residue over the live
folder would turn this guard red the day he deletes the PNG, and a flaky guard is worse than
a red one. The mechanism is exercised against a temporary folder whose contents are known.

Producer: `scripts/the_census_counts_what_the_reader_excludes_2026-11-04.py`.
"""
import importlib.util
import pathlib
import re

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
READER = REPO / "scripts" / "read_founder_responses_2026-10-11.py"


def _load():
    spec = importlib.util.spec_from_file_location("_rfr_census", READER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def m():
    return _load()


@pytest.fixture(scope="module")
def census(m):
    return m.claim_a_naive_grep_is_blind_to_some_of_them()


@pytest.fixture(scope="module")
def his(m):
    """`annotations()` costs ~2.5 s over the live corpus and 4 tests want it.

    MODULE-SCOPED FOR COST, NOT CONVENIENCE. The commit gate's own header
    already carries a cost limit this project has measured it exceeding, so a
    guard that recomputes the same corpus 4 times is a cost nobody chose.
    """
    return m.annotations()


@pytest.fixture(scope="module")
def banner():
    """The FIRST READ line, computed ONCE.

    `_responses_label()` shells out to the reader with `--json`, so it costs
    ~12 s a call and 2 tests need it. Both assertions still run against the
    real label; only the subprocess is shared.
    """
    spec = importlib.util.spec_from_file_location(
        "_rec_census", REPO / "scripts" / "cdsfl_recover.py")
    rec = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rec)
    return rec._responses_label()


# ----------------------------------------------------------------- the invariant

def test_the_census_total_equals_what_the_reader_yields(census, his):
    """THE BROKEN INVARIANT. A producer and a consumer that disagree is the defect
    `execute-do-not-grep` names, so this CALLS both and compares outputs."""
    assert census["annotations_total"] == len(his)


def test_the_blind_count_cannot_exceed_the_total(census):
    assert census["annotations_in_blind_files"] <= census["annotations_total"]


def test_the_annotated_file_count_equals_the_reader_s_file_set(census, his):
    files = {a["file"] for a in his}
    assert census["annotated_files"] == len(files)


# ------------------------------------------- the agreement was won the right way

def test_the_readability_denominator_stayed_wide(m, census):
    """A future repair must not make the figures agree by narrowing READABILITY."""
    broad = [p for p in m.RESPONSES.glob("*") if m.is_a_response_file(p)]
    assert census["files"] == len(broad)
    narrow = [p for p in m.RESPONSES.glob("*")
              if m.is_one_of_his_annotated_responses(p)]
    assert len(broad) > len(narrow), (
        "readability has been narrowed to the his-writing set; the gap detectors "
        "`binaries_wearing_a_text_extension` and `unreadable_but_annotated` depend "
        "on it being wider")


def test_the_gap_detectors_still_use_the_broad_predicate(m):
    """Both read the same folder through readability, not through his-writing."""
    src = READER.read_text(encoding="utf-8")
    for fn in ("binaries_wearing_a_text_extension", "unreadable_but_annotated"):
        body = src.split(f"def {fn}(")[1].split("\ndef ")[0]
        assert "is_a_response_file" in body, fn
        assert "is_one_of_his_annotated_responses" not in body, fn


# ------------------------------------------------------- the residue is reported

def test_the_residue_is_named_not_merely_counted(census):
    named = sum(r["annotations"] for r in census["excluded_files"])
    assert census["annotations_excluded_as_not_his"] == named


def test_every_named_residue_entry_carries_its_evidence(census):
    for r in census["excluded_files"]:
        assert set(r) >= {"file", "annotations", "bytes", "suffix"}
        assert r["annotations"] > 0
        assert isinstance(r["file"], str) and r["file"]


def test_nothing_the_broad_pass_saw_is_silently_dropped(m, census):
    """his + residue == what the broad pass would have counted. Exact, by execution."""
    broad_total = 0
    for p in sorted(m.RESPONSES.glob("*")):
        if not m.is_a_response_file(p):
            continue
        broad_total += len(m._annotations_in(p))
    assert (census["annotations_total"]
            + census["annotations_excluded_as_not_his"]) == broad_total


# --------------------------------------------------- the mechanism, synthetically

def _plant(folder: pathlib.Path):
    """A folder holding 1 genuine annotated text file and 3 impostors."""
    (folder / "real_report_2026-01-01.txt").write_text(
        "SECTION 1.\nsome report prose here that is long enough\n"
        "# this is his verdict and it is conversational prose, at length\n"
        "# a second verdict from him, also prose and also long enough to count\n",
        encoding="utf-8")
    # A PNG wearing a .md extension, with markers after the signature.
    # ★ THE MARKERS MUST BE PROSE-SHAPED, with sentence punctuation. A `.md`
    # file's heading-shaped lines are filtered by `_looks_like_a_markdown_
    # heading`, so an earlier version of this fixture yielded 0 markers and the
    # impostor never reached the gate at all -- the test failed for a reason
    # that had nothing to do with the defect. His real annotations are
    # conversational prose, which is exactly why they survive that filter.
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
    for i in range(40):
        png += (f"\n# binary noise line {i}, not his writing, "
                f"and it ends in a stop.\n").encode()
    (folder / "screenshot_wearing_markdown.md").write_bytes(png)
    (folder / "archive.zip").write_bytes(
        b"PK\x03\x04" + b"\n# compressed noise masquerading as a verdict line\n" * 12)
    (folder / "notes.docx").write_bytes(
        b"PK\x03\x04" + b"\n# a foreign document, not one of his responses\n" * 5)


def test_the_census_excludes_an_impostor_and_names_it(m, tmp_path, monkeypatch):
    """THE ANTI-VACUITY CASE. Without the narrow gate the impostors are counted."""
    folder = tmp_path / "Responses"
    folder.mkdir()
    _plant(folder)
    monkeypatch.setattr(m, "RESPONSES", folder)

    c = m.claim_a_naive_grep_is_blind_to_some_of_them()
    assert c["files"] == 4, "all 4 are READABLE and the denominator must say so"
    assert c["annotated_files"] == 1, "only 1 of the 4 is his writing"
    assert c["annotations_total"] == len(m.annotations())
    assert c["annotations_total"] == 2
    assert c["annotations_excluded_as_not_his"] > 0
    named = {r["file"] for r in c["excluded_files"]}
    assert "screenshot_wearing_markdown.md" in named
    assert "archive.zip" in named


def test_the_impostors_would_dominate_without_the_gate(m, tmp_path, monkeypatch):
    """Quantifies what the gate prevents, so the guard is not merely structural."""
    folder = tmp_path / "Responses"
    folder.mkdir()
    _plant(folder)
    monkeypatch.setattr(m, "RESPONSES", folder)

    c = m.claim_a_naive_grep_is_blind_to_some_of_them()
    broad = c["annotations_total"] + c["annotations_excluded_as_not_his"]
    assert broad > 3 * c["annotations_total"], (
        f"the impostors contribute {c['annotations_excluded_as_not_his']} against "
        f"his {c['annotations_total']}; if this ratio is near 1 the fixture no "
        f"longer exercises the defect")


# ------------------------------------------------------------------- the banner

def test_the_first_read_banner_quotes_his_count(banner, his):
    """The FIRST READ line is where the wrong figure was actually read."""
    label = banner
    if "folder not present" in label:
        pytest.skip("Responses folder absent on this machine")
    n = re.search(r"—\s*(\d+)\s*'#' verdicts", label)
    assert n, f"banner shape changed, cannot locate the count: {label[:120]}"
    assert int(n.group(1)) == len(his)


def test_the_banner_names_the_exclusion_when_there_is_one(banner, census):
    label = banner
    if "folder not present" in label:
        pytest.skip("Responses folder absent on this machine")
    if census["annotations_excluded_as_not_his"]:
        assert "NOT his writing" in label
        assert str(census["annotations_excluded_as_not_his"]) in label
    else:
        assert "NOT his writing" not in label


# ------------------------------------------------------------------ the producer

PRODUCER = (REPO / "scripts"
            / "the_census_counts_what_the_reader_excludes_2026-11-04.py")


def test_the_producer_exists_and_is_reachable():
    assert PRODUCER.is_file()
    src = PRODUCER.read_text(encoding="utf-8")
    assert "parse_args" in src, "a script with no usage line is unreachable"
    for step in ("step_1_the_predicates_nest", "step_2_the_decomposition",
                 "step_3_the_share", "step_4_the_blind_figure"):
        assert f"def {step}" in src and f"{step}(m)" in src, step


#: ★ THE PER-TEST TIMEOUT MARK, AND IT IS THE LAYER THAT ACTUALLY GOVERNS.
#: Added 2026-11-26 after 3 commit boards refused here and 2 "fixes" of mine
#: changed nothing, because neither touched the limit that was firing.
#:
#: `pytest.ini` sets a GLOBAL `timeout = 300` with `timeout_method = thread`.
#: The census producer costs 306.47 s standalone -- 6.47 s OVER that limit --
#: so pytest-timeout killed the test at 300 s every single time and the
#: `subprocess.run(timeout=...)` value was never the operative bound. Raising
#: that subprocess budget from 300 to 600, and then deriving it to 1226, were
#: both repairs to a limit that never fired.
#:
#: THE A/B WAS ALREADY IN THE EVIDENCE AND I DID NOT READ IT. A manual run of
#: these 2 files with `--timeout=900` passed in 982.97 s; the board, using the
#: ini's 300, aborted. The same files, the same code, 2 different limits.
#:
#: 1286 = the fixture's derived subprocess floor of 1226 plus 60, which is the
#: relationship `test_precommit_gate_cost_2026-09-10.py` already uses
#: (`BOARD_BUDGET_SECONDS + 60`) and which
#: `test_desktop_mirrors_stay_current_2026-09-10.py` states the reason for: the
#: MARK must exceed the test's OWN subprocess budget, so a genuine hang
#: surfaces as that call's clean TimeoutExpired rather than as a suite-wide
#: kill that takes the summary down with it. That suite-wide kill is exactly
#: what hid 4 other failures on 2 earlier boards tonight.
#:
#: THIS WIDENS A TIMEOUT AND WEAKENS NO ASSERTION. 24 of 990 guards already
#: carry their own mark for the same reason.
def _census_mark_seconds() -> int:
    """The timeout mark, DERIVED from the board budget rather than pinned.

    ★ THIS REPLACED A STALE LITERAL, 2026-11-27. It read
    `CENSUS_MARK_SECONDS = 1286`, computed when `BOARD_BUDGET_SECONDS` stood at
    1226. That derived value is now 7340 -- a factor of 5.99 -- so the pinned
    number had stopped expressing the relationship the comment above claims for
    it, and the commit board of 2026-11-27T01:20 aborted here on a
    pytest-timeout kill, which takes the whole session down so no FAILED summary
    prints.

    MEASURED, not inferred: this file passes ALONE on an idle machine in
    980.86 s, so 1286 left 1.3111x headroom and any board contention above 1.31x
    breached it. The 3.207394 figure I had been treating as a board load factor
    is 982.97/306.47, which compares this TEST's cost with the PRODUCER SCRIPT's
    cost -- 2 different subjects. 980.86/982.97 = 0.997853 is what settles that.

    The sibling path comes from `__file__` and NOT from `REPO`, because the 2
    census guards disagree about what `REPO` means -- `parents[2]` in one and
    `parents[1]`, which is `bench/`, in the other.

    The fallback is the sibling's own declared floor plus the same 60, never the
    old literal: falling back to 1286 would quietly restore the very number this
    derivation exists to replace.
    """
    import importlib.util
    import sys as _sys
    try:
        _p = pathlib.Path(__file__).resolve().parent / "test_precommit_gate_cost_2026-09-10.py"
        _spec = importlib.util.spec_from_file_location("_gate_cost_for_census_mark", _p)
        _m = importlib.util.module_from_spec(_spec)
        _sys.modules["_gate_cost_for_census_mark"] = _m
        _spec.loader.exec_module(_m)
        return int(_m.BOARD_BUDGET_SECONDS) + 60
    except Exception:                                          # noqa: BLE001
        return 1860


CENSUS_MARK_SECONDS = _census_mark_seconds()
#: ONLY this test consumes the producer; the other 11 stay on the ini's 300 s,
#: so a hang in a fast test is still detected in 300 s and not in 1286.
@pytest.mark.timeout(CENSUS_MARK_SECONDS)
def test_the_producer_ACTUALLY_RUNS_AND_EXITS_ZERO(census_producer_run):
    """★ THE TEST ABOVE READ ITS SOURCE AND MISSED IT EXITING 1.

    Found 2026-11-04 by the `cc2` seat of the period panel, which RAN the
    producer. It was exiting **1** and printing a verdict that contradicted
    itself — *"the census over-reports his verdicts by 1114, a factor of
    1.0000"* — because B108's repair falsified the identity the producer
    asserted. `annotations_total == his + spurious` was the DEFECT'S signature
    (1953 == 839 + 1114); once the census reported 839 it read 839 == 839 +
    1114 and failed. The producer had outlived its defect, the shape
    `feedback_a_producer_outlives_its_defect_2026-10-15` already records.

    The source-text test above passed throughout, because every `def` it looks
    for was present and every description of the module was individually
    correct. That is `execute-do-not-grep` exactly: a test asserting on source
    text cannot see a producer and its subject disagree. So this one EXECUTES
    it and requires exit 0.
    """
    #: ★ THE PRODUCER IS NO LONGER RUN HERE. It is supplied by the
    #: session-scoped `census_producer_run` fixture in bench/tests/conftest.py,
    #: so a board executes it ONCE instead of twice.
    #:
    #: WHY, and the history is the argument. This guard ran the producer INLINE
    #: while its sibling, test_the_census_producer_actually_runs_2026-11-04.py,
    #: ran the BYTE-IDENTICAL invocation through a module fixture. Both passed
    #: cwd=REPO, capture_output=True, text=True, timeout=600, and both read only
    #: returncode and stdout -- so a board paid about 313.2 s twice and the 2nd
    #: payment bought nothing.
    #:
    #: RAISING THE BUDGET WAS TRIED FIRST AND FAILED. It went from 300 s to 600 s
    #: on 2026-11-26 to match the sibling, on the reasoning that 600 leaves 1.92x
    #: headroom over a measured 313.2 s. The next board TIMED OUT HERE ANYWAY at
    #: about 42 per cent and pytest was killed before printing its summary, so
    #: the other failures went unnamed -- the identical outcome this guard's own
    #: earlier comment recorded at 41 per cent. A budget sized by a STANDALONE
    #: measurement cannot cover a subprocess competing with 2500 other tests on
    #: 8 cores, and raising it again is the treadmill entry B178 names. Halving
    #: the WORK is the only change that reduces the exposure rather than
    #: extending the allowance.
    r = census_producer_run
    assert r.returncode == 0, (
        f"the producer exits {r.returncode}; its own checks do not hold:\n"
        f"{r.stdout[-900:]}\n{r.stderr[-400:]}")
    out = r.stdout
    assert "ALL HELD: True" in out, f"checks did not all hold:\n{out[-700:]}"
    # The verdict must not assert an over-report and a factor of 1 at once,
    # which is what the broken version did in a single sentence.
    assert not ("over-reports his verdicts by" in out
                and "a factor of 1.0000" in out), (
        "the verdict is self-contradictory again: it claims an over-report and "
        "a factor of 1.0000 in the same sentence")


# ---------------------------------------------------------------------------
# THE PRODUCER'S OWN CHECK MUST STILL BE ABLE TO FAIL
#
# ★ CONTRIBUTED BY THE `fable` SEAT of the 2026-11-04 period panel. The seat
# repaired this defect independently in its own sandbox and wrote a falsifier
# against ITS OWN repair; the half kept here is the one the incumbent guard
# lacked. Everything above checks that the producer exits 0 and that its verdict
# is not self-contradictory. Nothing above checks that `step_2_the_decomposition`
# would go RED if the census regressed, and a check that cannot fail is the
# vacuity shape this project has confirmed before -- `boundary_band_sensitivity`
# shipped as an unconditional constant and was vacuous in 41 of 41 reports.
#
# The seat's own script could not be adopted verbatim for 2 reasons, both worth
# recording. (1) NAMING: it looked for the verdict string "All structural checks
# held: True" and the keys `quotes_only_his` / `residue_named`, where the
# incumbent repair prints "ALL HELD: True" and names them
# `census_reports_his_count` / `residue_is_named_by_the_census` -- a divergence
# between 2 independent repairs of 1 defect, not a fault in either. (2)
# LOCATION: it computed its repository root as `parents[1]` of its own file, so
# run from a scratchpad it looked for the producer beside the scratchpad, found
# nothing, and reported FALSIFIED with Python's own exit 2 for a missing file --
# against a producer that exits 0. Here `parents[2]` of a file in `bench/tests`
# is the repository by construction, and the board runs it.
#
# The regression is driven through a PROXY over the real reader, so nothing on
# disk is edited and the real census is the input.

#: ★ THIS ONE TEST IS CAPPED ABOVE THE GLOBAL 300 s, MEASURED 2026-11-29.
#: It aborted a 51-minute commit board at 48 per cent, and pytest-timeout
#: aborts the WHOLE SESSION when it fires, so no FAILED summary printed and
#: nothing else on the board could be judged.
#:
#: WHY IT IS SLOW, PROFILED RATHER THAN GUESSED. The test runs the census
#: producer TWICE -- once real, once reverted -- and each pass walks the 127
#: readable files of his responses folder, 23.38 MiB in all. 92.8 per cent of
#: the time is `re.Pattern.search`: 978 searches took 5.204 s of 5.606 s across
#: 3 files. The cost concentrates in 2 large archives that the readability
#: predicate correctly admits, `Paintbrush-2.6.0.zip` at 5.47 MiB and
#: `CDSFL_UX_BESTOF_Screens_2026-10-23 (1).zip` at 3.54 MiB, which cost 12.68 s
#: and 5.57 s per pass on their own.
#:
#: ★ AND THE FIX IS NOT TO NARROW `is_a_response_file`. That predicate's job is
#: READABILITY, its docstring records that a text-suffix rule was put there on
#: 2026-10-20 and removed the same day, and
#: `bench/tests/test_a_foreign_document_is_not_his_annotation_2026-10-17.py`
#: exists to catch exactly that narrowing -- 11 tests, green. The 818
#: annotations those 2 archives yield are the SPURIOUS RESIDUE this producer
#: exists to name, not fabricated rulings; its own docstring says
#: "1,953 = 839 + 1,114, exactly, and the 1,114 are named". Reading the loop
#: without reading the purpose nearly turned a feature into a defect report.
#:
#: SO THE TEST IS CAPPED AND NOTHING ELSE CHANGES, which is
#: `cap_the_test_that_hangs_not_the_one_you_suspect`. No predicate, no count and
#: no provenance decision is touched.
#:
#: ★ AND THE MARK IS THE DERIVED ONE ALREADY IN THIS FILE, NOT A SECOND NUMBER.
#: CORRECTED 2026-11-29 after the board refused on it. The first version of this
#: cap was a typed `900`, and it was wrong twice over. It was PINNED, which
#: `bench/tests/test_the_census_mark_is_derived_not_pinned_2026-11-27.py` exists
#: to refuse -- that guard resolves every timeout mark in this module and
#: requires them to agree, so a second number fails it by construction. And 900
#: was BELOW the quantity it was meant to clear: this file's measured solo cost
#: is 980.86 s, so 900 allows 0.9176x, against the 2.0x minimum headroom that
#: guard sets and the 7.5442x the derived mark allows.
#:
#: The 707 s in the paragraph above is this ONE test's 2 producer passes; 980.86
#: s is the WHOLE FILE's 16 tests. Capping one test against the other's figure
#: is `a_figure_can_answer_a_different_question`, and sizing a bound from the
#: narrower of the 2 is how the bound came out under the cost. Deriving it
#: removes the choice: `CENSUS_MARK_SECONDS` is `BOARD_BUDGET_SECONDS + 60`,
#: which moves with the ledger instead of going stale as `1286` did.
@pytest.mark.timeout(CENSUS_MARK_SECONDS)
def test_the_census_check_goes_red_on_a_reverted_census(m):
    """ANTI-VACUITY for the producer's own verdict.

    Simulates the PRE-FIX census -- the residue folded back into
    `annotations_total` and no longer named -- and requires the producer's
    decomposition step to refuse it.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location("_census_producer", PRODUCER)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)

    real = m.claim_a_naive_grep_is_blind_to_some_of_them

    class Reverted:
        """Delegates everything to the real reader except the census."""

        def __getattr__(self, k):
            return getattr(m, k)

        def claim_a_naive_grep_is_blind_to_some_of_them(self):
            c = dict(real())
            c["annotations_total"] = (c["annotations_total"]
                                      + c["annotations_excluded_as_not_his"])
            c["annotations_excluded_as_not_his"] = 0
            return c

    # ANTI-VACUITY OF THE PROXY ITSELF: the reversion must actually change the
    # numbers, or the test below would pass for the wrong reason.
    before, after = real(), Reverted().claim_a_naive_grep_is_blind_to_some_of_them()
    assert after["annotations_total"] > before["annotations_total"], (
        "the proxy did not inflate the total, so this test proves nothing; the "
        "residue may have gone to 0 legitimately, in which case this guard "
        "needs a different reversion")

    s2 = producer.step_2_the_decomposition(Reverted())
    assert not (s2["census_reports_his_count"]
                and s2["residue_is_named_by_the_census"]), (
        "step_2_the_decomposition stayed GREEN on a census that folds the "
        "residue back into the total and stops naming it, so the producer's "
        "own check measures nothing")


def test_a_fact_about_the_file_is_asked_once_and_not_at_every_line(m, tmp_path,
                                                                  monkeypatch):
    """★ THE COST, HELD BY A NUMBER OF QUESTIONS AND NOT BY A NUMBER OF SECONDS.

    From 27 November to 23 December the reader searched the whole file again at every
    line he had marked: 780 searches of the same 11 MB. The board took about twice as
    long from that day, and the test below this one stood at 252 s of a 300 s limit, so
    a busy machine would have stopped the board on it. Seconds depend on the machine and
    on his folder. The number of questions does not.
    """
    asked = []
    for name in ("declares_attribution", "_oracle_is_contemporaneous"):
        real = getattr(m, name)
        monkeypatch.setattr(m, name, lambda x, _r=real, _n=name:
                            asked.append(_n) or _r(x))
    f = tmp_path / "his_reply.txt"
    f.write_text("\n\n".join(f"# his comment {i}" for i in range(40)), encoding="utf-8")
    assert len(m._annotations_in(f)) == 40
    assert sorted(asked) == ["_oracle_is_contemporaneous", "declares_attribution"]


def test_the_census_check_is_green_on_the_real_reader(m):
    """The other side of the pair: it must pass on the unmodified reader.

    Without this, the test above could be satisfied by a check that is red on
    everything.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location("_census_producer2", PRODUCER)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    s2 = producer.step_2_the_decomposition(m)
    assert s2["census_reports_his_count"] and s2["residue_is_named_by_the_census"], (
        f"the producer's decomposition refuses the REAL reader: {s2}")
