"""Task 2.2: the falsifiers exp42 C0036 and C0054 never got.

ONE DEFECT, RAISED TWICE BY DEEPSEEK IN ONE RUN, at severity 0.80 and 0.70. Both
recorded UNCONFIRMED / UNTOOLABLE with an empty falsifier_code.

THE FINDING, verbatim from the archived reply (F011): "`resolve_layer_conflicts()`
relies on `_directive_topic_and_stance()` to detect conflicts. That helper only
recognises four topics (verbosity, examples, rationale, table). All other
directive disagreements -- e.g., 'never infer missing data' vs. 'fill missing
values with defaults', 'use metric A' vs. 'use metric B' -- are not recognised as
conflicts and are both retained."

THE FINDING TEXT HAD TO BE RECOVERED FROM THE RAW REPLY, and that is worth
recording. The registry's stored description is truncated at 200 characters --
decision 15's known damage -- and cuts off mid-sentence at "That helpe". The
run's `descriptions_backfill.json` holds 18 of 67 entries and neither of these.
The full text survives in `r4_deepseek_20260606T213045Z.json`, so the truncation
is REPAIRABLE from the archived replies rather than lost. That is better news
than decision 15 currently assumes.

CONFIRMED, AND THE BLIND SPOT IS 95.6120% OF THE CORPUS. Over the 866 directive
blocks in `bench/directives`, 828 return `(None, None)` -- Wilson
[94.0346%, 96.7866%], Clopper-Pearson [94.0266%, 96.8764%], statsmodels and
mpmath agreeing to 0.0e+00. Only 38 blocks get a topic at all: table 30,
rationale 7, verbosity 1, and `examples` never fires once. DeepSeek's own 4
example directives all return `(None, None)`.

IT IS REACHED. `composer.py:1415` calls `resolve_layer_conflicts` on every
compose, and compose is the live runner's system-prompt mechanism.

NO FIX IS APPLIED. Widening topic detection changes which directives survive
composition, so it changes the prompt every model receives and invalidates replay
of archived runs -- the same class as C0040 and C0037. Confirmed, measured,
tested and parked.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from bench.cdsfl_registry.composer import (  # noqa: E402
    DIRECTIVES_DIR,
    _directive_topic_and_stance,
    _split_packet_directives,
)

#: The (run directory, canonical id) of every critical finding this file writes
#: the falsifier for. `scripts/missing_falsifiers_2026-09-10.py` derives ALREADY
#: WRITTEN and REMAINING from these declarations, and
#: `test_missing_falsifiers_all_covered_2026-09-17.py` requires their union to
#: equal the script's population. The run is part of the key because a
#: canonical id is only unique within a run.
COVERS = {
    ("exp42_composer_20260606T202037Z", "C0036"),
    ("exp42_composer_20260606T202037Z", "C0054"),
}

#: The 4 topics the helper knows. Named so a 5th arriving is loud.
KNOWN = {"verbosity", "examples", "rationale", "table"}


def _blocks():
    out = []
    for f in sorted(pathlib.Path(DIRECTIVES_DIR).rglob("*.txt")):
        out += [b for b in _split_packet_directives(
            f.read_text(encoding="utf-8", errors="replace")) if b.strip()]
    return out



@pytest.fixture(autouse=True)
def _restore_mpmath_precision():
    """Restore mpmath's GLOBAL precision after every test in this file.

    `mp.mp.dps = 30` is a module-level setting that outlives the test that made
    it. On 2026-09-10 it broke `test_sk_break_even_2026-09-06.py` in the full
    suite: `mp.findroot` at 30 digits demanded a tolerance it could not reach and
    raised "Could not find root within given tolerance". The failure appeared
    only in a full run, never in isolation, which is the signature of exactly
    this. A test that changes interpreter state for every test after it is a
    defect whatever it asserts.
    """
    import mpmath as _mp
    _before = _mp.mp.dps
    try:
        yield
    finally:
        _mp.mp.dps = _before

class TestTheHelperKnowsExactlyFourTopics:
    def test_it_returns_none_for_anything_else(self):
        for text in ("never infer missing data",
                     "fill missing values with defaults",
                     "use metric A", "use metric B"):
            assert _directive_topic_and_stance(text) == (None, None), (
                f"{text!r} is now classified, so the finding's own example no "
                f"longer demonstrates the gap")

    def test_the_topic_vocabulary_has_not_silently_grown(self):
        found = {t for t, _s in (_directive_topic_and_stance(b) for b in _blocks())
                 if t is not None}
        assert found <= KNOWN, f"a new topic appeared: {found - KNOWN}"


class TestTheBlindSpotIsMostOfTheCorpus:
    def test_the_overwhelming_majority_of_blocks_get_no_topic(self):
        blocks = _blocks()
        assert len(blocks) > 500, f"only {len(blocks)} blocks; recheck the corpus"
        blind = sum(1 for b in blocks
                    if _directive_topic_and_stance(b) == (None, None))
        # TWO TOOLS on the proportion, as this project requires.
        from statsmodels.stats.proportion import proportion_confint
        lo, hi = proportion_confint(blind, len(blocks), method="wilson")
        lo_c, hi_c = proportion_confint(blind, len(blocks), method="beta")
        import mpmath as mp
        mp.mp.dps = 30
        z = mp.mpf("1.959963984540054")
        P, N = mp.mpf(blind) / len(blocks), mp.mpf(len(blocks))
        c = (P + z**2 / (2 * N)) / (1 + z**2 / N)
        h = (z / (1 + z**2 / N)) * mp.sqrt(P * (1 - P) / N + z**2 / (4 * N**2))
        assert abs(lo - float(c - h)) < 1e-9, "statsmodels and mpmath disagree"
        assert lo > 0.9, (
            f"the blind spot fell to [{lo:.4%}, {hi:.4%}]; the finding's scale "
            f"has changed and the parked disposition should be revisited")

    def test_the_examples_topic_is_reached(self):
        """★ RE-PINNED 2026-11-30, AND THE ASSERTION IS NOW INVERTED.

        It read `assert not hits` -- the examples branch fires on NOTHING -- and
        its own failure message explained why that was bad news: "the additive
        standard's unwired half sitting inside a live classifier". So 0 was the
        DEFECT this test recorded, not the behaviour it wanted to protect, and
        when the branch finally became reachable the guard turned red to report
        an IMPROVEMENT.

        That is `a guard can pin the defect as current behaviour`: fixing the
        subject makes the guard fail, so the guard argues for leaving the defect
        in place. Measured today the branch fires on 8 blocks of the corpus.

        The assertion is therefore a FLOOR in the additive direction: the branch
        must stay REACHED. Falling back to 0 would restore the unwired state and
        is what this now refuses. No ceiling is set, because nothing measures
        how many blocks the branch OUGHT to claim, and inventing one would be a
        drifting quantity set against a typed threshold.
        """
        hits = [b for b in _blocks()
                if _directive_topic_and_stance(b)[0] == "examples"]
        assert hits, (
            "the examples branch fires on 0 block(s). It fired on 0 when first "
            "measured on 2026-09-10 and on 8 when re-measured on 2026-11-30, so "
            "a return to 0 means the classifier has stopped reaching a live "
            "branch -- the additive standard's unwired half, restored")

    def test_the_examples_branch_is_not_reached_by_everything(self):
        """ANTI-VACUITY for the floor above, in both directions.

        A floor is satisfied by a predicate that returns `examples` for every
        input, which would be a worse defect than the one it replaced. So the
        classifier must also DECLINE: the examples count must sit strictly below
        the corpus size, and a block of unrelated prose must not be claimed.
        """
        blocks = _blocks()
        hits = [b for b in blocks
                if _directive_topic_and_stance(b)[0] == "examples"]
        assert len(hits) < len(blocks), (
            f"the examples branch claims all {len(blocks)} blocks, so the floor "
            f"above is satisfied by a predicate that discriminates nothing")
        topic, _stance = _directive_topic_and_stance(
            "The commit board ran for 1876 seconds and refused on 3 guards, "
            "none of which names a staged file.")
        assert topic != "examples", (
            f"a sentence about board timings was classified as {topic!r}; the "
            f"branch is over-matching rather than being reached")


class TestItIsReachedOnEveryComposition:
    def test_the_resolver_is_called_by_compose(self):
        src = (ROOT / "bench" / "cdsfl_registry" / "composer.py").read_text(
            encoding="utf-8")
        assert "resolve_layer_conflicts(preliminary)" in src, (
            "the conflict resolver is no longer called by compose, which would "
            "make this finding moot rather than fixed")


class TestTheTruncationIsRepairable:
    """Better news than decision 15 assumes, and worth keeping asserted."""

    def test_the_registry_description_is_truncated(self):
        import json
        p = (ROOT / "bench" / "logs" / "exp42_composer_20260606T202037Z"
             / "runner_state.json")
        if not p.is_file():
            pytest.skip("the exp42 archive is not in this clone")
        reg = json.loads(p.read_text())["registry"]
        ent = reg.get("entries", reg)
        vals = {v.get("canonical_id"): v
                for v in (ent.values() if isinstance(ent, dict) else ent)
                if isinstance(v, dict)}
        desc = vals["C0036"].get("description") or ""
        assert desc.rstrip().endswith("That helpe"), (
            "C0036's stored description is no longer truncated mid-word; the "
            "backfill may have been re-run")

    def test_the_full_text_survives_in_the_raw_reply(self):
        import json
        p = (ROOT / "bench" / "logs" / "exp42_composer_20260606T202037Z"
             / "r4_deepseek_20260606T213045Z.json")
        if not p.is_file():
            pytest.skip("the raw reply is not in this clone")
        r = json.loads(p.read_text()).get("response", "")
        assert "only recognises four topics" in r, (
            "the full finding text is no longer recoverable from the raw reply, "
            "so decision 15's damage really is lost for this entry")
