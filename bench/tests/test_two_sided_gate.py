"""Two-sided convergence gate (founder ruling 2026-06-10). Convergence requires BOTH
sides of the same diminishing-returns coin: gamma_critical >= gamma_alt_threshold (the
decay curve has flattened) AND K consecutive zero-new-critical rounds (the strict
'insurance' endpoint). gamma is an ACTIVE convergence condition, NOT 'reported only'."""
import pytest

import bench.reference_runner_v3 as rr


def test_both_sides_required():
    """Each arm must be able to block on its own, at whatever quiet run is set.

    THE SERIES ARE DERIVED FROM THE CONFIGURED QUIET RUN, 2026-10-17. They were
    literals built for a quiet run of 3 -- `[3, 1, 0, 0, 0]` -- and his ruling of
    2026-10-08 raised it to 7, so the "both sides met" case stopped meeting the
    count side and the test failed on the arm it was not testing. The claim here
    is that BOTH arms are active, which is a property of the gate rather than of
    the number 3.
    """
    cfg = rr.RunnerConfig()
    K = cfg.gamma_alt_consecutive_zero_crit
    full = [3, 1] + [0] * K            # the count side MET
    short = [3, 1] + [0] * (K - 1) + [1, 0]   # the count side NOT met
    r_idx = len(full) - 1

    # BOTH sides met -> converge
    conv, _ = rr._check_gamma_alt_convergence(r_idx, 0.5, full, cfg,
                                              gamma_critical=0.607)
    assert conv, f"gamma above threshold + {K} zeros must converge"

    # gamma below threshold (curve NOT flattened) -> gamma BLOCKS even when
    # the count side is satisfied
    conv2, r2 = rr._check_gamma_alt_convergence(r_idx, 0.5, full, cfg,
                                                gamma_critical=0.20)
    assert not conv2 and "gamma_critical" in r2, (
        "low gamma must block, which is what makes gamma an active condition "
        "rather than a report")

    # count NOT met -> blocks even with a high gamma
    conv3, _ = rr._check_gamma_alt_convergence(len(short) - 1, 0.5, short, cfg,
                                               gamma_critical=0.9)
    assert not conv3, (
        f"high gamma alone must not converge without {K} consecutive "
        f"zero-critical rounds")


def test_the_recorded_live_run_replays_under_both_quiet_runs():
    """The 9 June live run, replayed, and what the raised quiet run does to it.

    IT ASSERTED `first == 6`, WHICH WAS TRUE UNDER A QUIET RUN OF 3 and went red
    when his ruling of 2026-10-08 raised it to 7. The series is a RECORDED run,
    so lengthening it to make the test green would be falsifying the record. What
    changed is the gate, and the honest test records both readings.

    THE SERIES HAS 3 TRAILING ZEROS. Under a quiet run of 3 it converges at round
    6, which is the historical result and is reproduced here. Under 7 it does NOT
    converge within its 7 recorded rounds at all -- the run would have kept
    going. That is exactly the cost his ruling buys: the measured false-quiet rate
    at 3 consecutive quiet rounds was 0.126374 against a 0.05 target, and 7 is the
    smallest window with zero premature closes observed in the archive.
    """
    loc = [10, 1, 5, 1, 0, 0, 0]
    gcrit = [0.0, 0.0, 0.59, 0.58, 0.571, 0.584, 0.607]

    def first_converge(k):
        cfg = rr.RunnerConfig()
        cfg.gamma_alt_consecutive_zero_crit = k
        return next((r for r in range(len(loc))
                     if rr._check_gamma_alt_convergence(
                         r, 0.5, loc[:r + 1], cfg, gamma_critical=gcrit[r])[0]),
                    None)

    # 1. THE HISTORICAL READING, reproduced rather than taken on trust.
    assert first_converge(3) == 6, (
        "under the quiet run of 3 that was configured when this run was recorded, "
        "it converged at round 6; if that no longer reproduces, something other "
        "than the quiet run has changed")

    # 2. THE READING UNDER THE CONFIGURED QUIET RUN, derived from the series.
    cfg = rr.RunnerConfig()
    K = cfg.gamma_alt_consecutive_zero_crit
    first_zero = loc.index(0)
    needed = first_zero + K - 1
    got = first_converge(K)
    if needed < len(loc):
        assert got == needed, (
            f"with a quiet run of {K} and zeros from round {first_zero}, the gate "
            f"should fire at round {needed}; got {got}")
    else:
        assert got is None, (
            f"a quiet run of {K} needs {needed + 1} rounds and this recorded run "
            f"has {len(loc)}, so it must NOT converge; got round {got}")


# ===========================================================================
# WHEN 2 ENABLED CRITERIA DISAGREE, THE RUN SAYS SO -- qs:e85f3d2e1c13
# ===========================================================================
#: ★ WHAT IS AND IS NOT CHANGED, because the distinction is the whole point.
#: In run `severity_bounds_validation_20261102T004713Z` the novel-critical
#: series was [2, 1, 0, 0, 1, 0], so the two-sided gate's COUNT side never
#: closed at any round, and the run stopped at round 5 on STATE_CONVERGED, whose
#: `max_novel_findings` tolerance of 2 admits novel=1. 2 enabled criteria
#: disagreed and the more permissive one decided, SILENTLY.
#:
#: THE SEMANTICS ARE NOT CHANGED HERE. Whether a run may declare convergence on
#: the state gate while the count side is open changes what CONVERGENCE MEANS in
#: CDSFL, which is the founder's 4th human-in-the-loop category. It is also a
#: documented property of long standing: `bench/convergence_location.py` states
#: that the state gate "does not require a zero count" and tabulates 3 of 6
#: completed runs closing that way. So the decision stands pending his ruling.
#:
#: WHAT IS CHANGED IS THAT THE DISAGREEMENT IS RECORDED. That is the half which
#: makes the item a B20 blocker: a reader of the artefact must be able to SEE
#: that 2 criteria disagreed rather than meeting the word CONVERGED alone.
#:
#: ★ THIS FILE IS OFF THE PER-COMMIT BOARD, DELIBERATELY AND STATED. It is 1 of
#: the 643 files the commit gate does not reach, so these cases run in the FULL
#: collection -- which is the milestone board before the bounded-orchestrator
#: run, and therefore before the property is needed. Putting them on the
#: per-commit gate would cost a de-boarding under the non-increasing ratchet for
#: a property only a milestone needs. That is the tier split working.
import ast as _ast
import pathlib as _pathlib

_RUNNER = _pathlib.Path(__file__).resolve().parents[2] / "bench" / "reference_runner_v3.py"


def _count_side_fn():
    """Load ONLY the helper, by ast, without importing the whole runner.

    Importing `reference_runner_v3` pulls a tree this project measures at
    364.7 MiB and the heavy-work budget on the founder's machine is 1.
    """
    src = _RUNNER.read_text(encoding="utf-8", errors="replace")
    fn = next((n for n in _ast.parse(src).body
               if isinstance(n, _ast.FunctionDef)
               and n.name == "count_side_earliest_close"), None)
    assert fn is not None, (
        "count_side_earliest_close is gone from reference_runner_v3, so the "
        "state-gate disagreement can no longer be detected")
    ns: dict = {}
    exec(compile(_ast.Module(body=[fn], type_ignores=[]), "<helper>", "exec"), ns)
    return ns["count_side_earliest_close"]


class TestTheCountSideIsReportedWhenTheStateGateConverges:

    def test_the_live_series_never_closes_the_count_side(self):
        """THE OBSERVED CASE, reproduced. 3 independent routes agreed on None:
        this helper, a NumPy sliding window, and z3 returning unsat."""
        f = _count_side_fn()
        assert f([2, 1, 0, 0, 1, 0], 3) is None

    def test_a_closing_series_reports_its_earliest_round(self):
        """ANTI-VACUITY. A helper that answered None to everything would pass
        the case above and be useless."""
        f = _count_side_fn()
        assert f([0, 0, 0], 3) == 3
        assert f([1, 0, 0, 0], 3) == 4
        assert f([2, 1, 0, 0, 1, 0], 1) == 3

    def test_a_short_or_empty_series_is_None_rather_than_an_error(self):
        f = _count_side_fn()
        assert f([], 3) is None
        assert f([0, 0], 3) is None
        assert f(None, 3) is None

    def test_a_nonsense_k_is_None_rather_than_an_error(self):
        """A missing or unparsable requirement must not crash a live run."""
        f = _count_side_fn()
        assert f([0, 0, 0], 0) is None
        assert f([0, 0, 0], None) is None
        assert f([0, 0, 0], "x") is None

    def test_the_decision_itself_is_NOT_changed(self):
        """★ THE GUARD AGAINST MY OWN OVERREACH. Whether the state gate may stop
        a run while the count side is open is HIS ruling. If a future edit makes
        the recorded disagreement BLOCK convergence, this goes red and the
        change has to be argued rather than slipped in."""
        src = _RUNNER.read_text(encoding="utf-8", errors="replace")
        i = src.index("_two_sided_disagrees = ")
        window = src[i:i + 2600]
        for forbidden in ("converged = False", "converged=False",
                          "return False, _state_vs_count"):
            assert forbidden not in window, (
                f"the recorded disagreement now ALTERS the verdict "
                f"({forbidden!r}); that is a change to what convergence means "
                f"and it is the founder's 4th category, not mine")


# ===========================================================================
# BLOCKERS 1 AND 2 OF B20, BUILT 2026-12-09 -- fr:3599a74cc1aa, pf:573681c2b46f
# ===========================================================================
#: ★ THESE LIVE HERE RATHER THAN IN A NEW FILE for the reason recorded above:
#: the non-increasing board ratchet refuses a new board file without removing
#: one, and this file is already the subject-matter home for the runner's
#: convergence and stop behaviour. It is off the per-commit gate, so these run in
#: the FULL collection, which is the milestone board before the orchestrator run
#: -- the tier at which a B20 property is needed.
class TestTheHilInteractionSpecIsBuiltAndWired:
    """fr:3599a74cc1aa. The trigger decided WHEN to pause and said nothing about
    WHAT a pause emits, so a pause produced no defined record."""

    def _hrt(self):
        import importlib.util, sys
        p = _pathlib.Path(__file__).resolve().parents[2] / "bench" / "hil_review_trigger.py"
        spec = importlib.util.spec_from_file_location("_hrt_guard", p)
        m = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = m
        spec.loader.exec_module(m)
        return m

    def test_the_specification_file_exists(self):
        m = self._hrt()
        assert m.interaction_spec_path().is_file()

    def test_a_missing_specification_RAISES_rather_than_defaulting(self, tmp_path):
        """A silent fallback would recreate the defect: a pause under no
        specification is exactly what fr:3599a74cc1aa is about."""
        import pytest as _pytest
        m = self._hrt()
        with _pytest.raises(FileNotFoundError):
            m.interaction_spec_path(repo=tmp_path)

    def test_the_specification_carries_all_5_of_his_elements(self):
        m = self._hrt()
        text = m.interaction_spec_path().read_text(encoding="utf-8").lower()
        for needle in ("onboarding", "purpose of the experiment",
                       "which target", "no target exists", "register"):
            assert needle in text, needle
        assert len(m.INTERACTION_ELEMENTS) == 5, m.INTERACTION_ELEMENTS

    def test_a_complete_record_is_complete(self):
        m = self._hrt()
        #: A real `Verdict`: a stand-in with the wrong field names hid an empty reason.
        v = m.Verdict(True, "STALLED_AND_OUT_OF_ROOM", ("no progress", "no room"))
        r = m.interaction_record(v, 5, {
            "onboarding_first_skipping_installed": "run it, skip installed",
            "purpose_of_the_experiment": "dry run",
            "which_target_to_use": "bench/targets/x.md",
            "same_register_he_uses_now": "plain language"})
        assert r["complete"] is True, r
        assert (r["verdict"], r["reason"]) == (v.clause, "no progress; no room")

    def test_an_absent_element_is_named_MISSING_not_omitted(self):
        """An omitted element and a satisfied one must never look the same."""
        m = self._hrt()
        r = m.interaction_record(m.Verdict(True, "X"), 5, {"purpose_of_the_experiment": "p"})
        assert r["complete"] is False
        assert r["elements"]["onboarding_first_skipping_installed"] == "MISSING"
        assert "onboarding_first_skipping_installed" in r["missing_elements"]

    def test_supplying_BOTH_alternatives_is_ambiguous_and_refused(self):
        """Elements 3 and 4 are alternatives; both supplied leaves what was run
        undetermined, so it is not complete."""
        m = self._hrt()
        r = m.interaction_record(m.Verdict(True, "X"), 5, {
            "onboarding_first_skipping_installed": "a",
            "purpose_of_the_experiment": "b",
            "which_target_to_use": "c",
            "nature_of_the_experiment_when_no_target": "d",
            "same_register_he_uses_now": "e"})
        assert r["complete"] is False
        assert r["either_or_satisfied"] is False


class TestTheDiscriminationTallyReportsDeterminacy:
    """pf:573681c2b46f. The per-outcome breakdown was printed; how many controls
    actually DECIDED anything was not, so a reader had to know which outcome
    names count as determinate."""

    def _said(self, monkeypatch, capsys, *ends) -> str:
        """What the falsifier gate reports of its controls, run over 1 confirmed finding for
        each of `ends`: the outcome of its control, or None where it has no corrected copy."""
        import bench.falsifier_verify as falsifiers
        registry = rr.FindingRegistry()
        for n, end in enumerate(ends):
            registry.entries[f"C{n:04}"] = {
                "canonical_id": f"C{n:04}", "status": "OPEN", "severity": 0.5, "verdicts": [],
                "source_model": "CC2-SIM", "falsifier_code": f"assert {end!r}",
                "corrected_copy": "corrected" if end else ""}
        outcomes = iter([end for end in ends if end])
        monkeypatch.setattr(falsifiers, "reverify_falsifier", lambda *_a, **_k: "CONFIRMED")
        monkeypatch.setattr(rr, "run_discrimination_control",
                            lambda *_a, **_k: {"outcome": next(outcomes), "detail": ""})
        rr.apply_falsifier_verdicts(registry, 0, cfg=rr.RunnerConfig(falsifier_gate_enabled=True))
        return "".join(capsys.readouterr())

    def test_the_aggregate_line_exists(self, monkeypatch, capsys):
        said = self._said(monkeypatch, capsys, rr.DISC_PASSED, rr.DISC_FAILED, rr.DISC_PASSED,
                          rr.DISC_ERROR, None, None)
        assert ("3 of 6 DETERMINATE (2 discriminate, 1 no-discrimination), 1 indeterminate, "
                "2 with no control supplied") in said, (
            "the determinate/indeterminate aggregate is gone or miscounts, so 9 per-finding "
            "control lines can again read as 9 controls having run", said)
        assert "fall in NONE" not in said, said

    @pytest.mark.parametrize("ends,warned", [((rr.DISC_ERROR, None), True),
                                             ((rr.DISC_ERROR, rr.DISC_PASSED), False)])
    def test_the_zero_determinate_warning_exists(self, monkeypatch, capsys, ends, warned):
        said = self._said(monkeypatch, capsys, *ends)
        assert ("PROVIDED NO DISCRIMINATION" in said) is warned, said
        assert ("pf:573681c2b46f" in said) is warned, said

    def test_the_split_is_DERIVED_from_the_outcome_names(self, monkeypatch, capsys):
        """Not a typed constant: the determinate set must be computed from
        DISC_PASSED and DISC_FAILED, so adding an outcome cannot silently land
        on the wrong side. So every outcome there is goes through once, and a new one."""
        never = sorted(rr.DISC_INDETERMINATE)
        said = self._said(monkeypatch, capsys, rr.DISC_PASSED, rr.DISC_FAILED, *never,
                          "A_NEW_OUTCOME")
        assert (f"2 of {len(never) + 3} DETERMINATE (1 discriminate, 1 no-discrimination), "
                f"{len(never)} indeterminate, 0 with no control supplied") in said, said
        assert "1 outcome(s) fall in NONE" in said, said

    def test_the_misattribution_is_corrected_in_the_OPERATIVE_text(self):
        """pf:656ef00432e2's reader-facing half: 3 sites said the falsifier never
        read the target, which the measurement refutes -- 36 of 36 parseable
        falsifiers in that run DO read a file.

        ★ THIS TEST WAS TOO STRICT IN ITS FIRST VERSION AND ITS OWN RUN SAID SO.
        It forbade the phrase ANYWHERE, which also forbade the correction comments
        that RECORD what was changed by quoting the old wording -- a guard that
        makes documenting history a failure. It also caught a pre-existing comment
        that is already correctly framed, `never read the target through the
        overlay`, which names the interception mechanism and is therefore not the
        misattribution at all. So the assertion is now on the OPERATIVE text: the
        rendered string a reader sees, and the trailing comment on the constant.
        """
        root = _pathlib.Path(__file__).resolve().parents[2]

        #: 1. the RENDERED string, which is what a human actually reads
        import importlib.util, sys
        fe_path = root / "bench" / "fix_efficacy.py"
        spec = importlib.util.spec_from_file_location("_fe_guard", fe_path)
        fe = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = fe
        spec.loader.exec_module(fe)
        rendered = None
        for v in fe.__dict__.values():
            if isinstance(v, dict) and fe.NOT_INTERCEPTED in v:
                rendered = v[fe.NOT_INTERCEPTED]
                break
        assert rendered, "no rendered reason found for NOT_INTERCEPTED"
        assert "falsifier never read" not in rendered, rendered
        assert "did not intercept" in rendered, rendered
        assert "limit of the PROBE" in rendered, rendered

        #: 2. the trailing comment on each constant, which is what a maintainer
        #: reads at the definition
        for rel, const in (("bench/fix_efficacy.py", "NOT_INTERCEPTED ="),
                           ("bench/reference_runner_v3.py",
                            "DISC_NOT_INTERCEPTED =")):
            src = (root / rel).read_text(encoding="utf-8", errors="replace")
            line = next(l for l in src.splitlines()
                        if l.startswith(const) or l.lstrip().startswith(const))
            assert "never read" not in line, (rel, line)
            assert "did not intercept" in line, (rel, line)

        #: 3. and the correction is ATTRIBUTED to its measurement, so a later
        #: reader can check it rather than take it on trust
        rr = (root / "bench" / "reference_runner_v3.py").read_text(
            encoding="utf-8", errors="replace")
        assert "do_the_falsifiers_read_their_target_2026-12-09.py" in rr


class TestTheReadIsResolvedToTheTarget:
    """Seat `fable`, joint round, 2026-12-09. `measure()` counts any call NAMED
    like a read; `classify()` resolves the read's PATH. Each class is driven."""

    def _p(self):
        import importlib.util, pathlib
        path = (pathlib.Path(__file__).resolve().parents[2] / "scripts"
                / "do_the_falsifiers_read_their_target_2026-12-09.py")
        spec = importlib.util.spec_from_file_location("_dfr", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def test_each_class_is_reachable(self):
        c, t = self._p().classify, {"t.md"}
        assert c('s = open("t.md").read()', t) == "READS_TARGET"
        assert c('import pathlib\ns = pathlib.Path("d/t.md").read_text()', t) == "READS_TARGET"
        assert c('import os\nT = os.environ.get("CDSFL_TARGET", "x")\ns = open(T).read()', t) == "READS_TARGET"
        assert c('s = open("other.md").read()', t) == "READS_OTHER_ONLY"
        assert c('s = open(somewhere()).read()', t) == "UNRESOLVED"
        assert c('print(1)', t) == "NO_READ"
        assert c('def (', t) == "UNPARSED"

    def test_a_write_or_a_pipe_read_is_not_a_read_of_the_target(self):
        """The 2 inputs the call-name count accepts and should not."""
        c, t = self._p().classify, {"t.md"}
        assert c('open("t.md", "w").write("x")', t) == "NO_READ"
        assert c('import subprocess\nsubprocess.Popen(["ls"]).stdout.read()', t) == "NO_READ"

    def test_the_archived_run_has_no_falsifier_that_reads_only_another_file(self):
        m = self._p().measure_target()
        if "error" in m:
            import pytest
            pytest.skip(m["error"])
        assert m["counts"].get("READS_OTHER_ONLY", 0) == 0, m["rows"]
        assert m["counts"].get("NO_READ", 0) == 0, m["rows"]


class TestAPauseEmitsTheInteractionRecord:
    """Seat `fable`, joint round, 2026-12-09. `interaction_record` had 0 callers
    outside this file, so no pause emitted what the specification requires."""

    from bench.hil_review_trigger import Verdict
    PAUSED = Verdict(True, "STALLED_AND_OUT_OF_ROOM", ("no progress",))

    def _rr(self):
        import pathlib, sys
        bench = pathlib.Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(bench))
        import reference_runner_v3 as rr
        return rr

    def test_the_target_is_derived_and_nothing_else_is_invented(self):
        rr = self._rr()

        class Cfg:
            test_article, hil_interaction = "docs/t.md", {}
        r = rr._hil_interaction_at_pause(Cfg(), self.PAUSED, 3)
        assert r["elements"]["which_target_to_use"] == "docs/t.md"
        assert r["either_or_satisfied"] is True
        assert r["complete"] is False
        assert "purpose_of_the_experiment" in r["missing_elements"]

    def test_a_stated_nature_is_not_overridden_by_the_target(self):
        rr = self._rr()

        class Cfg:
            test_article = "docs/t.md"
            hil_interaction = {"nature_of_the_experiment_when_no_target": "a dry run"}
        r = rr._hil_interaction_at_pause(Cfg(), self.PAUSED, 3)
        assert r["either_or_supplied"] == ["nature_of_the_experiment_when_no_target"]

    def test_the_proposed_settings_leave_nothing_missing(self):
        """The settings the orchestrator run starts from, put through the real wrapper."""
        import json
        import types
        path = _pathlib.Path(__file__).resolve().parents[2] / "bench/b20_configs/b20_dry_run_arm.json"
        cfg = types.SimpleNamespace(**json.loads(path.read_text(encoding="utf-8")))
        r = rr._hil_interaction_at_pause(cfg, self.PAUSED, 1)
        assert r["complete"], (r["missing_elements"], r["either_or_supplied"])


def test_the_read_producer_separates_rows_sources_target_and_apparatus(tmp_path):
    """2026-12-09 joint round. `read_a_file` counts REGISTRY ROWS that open ANY
    file. The producer must also report distinct sources, how many NAME the
    target, and how many NOT_INTERCEPTED records had 0 retarget substitutions
    (the overlay was never on the path read)."""
    import importlib.util, json, pathlib
    repo = pathlib.Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location(
        "_read_producer", repo / "scripts" /
        "do_the_falsifiers_read_their_target_2026-12-09.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    reads_target = "print(open('/x/staged/T.md').read())"
    reads_other = "print(open('/etc/hosts').read())"
    rep = {"target_file": "/x/staged/T.md", "registry": {"entries": {
        "C1": {"falsifier_code": reads_target,
               "alt": {"falsifier_code": reads_target}},
        "C2": {"falsifier_code": reads_other,
               "disc": {"outcome": "INDETERMINATE_NOT_INTERCEPTED",
                        "intercepted": False, "retarget_substitutions": 0}}}}}
    p = repo / "bench" / "logs" / f"_read_producer_probe_{tmp_path.name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        p.write_text(json.dumps(rep))
        got = m.measure(p)
    finally:
        p.unlink()
    assert got["read_a_file"] == 3 and got["distinct"] == 2, got
    assert got["distinct_read_a_file"] == 2, got
    assert got["names_target"] == 1, "opening /etc/hosts is not reading the target"
    assert got["not_intercepted"] == 1 and got["not_intercepted_zero_retarget"] == 1


def test_every_hil_pause_emits_the_interaction_record():
    """2026-12-09 joint round. `interaction_record` had no production caller.
    Every `sys.exit(42)` (the HIL pause) in the runner must be preceded, in the
    same block, by a call to `interaction_record`."""
    import ast, pathlib
    src = (pathlib.Path(__file__).resolve().parents[2] / "bench" /
           "reference_runner_v3.py").read_text(encoding="utf-8", errors="replace")
    tree = ast.parse(src)
    sites, wired = 0, 0
    blocks = [getattr(n, f) for n in ast.walk(tree)
              for f in ("body", "orelse", "finalbody")
              if isinstance(getattr(n, f, None), list)]
    for body in blocks:
        for i, st in enumerate(body):
            if (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
                    and ast.unparse(st.value) == "sys.exit(42)"):
                sites += 1
                #: `_hil_interaction_at_pause` is the runner's one wrapper round
                #: `interaction_record` (composed 2026-12-09, joint round 2): the
                #: direct call and the wrapper both count, and the wrapper is
                #: separately required to reach `interaction_record` below.
                wired += any("interaction_record" in ast.unparse(b)
                             or "_hil_interaction_at_pause" in ast.unparse(b)
                             for b in body[:i])
    assert sites >= 2, sites
    assert wired == sites, f"{sites - wired} HIL pause(s) emit no interaction record"
    helper = next((n for n in tree.body if isinstance(n, ast.FunctionDef)
                   and n.name == "_hil_interaction_at_pause"), None)
    if helper is not None:
        assert "interaction_record" in ast.unparse(helper), (
            "the pause wrapper no longer reaches interaction_record")


class TestTheSeatDisagreementProducerRuns:
    """`scripts/what_the_two_seats_disagreed_about_2026-12-09.py` is EXECUTED here.

    WHY THIS CLASS EXISTS AND WHY IT IS HERE RATHER THAN IN A NEW FILE. The
    producer backs 9 numeric claims quoted to 2 panel seats, so
    `measured-rate-travels-with-its-script` requires it committed beside them.
    But a committed producer nothing reaches is the additive standard's
    SYMMETRIC failure -- an addition wired to no caller -- and the free panel
    caught exactly that defect twice in the round this producer measures
    (`interaction_record` had no production caller, found independently by both
    seats). Measured before this class was written: the producer was named in
    1 file, `bench/logs/.../BRIEF.md`, and `bench/logs/**` is GITIGNORED, so the
    only citation would not have survived the commit.

    A NEW DATED GUARD FILE WAS THE OBVIOUS MOVE AND IS THE WRONG ONE. The
    project has 10 of them and each costs about 16.9 s on every full suite run
    for ever, against a suite already at 1016 files. This file is already
    today's guard for today's work and already names today's other producer, so
    the marginal cost here is 1 subprocess rather than a whole collection entry.

    THE ASSERTIONS ARE ON THE PRODUCER'S DECISIONS, NOT ON ITS PROSE. A test
    that grepped the output for `0.500000` would pass on a producer that printed
    the string and computed nothing -- the `execute-do-not-grep` failure this
    project has recorded 4 times. So the module is imported and its functions
    are CALLED.
    """

    PRODUCER = "what_the_two_seats_disagreed_about_2026-12-09.py"

    @staticmethod
    def _repo():
        """DERIVED from this file, never from a module-level REPO.

        This file defines `rr`, `_ast`, `_pathlib` and `_RUNNER` at module
        level and NOTHING ELSE. Assuming a `REPO` constant here is the
        repo-root-name guess this session has now made 4 times in a day.
        """
        return _pathlib.Path(__file__).resolve().parents[2]

    def _module(self):
        import importlib.util
        import pytest
        path = self._repo() / "scripts" / self.PRODUCER
        if not path.is_file():
            pytest.skip(f"{self.PRODUCER} absent")
        spec = importlib.util.spec_from_file_location("_seatdis", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_the_producer_runs_to_exit_zero(self):
        import subprocess
        import sys
        import pytest
        repo = self._repo()
        path = repo / "scripts" / self.PRODUCER
        if not path.is_file():
            pytest.skip(f"{self.PRODUCER} absent")
        r = subprocess.run([sys.executable, "-I", str(path)],
                           capture_output=True, text=True, cwd=str(repo),
                           timeout=180)
        # The producer READS AN UNCOMMITTED ROUND. In a clone without it the
        # producer REFUSES by design, and that refusal is a pass here: what is
        # asserted is that it never returns a figure it could not compute.
        if r.returncode != 0:
            assert "REFUSED" in (r.stdout + r.stderr), (
                f"non-zero exit without a refusal:\n{r.stdout}\n{r.stderr}")
            return
        assert "PAIRED SUBJECTS" in r.stdout, r.stdout[-700:]
        assert "SEVERITY DISAGREEMENT" in r.stdout, r.stdout[-700:]

    def test_an_absent_round_refuses_rather_than_returning_zero(self):
        import pytest
        mod = self._module()
        with pytest.raises(SystemExit) as exc:
            mod.seat_findings("a_round_that_cannot_exist_2026-12-09")
        assert "REFUSED" in str(exc.value)

    def test_a_subject_matching_unevenly_is_unpaired_not_guessed(self):
        """The C1-digest subject matches 1 finding for cc2 and 2 for fable."""
        import pytest
        mod = self._module()
        try:
            found = mod.seat_findings()
        except SystemExit:
            pytest.skip("the measured round is not in this tree")
        paired, unpaired = mod.pairs(found)
        keys = [k for k, _ in unpaired]
        assert "c1_digest" in keys, (
            f"a subject with 1 finding against 2 must NOT pair; unpaired={keys}")
        for key, a, b in paired:
            assert a[0] and b[0], f"{key} paired an empty title"

    def test_the_clopper_pearson_interval_is_not_inverted(self):
        """The bug this producer was built with: the 2 targets swapped.

        The first version put `alpha/2` on the UPPER bound and `1-alpha/2` on
        the lower, and returned [0.805880, 0.194120]. Bisection found the same
        inverted pair, so the solver was never the fault -- the domain
        assertion is what caught it.
        """
        mod = self._module()
        for x, n in ((0, 4), (2, 4), (4, 4), (10, 22)):
            a, b = mod.cp_two_routes(x, n)
            for lo, hi in (a, b):
                assert 0.0 <= lo <= hi <= 1.0, f"inverted at {x}/{n}: [{lo}, {hi}]"
            assert abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9, (
                f"the 2 routes disagree at {x}/{n}: {a} against {b}")

    def test_wilson_agrees_across_its_two_routes(self):
        mod = self._module()
        for x, n in ((0, 4), (2, 4), (4, 4), (10, 22), (1, 100)):
            a, b = mod.wilson_two_routes(x, n)
            assert abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9, (
                f"Wilson routes disagree at {x}/{n}: {a} against {b}")
