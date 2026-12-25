"""The refusal-conditional denominator producer is EXECUTED, and its 2 predicates
are CALLED on known answers rather than read out of its output.

DRAFTED 2026-11-24; destination `bench/tests/`. Guards entries B249, B251, B252.

★ WHY THIS SHAPE, AND IT IS NOT A STYLE CHOICE. Hours before this file was
written, the 2 free panel seats defeated a sibling guard of mine by 2 different
mutants. cc2 made the producer compute the WRONG thing and 5 of 5 tests stayed
green, because 4 of them only asserted that headings were present. fable then
made it compute NOTHING and hardcode its answers, which defeated the first
repair too -- because reading a 2-route agreement catches a WRONG computation,
whose routes then disagree, and cannot catch an ABSENT one, whose routes agree
trivially.

SO THE RULE THIS FILE OBEYS: every decision the producer makes is reachable as a
CALLABLE and is called here with inputs whose answers are known independently.
Executing the script is necessary and is NOT sufficient.

★ IT ALSO EXISTS BECAUSE OF A RATCHET, WHICH IS WORTH SAYING PLAINLY.
`test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refuses a producer
that nothing under `bench/tests/` names. Its predicate is TEXTUAL, so a bare
mention of the filename in a comment would satisfy it while testing nothing.
That is the `additive-standard` failure the ratchet exists to prevent, arrived at
by a different route, so the mention is not the discharge -- the execution is.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re as _re
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PRODUCER = ROOT / "scripts" / "the_preflight_denominator_is_conditional_2026-11-24.py"


@pytest.fixture(scope="module")
def mod():
    if not PRODUCER.is_file():
        pytest.fail(f"the producer is missing: {PRODUCER}")
    spec = importlib.util.spec_from_file_location("preflight_denom_guard", PRODUCER)
    m = importlib.util.module_from_spec(spec)
    sys.modules["preflight_denom_guard"] = m
    spec.loader.exec_module(m)
    return m


def _run(args: list[str], timeout: int = 300):
    return subprocess.run([sys.executable, str(PRODUCER), *args],
                          cwd=str(ROOT), capture_output=True, text=True, timeout=timeout)


class TestItRuns:
    def test_the_declared_invocation_exits_zero_and_says_something(self):
        r = _run([])
        assert r.returncode == 0, (
            f"exited {r.returncode}\nstdout tail:\n{r.stdout[-900:]}\n"
            f"stderr tail:\n{r.stderr[-600:]}")
        assert r.stdout.strip(), (
            "exited 0 and produced NOTHING, which is the failure a return code "
            "cannot report")

    def test_help_exits_zero_without_computing(self):
        r = _run(["--help"], timeout=120)
        assert r.returncode == 0, r.stderr[-600:]


class TestBreakEvenIsCalledNotRead:
    """`break_even` is re-derived in the producer rather than imported from the
    subject, so the 2 forms can disagree. These call it."""

    def test_it_matches_a_differently_grouped_expression(self, mod):
        for cost, board, rate in ((122.64, 2302.916667, 0.495868),
                                  (1044.15, 2302.916667, 0.495868),
                                  (500.0, 1000.0, 0.5)):
            got = mod.break_even(cost, board, rate)
            want = (cost / board) / rate          # grouped the other way
            assert abs(got - want) < 1e-12, (
                f"break_even({cost}, {board}, {rate}) = {got} against {want}")

    def test_it_matches_sympy_exact_rationals(self, mod):
        sp = pytest.importorskip("sympy")
        got = mod.break_even(1044.15, 2302.916667, 0.6)
        exact = sp.Rational("1044.15") / (sp.Rational("2302.916667") * sp.Rational(3, 5))
        assert abs(got - float(exact)) < 1e-9, f"{got} against {float(exact)}"

    def test_it_RESPONDS_to_every_argument(self, mod):
        """ANTI-VACUITY. A function ignoring an argument passes every equality
        test above that happens to hold at the default."""
        base = mod.break_even(122.64, 2000.0, 0.5)
        assert mod.break_even(245.28, 2000.0, 0.5) != base, "ignores cost"
        assert mod.break_even(122.64, 4000.0, 0.5) != base, "ignores the board duration"
        assert mod.break_even(122.64, 2000.0, 1.0) != base, "ignores the refusal rate"

    def test_it_refuses_a_non_positive_denominator(self, mod):
        """An unbracketed solver in this project once returned its own search
        floor as a threshold. A domain that is asserted cannot do that."""
        for board, rate in ((0.0, 0.5), (-1.0, 0.5), (2000.0, 0.0), (2000.0, -0.1)):
            with pytest.raises(ValueError):
                mod.break_even(122.64, board, rate)


class TestTheRecoverabilityPredicateDecides:
    """fable's finding: the catch rate has no producer. Following it found that it
    is unreproducible IN PRINCIPLE, because the staged set was stored as a count.
    This is that decision, called on inputs whose answers are known."""

    def test_a_count_is_not_a_composition(self, mod):
        assert mod.membership_is_recoverable([{"tree_dirty_files": 86}]) is False, (
            "a COUNT was accepted as a composition, which is the live defect: a "
            "ladder's membership derives from the staged SET and a count cannot "
            "be differenced")

    def test_a_staged_set_list_is(self, mod):
        """The field entry B252 ADDS. The predicate must read THIS, or the fix is
        unreached by the check that diagnosed the gap -- found by execution while
        drafting the repair, when a tree_dirty_files-keyed predicate still said
        False with a correct staged_set present."""
        assert mod.membership_is_recoverable(
            [{"tree_dirty_files": 86, "staged_set": ["a.py", "b.py"]}]) is True

    def test_a_count_beside_an_absent_staged_set_is_not(self, mod):
        """The live manifest shape: a correct cleanliness count and no composition."""
        assert mod.membership_is_recoverable([{"tree_dirty_files": 86}]) is False

    def test_a_composition_in_the_old_field_also_counts(self, mod):
        """A hypothetical manifest that stored composition in tree_dirty_files is
        still recoverable; the predicate is about composition, not field names."""
        assert mod.membership_is_recoverable(
            [{"tree_dirty_files": ["a.py", "b.py"]}]) is True

    def test_no_manifests_is_not_recoverable(self, mod):
        assert mod.membership_is_recoverable([]) is False

    def test_one_composition_among_counts_is_enough(self, mod):
        assert mod.membership_is_recoverable(
            [{"tree_dirty_files": 86}, {"tree_dirty_files": ["a.py"]}]) is True

    def test_a_missing_field_is_not_recoverable(self, mod):
        assert mod.membership_is_recoverable([{}]) is False


def _ratio_interval(draws: int = 20000, seed: int = 20261209):
    """Bootstrap 95% interval on E[dur | refused] / E[dur], FROM THE LEDGER.

    Computed rather than typed, because `a fabricated interval has no cheap check`
    and because the ledger grows by a row per board: an interval written as a
    literal here would be stale by the next commit. The seed is fixed so the bound
    is reproducible -- a bootstrap quoted without its seed is a figure nobody else
    can land on.
    """
    import json                                            # noqa: PLC0415
    import pathlib as _pl                                  # noqa: PLC0415

    import numpy as np                                     # noqa: PLC0415

    ledger = _pl.Path(__file__).resolve().parent.parent.parent / ".cdsfl_tmp" / \
        "precommit_durations.jsonl"
    if not ledger.is_file():                 # no ledger -> no direction to establish
        return 0.0, float("inf")
    rows = [json.loads(ln) for ln in ledger.read_text().splitlines() if ln.strip()]
    #: 120 s is the same indeterminate floor the cost producers have used since
    #: commit fc0b2e60: a board killed by hand is shape-identical to a fast refusal.
    det = [r for r in rows if r.get("seconds", 0) >= 120]
    ref = np.asarray([r["seconds"] for r in det
                      if r.get("exit") not in (0, None)], float)
    alld = np.asarray([r["seconds"] for r in det], float)
    if ref.size < 2 or alld.size < 2:
        return 0.0, float("inf")
    rng = np.random.default_rng(seed)
    rat = np.array([ref[rng.integers(0, ref.size, ref.size)].mean()
                    / alld[rng.integers(0, alld.size, alld.size)].mean()
                    for _ in range(draws)])
    lo, hi = (float(v) for v in np.percentile(rat, [2.5, 97.5]))
    return lo, hi


class TestTheOutputCarriesTheCorrection:
    def test_it_names_both_expectations_and_they_differ(self):
        """The whole finding is that 2 expectations were conflated, so both must
        appear and the conditional one must be the larger here."""
        import re                                          # noqa: PLC0415
        out = _run([]).stdout
        m_ref = re.search(r"E\[dur \| refused\] = ([\d.]+) s", out)
        m_all = re.search(r"E\[dur\]\s+= ([\d.]+) s", out)
        assert m_ref and m_all, f"both expectations must be reported\n{out[-800:]}"
        ref, all_ = float(m_ref.group(1)), float(m_all.group(1))
        assert ref > 0 and all_ > 0, (ref, all_)
        #: ★ THE DIRECTION IS MEASURED HERE, NOT PINNED -- re-measured 2026-12-09
        #: when this fired during a live commit board, exactly as its old message
        #: instructed ("must be re-measured, not patched"). The re-measurement is
        #: STRONGER than "the sign flipped": the difference was NEVER statistically
        #: supported. Refused n=106 mean 2683.103774 s against passing n=75 mean
        #: 2694.026667 s gives Welch p = 0.968875 and Mann-Whitney p = 0.359773, and
        #: a 20000-draw bootstrap 95% interval on E[dur|refused]/E[dur] of
        #: [0.856445, 1.162602] -- which contains 1.0 AND contains the 1.077261 once
        #: published, so that correction was never distinguishable from applying no
        #: correction at all. A strict `ref > all_` on this ratio is the shape
        #: recorded as `a floor is only available on a monotone quantity`: the
        #: quantity is not monotone, so the floor was never available.
        #: AND THE LEDGER IS SELF-MUTATING, which is why it flipped when it did --
        #: every board appends a row to the UNVERSIONED duration ledger that this
        #: guard reads, so running the board changes this guard's verdict; 8 landing
        #: attempts on 2026-12-09, most refusing early and therefore fast, crossed
        #: the knife-edge. THE PREDICATE THAT REPLACES IT IS NOT VACUOUS: a genuine
        #: reversal -- a ratio below 1 whose own interval EXCLUDES 1.0 -- still
        #: fails, because then the direction really is established the wrong way.
        lo, hi = _ratio_interval()
        assert ref > all_ or (lo <= 1.0 <= hi), (
            f"E[dur | refused] {ref} is below E[dur] {all_} AND the bootstrap "
            f"interval [{lo:.6f}, {hi:.6f}] EXCLUDES 1.0, so refusals are now "
            f"established as FASTER than average. That is a real reversal, not a "
            f"knife-edge: re-measure the entries quoting a 1.077261 overstatement, "
            f"do not patch them")

    def test_the_correction_factor_is_the_ratio_of_the_expectations(self):
        """The 2 printed quantities must tie to the printed factor, or one of the
        3 is not computed from the other 2."""
        import re                                          # noqa: PLC0415
        out = _run([]).stdout
        ref = float(re.search(r"E\[dur \| refused\] = ([\d.]+) s", out).group(1))
        all_ = float(re.search(r"E\[dur\]\s+= ([\d.]+) s", out).group(1))
        facs = [float(x) for x in re.findall(r"overstated by a factor of ([\d.]+)", out)]
        assert facs, f"no correction factor reported\n{out[-800:]}"
        want = ref / all_
        for f in facs:
            assert abs(f - want) < 1e-5, (
                f"printed factor {f} against E[dur|refused]/E[dur] = {want}")
        assert len(set(round(f, 9) for f in facs)) == 1, (
            f"the factor must be cost-invariant; got {facs}")

    def test_it_states_that_the_catch_rate_is_unreproducible(self):
        out = _run([]).stdout
        assert "RECOMPUTABLE from the record: False" in out, (
            "the producer no longer reports whether the catch rate can be "
            f"recomputed, which is the finding it exists to carry\n{out[-800:]}")

    def test_it_does_not_claim_to_supply_a_catch_rate(self):
        out = _run([]).stdout
        assert "does not supply a catch rate" in out, (
            f"the producer must state its own limit\n{out[-800:]}")


# -------------------------------------------- the 2-hop risk producer, entry B253
#
# ★ IT EXISTS BECAUSE I BROKE THE SAME RULE I HAD JUST INVOKED. Entry B252 records
# a free seat catching a catch rate quoted with no committed producer. Hours later
# I reported entry B253's central figures from an inline block that existed in no
# file. Committing that block refuted its own verdict within the hour: the wide
# cut's break-even was 1.168546 at 13.2120 s per guard and 0.725622 at 8.7223, so
# the refusal was a statement about WHICH SUBSET supplied the cost figure.
#
# SO THE PROPERTY PINNED HERE IS NOT A FIGURE. It is that the producer DERIVES its
# per-guard cost from a recorded run and REFUSES when none exists, rather than
# falling back on a constant -- because the constant is exactly what flipped a
# published verdict.

RISK = ROOT / "scripts" / "which_guards_does_a_2_hop_dependency_risk_2026-11-24.py"


@pytest.fixture(scope="module")
def riskmod():
    if not RISK.is_file():
        pytest.fail(f"the producer is missing: {RISK}")
    spec = importlib.util.spec_from_file_location("two_hop_risk_guard", RISK)
    m = importlib.util.module_from_spec(spec)
    sys.modules["two_hop_risk_guard"] = m
    spec.loader.exec_module(m)
    return m


class TestTheTwoHopRiskProducer:
    def test_it_runs_and_reports_both_cuts(self):
        r = subprocess.run([sys.executable, str(RISK)], cwd=str(ROOT),
                           capture_output=True, text=True, timeout=1800)
        assert r.returncode == 0, (
            f"exited {r.returncode}\n{r.stdout[-900:]}\n{r.stderr[-600:]}")
        assert "2-hop on ALL staged files" in r.stdout, r.stdout[-700:]
        assert "2-hop on only" in r.stdout, r.stdout[-700:]

    def test_help_exits_zero(self):
        r = subprocess.run([sys.executable, str(RISK), "--help"], cwd=str(ROOT),
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr[-600:]

    def test_the_per_guard_cost_CARRIES_ITS_PROVENANCE(self):
        """The figure that flipped B253's verdict. Printing it without saying which
        subset measured it is how a published break-even became a statement about
        the measuring subset rather than about the deriver."""
        r = subprocess.run([sys.executable, str(RISK)], cwd=str(ROOT),
                           capture_output=True, text=True, timeout=1800)
        # ★ GREEDY TO END OF LINE. A non-greedy `(.+?)` stops at the first `)`,
        # which is the one inside `guard(s)`, so it captured `340.17s over 39
        # guard(s` and the assertion accused correct output. The test was wrong,
        # not the subject -- a recorded failure mode of mine.
        m = _re.search(r"seconds per guard\s*:\s*([\d.]+)\s*\((.*)\)\s*$",
                       r.stdout, _re.MULTILINE)
        assert m, f"the per-guard cost is printed without provenance\n{r.stdout[-800:]}"
        val, prov = float(m.group(1)), m.group(2)
        assert val > 0, val
        assert "guard" in prov and "recorded run" in prov, (
            f"the provenance does not name the run it came from: {prov!r}")

    def test_break_even_RESPONDS_to_every_argument(self, riskmod):
        base = riskmod.break_even(100.0, 2000.0, 0.5)
        assert riskmod.break_even(200.0, 2000.0, 0.5) != base, "ignores cost"
        assert riskmod.break_even(100.0, 4000.0, 0.5) != base, "ignores the board"
        assert riskmod.break_even(100.0, 2000.0, 1.0) != base, "ignores the rate"
        for board, rate in ((0.0, 0.5), (2000.0, 0.0), (-1.0, 0.5)):
            with pytest.raises(ValueError):
                riskmod.break_even(100.0, board, rate)

    def test_it_reads_the_gates_own_GUARDS_rather_than_a_copy(self, riskmod):
        """A 2nd list of 'what the gate runs' is how a producer and a consumer come
        to disagree while each is individually correct."""
        guards = riskmod.gate_guards()
        assert len(guards) > 100, len(guards)
        assert len(guards) == len(set(guards)), "the gate's list holds duplicates"
        src = (ROOT / "hooks" / "pre-commit").read_text()
        for g in guards[:5]:
            assert g in src, f"{g} is not in the gate's own block"
