"""THE DOMAIN-CUT ENFORCEMENT SWITCH MUST BE THROWABLE BY A REAL RUN.

WHY THIS EXISTS. The free `cc2` seat found, in the JOINT panel round of
2026-11-26, that `domain_cut_enforced` was a DEAD SWITCH.
`wire_module_mirrors` read it as `getattr(cfg, "domain_cut_enforced", False)`
and the run artefact recorded it as `critical_severity_domain_cut_enforced`,
but `RunnerConfig` carried no such field across its 101 fields and
`bench/tools/run_simulated_experiment.py` carried no flag, so the ONLY thing
that had ever set it was a test double. An opt-in that cannot be opted into is
the addition-nothing-reaches half of `additive-standard`, and it is the same
class as the 11 confirmed defects that standard's own measurement counts.

VERIFIED BEFORE THE FIX WAS ADOPTED, not after: `domain_cut_enforced` was
absent from `dataclasses.fields(RunnerConfig)`, the 2 product readers were both
`getattr` sites that could only ever see False, and `--help` on the launcher
printed no such flag. The seat's diagnosis was reproduced by execution before
any of its code was taken.

WHAT THE FIX MUST NOT DO, and this is the other seat's finding. `fable`, in the
same round, measured that ENFORCING the domain cut moves +4747 CRITICAL calls
on biology and -6573 on chemistry over 36,928 archived severities, on floats
never scored on CTCAE or GHS -- CTCAE Grade 3 of 5 is 0.600 under `grade/5` and
0.500 under `(grade-1)/(5-1)`, both strictly increasing, and the biology cut of
0.6 splits them. So the DEFAULT MUST STAY OFF, and this guard pins that as
hard as it pins the switch's existence. Making the switch throwable and leaving
it thrown would have been worse than the dead switch.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import subprocess
import sys
import types

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
LAUNCHER = REPO / "bench" / "tools" / "run_simulated_experiment.py"


@pytest.fixture(scope="module")
def runner():
    import bench.reference_runner_v3 as r
    return r


@pytest.fixture
def threshold_restored(runner):
    """★ RESTORE THE CAPTURED ORIGINAL, NOT A FRESH DEFAULT.

    `wire_module_mirrors` assigns module globals, so any test calling it leaks
    into the rest of the session. The seat's own version restored by calling
    `wire_module_mirrors(RunnerConfig())`, which is itself a mutation and
    assumes the default domain still yields the value the session started with
    -- `a_restore_is_itself_a_mutation`. This captures the actual value and puts
    it back, and does so in teardown so a failing assertion cannot skip it.
    """
    import bench.evidence as evidence
    before, why = runner.CRITICAL_SEVERITY_THRESHOLD, runner.CRITICAL_SEVERITY_PROVENANCE
    ledger, scale = evidence.LEDGER_CRITICAL_SEVERITY, dict(runner._SEVERITY_SCALE)
    reads = dict(sys.modules[runner.count_severities_by.__module__]._SEVERITY)
    yield before
    runner.CRITICAL_SEVERITY_THRESHOLD, runner.CRITICAL_SEVERITY_PROVENANCE = before, why
    evidence.LEDGER_CRITICAL_SEVERITY = ledger
    runner._SEVERITY_SCALE.update(scale)
    runner.count_severities_by(**reads)


def test_the_field_exists_and_defaults_off(runner):
    fields = {f.name: f for f in dataclasses.fields(runner.RunnerConfig)}
    assert "domain_cut_enforced" in fields, (
        "RunnerConfig carries no `domain_cut_enforced` field, so the opt-in "
        "`wire_module_mirrors` reads can only ever be False -- the dead switch "
        "the cc2 seat found on 2026-11-26")
    assert fields["domain_cut_enforced"].default is False, (
        "the default must be OFF: enforcing the domain cut moves +4747 biology "
        "and -6573 chemistry CRITICAL calls over 36,928 archived severities, on "
        "floats never scored on those scales")


def test_the_premise_holds_or_this_file_proves_nothing(runner):
    """PRECONDITION. If the default domain and the test domain resolved to the
    SAME cut, every assertion below would pass whether the switch worked or
    not."""
    default_cut, _, _ = runner._resolve_run_cut(runner.DEFAULT_SEVERITY_DOMAIN)
    chem_cut, _, declared = runner._resolve_run_cut("chemistry")
    assert declared is True, "chemistry must declare a scale for this test to bite"
    assert default_cut != chem_cut, (
        f"both domains resolve to {default_cut}, so nothing here can "
        f"distinguish an enforced cut from an unenforced one")


def test_the_switch_moves_the_live_cut_and_only_when_thrown(runner, threshold_restored):
    """EXECUTED in BOTH directions, which is the whole point: a flag that is
    read but changes nothing is the same defect as a flag nothing sets."""
    off = runner.wire_module_mirrors(runner.RunnerConfig(domain="chemistry"))
    assert off["critical_cut_enforced"] is False
    assert off["critical_cut"] == 0.8, "chemistry's own cut must still RESOLVE"
    assert off["critical_cut_live"] == 0.7, (
        "with the switch off the gate must keep the default-domain cut; "
        "moving it would apply a domain level to a bare float")
    assert off["critical_cut_diverges"] is True
    assert "NOT ENFORCED" in off["critical_cut_provenance"], (
        "a divergent unenforced run must SAY it is unenforced, or a reader "
        "cannot tell a domain-validated gate from the default")

    on = runner.wire_module_mirrors(
        runner.RunnerConfig(domain="chemistry", domain_cut_enforced=True))
    assert on["critical_cut_enforced"] is True
    assert on["critical_cut_live"] == 0.8, (
        "with the switch thrown the gate must use the run domain's own cut; "
        "if this is still 0.7 the flag is read and discarded")
    assert runner.CRITICAL_SEVERITY_THRESHOLD == 0.8, (
        "the module global the 21 comparison sites read must follow")


def test_the_definition_of_critical_that_was_fixed_beforehand_is_the_one_in_force(runner, threshold_restored):
    """The file frozen before the 3 paid runs holds the scales that the harness uses; their settings and reports name it."""
    from bench.ordinal_gate import critical_cut, level_codes, written
    frozen = "bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-12-29.md"
    rows = {cells[0]: cells[1:] for line in (REPO / frozen).read_text(encoding="utf-8").splitlines()
            if len(cells := [c.strip() for c in line.strip("|").split("|")]) == 4}
    for domain in ("engineering", "software", "biology", "chemistry"):
        levels, (cut, why) = level_codes(domain), critical_cut(domain)
        scale, stated, critical = rows[domain]
        assert why.startswith(f"{domain}: {scale}, critical level")
        assert stated == "; ".join(map(written, levels))
        assert critical == written(next(level for level in levels if level[0] == cut))

    def report(**settings):
        runner.wire_module_mirrors(runner.RunnerConfig(**settings))
        rounds = types.SimpleNamespace(entries={f"C{i}": {"open_since_round": i // 3, "severity": 0.7, "status": "OPEN"} for i in range(7)})
        return runner.gamma_threshold_profile(rounds, 3)
    for name in ("exp53_configs/53_control_zero_restart_2026-12-27", "exp50_configs/50_physics_exam_live_redesigned_2026-09-10",
                 "exp51_configs/51_biology_exam_live_redesigned_2026-09-10"):
        settings = json.loads((REPO / f"bench/{name}.json").read_text(encoding="utf-8"))
        assert settings["domain_cut_enforced"] is True and frozen in json.dumps(settings["_changes_2026_12_28"])
        said = report(**{key: settings[key] for key in ("domain", "domain_cut_enforced", "severity_application")})
        assert said["prereg"] == frozen
        assert "from 0.7 (7-8 high) on" in said["boundary_band_sensitivity"]["basis"]
        assert "from 0.9 (9-10 safety or regulatory) on" in said["boundary_band_sensitivity"]["basis"]
    assert report(domain="software")["prereg"] == "bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-05-18.md"


def test_a_run_that_enforces_a_cut_names_a_scale(runner, threshold_restored):
    """Physics declares none, so its run names the domain that its text serves; without one it does not start."""
    import bench.evidence as evidence

    def cut(**settings):
        runner.wire_module_mirrors(runner.RunnerConfig(domain_cut_enforced=True, **settings))
        return runner.CRITICAL_SEVERITY_THRESHOLD, evidence.LEDGER_CRITICAL_SEVERITY
    with pytest.raises(ValueError, match="severity_application"):
        cut(domain="physics")
    assert cut(domain="physics", severity_application="engineering") == (0.7, 0.7)
    assert cut(domain="biology") == (0.6, 0.6), "the ledger of evidence keeps a cut of its own"


def test_the_questions_speak_the_runs_own_scale(runner, threshold_restored):
    """And without a scale each of them reads as it did before 2026-12-28."""
    from bench.tests.test_routing_prompt_is_target_aware import DOC, FINDING
    residual = {"C0001": {"severity": 0.9, "status": "UNCONFIRMED", "description": "d"}}

    def asked(kind):
        return (runner._routing_resolve_prompt(FINDING, "t.md", DOC, kind), runner._falsification_field(kind, "/x/t.md"),
                runner._sweep_prompt(residual, "t.md", DOC))
    runner.wire_module_mirrors(runner.RunnerConfig(domain="physics"))
    assert not any("SEVERITY_IF_RIGHT" in q for kind in ("prose", "python") for q in asked(kind))
    assert runner._what_to_file("prose") is runner._POC_CONTEXT_INSTRUCTION and runner._example_severity() == "0.9"
    assert runner._severity_head().startswith("asserted")
    runner.wire_module_mirrors(runner.RunnerConfig(domain="physics", domain_cut_enforced=True,
                                                   severity_application="engineering"))
    for kind in ("prose", "python"):
        ladder, field, sweep = asked(kind)
        assert all("SEVERITY_AS_IT_STANDS" in q and "SEVERITY_IF_RIGHT" in q for q in (ladder, field, sweep))
        assert all("0.7 (7-8 high)" in q for q in (ladder, sweep)), "who did not file it has not seen the scale"
        assert "File EVERY fault you find" in runner._what_to_file(kind)
    assert "proof-of-concept" in runner._what_to_file("python")
    assert "proof-of-concept" not in runner._what_to_file("prose"), "a document is no codebase"
    assert runner._example_severity() == "0.4 (4-6 moderate)"
    head = runner._severity_head()
    assert "on the scale for engineering; critical from 0.7 (7-8 high)" in head and not head.startswith("asserted")


def test_the_harness_reads_a_severity_from_its_own_run(runner, threshold_restored, tmp_path):
    """Only where that run shows the fault. What the author filed stays beside it."""
    text = tmp_path / "text.md"
    text.write_text("The product of 2 and 3 is 7.")
    code = (f"text = open({str(text)!r}).read()\n"
            "print('SEVERITY_AS_IT_STANDS: 0.9 (9-10 safety or regulatory)\\nSEVERITY_IF_RIGHT: 0.1 (1 no effect)')\n"
            "assert 'and 3 is 7' not in text, 'FALSIFIED: 2 times 3 is 6'\n")
    enforced = runner.RunnerConfig(domain="engineering", domain_cut_enforced=True)
    runner.wire_module_mirrors(enforced)
    entry, held = {"severity": 0.4}, {"severity": 0.4}
    assert runner._run_test(entry, code) == "CONFIRMED"
    assert (entry["severity"], entry["severity_filed"], entry["severity_worked_out"]["state"]) == (0.9, 0.4, "differs")
    assert runner._run_test(entry, code) == "CONFIRMED" and entry["severity_filed"] == 0.4, "run again it is still the author's"
    assert runner._run_test(held, code.replace("is 7", "is 8")) == "REFUTED" and held == {"severity": 0.4}
    runner.wire_module_mirrors(runner.RunnerConfig(domain="engineering"))
    assert runner._run_test(held, code) == "CONFIRMED" and held == {"severity": 0.4}, "no scale, no reading"


#: The forms in which answers state a severity; the words of 1 level go in at {}.
STATED = {
    "a line": "FINDING_ID: F001\nSEVERITY: {}\nDESCRIPTION: 4 is wrong\n",
    "bold marks": "**FINDING_ID**: F001\n**Severity**: {}\n**DESCRIPTION**: 4 is wrong\n",
    "between bars": "FINDING_ID: F001 | SEVERITY: {} | FLAW_CLASS: 1\nDESCRIPTION: 4 is wrong\n",
    "a table": "FINDING_ID: F001\n| SEVERITY | {} |\nDESCRIPTION: 4 is wrong\n",
    "a heading": "### FINDING_ID\nF001\n### SEVERITY\n{}\nDESCRIPTION: 4 is wrong\n",
    "beside the name": "**F001** (severity {})\nFIND: 4 is wrong\nFIX: say 3\n",
    "JSON": '```json\n[{{"finding_id": "F001", "severity": "{}", "description": "4 is wrong"}}]\n```\n',
    "JSON that breaks off": '[{{"finding_id": "F001", "severity": "{}", "description": "4 is wrong", "verified": TRUE',
    "field marks": "".join(f"<<<CDSFL_FIELD field={field} id=F001>>>{said}<<<CDSFL_FIELD_END>>>\n" for field, said in (
        ("FINDING_ID", "F001"), ("SEVERITY", "{}"), ("DESCRIPTION", "4 is wrong"))),
    "marks behind the label": "FINDING_ID: F001\n**SEVERITY:** <<<CDSFL_FIELD field=SEVERITY id=F001>>>{}"
                              "<<<CDSFL_FIELD_END>>>\nDESCRIPTION: 4 is wrong\n",
}


@pytest.mark.parametrize("form", STATED)
def test_a_severity_is_read_on_the_runs_scale_in_every_form(runner, threshold_restored, form):
    """Until 2026-12-28 "Grade 3 (CTCAE v6.0)", a critical level, was filed at 0.5, as if it had not been stated, and
    the marks around a field refused every word. Of a number and a graver name the name counts."""
    runner.wire_module_mirrors(runner.RunnerConfig(domain="biology", domain_cut_enforced=True))
    for said, counts in (("0.4 (Grade 2 moderate)", 0.4), ("Grade 3 (CTCAE v6.0)", 0.6), ("0.2 (Grade 5)", 1.0),
                         ("0.65", 0.65)):
        got = runner.parse_findings("CC2", 1, STATED[form].format(said))
        assert [f.severity for f in got] == [pytest.approx(counts)], (said, got)


def test_a_finding_that_states_no_severity_is_not_a_mild_one(runner, threshold_restored, capsys):
    """Unknown is not "not critical": it stands at the critical level until it is worked out, and the log names it."""
    def read():
        return [runner.parse_findings("CC2", 1, f"FINDING_ID: F001\n{line}DESCRIPTION: 4 is wrong\n")[0].severity
                for line in ("", "SEVERITY: Grade 4 (CTCAE v6.0)\n")]
    runner.wire_module_mirrors(runner.RunnerConfig(domain="biology"))
    assert read() == [0.5, 0.5], "a run without a scale reads as before"
    assert "states no severity" not in "".join(capsys.readouterr())
    runner.wire_module_mirrors(runner.RunnerConfig(domain="biology", domain_cut_enforced=True))
    assert read() == [0.6, 0.8]
    assert "F001 states no severity" in "".join(capsys.readouterr())


def test_what_a_test_works_out_takes_the_place_of_a_severity_nobody_stated(runner, threshold_restored):
    """The log said "counts as 0.7 until it is worked out". Its test worked out 0.2, and it stayed at 0.7: critical in the
    stop rules, and "its author filed 0.7" was sent to an author that had filed none. What was stated is never lowered."""
    runner.wire_module_mirrors(runner.RunnerConfig(domain="engineering", domain_cut_enforced=True))
    test = 'print("SEVERITY_AS_IT_STANDS: 0.2")\nprint("SEVERITY_IF_RIGHT: 0.1")\nassert 3 * 4.5 == 14.5\n'
    as_json = '[{{"FINDING_ID": "F001", {}"FLAW_CLASS": 5, "FIND": "14.5 is wrong"}}]'
    in_marks = "FINDING_ID: F001\n{}<<<CDSFL_FIELD field=DESCRIPTION id=F001>>>14.5 is wrong<<<CDSFL_FIELD_END>>>\n"
    for form, line in (("FINDING_ID: F001\n{}DESCRIPTION: 14.5 is wrong\n", "SEVERITY: 0.7\n"),
                       (as_json, '"SEVERITY": 0.7, '), (in_marks, "<<<CDSFL_FIELD field=SEVERITY id=F001>>>0.7<<<CDSFL_FIELD_END>>>\n")):
        for stated, then, state in (("", 0.2, "proven"), (line, 0.7, "differs")):
            [found] = runner.parse_findings("CC2", 1, form.format(stated))
            registry = runner.FindingRegistry()
            cid = registry.register(found, "CC2")
            registry = runner.FindingRegistry.from_dict(json.loads(json.dumps(registry.to_dict())))      # a resume between
            entry = registry.entries[cid]
            assert entry["severity"] == 0.7
            for _ in range(2):          # a test is run again in later rounds
                assert runner._run_test(entry, test) == "CONFIRMED"
                assert (entry["severity"], entry["severity_worked_out"]["state"]) == (then, state), (form, entry["severity_worked_out"])


def test_a_calibrated_severity_is_not_raised_again_by_the_next_run_of_its_test(runner, threshold_restored):
    """The gate runs the test of a finding again until it is closed, and each run put back what the author had filed."""
    cfg = runner.RunnerConfig(domain="engineering", domain_cut_enforced=True, severity_calibration_enabled=True)
    runner.wire_module_mirrors(cfg)
    test = 'print("SEVERITY_AS_IT_STANDS: 0.7")\nprint("SEVERITY_IF_RIGHT: 0.1")\nassert 3 * 4.5 == 14.5\n'
    entry = {"severity": 0.7, "latent": True, "latent_source": "external", "status": "CONFIRMED"}
    registry = types.SimpleNamespace(entries={"C0001": entry})
    entry["falsifier_verdict"] = runner._run_test(entry, test)
    assert (entry["severity"], runner._apply_severity_calibration(registry, cfg, 3)) == (0.7, 1)
    lowered = entry["severity"]
    assert lowered < 0.7 and runner._run_test(entry, test) == "CONFIRMED" and entry["severity"] == lowered


def test_an_author_is_told_whose_severity_is_not_proven(runner):
    said = {"state": "asserted", "why": "its test prints no level of the scale"}
    entries = {"C0001": {"open_since_round": 2, "source_model": "CC2", "severity_worked_out": said},
               "C0002": {"open_since_round": 2, "source_model": "CC2", "severity_worked_out": {"state": "proven", "why": "w"}},
               "C0003": {"open_since_round": 1, "source_model": "CC2", "severity_worked_out": said},
               "C0004": {"open_since_round": 2, "source_model": "Gemini"}}
    told = runner._severities_not_proven(types.SimpleNamespace(entries=entries), 2)
    assert list(told) == ["CC2"] and "C0001: its test prints no level" in told["CC2"], told
    assert not any(name in told["CC2"] for name in ("C0002", "C0003")), told


def test_the_launcher_parses_the_flag(runner):
    """EXECUTED through the launcher's own parser, not by reading its source."""
    sys.path.insert(0, str(LAUNCHER.parent))
    import importlib.util
    spec = importlib.util.spec_from_file_location("_rse", LAUNCHER)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_rse"] = m
    spec.loader.exec_module(m)
    p = m.build_parser()
    args = p.parse_args(["--domain-cut-enforced"])
    assert getattr(args, "domain_cut_enforced", None) is True, (
        "the launcher's parser does not produce `domain_cut_enforced`")
    default_args = p.parse_args([])
    assert getattr(default_args, "domain_cut_enforced", None) is False, (
        "the flag must default to False at the launcher too")


def test_the_flag_is_threaded_into_the_config():
    """★ THE ONE SOURCE-TEXT ASSERTION IN THIS FILE, AND THE BOUNDARY IS STATED.

    `main()` builds its `RunnerConfig` inline and cannot be called without
    starting a real run, so there is no seam to execute for this one link.
    `execute-do-not-grep` holds that a source-text test asserts only that the
    module is self-consistent -- true here, and it is the strongest available
    form for THIS link. The 2 tests either side of it are executed: the parser
    really produces the attribute, and the field really moves the gate. What
    this one adds is that the 2 are connected, because a flag that parses and is
    never passed would satisfy both of them.
    """
    src = LAUNCHER.read_text(encoding="utf-8")
    assert "domain_cut_enforced=bool(getattr(args, \"domain_cut_enforced\"" in src, (
        "the launcher parses --domain-cut-enforced but does not pass it into "
        "RunnerConfig, so the flag would change nothing")
