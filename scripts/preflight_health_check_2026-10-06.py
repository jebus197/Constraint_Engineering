#!/usr/bin/env python3
"""CDSFL POST: pass or fail against each check, and halt the boot at the first fail.

THE FOUNDER'S ASK, 2026-10-06: *"We should probably have some kind of integrity check
anyway, before an experiment runs to report if all prerequisite modes are live and the
system overall is green - before an experiment can proceed. I believe some time ago I
gave an analogy of a computer bios health check."*

AND THE SEMANTICS, same day, which overrule the first version of this file: *"on a
bios screen when 'booting up' it prints a simple message against each check, which is
just 'pass or fail'. If a test passes then the next check fails, the system is halted,
giving the user an opportunity to investigate. This fits an early paradigm as CDSFL as
an 'operating system', that can operate over many models and many systems
independently of the underlying system itself."*

So: PASS or FAIL, nothing in between, and the first FAIL halts. The first version
reported 3 states and returned without blocking, on the reasoning that "a health check
that silently blocks is worse than none". The ruling answers that: a HALT is not
silent. It names the failing check, stops, and hands the operator the machine.

THE 3-STATE SCHEME WAS HIDING A DEFECT, and dropping it exposes it. AMBER never set
the exit code, and a check whose own code raised was mapped to AMBER -- so a BROKEN
CHECK BOOTED. Measured by `scripts/post_semantics_2026-10-06.py` part 1: injecting a
check that raises returned exit 0 from the previous version. A guard that cannot fail
is not a guard. Here, a check that raises is a FAIL.

WHY EACH ROW EXECUTES SOMETHING, which is the whole point. A facility can be ARMED IN
CONFIGURATION AND INERT IN FACT. The capability ladder was armed throughout and
climbed nothing, because every simulated seat resolved to one model -- 0 of 6 source
seats got a climb between 2 different models, and no configuration comparison could
ever have seen it.

THE ORDER IS LOAD-BEARING UNDER HALT-ON-FIRST, in a way it was not when every row ran.
A check that runs before its own precondition is reporting on an unestablished
premise, and the halt then stops at the wrong row. `post_semantics_2026-10-06.py`
part 2 holds the order against the declared dependencies with z3 and an independent
index scan.

`--all` RUNS EVERY CHECK INSTEAD OF HALTING, and it is not a weakening of the ruling.
Halt-on-first costs 1 boot cycle per failure: SymPy gives k runs to clear k failures
against 1 for a diagnostic listing, agreeing with a NumPy simulation on 2000 of 2000
trials. The halting screen is the default and the gate; `--all` is the service manual.

Run:  python3 scripts/preflight_health_check_2026-10-06.py
      python3 scripts/preflight_health_check_2026-10-06.py --all
      python3 scripts/preflight_health_check_2026-10-06.py --seats CC2-SIM,Fable-SIM
Exit: 0 every check passed, 1 a check FAILED (boot halted).
"""
from __future__ import annotations

import argparse
import os
import pathlib
import sys
import traceback

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

PASS, FAIL = "PASS", "FAIL"
#: Printed in the rows a halt never reached. Not a verdict -- an absence of one.
NOT_RUN = "not run"

DEFAULT_SEATS = ["CC2-SIM", "ChatGPT-SIM", "Codex-SIM", "DeepSeek-SIM",
                 "Gemini-SIM", "Fable-SIM"]

_WIDTH = 72


def _parse_args(argv=None):
    p = argparse.ArgumentParser(
        prog="preflight_health_check_2026-10-06.py",
        description="CDSFL POST — pass/fail per check, halting at the first fail.")
    p.add_argument("--seats", default=",".join(DEFAULT_SEATS),
                   help="comma-separated seat labels the run will dispatch")
    p.add_argument("--seat-models", default=None, dest="seat_models",
                   help="the seat-model mode the run RESOLVED to (uniform|ladder). "
                        "A caller that knows its own resolved value must pass it; "
                        "omitted, the launcher's declared default is read instead, "
                        "which is only correct when nothing overrode it.")
    p.add_argument("--expect-uniform-ladder", action="store_true",
                   dest="expect_uniform",
                   help="the run deliberately uses --seat-models uniform as a "
                        "control arm, so a non-climbing ladder is expected and is "
                        "reported as PASS rather than halting the boot")
    p.add_argument("--all", action="store_true", dest="run_all",
                   help="run every check instead of halting at the first failure; "
                        "lists all failures in 1 pass for diagnosis")
    return p.parse_args(argv)


# ───────────────────────── the checks ─────────────────────────
# Each returns (status, headline, notes). Each must EXECUTE something.
# A check declares whether it needs the seat roster; nothing is inferred from its
# position in CHECKS, because keying that on `fn is CHECKS[0][1]` meant replacing
# the list silently changed which check received the roster.

def _launcher_rung_budget() -> int:
    """The rung budget the simulated runner will actually use, read from it.

    0 means exhaust. Falls back to the dataclass default only if the launcher does
    not set it at all, and says so rather than guessing.
    """
    import ast
    from bench.reference_runner_v3 import RunnerConfig
    src = (REPO / "bench" / "tools" / "run_simulated_experiment.py").read_text(
        encoding="utf-8")
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Call) and (
                getattr(node.func, "attr", None)
                or getattr(node.func, "id", None)) == "RunnerConfig":
            for kw in node.keywords:
                if kw.arg != "routing_max_rungs":
                    continue
                v = kw.value
                # `x if cond else 0` — take the fallback, which is the default path
                if isinstance(v, ast.IfExp):
                    v = v.orelse
                if isinstance(v, ast.Constant) and isinstance(v.value, int):
                    return v.value
    return int(getattr(RunnerConfig, "routing_max_rungs", 2) or 2)


def _launcher_seat_models() -> str:
    """What `--seat-models` the simulated runner DEFAULTS to: "uniform" or "ladder".

    THIS IS THE SECOND CAUSE OF THE INERT LADDER, and reading `DEFAULT_LADDER`
    directly cannot see it. `run_simulated_experiment.py:697` consults the ladder
    ONLY when `--seat-models ladder` is passed, and the flag defaults to "uniform",
    which maps every seat to a single model. The project record names this as cause
    2 of 2: "the ORDER was right but every seat was answered by the SAME model, so
    0 of 6 source seats got a climb between 2 different models". The ladder ran,
    logged rungs, could record "ladder exhausted", and rehearsed nothing.

    The first version of this check read the ladder mapping and passed, which is the
    SAME error it caught once already one level up: measuring a configuration other
    than the one about to run.
    """
    import ast
    src = (REPO / "bench" / "tools" / "run_simulated_experiment.py").read_text(
        encoding="utf-8")
    for node in ast.walk(ast.parse(src)):
        if not (isinstance(node, ast.Call)
                and getattr(node.func, "attr", None) == "add_argument"):
            continue
        flags = [a.value for a in node.args
                 if isinstance(a, ast.Constant) and isinstance(a.value, str)]
        if "--seat-models" not in flags:
            continue
        for kw in node.keywords:
            if kw.arg == "default" and isinstance(kw.value, ast.Constant):
                return str(kw.value.value)
    return "unknown"


def check_facilities_armed():
    """Which named facilities the simulated runner actually sets."""
    import ast
    src = (REPO / "bench" / "tools" / "run_simulated_experiment.py").read_text(
        encoding="utf-8")
    want = ("burst_mode", "immune_memory_enabled", "hardened_gate_enabled",
            "apply_fixes_back_enabled", "routing_enabled", "falsifier_gate_enabled",
            "sk_enabled", "routing_max_rungs")
    seen = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Call) and (
                getattr(node.func, "attr", None)
                or getattr(node.func, "id", None)) == "RunnerConfig":
            for kw in node.keywords:
                if kw.arg in want:
                    seen.add(kw.arg)
    missing = [w for w in want if w not in seen]
    if missing:
        return FAIL, (f"{len(missing)} facility/-ies left at default, so the run's "
                      f"configuration is partly unknown: {missing}"), []
    budget = _launcher_rung_budget()
    return PASS, f"all {len(want)} named facilities set explicitly", [
        f"routing_max_rungs = {budget}" + (" (exhaust the ladder)" if budget == 0
                                           else " rung(s)")]


def check_severity_test_is_present():
    """Does a PROVEN sub-critical stop blocking, and an UNPROVEN one keep blocking?"""
    from bench.reference_runner_v3 import FindingRegistry
    base = {"canonical_id": "C1", "status": "UNCONFIRMED", "severity": 0.45,
            "verified": False, "verdicts": [], "description": "p",
            "source_model": "SIM", "proposed_fix": "", "open_since_round": 0,
            "last_status_change_round": 0, "computed_evidence": [],
            "routing_history": [], "falsifier_code": "", "falsifier_verdict": ""}
    r1 = FindingRegistry(); r1.entries = {"C1": dict(base)}
    unproven = r1.unverified_critical_count()
    r2 = FindingRegistry()
    proven_e = dict(base)
    proven_e["severity_proof"] = {"status": "PASS", "model_rk": 0.31,
                                  "recomputed_rk": 0.31}
    r2.entries = {"C1": proven_e}
    proven = r2.unverified_critical_count()
    if unproven == 1 and proven == 0:
        return PASS, "proven sub-critical clears, unproven still blocks", []
    if unproven == 0:
        return FAIL, ("an UNPROVEN sub-critical does NOT block — a model can open "
                      "the gate by asserting a number"), []
    return FAIL, (f"the severity test is absent or inert "
                  f"(unproven={unproven}, proven={proven})"), []


def check_in_round_clearance_is_monotone():
    """Can the in-round clearance ever RAISE the blocker count?"""
    from bench.reference_runner_v3 import FindingRegistry
    base = {"canonical_id": "C1", "status": "UNCONFIRMED", "severity": 0.95,
            "verified": False, "verdicts": [], "description": "p",
            "source_model": "SIM", "proposed_fix": "", "open_since_round": 0,
            "last_status_change_round": 0, "computed_evidence": [],
            "routing_history": [], "falsifier_code": "", "falsifier_verdict": ""}
    rises = []
    for new_status, new_ver in (("CONFIRMED", True), ("REFUTED", False)):
        r = FindingRegistry(); r.entries = {"C1": dict(base)}
        before = r.unverified_critical_count()
        r.entries["C1"]["status"] = new_status
        r.entries["C1"]["verified"] = new_ver
        if r.unverified_critical_count() > before:
            rises.append(new_status)
    if rises:
        return FAIL, (f"{len(rises)} clearance transition(s) RAISE the blocker "
                      f"count: {rises}"), []
    return PASS, "no clearance transition raises the blocker count", []


def check_blockers_are_not_labelled_settled():
    """Is any status both counted as an A4 blocker and printed under SETTLED?"""
    from bench.reference_runner_v3 import FindingRegistry, FINDING_STATUS_VOCABULARY
    bad = []
    for st in sorted(FINDING_STATUS_VOCABULARY):
        reg = FindingRegistry()
        reg.entries = {"C0001": {
            "canonical_id": "C0001", "status": st, "severity": 0.45,
            "verified": False, "verdicts": [], "description": "probe",
            "source_model": "SIM", "proposed_fix": "", "open_since_round": 0,
            "last_status_change_round": 0, "computed_evidence": [],
            "routing_history": [], "falsifier_code": "", "falsifier_verdict": ""}}
        try:
            n = reg.unverified_critical_count()
            text = reg.build_summary(3)
        except Exception:
            continue
        if n < 1 or "--- SETTLED" not in text:
            continue
        block = text.split("--- SETTLED", 1)[1].split("\n---", 1)[0]
        if "C0001" in block:
            bad.append(st)
    if bad:
        return FAIL, (f"{len(bad)} blocking status(es) printed as SETTLED: {bad} — "
                      f"the panel is told not to challenge what holds the run open"), []
    return PASS, "no blocking status is printed as SETTLED", []


def check_capability_ladder_climbs(seats, expect_uniform=False, seat_models=None):
    """Does climbing the ladder reach more than 1 distinct model, AS THE RUN WILL?"""
    from bench.routing import rank_falsifier_writers
    from bench.tools import sim_dispatch_shim as SHIM
    # THE BUDGET MUST COME FROM WHAT THE RUN WILL USE, NOT THE DATACLASS DEFAULT.
    # The first version of this check read `RunnerConfig.routing_max_rungs` and
    # reported the ladder INERT while the launcher had already been set to exhaust.
    # A preflight check that measures a different configuration from the one about
    # to run is worse than none — it is the "armed in config, inert in fact" error
    # it exists to catch, committed by the catcher.
    budget = _launcher_rung_budget()
    # THE RESOLVED VALUE WINS OVER THE DECLARED DEFAULT. Reading only the default
    # would re-commit, in this check's own wiring, the error it exists to catch:
    # a caller passing `--seat-models ladder` would still be told the ladder is
    # uniform, and the boot would halt on a configuration nobody was going to run.
    seat_models = seat_models or _launcher_seat_models()
    mixed = 0
    notes = [f"launcher --seat-models default: {seat_models}",
             f"launcher routing_max_rungs: {budget}"]
    for src in seats:
        rungs = rank_falsifier_writers(seats, exclude=(src,))
        eff = rungs if not budget else rungs[:budget]
        models = [SHIM.DEFAULT_LADDER.get(r, "opus") for r in eff]
        mixed += len(set(models)) > 1
        notes.append(f"{src} -> {models}")
    if len(seats) < 2:
        # A 1-seat roster legitimately has no rung to climb to. Informational,
        # not a failure: exp56's single-seat arm is a pre-registered condition.
        return PASS, ("1-seat roster: there is no rung above the source, so the "
                      "ladder is empty by construction, not inert"), notes
    if seat_models != "ladder":
        # THE MAPPING BEING MIXED IS NOT THE SAME AS THE RUN USING IT.
        if expect_uniform:
            return PASS, (f"ladder uniform BY REQUEST (--seat-models "
                          f"{seat_models}): a deliberate control arm"), notes
        return FAIL, (f"the ladder cannot climb: the launcher defaults to "
                      f"--seat-models {seat_models}, which answers every seat with "
                      f"1 model, so 0 of {len(seats)} seats get a cross-model "
                      f"climb however many rungs are budgeted"), notes
    if mixed < len(seats):
        return FAIL, (f"only {mixed} of {len(seats)} seats get a climb between 2 "
                      f"different models — the ladder is inert for "
                      f"{len(seats) - mixed} of them"), notes
    return PASS, f"all {mixed} of {len(seats)} seats get a mixed climb", notes


def check_every_seat_is_fully_registered(seats, expect_uniform=False,
                                         seat_models=None):
    """Is every seated model present in every per-model table, or does it default?

    TASKS B13 AND B21. HIS RULING, 2026-10-16: *"adding and removing models can
    become much simpler, because the only thing that governs capability is
    demonstrated measured capability, not model names"*, and *"The ideal scenario
    is that ... this should become a trivial feature of the harness for a
    researcher to do."*

    WHY A LOUD CHECK AND NOT A SINGLE REGISTRATION POINT YET.
    `scripts/how_many_places_must_change_to_add_a_model_2026-10-16.py` measures
    what a new seat costs: a researcher must edit **12 per-model tables across 6
    live-harness files** and add 1 registry `.toml`, and of the 10 steps a new
    seat passes through, **9 fail SILENTLY and only 1 fails loudly -- 90.0000%,
    Wilson [59.5850%, 98.2124%], Clopper-Pearson [55.4984%, 99.7471%]**. That
    producer's own conclusion is that *"the real problem is not the count, it is
    the failure mode"*, and that making admission trivial means making the misses
    LOUD first. A single registration point changes how every seat is configured
    and is recorded as needing his ruling; making the misses loud does not change
    any configuration at all, so it is built here.

    WHAT A MISS COSTS WITHOUT THIS. A researcher who misses a table gets a seat
    that RUNS while losing whatever that table gated -- what `base_model_label`'s
    own docstring calls *"a capability lost with no error"*, a shape recorded 8
    times in this project.

    REPORTS RATHER THAN REFUSES, deliberately, AND THE SCREEN STAYS 2-STATE. A
    missing per-model entry degrades a seat; it does not invalidate the run, and
    a POST check that refuses every run with an unregistered stand-in would be
    switched off -- the same reasoning the suite gate already applies to STALE.
    A third status was considered and rejected: this screen is PASS or FAIL and
    halts at the first FAIL, and `post_semantics_2026-10-06.py` reasons over that
    with z3. So an incomplete seat returns PASS with the absences NAMED in the
    headline and every missing table in the notes, which the screen prints on a
    PASS as well as on a FAIL. The operator sees them and decides.
    """
    notes = []
    missing_total = 0
    try:
        import importlib
        rc = importlib.import_module("runner_core")
    except Exception:                                              # noqa: BLE001
        try:
            from bench import runner_core as rc                    # type: ignore
        except Exception as exc:                                   # noqa: BLE001
            return FAIL, f"per-model tables unreadable ({exc})", notes
    try:
        from bench.cdsfl_registry import composer as comp
    except Exception as exc:                                       # noqa: BLE001
        return FAIL, f"composer tables unreadable ({exc})", notes
    #: ★ B267, 2026-12-11: THE IDENTITY TABLE WAS THE ONE PER-SEAT TABLE THIS
    #: CHECK NEVER VERIFIED, which is exactly the defect it exists to catch. A
    #: seat missing from `IDENTITY_CHECKS` gets `{}`, so `accept_terms` is `[]`
    #: and `any(... for term in [])` is False UNCONDITIONALLY -- the seat cannot
    #: pass identity whatever it answers. That happened for real to the Fable
    #: seat for its whole existence, and nothing reported it.
    #:
    #: IMPORTED STRICTLY, AND NOT WITH `getattr(orch, "IDENTITY_CHECKS", {})`:
    #: an empty dict would report 6 of 6 seats absent and recreate this very
    #: function's 2026-11-02 false positive, which is recorded in its own
    #: refusal text above. A failure to import is a FAIL with its reason named.
    try:
        from bench import experiment_11_orchestrator as orch      # type: ignore
    except Exception:                                              # noqa: BLE001
        try:
            import importlib
            orch = importlib.import_module("experiment_11_orchestrator")
        except Exception as exc:                                   # noqa: BLE001
            return FAIL, f"identity table unreadable ({exc})", notes
    if not isinstance(getattr(orch, "IDENTITY_CHECKS", None), dict) \
            or not orch.IDENTITY_CHECKS:
        return FAIL, ("the orchestrator's IDENTITY_CHECKS table is absent or "
                      "empty, so no seat could pass an identity check"), notes

    #: table name -> (mapping, how to key it from a seat label).
    #:
    #: THE COMPOSER TABLES ARE KEYED DIFFERENTLY, and getting that wrong
    #: produced a FALSE POSITIVE on the first run of this check: it reported CC2
    #: and ChatGPT as absent from `PHENOTYPE_TRANSFORMS` when both are present
    #: under the composer's own keys (`opus_4_6`, `chatgpt_5_4`). The mapping is
    #: `composer.COMPOSER_MODEL_MAP`, which is what
    #: `scripts/how_many_places_must_change_to_add_a_model_2026-10-16.py`
    #: already uses -- a reminder that the instrument for this existed and the
    #: first version of this check reinvented its key derivation and got it
    #: wrong.
    # ★ A SILENT DEFAULT INSIDE THE SILENT-DEFAULT DETECTOR, found 2026-11-02.
    # This read `base = getattr(rc, "base_model_label", lambda s: s)`.
    # `base_model_label` is defined in `bench/reference_runner_v3.py:790` and NOT
    # in `runner_core`, so the getattr ALWAYS took its default -- the identity
    # function -- and no seat label was ever resolved. The visible cost: all 6
    # simulated seats were reported absent from all 4 tables, when
    # `runner_core._spec_key` resolves `CC2-SIM` to `CC2`, which IS present. The
    # check was accusing correct code, and that false positive was the stated
    # reason this check reported instead of refusing.
    #
    # `_spec_key` is the right resolver and its own docstring says why it exists:
    # a simulated panellist carries the mandatory `-SIM` suffix, so an exact
    # lookup returns {} and the model silently gets default params.
    #
    # NO IDENTITY FALLBACK. If the resolver is gone, this check FAILS rather than
    # quietly comparing raw labels -- which is the whole lesson above.
    base = getattr(rc, "_spec_key", None)
    if base is None:
        return FAIL, ("runner_core._spec_key is gone, so a seat label cannot be "
                      "resolved to its table key. Refusing rather than comparing "
                      "raw labels, which reported 6 of 6 simulated seats as "
                      "unregistered on 2026-11-02."), notes
    cmap = getattr(comp, "COMPOSER_MODEL_MAP", {}) or {}

    def composer_key(label):
        return cmap.get(label, cmap.get(base(label), base(label)))

    tables = {
        #: keyed by `base`, the SAME resolver the 2 runner_core tables use, which
        #: strips the -SIM suffix -- verified 2026-12-11 that all 4 rosters still PASS.
        "orchestrator.IDENTITY_CHECKS": (orch.IDENTITY_CHECKS, base),
        "runner_core.MODEL_SPECS": (getattr(rc, "MODEL_SPECS", {}), base),
        "runner_core.INITIAL_FINGERPRINTS":
            (getattr(rc, "INITIAL_FINGERPRINTS", {}), base),
        "composer.PHENOTYPE_TRANSFORMS":
            (getattr(comp, "PHENOTYPE_TRANSFORMS", {}), composer_key),
        "composer.MODEL_COHERENCE_BUDGETS":
            (getattr(comp, "MODEL_COHERENCE_BUDGETS", {}), composer_key),
    }
    for seat in seats or ():
        label = str(seat or "").strip()
        if not label:
            continue
        absent = []
        for name, (mapping, key_fn) in tables.items():
            try:
                key = key_fn(label)
            except Exception:                                      # noqa: BLE001
                key = label
            if not isinstance(mapping, dict):
                continue
            if key not in mapping and label not in mapping:
                absent.append(f"{name} (looked for {key!r})")
        if absent:
            missing_total += len(absent)
            notes.append(f"{label}: absent from {len(absent)} table(s) — "
                         + "; ".join(absent))
        else:
            notes.append(f"{label}: present in all {len(tables)} table(s)")
    if not seats:
        return FAIL, "no seats declared, so registration cannot be checked", notes
    if missing_total:
        # ★ REFUSES AS OF 2026-11-02, ON HIS RULING of 2026-11-01, verbatim: *"If
        # a model a researcher wishes to add fails registration, then that is a
        # failure of both the intent to make adding a model trivial and of the
        # mechanics I asked you to build to make this the case. So it should
        # cause the pre-flight checks to fail and the issue should be raised
        # loudly for the researcher/HIL to investigate and to fix. But fixing a
        # failing registration should also preferably be made as trivial for a
        # HIL to fix as possible. So clear indications should be offered in the
        # pre-flight check for any such failures."*
        #
        # THIS CHECK USED TO REPORT RATHER THAN REFUSE, and the reason given was
        # that refusing every run with an unregistered stand-in would get the
        # screen switched off. THAT REASON RESTED ON THIS CHECK'S OWN FALSE
        # POSITIVE: the identity-fallback defect above reported all 6 simulated
        # seats as unregistered, so refusing really would have blocked every
        # simulated run. With the resolver wired, MEASURED 2026-11-02: the real
        # 5-seat roster is present in all 4 tables and so is the 6-seat
        # simulated roster, while the unregistered `Kimi` is correctly absent
        # from all 4. So refusing now costs nothing a researcher has not caused.
        bad = [n for n in notes if "absent from" in n]
        return FAIL, (
            f"{missing_total} per-model table entr(ies) MISSING across "
            f"{len(bad)} of {len(seats)} seat(s). Each absence is a SILENT "
            f"default at run time: the seat RUNS and loses whatever that table "
            f"gated. TO FIX: add the seat under the key named in each line "
            f"below. The 2 runner_core tables are keyed by VENDOR label and the "
            f"2 composer tables by the composer's own key via "
            f"composer.COMPOSER_MODEL_MAP, so a new vendor needs an entry in "
            f"that map as well. A simulated seat needs no entry: its `-SIM` "
            f"suffix resolves to the vendor label through "
            f"runner_core._spec_key."), notes
    return PASS, (f"all {len(seats)} seat(s) present in all {len(tables)} "
                  f"per-model table(s)"), notes


#: (name, fn, wants_seats). ORDER IS LOAD-BEARING — see the module docstring and
#: `post_semantics_2026-10-06.py` part 2, which holds it with z3.
def check_policy_layers_merge():
    """B21 step 4: every policy layer must merge against universal.

    HIS DIRECTION on B21, 2026-10-17: wire `validate_all_policies()` as the
    run-level preflight CC2 recommended, "reporting every missing registration
    at once and refusing the run".

    WHY THIS ONE IS SAFE WHERE STEP 1 IS NOT. This validator only ever refuses
    a run whose layers do not merge; it cannot change what a passing run does.
    Measured when it was wired: 17 layers validate and 0 are broken, so it
    lands GREEN and acts as a ratchet against a future break rather than
    fixing a present one. That is the honest description -- a check that lands
    green is not evidence that it was needed, only that it is not yet earning
    its keep.

    STEP 1, by contrast, was measured and REFUSED: wiring `load_effective_policy`
    so the merged policy decides would cap 46 of 47 shipped configs below their
    configured round count, 97.8723% Wilson [88.8870%, 99.6234%], because the
    policy's `protocol.max_rounds = 5` matches 0 of 47 configs and 0 configs
    leave the field unset. See
    scripts/would_wiring_the_policy_engine_change_a_run_2026-10-17.py.
    """
    try:
        from bench.cdsfl_registry.registry import validate_all_policies
    except Exception as exc:                                   # noqa: BLE001
        return FAIL, f"the policy registry could not be imported: {exc}", []
    results = validate_all_policies()
    if not results:
        return FAIL, ("the validator returned nothing at all, so it validated "
                      "nothing and a broken layer would pass"), []
    bad = {k: v for k, v in results.items() if v != "ok"}
    if bad:
        return FAIL, (f"{len(bad)} of {len(results)} policy layer(s) do not "
                      f"merge against universal, so the effective policy for a "
                      f"run is undefined"), [f"{k}: {v[:120]}"
                                             for k, v in sorted(bad.items())]
    return PASS, f"all {len(results)} policy layers merge against universal", []


def check_routes_are_authenticated(seats, expect_uniform=False, seat_models=None):
    """Every route this roster will dispatch through answers. HIS POLICY, 2026-10-28.

    HIS INSTRUCTION, verbatim: *"We should make a policy that Claude CLI and all
    other model logins (when running in multi-vendor paid mode), should be checked
    first before beginning any substantial body of work. If not a loud alert
    should be issued to do so. Then I won't come back and find a large body of
    work I thought I had authorised hadn't been done because of a simple failed
    re-auth."*

    WHAT IT COST TO LEARN. On 2026-10-28 his CLI's OAuth session had expired
    before he authorised a night's work. Nothing ran. The panel's aliveness probe
    caught it, but only at DISPATCH, after a 19,888-character brief was written.
    This POST already ran before every experiment and carried 7 checks, NONE of
    which looked at authentication.

    HIS FOLLOW-UP QUESTION IS WHAT FIXES THE DESIGN: *"But how does this solve
    needing to run a similar probe during free reviews and simulated runs? The
    probe would need to still function and to discern between the two conditions
    I think."* There are not 2 conditions. A free panel and a simulated run both
    dispatch through `claude -p`; a paid dispatch additionally names a seat whose
    route is not `claude_cli`. So the ROUTE SET is read from the roster and
    exactly those routes are probed. No mode flag exists, so none can be wrong.

    HIS RULING on the outbound half: *"Run the probe when a paid dispatch has been
    authorised, as you suggest."* A vendor endpoint is contacted only for a route
    the roster names, and every probe used is free of inference cost.

    FIRST IN THE ORDER, DELIBERATELY. Under halt-at-first-failure a check placed
    first hides the rest, and for this one that is correct: if the route is dead,
    every other verdict is moot because nothing will dispatch at all.
    """
    # NOT CONSULTED FROM INSIDE THE TEST SUITE, and this is a statement rather
    # than a silence. `conftest.py` sets CDSFL_UNDER_PYTEST and installs a
    # netguard that DENIES the `claude` subprocess, so a probe here would report
    # a logout that has not happened and would halt the POST at the wrong row --
    # measured: it changed which check the halt test observed. Under pytest no
    # real dispatch occurs either, so there is nothing to protect. The check's
    # own behaviour is verified directly, with the subprocess stubbed, in
    # bench/tests/test_the_route_probe_discerns_by_roster_2026-10-28.py.
    if os.environ.get("CDSFL_UNDER_PYTEST"):
        return PASS, "", ["routes NOT consulted: running under pytest, where the "
                          "netguard denies the CLI and no dispatch occurs"]
    import importlib.util as _ilu
    probe_path = REPO / "scripts" / "route_auth_probe_2026-10-28.py"
    spec = _ilu.spec_from_file_location("route_probe_post", probe_path)
    rp = _ilu.module_from_spec(spec)
    sys.modules["route_probe_post"] = rp
    spec.loader.exec_module(rp)

    # THE ROUTE MAP IS IMPORTED, NOT COPIED. 2 spellings of 1 table drift apart,
    # which is the defect class this project has measured more than any other.
    panel = REPO / "bench" / "confer_maths_panel_2026-09-05.py"
    pspec = _ilu.spec_from_file_location("panel_for_routes", panel)
    pm = _ilu.module_from_spec(pspec)
    sys.modules["panel_for_routes"] = pm
    pspec.loader.exec_module(pm)
    roster = {name: (name, model, route) for name, model, route in pm._ALL}

    wanted, unknown = [], []
    for s in seats:
        key = str(s).strip()
        if key in roster:
            wanted.append(roster[key])
        else:
            unknown.append(key)
    if not wanted:
        # A simulated run names SIM seats, which dispatch through the CLI.
        wanted = [("sim", "sim", "claude_cli")]

    res = rp.probe_routes(wanted)
    notes = [f"{'OK  ' if r.get('ok') else 'FAIL'} {r['route']}: {r['why']}"
             for r in res["probed"]]
    for r in res["failures"]:
        if r.get("remedy"):
            notes.append(f"     remedy: {r['remedy']}")
    if unknown:
        notes.append(f"     seats not in the roster, probed as CLI: {unknown}")
    if res["all_ok"]:
        return PASS, "", notes
    routes = ", ".join(r["route"] for r in res["failures"])
    return (FAIL,
            f"{len(res['failures'])} route(s) this roster dispatches through are "
            f"NOT authenticated ({routes}). Work sent through them will not run.",
            notes)


CHECKS = [
    # FIRST, on his policy of 2026-10-28. A dead route makes every verdict
    # below it moot, because nothing will dispatch at all.
    ("model routes are authenticated", check_routes_are_authenticated, True),
    ("facilities armed explicitly", check_facilities_armed, False),
    ("severity test present", check_severity_test_is_present, False),
    ("clearance is monotone", check_in_round_clearance_is_monotone, False),
    ("blockers not labelled SETTLED", check_blockers_are_not_labelled_settled, False),
    ("capability ladder climbs", check_capability_ladder_climbs, True),
    # BEFORE the seat check, because that one must stay LAST. Placing this
    # after it broke `test_the_check_is_on_the_screen_and_last` immediately:
    # the seat check is last deliberately -- it depends on nothing and REPORTS
    # rather than refuses, so under halt-on-first-failure it can never hide a
    # check above it. A refusing check placed after it would hide it.
    ("policy layers merge", check_policy_layers_merge, False),
    # LAST, because it depends on nothing and reports rather than refuses, so
    # under halt-on-first-failure it can never hide a check above it.
    ("every seat is fully registered", check_every_seat_is_fully_registered,
     True),
]


def _print_notes(notes, indent: str, cap: int = 6) -> None:
    """Print at most `cap` note lines AND say how many were withheld.

    A LISTING THAT TRUNCATES IN SILENCE IS A LISTING THAT LIES BY OMISSION, and on
    a POST screen it is worse than elsewhere: the withheld lines are the per-seat
    detail an operator uses to decide whether a FAIL is the one they expected. The
    first version printed `notes[:6]` and said nothing about the rest.
    """
    notes = list(notes or [])
    for n in notes[:cap]:
        print(f"{indent}{n}")
    withheld = len(notes) - cap
    if withheld > 0:
        print(f"{indent}... and {withheld} more line(s) not shown "
              f"(of {len(notes)} total)")


def _row(name: str, status: str) -> str:
    dots = "." * max(3, _WIDTH - len(name) - len(status) - 2)
    return f"  {name} {dots} {status}"


def run_checks(seats, run_all=False, expect_uniform=False, seat_models=None):
    """Execute the checks in order. Returns the list of (name, status, headline, notes).

    Halts after the first FAIL unless `run_all`. Rows never reached are NOT_RUN,
    which is an absence of a verdict rather than a pass.
    """
    rows = []
    halted = False
    for name, fn, wants_seats in CHECKS:
        if halted:
            rows.append((name, NOT_RUN, "", []))
            continue
        try:
            status, headline, notes = (
                fn(seats, expect_uniform=expect_uniform,
                   seat_models=seat_models) if wants_seats else fn())
        except Exception as exc:  # noqa: BLE001
            # A CHECK THAT RAISES IS A FAIL. The previous version mapped this to a
            # 3rd state that did not set the exit code, so a broken check booted.
            status = FAIL
            headline = f"the check itself raised {type(exc).__name__}: {exc}"
            notes = traceback.format_exc().strip().split("\n")[-3:]
        rows.append((name, status, headline, notes))
        if status == FAIL and not run_all:
            halted = True
    return rows


def main(argv=None) -> int:
    args = _parse_args(argv)
    seats = [s.strip() for s in args.seats.split(",") if s.strip()]

    print("CDSFL POST — Constraint Engineering preflight")
    print(f"Rev 2026-10-06    roster: {len(seats)} seat(s)    "
          f"{'diagnostic (--all)' if args.run_all else 'halt at first failure'}")
    print()

    rows = run_checks(seats, run_all=args.run_all,
                      expect_uniform=args.expect_uniform,
                      seat_models=args.seat_models)

    failed = []
    for i, (name, status, headline, notes) in enumerate(rows, start=1):
        print(_row(name, status))
        if status == FAIL:
            failed.append((i, name, headline))
            print(f"      {headline}")
            _print_notes(notes, "        ")
            print()
        elif status == PASS and notes:
            _print_notes(notes, "      ")

    print()
    n_total = len(rows)
    n_pass = sum(1 for r in rows if r[1] == PASS)
    if not failed:
        print(f"POST complete — {n_pass} of {n_total} checks passed. System ready.")
        return 0

    if args.run_all:
        print(f"*** POST FAILED — {len(failed)} of {n_total} checks failed. ***")
        for i, name, _ in failed:
            print(f"    check {i}: {name}")
        print("    Diagnostic mode ran every check. Fix these, then re-run.")
    else:
        i, name, _ = failed[0]
        print(f"*** SYSTEM HALTED — check {i} of {n_total} failed: {name} ***")
        print(f"    {n_pass} check(s) passed before it; "
              f"{sum(1 for r in rows if r[1] == NOT_RUN)} did not run.")
        print("    Investigate the failure above, then re-run.")
        print("    To list every failure in 1 pass instead: --all")
    return 1


if __name__ == "__main__":
    sys.exit(main())
