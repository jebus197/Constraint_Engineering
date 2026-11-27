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
import pathlib
import subprocess
import sys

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
    before = runner.CRITICAL_SEVERITY_THRESHOLD
    yield before
    runner.CRITICAL_SEVERITY_THRESHOLD = before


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
