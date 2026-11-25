"""The 4 producers behind this batch's entries are EXECUTED, and figures parsed.

B255 -- the master task list is a findings log and a work queue in one document,
so the queue can never drain -- quotes 2 measured proportions, and
`measured-rate-travels-with-its-script` requires the producer to be committed
beside any figure cited. Committing them made
`test_an_unreached_producer_set_cannot_grow_2026-11-08.py` red, because an
addition nothing reaches is not additive. Its refusal says, verbatim, that
re-pinning to silence it is how a ratchet becomes a rubber stamp. So they are
reached here by being RUN.

★ EXIT 0 ALONE IS NOT ENOUGH, which is the sibling producers guard's own reason
for pairing a return code with a pattern: a script whose measurement silently
produced nothing also exits 0. Every test below parses a FIGURE out of the
output and asserts something about its VALUE.

★ NO FIGURE IS PINNED, and that is deliberate. Both producers read the LIVE task
list, so every figure moves whenever an entry lands -- B255's own text records
that writing B255, B256 and B257 moved the instrument share from 159 of 183 to
162 of 186 and the open-entry denominator from 48 to 51. Pinning a live figure
here would make a correct new entry turn this file red, which is the defect
B239 names: an open entry's measurement is a snapshot. The assertions are on the
producer RUNNING, on it reporting the quantity it claims to report, on its
intervals being well formed, and on its own 2-route cross-check agreeing.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"

QUEUE = "why_the_queue_never_drains_2026-11-24.py"
BLOCKS = "what_actually_blocks_the_orchestrator_run_2026-11-24.py"
#: B260's producer. Streams every session transcript, so it gets a wide timeout.
META = "was_the_meta_prompting_protocol_ever_discussed_2026-11-24.py"
#: The B178 amendment's producer. It REFUSES at exit 2 when the durations ledger
#: is absent, and the ledger is UNVERSIONED -- so a fresh clone legitimately has
#: none. Demanding exit 0 here would make a correct refusal red, which is the
#: `a fail-safe must not be recorded as a fact` failure wearing the other hat.
COST = "what_it_costs_to_land_one_batch_2026-11-24.py"
#: His question of 2026-11-24: is the rise in billed tokens MORE WORK, or the
#: SAME work re-reading a bigger context each turn? It streams every session
#: transcript, so it gets the wide timeout the meta producer gets.
TOKENS = "is_the_token_use_actually_work_2026-11-24.py"
#: B268/B249's producer. 2 figures from it were quoted into a panel brief and
#: into a report to the founder before it existed, which is what
#: `measured-rate-travels-with-its-script` forbids, so it must be committed
#: AND reached. It reads committed board manifests, not a scratch file.
BOARD6 = "what_refused_board_six_2026-11-24.py"

#: Exit codes each producer is DECLARED to use, and what each means.
OK_EXITS = {QUEUE: (0,), BLOCKS: (0,), META: (0,), COST: (0, 2), TOKENS: (0,),
            BOARD6: (0, 2)}
TIMEOUTS = {QUEUE: 300, BLOCKS: 300, META: 900, COST: 300, TOKENS: 900,
            BOARD6: 300}

#: `k/n = p` as both producers print it.
RATIO = re.compile(r"(\d+)\s*/\s*(\d+)\s*=\s*([01]\.\d+)")
#: A named interval, either flavour. ★ THE QUALIFIER BETWEEN THE NAME AND THE
#: BRACKET IS REAL AND MUST BE ADMITTED: these producers write `Wilson [...]`,
#: `Wilson          [...]` and `Wilson manual [...]`, and a pattern allowing only
#: whitespace matched 2 of the 3 and reported the third as having no interval --
#: a guard accusing correct output, which is this project's 10th-recorded failure
#: class. Verified against all 3 producers' live output before being adopted.
INTERVAL = re.compile(
    r"(Wilson|Clopper-Pearson)[^\[\n]{0,44}\[\s*([01]\.\d+),\s*([01]\.\d+)\]")
#: The 2-route agreement, in BOTH phrasings the producers use: `agrees to 0.00e+00`
#: and `the 2 routes agree to: 1.110e-16`.
AGREE = re.compile(r"agree(?:s)? to:?\s*([\d.]+(?:e[+-]?\d+)?)")


#: ★ RUN EACH PRODUCER ONCE, NOT ONCE PER ASSERTION. The meta-prompting producer
#: streams every session transcript -- 1.3 GiB on 2026-11-24 -- and the first
#: version of this file re-ran it for each of 4 tests, taking the file from a few
#: seconds to 8 min 44 s. On a board of 342 guards that cost is paid every commit.
#: These producers are READ-ONLY over committed state, so 1 run per session is
#: sound; a producer that WROTE would have to be re-run per test.
_CACHE: dict[str, subprocess.CompletedProcess] = {}


def _run(name: str, timeout: int | None = None) -> subprocess.CompletedProcess:
    if name in _CACHE:
        return _CACHE[name]
    path = SCRIPTS / name
    if not path.is_file():
        pytest.fail(f"the producer is missing: {path}")
    r = subprocess.run([sys.executable, str(path)], cwd=str(ROOT),
                       capture_output=True, text=True,
                       timeout=timeout or TIMEOUTS.get(name, 300))
    _CACHE[name] = r
    return r


@pytest.mark.parametrize("name", [QUEUE, BLOCKS, META, COST, TOKENS],
                         ids=lambda n: n.split("_2026")[0])
class TestEachProducerRunsAndReports:
    def test_it_exits_as_declared_and_says_something(self, name):
        r = _run(name)
        assert r.returncode in OK_EXITS[name], (
            f"{name} exited {r.returncode}, not one of its declared "
            f"{OK_EXITS[name]}\nstdout tail:\n{r.stdout[-900:]}"
            f"\nstderr tail:\n{r.stderr[-600:]}")
        assert r.stdout.strip(), (
            f"{name} exited 0 and produced NOTHING, which is the failure mode a "
            f"return code cannot report")

    def test_it_reports_a_proportion_in_range(self, name):
        if name == COST:
            pytest.skip("the cost producer reports a DURATION, not a proportion; "
                        "its own figures are asserted in TestTheCostProducerComputes")
        out = _run(name).stdout
        ratios = RATIO.findall(out)
        assert ratios, f"{name} reports no `k/n = p` figure\n{out[-700:]}"
        for k, n, p in ratios:
            k, n, p = int(k), int(n), float(p)
            assert n > 0, f"a proportion over a 0 denominator in {name}"
            assert k <= n, f"{name} reports {k}/{n}, a numerator above its denominator"
            assert 0.0 <= p <= 1.0, f"{name} reports a proportion outside [0, 1]: {p}"
            assert abs(p - k / n) < 5e-6, (
                f"{name} prints {k}/{n} = {p} but {k}/{n} is {k/n:.6f}; the ratio and "
                f"its decimal disagree, which is a decimal literal that is not the "
                f"number it spells")

    def test_every_interval_is_well_formed_and_contains_its_estimate(self, name):
        if name == COST:
            pytest.skip("asserted in TestTheCostProducerComputes instead")
        out = _run(name).stdout
        ivs = INTERVAL.findall(out)
        assert ivs, f"{name} reports a proportion with no interval\n{out[-700:]}"
        ratios = [(int(k), int(n), float(p)) for k, n, p in RATIO.findall(out)]
        for kind, lo, hi in ivs:
            lo, hi = float(lo), float(hi)
            assert 0.0 <= lo <= hi <= 1.0, f"{name}: {kind} is inverted or out of range: [{lo}, {hi}]"
            assert any(lo - 1e-9 <= p <= hi + 1e-9 for _, _, p in ratios), (
                f"{name}: the {kind} interval [{lo}, {hi}] contains none of the "
                f"point estimates it is printed beside, {[p for _, _, p in ratios]}")

    def test_its_two_routes_agree(self, name):
        """The 2-route rule is the only thing that has ever caught these errors."""
        if name == COST:
            pytest.skip("its 2-route check is asserted in TestTheCostProducerComputes")
        out = _run(name).stdout
        ag = [float(x) for x in AGREE.findall(out)]
        assert ag, f"{name} no longer cross-checks its figure on a 2nd route\n{out[-700:]}"
        for d in ag:
            assert d < 1e-9, f"{name}: the 2 routes disagree by {d}, which is not agreement"


class TestTheProducersStateTheirOwnLimits:
    def test_the_queue_producer_states_what_it_does_not_claim(self):
        out = _run(QUEUE).stdout
        assert "WHAT THIS DOES NOT CLAIM" in out, (
            "the producer no longer states its own limit; a classifier over a living "
            "record is a snapshot and must say so")

    def test_the_blocker_producer_admits_its_predicate_is_textual(self):
        out = _run(BLOCKS).stdout
        assert "TEXTUAL" in out.upper(), (
            "the producer no longer records that its blocking predicate is textual, "
            "which is the limit that bounds every figure it prints")

    def test_both_are_reached_by_this_file(self):
        """ANTI-VACUITY, AND IT NOW EXECUTES INSTEAD OF READING ITSELF.

        ★ CONVERTED 2026-11-24 ON THE CENSUS'S OWN ADVICE. It used to bind
        `pathlib.Path(__file__).read_text()` and assert each producer was NAMED
        in it. That proves only that the file describes itself consistently and
        cannot tell whether a single producer was ever RUN ---
        `execute-do-not-grep` in a new costume, inside the test written to stop
        exactly that. `test_source_text_and_neighbour_audit_2026-09-11.py` named
        it as the 1 new member of that class and printed the standing advice:
        prefer CONVERTING an assertion to one that EXECUTES over widening the
        pinned set, because 4 guards of this class broke on CORRECT changes in a
        single day.

        It now RUNS each producer and asserts a real subprocess was recorded.
        A version of this file that stopped running them FAILS here.
        """
        outs = {}
        for name in (QUEUE, BLOCKS, TOKENS):
            r = _run(name)
            assert isinstance(r, subprocess.CompletedProcess), (
                f"{name} did not come back from this file's own runner, so "
                f"nothing here executed it")
            assert isinstance(r.returncode, int), (
                f"{name} has no integer return code, so no process ran")
            assert r.stdout.strip(), (
                f"{name} ran and produced NOTHING on standard output")
            outs[name] = r.stdout
        # ★ THE ASSERTION THAT CAN ACTUALLY FAIL, AND THE 2 THAT COULD NOT.
        # A first version of this conversion asserted `name in _CACHE` right
        # after calling `_run(name)` -- but `_run` POPULATES that cache, so the
        # assertion was tautological; and `len(_CACHE) >= 3` passes on entries
        # other tests in this file put there. Found by P-passing the conversion,
        # which is the same vacuity class the conversion was made to escape.
        # 3 DISTINCT producers must give 3 DISTINCT outputs: a stub standing in
        # for all of them, or 1 producer silently invoked 3 times, fails here.
        assert len(set(outs.values())) == 3, (
            "2 or more of the 3 producers returned IDENTICAL output, so they "
            "are not 3 distinct producers being run: "
            + ", ".join(f"{k}={len(v)}B" for k, v in outs.items()))


class TestTheCostProducerComputes:
    """It reports a DURATION and an expected board count, not a proportion, so its
    own figures are asserted here rather than through the shared parametrisation."""

    def test_it_derives_the_expectation_rather_than_asserting_it(self):
        r = _run(COST)
        if r.returncode == 2:
            assert "ledger is absent" in r.stdout, (
                "the producer refused without saying why; a refusal that does not "
                "name its cause is indistinguishable from a crash")
            pytest.skip("the durations ledger is absent; it is UNVERSIONED")
        out = r.stdout
        assert "SymPy solves E = 1 + p*E" in out, (
            "the producer no longer DERIVES the expectation; a typed 1/(1-p) is an "
            "assertion, not a derivation")
        m = re.search(r"E\[boards to land 1 batch\]\s*:\s*([\d.]+)", out)
        assert m, f"no expected board count reported\n{out[-700:]}"
        boards = float(m.group(1))
        assert boards >= 1.0, f"fewer than 1 board to land a batch: {boards}"
        s = re.search(r"NumPy simulation, 200,000\s*:\s*([\d.]+)\s+agree to\s*([\d.]+)", out)
        assert s, f"the simulation cross-check is gone\n{out[-700:]}"
        assert float(s.group(2)) < 0.05, (
            f"the closed form and the simulation disagree by {s.group(2)}")

    def test_it_states_the_independence_assumption(self):
        r = _run(COST)
        if r.returncode == 2:
            pytest.skip("the durations ledger is absent")
        assert "assumes_independent_boards: True" in r.stdout, (
            "the producer no longer prints its own assumption, so the figure could "
            "be quoted as though boards were independent when they are not")
        assert "NOT MEASURED" in r.stdout, (
            "the producer no longer states what it does not measure")


class TestTheMetaProducerSeparatesPhraseFromConcept:
    def test_it_reports_both_populations(self):
        out = _run(META).stdout
        assert "HIS EXACT PHRASE" in out.upper(), out[-700:]
        assert "THE CONCEPT" in out.upper(), out[-700:]

    def test_it_does_not_merge_them_into_one_count(self):
        """The whole point: 1 merged count cannot express that he has discussed the
        concept at length and never under the name he used."""
        out = _run(META).stdout
        assert "rg` IS dischargeable" in out or "dischargeable" in out, (
            f"the producer no longer states its verdict\n{out[-700:]}")


class TestTheFablePatchRefusesASecondApplication:
    """★ A ONE-SHOT PATCH IS REACHED BY RUNNING IT AND BEING REFUSED.

    `scripts/apply_fable_identity_check_2026-11-24.py` adds the missing `Fable`
    entry to `IDENTITY_CHECKS`. It is a one-shot: it MUTATES the orchestrator, so a
    test cannot run it for effect without editing the subject mid-board, which is
    the 2026-11-02 failure where 2 of 8 findings were timing rather than defects.

    What CAN be run safely, and is a real property rather than a formality, is its
    IDEMPOTENCE GUARD. Having applied once, it must refuse -- because a second
    application would add a duplicate `Fable` key, and a duplicate key in a dict
    literal silently shadows the first. So the refusal path is the one worth
    pinning, and running it proves the script is reachable AND that re-running it is
    safe. The alternative, exempting it from the producer ratchet, would have proved
    neither.
    """

    PATCH = "apply_fable_identity_check_2026-11-24.py"

    def test_it_refuses_once_the_entry_exists_and_says_why(self):
        r = _run(self.PATCH, timeout=120)
        assert r.returncode == 1, (
            f"the patch exited {r.returncode}; having already been applied it must "
            f"REFUSE with 1, not re-apply\nstdout:\n{r.stdout[-500:]}")
        assert "already exists" in r.stdout, (
            f"it refused without naming the cause, which is indistinguishable from "
            f"a crash\nstdout:\n{r.stdout[-500:]}")

    def test_the_entry_it_adds_is_actually_present_and_unique(self):
        """ANTI-VACUITY. The refusal above would also be printed by a patch that
        never worked, if something else had added the key -- so the key is checked
        on the orchestrator's own syntax tree, and checked to appear ONCE."""
        import ast
        src = (ROOT / "bench" / "experiment_11_orchestrator.py").read_text()
        tree = ast.parse(src)
        table = None
        for n in ast.walk(tree):
            if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", "") == "IDENTITY_CHECKS":
                table = n.value
        assert table is not None, "IDENTITY_CHECKS is no longer an annotated assignment"
        keys = [k.value for k in table.keys]
        assert keys.count("Fable") == 1, (
            f"Fable appears {keys.count('Fable')} time(s) in IDENTITY_CHECKS; a "
            f"duplicate key silently shadows the first")
        checks = ast.literal_eval(table)
        assert checks["Fable"]["reject"], (
            "Fable's rejection list is empty, which is the DeepSeek weakness "
            "reproduced in a new seat: accept confirms the vendor, reject catches a "
            "wrong model from the right vendor")


class TestTheTokenProducerSeparatesWorkFromContext:
    """★ WHY THIS PRODUCER EXISTS AT ALL. A rise in billed tokens has 3 causes
    and only 2 of them are "more useful work": more OUTPUT per turn, a bigger
    CACHE-READ per turn, and more TURNS in the same clock. The middle one would
    look identical on a usage dashboard while meaning the opposite, because the
    OPEN-entry roster injected every turn grows with the backlog without bound.
    A version of this producer that merged them into one number would answer a
    different question than the one asked."""

    def test_it_reports_all_three_causes_separately(self):
        out = _run(TOKENS).stdout
        for token in ("out/turn", "cache/turn", "idle_share"):
            assert token in out, (
                f"the producer no longer reports {token!r}; the 3 causes of a token "
                f"rise must stay separated or the figure answers a different question"
                f"\n{out[-700:]}")

    def test_the_idle_share_is_a_share(self):
        out = _run(TOKENS).stdout
        shares = [float(m.group(1)) for m in
                  re.finditer(r"idle SHARE of wall-clock on \d{4}-\d{2}-\d{2}: "
                              r"([01]\.\d+)", out)]
        assert shares, f"no idle share reported\n{out[-700:]}"
        for v in shares:
            assert 0.0 <= v <= 1.0, f"an idle share outside [0, 1]: {v}"

    def test_it_names_the_composition_confound_it_cannot_separate(self):
        """The idle drop has an obvious competing explanation -- a day with fewer
        commit boards waits less with no fix at all. A producer that reported the
        drop without naming that confound would be the flattering measure."""
        out = _run(TOKENS).stdout
        assert "COMPOSITION" in out.upper(), (
            "the producer no longer names the composition confound, so its idle "
            "figure reads as an improvement it cannot establish")

    def test_the_regex_route_is_validated_against_full_json(self):
        """★ ANTI-VACUITY, AND THE POINT OF THE WHOLE FILE. The fast path reads
        1.3 GiB by regex. An instrument that has not been checked against a known
        answer is not a reading, so the producer carries a `--validate` mode that
        re-reads a prefix with `json.loads` and must find 0 disagreements."""
        r = subprocess.run([sys.executable, str(SCRIPTS / TOKENS),
                            "--validate", "40000"],
                           cwd=str(ROOT), capture_output=True, text=True,
                           timeout=300)
        assert r.returncode == 0, (
            f"the validation route exited {r.returncode}; its own contract is that "
            f"a disagreement between the regex and json.loads exits non-zero"
            f"\n{r.stdout[-700:]}")
        m = re.search(r"disagree\s*:\s*(\d+)", r.stdout)
        assert m, f"the validation no longer reports a disagreement count\n{r.stdout[-700:]}"
        assert int(m.group(1)) == 0, (
            f"{m.group(1)} line(s) disagree between the 2 extraction routes, so the "
            f"producer's figures are not a reading of the transcript")
        agree = re.search(r"agree\s*:\s*(\d+)", r.stdout)
        assert agree and int(agree.group(1)) > 1000, (
            f"the validation compared too few lines to mean anything: {r.stdout[-400:]}")


#: The CLI pre-dispatch probe. Entry B270 and ticket pf:1e07987d7a21.
CLI = "does_the_cli_answer_from_here_2026-11-24.py"


class TestTheCliProbeIsReachedAndBoardSafe:
    """★ IT IS EXERCISED IN `--quick` MODE AND THAT IS THE ONLY HONEST CHOICE ON
    A BOARD, not a weaker test. The full probe dispatches `claude -p`, whose seat
    budget this project sets at 900 s per seat; running that inside a commit
    board would add a quarter of an hour to every commit AND would report a
    failure on a machine that is merely busy. `--quick` dispatches NOTHING.

    The parts that CAN be decided deterministically --- the quiet predicate and
    the derived bound --- are executed against controlled inputs instead.
    """

    @staticmethod
    def _mod():
        import importlib.util
        spec = importlib.util.spec_from_file_location("cliprobe", SCRIPTS / CLI)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def test_quick_mode_runs_and_dispatches_nothing(self):
        r = subprocess.run([sys.executable, str(SCRIPTS / CLI), "--quick"],
                           cwd=str(ROOT), capture_output=True, text=True, timeout=300)
        assert r.returncode == 0, f"--quick exited {r.returncode}\n{r.stdout[-700:]}"
        assert "NOTHING was dispatched" in r.stdout, (
            f"--quick no longer states that it dispatched nothing, so a reader "
            f"cannot tell whether the CLI was actually called\n{r.stdout[-700:]}")
        assert "probing" not in r.stdout, (
            "--quick appears to have probed a directory; that mode must not "
            "dispatch the CLI")

    def test_the_bound_is_CALLED_out_of_the_dispatcher_not_typed(self):
        """★ THE FIGURE THAT MATTERS. A seat budget read wrongly as 100 s turned a
        working CLI into a reported blocker on 2026-11-24. The bound must come
        from the dispatcher's own config, and the origin string must SAY it was
        called --- a silent fallback that happens to equal the truth is the
        failure this asserts against."""
        m = self._mod()
        bound, origin = m.seat_timeout()
        assert bound >= m.FALLBACK_SEAT_TIMEOUT, (
            f"the derived bound {bound} is below the floor "
            f"{m.FALLBACK_SEAT_TIMEOUT}; a short bound cannot distinguish a dead "
            f"CLI from a working one, because `claude -p` emits nothing until done")
        assert "CALLED load_default_config()" in origin, (
            f"the bound was not obtained by CALLING the dispatcher's config "
            f"builder; origin was {origin!r}, which means it fell back")
        assert "claude_cli seat(s)" in origin and "max is" in origin, origin

    def test_a_busy_machine_is_not_quiet(self):
        """Executed against SYNTHETIC readings, so the verdict does not depend on
        how busy the real machine happens to be while the board runs."""
        m = self._mod()
        assert m.is_quiet({"pytest_live": 1, "load1": 0.1})[0] is False, (
            "a live test runner must make the machine NOT quiet")
        assert m.is_quiet({"pytest_live": 0, "load1": 9.9})[0] is False, (
            "a load of 9.9 must make the machine NOT quiet")
        assert m.is_quiet({"pytest_live": 0})[0] is False, (
            "an UNREADABLE load must fail closed, not open")
        assert m.is_quiet({"pytest_live": 0, "load1": 0.2})[0] is True, (
            "ANTI-VACUITY: a predicate that always returned False would pass "
            "the 3 assertions above while being useless")

    def test_it_reports_the_machine_before_any_verdict(self):
        r = subprocess.run([sys.executable, str(SCRIPTS / CLI), "--quick"],
                           cwd=str(ROOT), capture_output=True, text=True, timeout=300)
        for token in ("RECLAIMABLE", "swap used", "QUIET", "load averages"):
            assert token in r.stdout, (
                f"the probe no longer reports {token!r}; a 0-byte CLI result is "
                f"not attributable without the load it was taken under"
                f"\n{r.stdout[-700:]}")
        assert "NOT headroom" in r.stdout, (
            "the probe no longer warns that free pages are not headroom, which "
            "is the reading that was briefly mistaken for memory exhaustion")


class TestTheBoardSixProducerStatesItsOwnLimits:
    """★ IT IS REACHED HERE BECAUSE ITS FIGURES WERE QUOTED BEFORE IT EXISTED.
    Its own docstring records that: a share of one board's problems and a Wilson
    bound on a false-refusal rate both reached a panel brief and a report with no
    producing code. Committing it satisfies
    `measured-rate-travels-with-its-script`; running it here satisfies the
    symmetric half of `additive-standard`, under which an addition nothing
    reaches is not additive either."""

    def test_it_runs_and_reports_a_share_with_an_interval(self):
        r = _run(BOARD6)
        assert r.returncode in OK_EXITS[BOARD6], (
            f"{BOARD6} exited {r.returncode}\n{r.stdout[-700:]}")
        assert r.stdout.strip(), "it exited 0 and produced nothing"
        if r.returncode == 2:
            pytest.skip("it refuses when no board manifest is committed, which a "
                        "fresh clone legitimately has")
        ivs = INTERVAL.findall(r.stdout)
        assert ivs, f"no interval reported\n{r.stdout[-700:]}"
        for kind, lo, hi in ivs:
            assert 0.0 <= float(lo) <= float(hi) <= 1.0, f"{kind}: [{lo}, {hi}]"

    def test_it_refuses_to_let_a_wilson_interval_pass_as_a_rate(self):
        """★ THE SENTENCE WORTH GUARDING. These failures are NOT independent
        Bernoulli trials -- many share a producer, so 1 upstream fault moves a
        block of them together. A producer that printed the interval without
        that caveat would be citing a repeatable rate it cannot support."""
        out = _run(BOARD6).stdout
        if not out.strip():
            pytest.skip("no output")
        assert "NOT" in out and "independent" in out, (
            f"the producer no longer states that its trials are not independent, "
            f"so its interval reads as a repeatable rate\n{out[-700:]}")
        assert "post-hoc" in out, (
            "the producer no longer records that its classification into a family "
            "is the author's and post-hoc")

    def test_it_states_what_a_green_guard_run_is_worth(self):
        """8 tests observing 0 false refusals bounds that rate at a Wilson upper
        limit near 0.32, which excludes almost nothing. The producer exists partly
        to stop a green run being cited as evidence of specificity."""
        out = _run(BOARD6).stdout
        if not out.strip():
            pytest.skip("no output")
        assert "excludes" in out and "specificity" in out, (
            f"the producer no longer says what a green guard run is worth"
            f"\n{out[-700:]}")
