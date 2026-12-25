# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 540badbe08c13e6c888e6ce40a0a9c21bec21807f50bd12c44dddcf5fd3196e3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Run a REAL experiment with agents standing in for the paid models.

    PANEL LABELS CARRY THE MANDATORY `-SIM` SUFFIX. They stand in for CC2, DeepSeek, ChatGPT,
    Gemini, Codex and Fable and are NOT those models. Labelling a simulated agent
    with a vendor name on 2026-08-04 put two indistinguishable panels into the
    record and results were reported as though vendors had produced them.

WHAT THIS IS, AND WHY IT IS DIFFERENT FROM `simulated_bench.py`
==============================================================
`bench/tools/simulated_bench.py` calls runner FUNCTIONS in a hand-written order.
Measured 2026-08-30: it invokes 7 of the 53 functions `run_experiment` calls —
13.2%, 95% Wilson CI [6.5%, 24.8%] — has NO round loop, and never touches
`_dispatch_round_star`, `_compute_rho`, `_estimate_gamma`, `_apply_routing`,
`_build_feedback_for_next_round`, or three of the four convergence gates. Its
"converged=True" came from a stage passing hardcoded arguments.

This runs `run_experiment()` ITSELF — all 2,363 lines of it. Real rounds, real
rho and gamma, all four gates, routing, the feedback channel, and a convergence
verdict at a real round number.

THE SEAM
========
`_dispatch_single_model(mc, mgr, prompt, ...) -> (findings, raw_text)` is the only
place a paid model is called. This patches that one function. Everything upstream
and downstream is untouched, and the agent's raw text is parsed by the runner's
OWN `parse_findings` — no fabricated Finding objects, so the parse path under test
is the real one.

COST: none. Claude subagents on the founder's plan.

IS NOT AN EXPERIMENT. A simulated panel differs in character from six frontier
models under the full directive. Nothing here is an experimental result and none
of it belongs in the paper.
"""
from __future__ import annotations

import dataclasses
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import time

REPO = pathlib.Path(__file__).resolve().parents[2]
for p in (str(REPO), str(REPO / "bench")):
    if p not in sys.path:
        sys.path.insert(0, p)

import reference_runner_v3 as R   # noqa: E402
from bench import panel_sandbox   # noqa: E402
from bench.cdsfl_registry import composer   # noqa: E402
from experiment_11_orchestrator import (  # noqa: E402
    STALL_RETRY_MIN_WAIT, WOLFRAM_ARGS, seat_environment,
    stalled_mid_stream)

#: Vendor label -> simulated stand-in. Order fixed so a run is reproducible.
#: Founder ruling 2026-08-08 supersedes the earlier ``SIM-A``..``SIM-E`` form:
#: the mandated names are ``CC2-SIM``, ``DeepSeek-SIM`` and so on. The suffix
#: carries the role information the bare letter threw away.
#: Founder ruling 2026-08-08 supersedes the earlier ``SIM-A``..``SIM-E`` form:
#: the mandated names are ``CC2-SIM``, ``DeepSeek-SIM`` and so on. The suffix
#: carries the role information the bare letter threw away.
LABEL_MAP = {v: f"{v}-SIM" for v in
             ("CC2", "DeepSeek", "ChatGPT", "Gemini", "Codex", "Fable")}

_LOCK = threading.Lock()
_CALLS: list = []


#: How many times a STALLED dispatch is re-attempted before the run is
#: told the transport is dead. 3 attempts, 20 s then 40 s apart, covers a
#: brief outage without masking a sustained one.
STALL_ATTEMPTS = 3

def _sim_label(mc_label: str) -> str:
    return LABEL_MAP.get(mc_label, mc_label if str(mc_label).endswith("-SIM")
                         else f"{mc_label}-SIM")


def _record(label: str, elapsed: float, chars: int, budget: int,
            failure: str | None, protection: str = "") -> None:
    """Telemetry, recorded BEFORE any raise.

    The shim now raises on transport death rather than returning a sentinel, so
    a failure leaves this function by exception and would take its own telemetry
    with it. The v3.1 timeout rate (7 of 20 dispatches) was only measurable
    because failures were recorded; losing that would make the next run's
    reliability invisible.
    """
    with _LOCK:
        _CALLS.append({"model": label, "seconds": round(elapsed, 1),
                       "chars": chars, "budget_s": budget,
                       "failed": failure is not None, "failure": failure,
                       "write_protection": protection})
    print(f"    [{label}] {chars} chars, {elapsed:.0f}s"
          + (f" FAILED: {failure}" if failure else ""), flush=True)


# THE STAND-IN MODEL IS OPUS, NOT SONNET (founder, 2026-09-07: "They should be Opus
# Agents! Opus is your dedicated coding platform. Sonnet is its 'chatbot' cousin and
# significantly less capable").
#
# `sonnet` had been the default since this file was written and NO rationale for it
# appears anywhere in the record -- not a comment, not a note, not a commit message.
# It was a default nobody revisited, and it mattered: a simulated run exists to
# rehearse what the paid frontier panel will do, so a stand-in materially weaker
# than the seats it stands in for biases the rehearsal in the one direction that
# makes it useless -- it under-finds, and the run looks cleaner than the real one
# will be. Both entry points now default to opus and both accept an override.
#: A MIXED-CAPABILITY LADDER FOR THE STAND-IN SEATS (founder ruling 2026-10-05).
#:
#: Until this date every simulated seat was answered by ONE model, defaulting to
#: `opus`. That had 2 costs. The first is money: measured 2026-10-04, dispatches
#: carrying a reply went from 6.6959% simulated before 2026-10-01, Wilson [6.0633%,
#: 7.3894%], to 100% after, Wilson [95.5765%, 100.0000%] -- so Max-plan dispatches
#: per active day rose 5.7828x even though TOTAL dispatches fell to 0.3872x of the
#: old rate. Every one of those is the most expensive model available.
#:
#: The second cost is FIDELITY, and it runs the opposite way to the comment above
#: this function. That comment warns that a stand-in WEAKER than the seats it
#: replaces "under-finds, and the run looks cleaner than the real one will be" --
#: a sound argument against a uniformly weak bench, and no argument at all against
#: a mixed one. The real panel is 6 vendors of DIFFERING capability. Six identical
#: seats removes exactly the diversity the panel exists to exploit, so a uniform
#: bench is arguably the less faithful rehearsal, not the more faithful one.
#:
#: Only model names this project already dispatches are used: `fable` and `opus`,
#: per the roster in `.claude/CLAUDE.md`. No model id is invented here.
#:
#: EMPTY BY DEFAULT, so behaviour is unchanged unless a ladder is asked for.
SEAT_MODEL_LADDER: dict = {}

#: The ladder the founder described: "some of these sim instances can be cc2, some
#: can be Opus and some can be Fable", with the schema free to decide placement
#: later from the per-seat fingerprints in `bench/fingerprints/`. Selected with
#: `--seat-models ladder`. The assignment below is a STARTING POINT, not a measured
#: optimum: no run has yet compared it against the uniform bench, and that
#: comparison is the thing that would justify it.
#: Seat -> CLI model id, for the simulated panel. WIDENED 2026-10-07 from 2 distinct
#: models to 4, on the founder's ruling that the simulated runs "can involve a mix of
#: models from Anthropic" and that the schema should not care what a model is called.
#:
#: THE ASSIGNMENT IS ARBITRARY AND DETERMINISTIC, AND THAT IS THE POINT. It is a
#: round-robin over the seats in sorted order. It encodes NO capability claim, because
#: his standing position is that "the only thing that should impact on capability is
#: measured capability. A models name should have little to do with it, beyond
#: recording this." A map that paired a seat labelled Codex with a model chosen because
#: someone believes Codex is strong would be the exact defect he has now objected to 4
#: times. This map exists to give the ladder REAL HETEROGENEITY TO MEASURE, and nothing
#: else; which seat holds which model is not a statement about either.
#:
#: EVERY ID WAS PROBED BEFORE IT WAS WRITTEN HERE, not assumed. On 2026-10-07 each
#: candidate was dispatched through the aliveness probe at a 16-token ceiling and
#: answered: opus 6.60 s, fable 5.69 s, sonnet 7.24 s, haiku 3.97 s. `opusplan` also
#: answered but is DELIBERATELY EXCLUDED: it is a routing alias that serves different
#: models for planning and execution, so what actually replied could not be recorded,
#: and provenance is the one thing the founder does want a name to carry.
#:
#: COST MOVES DOWN, NOT UP. 4 of the 6 seats previously resolved to `opus`; now 2 do.
#: ★ PINNED TO EXACT MODEL NAMES, NOT ALIASES — founder's instruction 2026-10-15.
#:
#: HIS WORDS: *"You can have Opus 4.7, Opus 4.8 (CC2), Fable, and maybe 2
#: instances of Opus 5.5. The only instance where this might not be the case is
#: if Anthropic have withdrawn their earlier Opus models(?), in which case you
#: would need to default to 4x Opus 5x and 1 Fable instance in the simulated
#: runs. The problem with running all Opus 5.x subagents ... is that this burns
#: through my weekly token allowance at an unreasonable rate over long
#: experiments."*
#:
#: ★ HIS CONDITIONAL IS INVERTED BY MEASUREMENT, AND THAT IS THE LOAD-BEARING
#: FINDING. Probed 2026-10-15 03:18 through the real `claude -p --model` on the
#: installed CLI, which is **2.1.220**:
#:
#:     claude-opus-4-7   -> OK, served
#:     claude-opus-4-8   -> OK, served
#:     claude-opus-5-5   -> API Error 400: "Claude Code 2.1.220 does not support
#:                          this model; version 2.1.280 or newer is required"
#:     claude-fable-5-1  -> API Error 400: version 2.1.251 or newer required
#:
#: So the EARLIER Opus models are available and the NEWER ones are refused by the
#: local CLI. His fallback clause ("if Anthropic have withdrawn their earlier
#: Opus models") therefore does NOT apply: nothing has been withdrawn, and Opus
#: 5.5 is unreachable from here regardless of what we might prefer. Omitting it
#: is FORCED, not chosen.
#:
#: WHAT THE ALIASES RESOLVE TO on this CLI, measured the same way, which is why
#: they are no longer used for the 2 seats he named: `opus` -> `claude-opus-5`,
#: `fable` -> `claude-fable-5`, `sonnet` -> `claude-sonnet-5`, `haiku` ->
#: `claude-haiku-4-5-20251001`. AN ALIAS SILENTLY CHANGES MEANING WHEN THE CLI
#: UPDATES -- `opus` would become `claude-opus-5-5` after an update to 2.1.280 --
#: which would change the cost of a run mid-programme with nothing in the record
#: saying so. The 2 seats he named by version are pinned for that reason.
#:
#: THE SHARE OF OPUS 5 FALLS FROM 2 OF 6 TO 1 OF 6. Before: CC2-SIM and Fable-SIM
#: both on the `opus` alias. After: 1 seat, kept so the panel retains a
#: current-generation seat.
#:
#: ★ ONE AMBIGUITY, STATED RATHER THAN RESOLVED SILENTLY. "maybe 2 instances of
#: Opus 5.5" is permissive and 5.5 is unreachable, so it is not clear whether he
#: wants `claude-opus-5` substituted for it (up to 2 seats) or wants no Opus 5 at
#: all. The cheaper reading is taken -- 1 seat -- and flipping it is a 1-line
#: change here. Set `"Fable-SIM": "claude-opus-4-7"` for 0 Opus 5 seats.
DEFAULT_LADDER: "dict[str, str]" = {
    # ★ THE FAITHFUL MAP, HIS RULING 2026-10-15: "3 Opus 4.8 subagents, 1 Opus 5x
    # and Fable". The 3 STRONG VENDORS sit on the SAME strong model, which is
    # what this project already measured as the FAITHFUL arrangement on
    # 2026-10-05 -- see
    # `bench/tests/test_the_exercised_ladder_prefix_is_mixed_2026-10-05.py`,
    # whose docstring records that scattering them was FALSIFIED BY EXECUTION
    # because it made every mixed prefix weak-then-strong, "rehearsing an
    # algorithm the real run does not execute".
    "CC2-SIM": "claude-opus-4-8",
    "Codex-SIM": "claude-opus-4-8",
    "ChatGPT-SIM": "claude-opus-4-8",
    # 1 current-generation seat. `opus` resolves to `claude-opus-5` on CLI 2.1.220.
    "Gemini-SIM": "opus",
    "Fable-SIM": "fable",
    "DeepSeek-SIM": "fable",
}

#: The tools of a stand-in, and no others.
SEAT_TOOLS = ("Bash", "Read", "Grep", "Glob")

#: Beside `seat_environment()`. Without the 1st the Claude program adds a reminder of its own to
#: the question, and a word such as `@name` in the question pulls in the file of that name; without
#: the 2nd it adds what it remembers about the folder it is started in.
SEAT_EXTRAS = {"CLAUDE_CODE_DISABLE_ATTACHMENTS": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}

UNIVERSAL = REPO / "bench" / "directives" / "universal"


def seat_command(model: str, system: str, *extra: str) -> list:
    """The command that starts 1 stand-in under `system`. The question goes in on stdin, as on
    the route of the real Claude seats: as an argument, 1 that begins with a dash is an option.

    HIS INSTRUCTION, 2026-12-25, verbatim: "our orchestrator in this experiment is to run
    exclusively under the full CDSFL system prompt, and not anything else. (As should the
    simulated subagents for this experiment.)" Until then the CDSFL text was an ordinary message
    under 11,733 characters of the Claude program's own instructions. `--system-prompt` REPLACES
    those. What no switch takes out: 1 line ("You are a Claude agent, built on Anthropic's Claude
    Agent SDK."), a few facts (folder, system, model, date, the address of the account), some
    short working rules, and the descriptions of the 4 tools.

    `--setting-sources ""`, FOUNDER RULING 2026-08-31: "remove personal directives like this and
    any disability directives from the directive set fed to the models... do it."

    A `claude -p` subagent loads BOTH ~/.claude/CLAUDE.md and the project .claude/CLAUDE.md
    before it sees the brief. Measured: 66,533 of 93,442 briefing characters (71.2%) were
    inherited config, 2.5x more than the CDSFL directive it is meant to apply. Two panellists
    refused to review at all, citing the operator's personal working-hours directive; a third
    objected using a naming rule superseded on 2026-08-08.

    `--setting-sources ""` suppresses both. Verified by execution: the same probe answered YES to
    both files before and "No. No." after. `--bare` also works but forces API-key auth, which
    would break subscription dispatch -- rejected."""
    return ["claude", "-p", "--model", model, "--system-prompt", system,
            "--tools", ",".join(SEAT_TOOLS), "--no-session-persistence",
            "--setting-sources", "",
            "--settings", '{"includeCoAuthoredBy": false, "includeGitInstructions": false}',
            *WOLFRAM_ARGS(), *extra, "--allowedTools", *SEAT_TOOLS]


def under_cdsfl(system: str, question: str) -> tuple:
    """(system prompt, question), with the full CDSFL text as the system prompt every time.
    The findings calls hand it over themselves. The calls that write a falsifier, sweep, verify
    or arbitrate hand over a line of their own, or nothing: that line then opens the question."""
    core = (UNIVERSAL / "cdsfl_core_formal.md").read_text(encoding="utf-8")
    if core.split("\n", 1)[0] in (system or ""):
        return system, question
    operational = (UNIVERSAL / "cdsfl_operational.md").read_text(encoding="utf-8")
    return f"{core}\n\n{operational}", f"{system}\n\n{question}" if system else question


def _fenced(command: list, here: str, own: str) -> tuple:
    """(the command to start in `here`, what holds it back: a sentence for the record).

    The stand-ins of a round work in the same files at the same moment, and their Bash can write
    into any of them. In 3 runs 1 of them changed the file that all of them were reviewing
    (commissioning_arm1_panel_20260921T215405Z and _20260929T214647Z, sim45_memory_20260908T033012Z).
    So none may write into the folder it works in, the run's own tree or the copy under review;
    none may read what the others have answered; and the project the run was copied from, where
    the notes on earlier runs are, is closed to it."""
    original = os.environ.get("CDSFL_ORIGINAL_ROOT")
    return panel_sandbox.confine(
        command, REPO, own, tuple(filter(None, (here, R._staged_root(), original))),
        tuple(filter(None, (f"{REPO}/bench/logs", f"{here}/bench/logs", original))))


def make_shim(model: str = "opus", timeout: int = 900,
              seat_models: dict | None = None):
    """Return a drop-in replacement for ``dispatch_to_model``.

    THE SEAM MOVED DOWN ONE LEVEL, 2026-08-30, AND THIS IS WHY
    ----------------------------------------------------------
    The first version patched ``_dispatch_single_model``. That is ONE of EIGHT
    call sites, in SEVEN enclosing functions, that dispatch to a model
    (``_apply_routing`` and ``run_experiment`` reach it only through the nested
    ``resolve_fn`` and ``_arb_dispatch``; the count was stated as nine here and
    CC2 corrected it by AST on 2026-08-30):

        _apply_routing, _post_convergence_sweep, _inround_reask,
        _dispatch_single_model, _verification_step, run_preflight,
        run_experiment, resolve_fn, _arb_dispatch

    Every one of the other eight therefore dispatched to a REAL, unconfigured
    model during the v3.1 simulated run. The consequences were measured, not
    assumed:

      * ``resolve_fn`` is the routing ladder's FALSIFIER WRITER. Its call raised,
        was swallowed by a bare ``except`` that returns "", and the run logged
        "routing: 0 resolved by strong writer" in all 4 rounds. Result: 0 of 19
        entries carried ``falsifier_code``, against 23 of 39 in the real exp45
        on the same target (scipy Fisher p = 6.0e-06). The falsification core --
        the point of the whole schema -- was silent for the entire run.
      * ``_verification_step`` never ran, so ``verified`` was False on all 19
        entries against 24 of 39 in the real run.
      * the fix-efficacy probe depends on ``falsifier_code``, so it reached 0
        of 19 as a downstream consequence of the same single cause.

    Patching the PRIMITIVE fixes all nine by construction. There is no list of
    call sites to keep in sync -- which is the failure this replaces.

    The runner now does ALL of its own parsing, including
    ``parse_findings``, ``_extract_routing_falsifier`` and
    ``_extract_corrected_copies``. Provenance is correct by construction because
    ``mc.label`` is already ``CC2-SIM`` at source; nothing here relabels
    anything, so there is no longer a place where a label can be dropped.
    """

    def _dispatch_once(model_config, prompt, cdsfl_text, own,
                  wall_clock_limit: float = 0, enable_tools: bool = False):
        label = _sim_label(getattr(model_config, "label", "?"))
        t0 = time.monotonic()
        # The agent receives the SAME prompt the paid model would, whichever of
        # the nine paths asked for it -- a findings prompt, a routing prompt
        # asking for a runnable falsifier, a sweep prompt, a verification
        # prompt. The prompts already carry their own instructions, so one
        # handler serves every path without the shim second-guessing any of it.
        system, question = under_cdsfl(cdsfl_text, prompt)
        # TOOL-NAME BRIDGE (CC2, second-pass review 2026-08-30). The falsifier
        # directive instructs "Run it with the execute_python tool first". A
        # stand-in agent has Bash, not a tool of that name, so an agent taking
        # the instruction literally could decline to write a falsifier at all --
        # which is the exact failure this simulation exists to catch.
        #
        # Appended in the SIMULATION ONLY. The directive text itself is what the
        # real paid models read and is left untouched, so this changes the
        # rehearsal without changing the experiment.
        if "execute_python" in system or "execute_python" in question:
            question += ("\n\n[SIMULATION NOTE: you do not have a tool literally named "
                         "`execute_python`. Where the directive says to run code with it, "
                         "run the code with Bash (`python3 - <<'PY' ... PY`) instead. The "
                         "requirement to actually EXECUTE the falsifier before reporting "
                         "on it is unchanged.]")
        budget = int(wall_clock_limit) if wall_clock_limit and wall_clock_limit > 0 else timeout
        # THE PANEL'S COPY, `cfg.panel_cwd`. Until 2026-12-25 this route never read it: the log and
        # the report named the copy, and every stand-in worked in the run's own tree.
        here = str(pathlib.Path(R._PANEL_CWD_FOR_WORKERS["path"] or REPO).resolve())
        command, protection = _fenced(
            # PER-SEAT MODEL. Falls back to the single `model` for any seat the map
            # does not name, so an absent or partial map behaves exactly as
            # before -- the ladder adds a path and removes none.
            seat_command((seat_models or {}).get(label, model), system,
                         "--output-format", "text"), here, own)
        try:
            r = subprocess.run(
                command, input=question, capture_output=True, text=True, timeout=budget, cwd=here,
                env={**seat_environment(), **SEAT_EXTRAS, "CDSFL_SHADOW_LOG_DIR": own},
            )
            # A test that names the copy is run after the round, in the run's own tree, and a
            # later leg has another copy. macOS spells the same folder with and without /private.
            text = re.sub(f"(?:/private)?{re.escape(here.removeprefix('/private'))}\\b",
                          lambda _: str(REPO), (r.stdout or "").strip())
            # ANY EXIT CODE BUT 0 IS A FAILURE, WHATEVER WAS PRINTED (2026-12-24). The Claude
            # program prints its own notices where an answer would stand, "You've hit your
            # limit" among them, and ends with 1. Until then only an EMPTY output counted as a
            # failure, so such a notice was a seat that had read the target and found nothing.
            # A stream that broke is left to `_dispatch`, which asks again.
            if r.returncode != 0 and not stalled_mid_stream(text):
                said = " ".join((text or r.stderr or "").split())[:200]
                _record(label, time.monotonic() - t0, 0, budget,
                        f"rc={r.returncode} {said[:80]}".strip(), protection)
                raise RuntimeError(
                    f"{label} dispatch process exited without result "
                    f"(exit code {r.returncode}): {said or 'it said nothing'}")
        except subprocess.TimeoutExpired:
            # RAISE, DO NOT RETURN A SENTINEL (Fable, second-pass review
            # 2026-08-30). THE ERROR CONTRACT IS PART OF THE SEAM.
            #
            # The real `dispatch_to_model` RAISES on transport death
            # (runner_core.py:1271 TimeoutError, :1277 RuntimeError, :1284
            # re-raised payload). `_dispatch_single_model` catches that and
            # converts it to the `__DISPATCH_FAILED__` sentinel ITSELF
            # (reference_runner_v3.py:6947) -- so the sentinel belongs to the
            # findings path alone.
            #
            # Returning the sentinel instead of raising made every OTHER path
            # read a dead subprocess as a successful dispatch. `resolve_fn`
            # detects transport death by EXCEPTION; a normal return reaches
            # `_routing_attempts.append(model_label)  # a model was genuinely
            # reached`. So a `claude -p` timeout burned the sub-critical
            # one-attempt and, with every rung timing out, minted
            # irreducible_escalation=True on a critical -- which
            # unverified_critical_count skips. THE SIMULATED RUN COULD CONVERGE
            # BECAUSE SUBPROCESSES TIMED OUT, and the transport-dead guard
            # hoisted in v3.2 could never fire in simulation, so the sim could
            # not exercise the repair that most needed exercising.
            #
            # Measured: the v3.1 run lost 7 of 20 dispatches to timeout at 300s.
            _record(label, time.monotonic() - t0, 0, budget, "TimeoutExpired", protection)
            raise TimeoutError(
                f"{label} dispatch exceeded wall-clock limit ({budget:.0f}s). "
                f"Process forcibly terminated.")

        el = time.monotonic() - t0
        _record(label, el, len(text), budget, None, protection)
        return text, el

    def _dispatch(model_config, prompt, cdsfl_text,
                  wall_clock_limit: float = 0, enable_tools: bool = False,
                  require_substance: bool = False):
        """Retry a dispatch whose STREAM BROKE, which is not a bad answer.

        THE DEFECT, MEASURED ON SIMULATED RUN 1, 2026-10-02. The Claude CLI
        exits 0 and prints its transport failure into STDOUT, so 4 of 5 seats
        returned 141 to 246 characters ending "API Error: Response stalled
        mid-stream" and each was recorded as a seat response CREDITED WITH 1
        FINDING; the 5th returned 39,616 characters. Round 0 would have been
        built from 4 near-empty seats and 1 real one, and the run would still
        have reported a number. The cause was a VPN toggled on the operator's
        machine, which he does routinely: "Sometimes I need to turn vpn on and
        off on my Mac Mini. The outage is only ever brief."

        SO A BRIEF OUTAGE COSTS A RETRY, NOT A RUN, and the waits are seconds
        rather than milliseconds because `backoff_base` was built for rate
        limits and 1 second is shorter than a VPN handshake.

        AND IF EVERY ATTEMPT STALLS IT RAISES, deliberately. This module's own
        error contract says so: the real `dispatch_to_model` RAISES on
        transport death and `_dispatch_single_model` converts that to the
        `__DISPATCH_FAILED__` sentinel itself, so returning a sentinel here
        made every other path read a dead subprocess as a success. A stall is
        transport death; it is never a finding.
        """
        # THE SIGNATURE IS SPELLED OUT, NOT `*a, **kw`, because
        # `test_the_shim_signature_matches_the_primitive` compares the shim's
        # parameter LIST against the real `dispatch_to_model`'s. A varargs
        # wrapper passes every call correctly and still breaks the seam's
        # contract, which is the thing that guard exists to hold: the stand-in
        # must be substitutable by inspection, not merely by behaviour.
        label = _sim_label(getattr(model_config, "label", "") or "")
        last = None
        for attempt in range(1, STALL_ATTEMPTS + 1):
            # Not its work folder: this holds its write protection and the log of what it imports.
            with tempfile.TemporaryDirectory(prefix="cdsfl_stand_in_",
                                             ignore_cleanup_errors=True) as own:
                text, el = _dispatch_once(
                    model_config, prompt, cdsfl_text, own,
                    wall_clock_limit=wall_clock_limit, enable_tools=enable_tools)
            reason = stalled_mid_stream(text)
            if not reason:
                # SUBSTANCE IS PART OF THE SEAM, 2026-10-11. The primitive gained
                # `require_substance` the same night and this shim did not, so the
                # parameter lists diverged and `test_the_shim_signature_matches_the
                # _primitive` went red -- the guard built on 2026-08-30 for exactly
                # this, after a mismatched shim raised inside a bare `except` and
                # read as a model that returned nothing (falsifier_code 0 of 19
                # against 23 of 39, Fisher p = 6.0e-06). Two call sites in
                # `reference_runner_v3` now pass `require_substance=True`, so
                # without this the next simulated run would have silenced its own
                # falsification core again.
                #
                # It RAISES, matching `runner_core.dispatch_to_model`: a hollow
                # reply is a dispatch that produced no answer, which is the class
                # this module already raises for on a stall and a dead process.
                if require_substance:
                    try:
                        from experiment_11_orchestrator import verdict_is_substantive
                    except ImportError:              # pragma: no cover
                        from bench.experiment_11_orchestrator import verdict_is_substantive
                    why = verdict_is_substantive(text if isinstance(text, str) else "")
                    if why:
                        _record(label, el, len(text), 0, f"NOT SUBSTANTIVE: {why}")
                        raise RuntimeError(
                            f"{label} answered without answering: {why}. The reply "
                            f"was not substantive, so it is reported as a failed "
                            f"dispatch rather than parsed as findings (his ruling "
                            f"of 2026-10-07).")
                return text, el
            last = reason
            _record(label, el, len(text), 0, f"STALLED attempt {attempt}")
            print(f"    [{label}] attempt {attempt} STALLED after {el:.1f}s "
                  f"({len(text)} chars): {reason}", flush=True)
            if attempt < STALL_ATTEMPTS:
                wait = STALL_RETRY_MIN_WAIT * attempt
                print(f"    [{label}] waiting {wait:.0f}s for the transport, "
                      f"then re-dispatching", flush=True)
                time.sleep(wait)
        raise RuntimeError(
            f"{label} dispatch stalled mid-stream on all {STALL_ATTEMPTS} "
            f"attempts ({last}). A broken stream is not a reply: refusing to "
            f"record it as one.")

    return _dispatch


def make_multiturn_shim(dispatch):
    """Stand in for ``_multiturn_fallback``, the SECOND dispatch primitive.

    THE SEAM WAS TWO PRIMITIVES, NOT ONE (2026-09-01). Patching
    ``dispatch_to_model`` covers every path that funnels through it -- but
    ``_multiturn_fallback`` does not. It calls ``decomposed_dispatch``, a
    separate function with its own API table listing google, openrouter,
    deepseek and codex_exec. A simulated ModelConfig carries ``api="sim"``, so
    the moment the runner fell back to the multi-turn path every agent died on
    ``ValueError: Unknown API: sim``. Measured on the first launch of the final
    exp45 run: 5 of 6 agents failed in Round 0, before a single finding.

    This is the same shape as the 2026-08-30 defect where the shim patched one
    of nine dispatch sites. The lesson taken then was "patch the primitive";
    the lesson that survives now is "count the primitives".

    The real function delivers the target in chunks across several turns and
    then asks for a synthesis. The stand-in agent has the whole target in one
    context, so the chunking has nothing to model: the same content and the
    same final instruction go over in one turn. Returns ``(text, elapsed)``,
    the real function's contract.
    """
    def _mt(mc, prompt, cdsfl_text, full_code, round_idx, pattern_text,
            logs_dir, enable_tools: bool = True):
        composed = f"{full_code}\n\n{pattern_text}\n\n{prompt}"
        # HELD TO THE SUBSTANCE TEST OF THE FIRST ROUTE (2026-12-24). His ruling of 2026-10-07 is
        # about every reply, and 437 of the 602 archived stand-in answers came this way, where no
        # test was made: a notice the first route had just refused was accepted here.
        return dispatch(mc, composed, cdsfl_text, enable_tools=enable_tools,
                        require_substance=True)
    return _mt


def make_decomposed_shim(dispatch):
    """Backstop for ``decomposed_dispatch`` itself.

    ``make_multiturn_shim`` covers the runner's own fallback, which is the path
    that failed. This covers any OTHER caller reaching the decomposed primitive
    during a simulated run, so a third route cannot rediscover the same crash.
    It cannot recover the agent's label -- every simulated ModelConfig carries
    ``model_id="sim"`` -- so telemetry lands under the api name. That is why the
    multi-turn patch above exists as well rather than relying on this alone.
    """
    class _Stand:
        label = "sim"

    def _dd(api, model_id, system_prompt, chunks, final_instruction,
            max_tokens: int = 32768, timeout: int = 600,
            cdsfl_directives=None, enable_tools: bool = False,
            extra_body=None):
        from decomposed_dispatch import DecomposedResult
        body = "\n\n".join(getattr(c, "content", str(c)) for c in chunks)
        text, elapsed = dispatch(
            _Stand(), f"{body}\n\n{final_instruction}",
            cdsfl_directives or system_prompt or "", enable_tools=enable_tools)
        return DecomposedResult(
            text=text, model_id=model_id or "sim", api=api,
            chunks_delivered=len(chunks), total_chars_delivered=len(body),
            elapsed_s=elapsed)
    return _dd


def install(model: str = "opus", timeout: int = 900,
            seat_models: dict | None = None):
    """Patch BOTH dispatch primitives. Returns the originals for restore().

    `seat_models` maps a SIM seat label to the model that answers for it, so a
    run can use a mixed-capability bench instead of one model for all 6 seats.
    Absent or partial, every unnamed seat falls back to `model` and behaviour is
    exactly as before.

    Nothing is cut from the text of a stand-in, which is a Claude model whatever its name. The
    composer's bounds are those of the real models: they took the CDSFL pattern, or its 2nd half,
    out of 4 of the 6 prompts, and his instruction of 2026-12-25 says "full". Nor is a word of it
    changed: with the bound alone lifted, DeepSeek's `simplify_language` still made "the simplest
    sufficient correction" of FFAFP "the simplest enough correction", and the "concise" style of 4
    seats still dropped a label of the text for the domain. So every stand-in gets CC2's text.
    """
    dispatch = make_shim(model, timeout, seat_models)
    originals = (R.dispatch_to_model, R._multiturn_fallback,
                 R.decomposed_dispatch, composer.PHENOTYPE_TRANSFORMS)
    R.dispatch_to_model = dispatch
    R._multiturn_fallback = make_multiturn_shim(dispatch)
    R.decomposed_dispatch = make_decomposed_shim(dispatch)
    composer.PHENOTYPE_TRANSFORMS = {
        name: dataclasses.replace(form, max_directive_chars=10**6, strip_examples=False,
                                  strip_rationale=False, simplify_language=False,
                                  compress_tables=False, format_style="full")
        for name, form in composer.PHENOTYPE_TRANSFORMS.items()}
    return originals


def restore(originals) -> None:
    # Tuple since 2026-09-01. A bare callable is still accepted so an older
    # caller restores the primary seam rather than raising here.
    if not isinstance(originals, tuple):
        R.dispatch_to_model = originals
        return
    (R.dispatch_to_model, R._multiturn_fallback,
     R.decomposed_dispatch, composer.PHENOTYPE_TRANSFORMS) = originals


def calls() -> list:
    with _LOCK:
        return list(_CALLS)
