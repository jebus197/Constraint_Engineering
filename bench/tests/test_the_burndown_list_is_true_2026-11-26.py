"""THE BURNDOWN LIST HE HOLDS ME TO MUST BE TRUE WHEN HE RE-RUNS IT.

★ HIS INSTRUCTION, 2026-11-26: *"When done use the 'burndown list' I requested to
verify all tasks from this list and from my last 2 tts responses are complete. If
not, continue to refer to these and use the burndown list to verify until all
tasks on this list are complete."* And on its name: *"I probably misnamed it.
Drill down, burndown, its the same thing."*

★ WHY IT NEEDS A GUARD AND NOT JUST A LINT. The file is GENERATED from the ticket
store precisely so that re-running it reports real progress rather than repeating
a snapshot. That property is worth nothing if the generator can drift from the
store, and a lint cannot see drift: it reads the words, not whether they are true.

★ WHAT THIS FILE EXISTS BECAUSE OF. A failable check written on 2026-11-26 found
2 defects the linter reported 0 findings on:
  1. `entry_titles()` was a hand-written regex accepting only `B`-prefixed codes
     and bounding a title at 160 characters before requiring a terminator. `R1`
     and every LONGER heading resolved to nothing, so 8 of 27 items carried no
     entry title -- and Rule 32 did not fire, because the no-title fallback
     produces a sentence it does not accuse. Replaced by the project's own
     parser, which already handled all 418: the defect is exactly
     `do_not_re_derive_a_population_a_helper_defines`.
  2. With real titles in place, 4 findings appeared from 1 source: entry B274's
     own heading read "HE HAS ORDERED ONE BUILT", and a pronoun "one" trips the
     digits-only rule. The HEADING was corrected, not the renderer.
"""
import importlib.util
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
TTS = pathlib.Path.home() / "Desktop" / "CDSFL_tts" / "His_Verdicts_Drilldown_2026-11-26.txt"
MD = REPO / "experimental_notes" / "His_Verdicts_Drilldown_2026-11-26.md"


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    argv, sys.argv = sys.argv, [name]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    return m


@pytest.fixture(scope="module")
def bld():
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    return _load("scripts/build_his_drilldown_list_2026-11-26.py", "_bld_guard")


@pytest.fixture(scope="module")
def lint():
    return _load("scripts/note_vagueness_lint.py", "_nvl_guard")


@pytest.fixture(scope="module")
def halves(bld):
    return bld.rows(), bld.second_half_rows()


# ───────────────── the list must agree with the store ─────────────────

def test_every_item_resolves_to_a_live_ticket(halves):
    from bench.ticket_store import TicketStore
    store = TicketStore()
    first, second = halves
    for r in first + second:
        t = store.get(r["tid"])
        assert t is not None, f"{r['ref']}: ticket {r['tid']} is not in the store"
        assert t.kind == r["kind"], (r["tid"], t.kind, r["kind"])
        assert t.status == r["status"], (
            f"{r['tid']} state drifted: store says {t.status}, the list says "
            f"{r['status']}. A burndown that disagrees with the store is worse "
            f"than none.")


def test_both_halves_are_present_and_neither_is_empty(halves):
    first, second = halves
    assert len(first) == 20, len(first)
    assert len(second) >= 7, len(second)


def test_every_item_carries_the_entrys_own_title(halves):
    """★ THE DEFECT THIS GUARD WAS WRITTEN FOR. 8 of 27 carried none, and the
    linter reported 0 findings because the fallback sentence is not accusable."""
    first, second = halves
    missing = [r["ref"] for r in first + second if not r["entry_title"]]
    assert not missing, (
        f"{len(missing)} item(s) resolve to no entry title, so a code reaches him "
        f"without its subject named: {missing}")


def test_the_title_lookup_covers_every_entry_not_just_b_codes(bld):
    """`R1` is the witness: a `B`-only pattern resolved it to nothing."""
    titles = bld.entry_titles()
    assert len(titles) >= 418, len(titles)
    assert titles.get("R1"), "a non-B entry code must resolve to a title"
    assert titles.get("B274"), "a LONG heading must resolve to a title"
    assert all(v for v in titles.values()), (
        "every entry must resolve to a non-empty title")


def test_the_printed_counts_equal_the_store(halves):
    first, second = halves
    txt = TTS.read_text()
    total = len(first) + len(second)
    done = sum(1 for r in first + second if r["status"] != "OPEN")
    assert f"{total} actions of his in total" in txt, (
        "the printed total is not the one the store supports")
    assert f"{done} are resolved" in txt, (
        f"the printed resolved count is not {done}")


# ───────────────── the delivered pair must be deliverable ─────────────────

def test_both_halves_lint_clean(lint):
    for f in (TTS, MD):
        hits = lint.blocking(f)
        assert hits == [], f"{f.name}: {len(hits)} blocking finding(s): {hits[:3]}"


def test_the_spoken_file_obeys_the_convention_it_declares(lint):
    txt = TTS.read_text()
    assert lint.declares_attribution(txt), "it must declare the convention"
    assert lint.unattributed_paragraphs(TTS, txt) == [], (
        "a declaring file with an unmarked prose paragraph breaks its own rule")


def test_the_spoken_file_carries_no_forbidden_markup():
    txt = TTS.read_text()
    for bad, name in ((chr(96), "backtick"), ("|", "pipe"),
                      (chr(8212), "em-dash"), ("**", "bold span")):
        assert bad not in txt, f"the spoken file contains a {name}"
    assert not [c for c in txt if ord(c) > 127], "it contains non-ASCII"


def test_the_builder_is_idempotent():
    """★ THE PROPERTY THAT MAKES IT SAFE FOR HIM TO RE-RUN.

    He re-runs this to check progress. If a run with no underlying change still
    rewrote the file, he could not tell a real change from churn.
    """
    before = TTS.read_bytes()
    r = subprocess.run(
        [sys.executable, str(REPO / "scripts/build_his_drilldown_list_2026-11-26.py")],
        capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr[-500:]
    assert TTS.read_bytes() == before, (
        "a re-run with no change rewrote the file, so churn is indistinguishable "
        "from progress")


def test_the_duplication_is_disclosed_rather_than_hidden():
    """2 items carry both my own raising and his instruction. The file says so."""
    txt = TTS.read_text()
    assert "appear in the ticket store twice" in txt, (
        "the duplicate tracking must be stated in the file he reads, not left "
        "for him to discover")
