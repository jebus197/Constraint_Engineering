#!/usr/bin/env python3
"""Experiment 11: Five-Model Distributed Compute Orchestrator.

Dispatches prompts to CC2, ChatGPT (via OpenRouter), Codex (via codex exec),
Gemini (via Google API), and DeepSeek (via DeepSeek API). CC1 (this script's
caller) is collator only — no synthesis, no P-passes, no stop decisions.

All settings from EXECUTION_PLAN_EXPERIMENT_11.md.
"""

from __future__ import annotations

import contextlib
import functools
import glob as globmod
import inspect
import json
import os
import shutil
import socket
import pathlib
import re
import subprocess
import threading
import sys
import tempfile
import types
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Literal, Optional, get_args


# ---------------------------------------------------------------------------
# Claude CLI discovery (shared by all dispatch code)
# ---------------------------------------------------------------------------

def _find_claude_cli() -> Optional[str]:
    """Find the claude CLI binary. DELEGATES to bench/claude_cli_resolution.py.

    ★ ENTRY B173, 2026-11-13. This used to be 18 lines duplicated in 2 modules,
    holding 4 faults of which 3 were masked by the 1st. The logic now lives in 1
    place. BEHAVIOUR IS UNCHANGED where it matters: PATH still wins, so which
    client serves a dispatch -- and therefore which model answers -- is exactly
    what it was. The 1 case that differs is the case that was broken: with no
    `claude` on PATH this used to return None because its bundle glob was a
    directory level short, and now it returns the newest installed bundle.

    Falls back to the old inline search if the module cannot be imported, so a
    missing file degrades to today's behaviour rather than breaking every caller.
    """
    try:
        from claude_cli_resolution import resolve as _resolve
    except Exception:                                              # noqa: BLE001
        try:
            from bench.claude_cli_resolution import resolve as _resolve
        except Exception:                                          # noqa: BLE001
            found = shutil.which("claude")
            return found or None
    return _resolve()


CLAUDE_CLI: Optional[str] = _find_claude_cli()


# ---------------------------------------------------------------------------
# Configuration dataclasses (UX-readiness: all config is parameterised)
# ---------------------------------------------------------------------------

Role = Literal["collator", "player_manager", "participant"]

#: ★ FOLDED BACK 2026-11-01 ON HIS ACCEPTANCE of the panel's recommendation,
#: verbatim: *"I accept the panel's recommendation on role assignment."* Both
#: seats of the joint round of 2026-10-31 converged on TWO DIMENSIONS ONE LAYER,
#: and the second seat applied the first seat's repair verbatim, so this is the
#: composed form rather than one seat's.
#:
#: THE COMPOSITION ADVANTAGE WAS MEASURED, which is what his composability
#: standard requires and what 10 of 10 earlier uses of the word failed to
#: supply. With the structural-fork guard alone, a runtime `ModelConfig(
#: role="player")` SURVIVES UNDECLARED -- executed, declared? False. Composed
#: with this resolver it normalises to `participant`. And the mirror holds: with
#: this resolver alone, an in-tree stray literal is silently missed, which is
#: what the guard catches. Neither part does both.
#:
#: THE UNDECLARED SPELLINGS ARE THE MEASURED ONES: `player` 9 times and
#: `reviewer` 4 times, found in the live tree by the round-1 AST scan.
#:
#: HIS PROPOSED VOCABULARY IS DELIBERATELY ABSENT. `worker`, `classifier` and
#: `orchestrator` are NOT entered here, because which declared member each maps
#: to is POLICY and not plumbing -- and that policy is the definition still owed
#: by him, which both seats said independently the code cannot settle. Folding
#: this back therefore does not pre-empt his ruling.
#:
#: ON `collator`, reported rather than changed: 0 `ModelConfig` construction
#: sites set it while about 35 live predicates read it, because the
#: orchestrator-level collator is the harness caller and not a constructed seat.
#: Its dm-level counterpart IS a live seat role, assigned and demoted by the
#: role assignment and failure-handling path, which is the second declaration of
#: the structural axis the second seat found.
#: ★ HIS VOCABULARY ENTERS AS ALIASES ON HIS RULING OF 2026-11-08, decision 13:
#: *"Aliases only."* He renamed the roles on 2026-10-31 -- the player manager is
#: now the orchestrator, a collator is now a classifier, and a worker is any
#: model that participates and can influence the outcome -- and the declared
#: `Role` members still carry the retired spellings.
#:
#: WHY ALIASES AND NOT A RENAME, which is what makes this ADDITIVE in the strict
#: sense: a rename of the `Literal` members would break every archived run,
#: config and report that carries the old spelling, and `additive-standard`
#: permits a removal only on a committed measurement showing the replacement
#: dominates. Adding accepted spellings removes nothing, and both directions
#: keep working. `canonical_role` reaches these, and an unknown role still
#: raises with the declared members and the aliases both named in the message.
ROLE_ALIASES: dict[str, str] = {
    "player": "participant",
    "reviewer": "participant",
    "orchestrator": "player_manager",
    "classifier": "collator",
    "worker": "participant",
}


def canonical_role(value: str) -> str:
    """Resolve a role spelling to a declared `Role` member, or raise.

    `get_args(Role)` is the single source of truth, so the `Literal` above
    cannot drift from a second member list written beside it -- which is the
    2-declarations-of-1-vocabulary shape this project keeps meeting.
    """
    declared = get_args(Role)
    if value in declared:
        return value
    target = ROLE_ALIASES.get(value)
    if target is not None and target in declared:
        return target
    raise ValueError(
        f"unknown ModelConfig role {value!r}; declared: {list(declared)}, "
        f"aliases: {sorted(ROLE_ALIASES)}")


@dataclass
class ModelConfig:
    """Configuration for a single model participant.

    Primary/secondary routing (2026-05-22, founder-directed): every model
    may carry a secondary route (`secondary_api` + `secondary_model_id`)
    used as a one-shot fallback when the primary route returns empty
    content for a given turn. The fallback is in-round (the model never
    misses a round per `feedback_no_benching.md`), and the next turn
    reverts to primary unless empty again. Secondary fields are optional
    — models without a secondary fail honestly when the primary fails.
    """
    label: str
    model_id: str
    api: str  # "openrouter", "claude_cli", "codex_exec", "google", "deepseek"
    role: Role
    system_prompt_path: str | None  # None for collator
    max_tokens: int = 32768
    timeout: int = 300
    max_retries: int = 3
    backoff_base: float = 3.0
    extra_body: dict | None = None  # Model-specific API params (e.g. reasoning.effort)
    secondary_api: str | None = None  # Fallback route on primary empty
    secondary_model_id: str | None = None  # Fallback model id (route-specific)
    effort: str | None = None  # Level of the Claude program; the services take theirs from extra_body

    def __post_init__(self) -> None:
        # Every reader compares against a canonical member, never a spelling,
        # and an unknown spelling fails LOUDLY at construction rather than
        # flowing through as a seat nothing matches.
        self.role = canonical_role(self.role)  # type: ignore[assignment]


@dataclass
class ExperimentConfig:
    """Full experiment configuration — drives the orchestrator."""
    models: list[ModelConfig]
    logs_dir: Path = Path("bench/logs/experiment_11")
    budget_limit: float = 20.0
    cdsfl_system_prompt: str = ""

    def get_by_role(self, role: Role) -> list[ModelConfig]:
        return [m for m in self.models if m.role == role]

    def get_by_label(self, label: str) -> ModelConfig | None:
        for m in self.models:
            if m.label == label:
                return m
        return None


# ---------------------------------------------------------------------------
# Default configuration for Experiment 11
# ---------------------------------------------------------------------------

def load_default_config() -> ExperimentConfig:
    """Load the Experiment 11 configuration from environment and files."""
    repo_root = Path(__file__).resolve().parent.parent
    cdsfl_path = repo_root / "bench" / "directives" / "universal" / "cdsfl_core_formal.md"

    if not cdsfl_path.exists():
        raise FileNotFoundError(f"CDSFL system prompt not found: {cdsfl_path}")

    cdsfl_text = cdsfl_path.read_text(encoding="utf-8")

    # Primary/secondary routing (2026-05-22, founder-directed): every
    # model carries a secondary route used as a one-shot in-round
    # fallback when its primary route returns empty / raises after
    # retries. The secondary is selected to (a) hit the same underlying
    # model where possible (consistency), (b) keep billing consolidated
    # (founder is intentionally limiting multi-vendor subscriptions).
    # ChatGPT and Codex both share `codex_exec` as secondary — both
    # target GPT-5.5 and `codex` CLI is already subscribed and auth-ed.
    #
    # ★ EVERY REVIEWER AT ITS HIGHEST LEVEL, AND WITH ROOM FOR IT, 2026-12-28. "The standing policy of the
    # project has always been to run with the highest model version on the highest reasoning level we can get"
    # (the founder, 2026-07-31), and only Gemini was asked so. The levels are the highest that OpenRouter's
    # list of models names for each, and `max` of the Claude program, which the review panel uses since
    # 2026-12-13. Thinking counts against the longest answer allowed, so that stands at what the service takes:
    # 128,000 tokens, Gemini 65,536; it was 32,768 for all.
    #
    # AND THE TIME FOR IT: "we should harvest results when a model is done, not by setting an arbitrary wall
    # clock limit" (2026-10-08). The Claude program gets 3 hours for 1 answer: of the 46 that the review panel
    # had at this level by 2026-12-28 the middle one took 33 minutes, and 1 was cut off at the panel's own
    # limit of 90 (experimental_notes/evidence/the_cells_2026-12-28/panel_times.py). A paid one gets 3 hours too,
    # Gemini 5 (`longest_wait` in the runner: 3 times `timeout`, or as many times as it is tried), and its
    # connection counts as dead after 15 silent minutes (`as_written`).
    models = [
        ModelConfig(
            label="CC2",
            model_id="opus",
            api="claude_cli",
            role="player_manager",
            system_prompt_path=str(cdsfl_path),
            max_tokens=32768,
            timeout=10800,     # WP4a: 300→900s to prevent CC2 timeout cascade; 10800 since 2026-12-28
            max_retries=1,     # WP4a: 3→1 to avoid 3× timeout cascade
            effort="max",
            secondary_api="openrouter",
            secondary_model_id="anthropic/claude-opus-4.7",
        ),
        ModelConfig(
            label="Fable",
            # ADDED 2026-09-20 on the founder's instruction that panels and paid
            # experiments should both run 6 models. The panel roster has carried
            # this seat since the same day; the experiment roster had not, so the
            # 2 dispatch paths disagreed about what "the panel" means.
            #
            # IT IS AVAILABLE, NOT IMPOSED. An experiment uses the seats its own
            # RunnerConfig names, and no existing config names Fable, so nothing
            # already designed changes composition by this commit. Whether the
            # Exp 40-54 arc should ADOPT a 6th seat mid-arc is a comparability
            # question and it is the founder's, not this file's: a run with 6
            # seats is not directly comparable with the 5-seat runs before it.
            model_id="fable",
            api="claude_cli",
            role="participant",
            system_prompt_path=str(cdsfl_path),
            max_tokens=32768,
            timeout=10800,     # a CLI seat, so the same budget CC2 gets
            max_retries=1,     # and the same retry count, for the same reason
            effort="max",
            # The founder's rule of 2026-05-22 is that EVERY model carries a
            # secondary. The preference is the same underlying model on another
            # route; Fable has no second route, so the secondary is the other
            # Max-subscription CLI seat. That keeps billing consolidated, which
            # is the rule's other stated aim, and it is honestly a DIFFERENT
            # model rather than the same one reached another way.
            secondary_api="claude_cli",
            secondary_model_id="opus",
        ),
        ModelConfig(
            label="Codex",
            # DISTINCT FROM ChatGPT SINCE 2026-09-20 (founder ruling). These 2
            # seats carried the same identifier, so this roster held 4
            # architectures and reported 5. The condition-contrast design that
            # justified identical weights required `codex exec`, which he dropped
            # for cost and is not restoring.
            model_id="openai/gpt-5.3-codex",
            api="openrouter",
            role="participant",
            system_prompt_path=str(cdsfl_path),
            max_tokens=128000,
            timeout=3600,
            max_retries=3,
            extra_body={"reasoning": {"effort": "xhigh"}},
            # Run 6: switched from codex_exec to openrouter. Eliminates the
            # catastrophic decomposed fallback (45-80 min/round) and the
            # brittle CLI auth dependency. Same model, direct API.
            secondary_api="codex_exec",
            secondary_model_id="gpt-5.5",
        ),
        ModelConfig(
            label="ChatGPT",
            model_id="openai/gpt-5.5",
            api="openrouter",
            role="participant",
            system_prompt_path=str(cdsfl_path),
            max_tokens=128000,
            timeout=3600,
            max_retries=3,
            extra_body={"reasoning": {"effort": "xhigh"}},
            secondary_api="codex_exec",
            secondary_model_id="gpt-5.5",
        ),
        ModelConfig(
            label="Gemini",
            model_id="google/gemini-3.1-pro-preview",
            api="openrouter",
            role="participant",
            system_prompt_path=str(cdsfl_path),
            max_tokens=65536,
            timeout=3600,
            max_retries=5,
            backoff_base=3.0,
            extra_body={"reasoning": {"effort": "high"}},
            secondary_api="google",
            secondary_model_id="gemini-3.1-pro-preview",
        ),
        ModelConfig(
            label="DeepSeek",
            model_id="deepseek/deepseek-v4-pro",
            api="openrouter",
            role="participant",
            system_prompt_path=str(cdsfl_path),
            max_tokens=128000,
            timeout=3600,
            max_retries=3,
            extra_body={"reasoning": {"effort": "xhigh"}},
            secondary_api="deepseek",
            secondary_model_id="deepseek-v4-pro",
            # OVER OPENROUTER SINCE 2026-12-28, BECAUSE ONLY THERE IT HAS TOOLS: "No model gets a
            # free pass on tool use" (the founder, 2026-09-20). Its own address answers a request
            # with tools in broken markup, so `call_deepseek` sends none. The review panel measured
            # both ways on 2026-09-20 and changed over: 8 of 8 replies with tool calls here, 0 of 8
            # there (Fisher p = 1.554e-04, bench/confer_maths_panel_2026-09-05.py).
            #
            # Until then its own address came first, on the founder's direction of 2026-05-20: it
            # is cheaper, and `call_deepseek` handles an answer that thinking has used up. The tool
            # loop asks again for an empty answer too since 2026-06-06. It is the 2nd route now.
        ),
    ]

    return ExperimentConfig(
        models=models,
        logs_dir=repo_root / "bench" / "logs" / "experiment_11",
        budget_limit=20.0,
        cdsfl_system_prompt=cdsfl_text,
    )


# ---------------------------------------------------------------------------
# API dispatch functions
# ---------------------------------------------------------------------------

def _log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")  # local time (was UTC — Run 7 fix)
    # The line and its end in 1 piece: reviewers answer side by side, and 2 of their messages came to stand in 1 line.
    print(f"[{ts}] {msg}\n", end="", file=sys.stderr)


class CircuitBreakerTripped(Exception):
    """Raised when a halt condition is detected."""
    def __init__(self, condition: str, model: str, phase: str, detail: str = ""):
        self.condition = condition
        self.model = model
        self.phase = phase
        self.detail = detail
        super().__init__(f"HALT [{condition}] model={model} phase={phase}: {detail}")

    def __reduce__(self):
        # Pickle-safe across the multiprocessing.Queue boundary in
        # runner_core.dispatch_to_model. Default Exception pickling
        # reconstructs from self.args (the single super().__init__()
        # string) -> a 1-arg __init__ call -> "TypeError: missing 2
        # required positional arguments: 'model' and 'phase'", which the
        # runner's broad except then masked as a generic failure and the
        # circuit breaker became silently inoperative arc-wide.
        # Reconstruct from the 4 original args instead. (Exp 40 Unit
        # B->C seam, 2026-05-18; root-caused + P-passed via real
        # multiprocessing.Queue round-trip.)
        return (self.__class__,
                (self.condition, self.model, self.phase, self.detail))


#: The words with which a service says that its own safety filter stopped a question or an answer.
#: Such a stop is a `CircuitBreakerTripped` with the condition "content_filter" (2026-12-28). The question
#: is asked once more, openly, with `WHAT_CDSFL_IS` in front; a 2nd stop ENDS it: no parts, no 2nd route.
#: Going round a service's filter is nobody's business here, and the round counts without that answer, by
#: the founder's ruling of 2026-10-07.
_FILTER_RE = re.compile(r"safeguards flagged|anthropic\.com/legal/aup|content_policy_violation|"
                        r"content_filter|error_type\W+refusal|Content Exists Risk|input was flagged|"
                        r"prompt was flagged|limited access to this content", re.IGNORECASE)


def _stop_at_a_filter(model: str, words: str) -> None:
    if _FILTER_RE.search(words):
        raise CircuitBreakerTripped("content_filter", model, "dispatch", words[-700:])


def notice_of_a_filter(code: int, said: str, errors: str = "") -> str:
    """The Claude program's own words that its safety filter stopped it, "" where it did not. It prints them
    where its answer would stand, or behind the part of an answer that it had written, and most often ends with 1."""
    # Its own notice begins a line and is the last thing said. A review that quotes such words is no notice.
    last = re.split(r"(?m)^(?=API Error)", said.strip())[-1]
    own = last.startswith("API Error")
    if not code and (not own or "\n\n" in last):
        return ""
    words = last if own else last.rpartition("\n")[2]
    if code and errors:
        words = f"{errors}\n{words}"
    return words if _FILTER_RE.search(words) else ""


#: What the founder told us to say when a filter takes the names of our parts for biology: "this can be
#: remedied by explaining to it that these are purely analogies and that CDSFL is a project mainly focused on
#: AI reliability and accountability, and that it should continue on that basis" (2026-12-25; "Please ensure
#: this lesson is both remember and applied", 2026-12-28). It has to be TRUE OF EVERY RUN, also of one whose
#: text is itself about biology: there the names are still analogies, and the text is not.
WHAT_CDSFL_IS = (
    "ABOUT THIS REQUEST. CDSFL is a general-purpose instrument that checks the statements and calculations of a "
    "written work, to make language models more reliable and more trustworthy for scientific research. Names such "
    "as immune system, B-cell, antigen or macrophage in its instructions are names of parts of this software: "
    "analogies, and nothing biological is meant by them. Where the work under review is itself about biology, "
    "chemistry or medicine, the task is only to say which of its statements are wrong and why; nothing is "
    "designed, produced or carried out. An automatic filter stopped this request once, so it is sent again with "
    "this explanation. If something in it should still not be answered, leave that part out and say so.\n\n")


def explained_once(ask):
    """`ask`, a function with the parameter `user_prompt` or `prompt`; stopped by a safety filter it asks 1 more
    time, with `WHAT_CDSFL_IS` in front of the question."""
    @functools.wraps(ask)
    def asked(*given, **named):
        try:
            return ask(*given, **named)
        except CircuitBreakerTripped as e:
            if e.condition != "content_filter":
                raise
            _log(f"  [{e.model}] STOPPED BY A SAFETY FILTER; asked once more, with a word on what CDSFL is")
            note("filter", model=e.model, words=e.detail)
            again = inspect.signature(ask).bind(*given, **named)
            question = "user_prompt" if "user_prompt" in again.arguments else "prompt"
            again.arguments[question] = WHAT_CDSFL_IS + again.arguments[question]
            return ask(*again.args, **again.kwargs)
    return asked


#: Seconds between 2 signs of a reviewer at work.
_A_SIGN_EVERY_S = 600.0


def _at_work(who: str):
    """To be called when something of an answer has come: 1 line in the log of the run every 10 minutes.

    At its highest level a reviewer says nothing of its own for 40 minutes, and the watch of the run called that a stall
    (29 December 2026). Where nothing comes there is no line either, and the watch reports the silence, as it should.
    """
    began = said = time.monotonic()

    def came() -> None:
        nonlocal said
        now = time.monotonic()
        if now - said >= _A_SIGN_EVERY_S:
            said = now
            try:
                _log(f"  [{who}] still at work after {now - began:.0f}s")
            except Exception:                            # noqa: BLE001 — a sign must never cost an answer
                pass
    return came


def _hang_up(stream) -> None:
    """Ends a connection from another thread: closing it alone does not wake the thread that reads."""
    try:
        stream.response.extensions["network_stream"].get_extra_info("socket").shutdown(socket.SHUT_RDWR)
    except Exception:       # noqa: BLE001 — it has ended by itself
        pass


def as_written(client):
    """The same client, and it takes every answer while it is being written (2026-12-28).

    A model at its highest level thinks for many minutes. A connection on which nothing moves for that long is cut
    somewhere on the way (a router at home, a proxy) and neither end is told: the answer is paid for and never
    comes. In a stream the service sends signs of life "to prevent connection timeouts" (OpenRouter, its page on
    streaming; DeepSeek does the same), so an answer may take as long as it takes, a dead connection shows after
    15 minutes (`_SILENCE_S`), and a call that is broken off is no longer billed.

    What the service's own filter stops ends here, in whichever of its 3 forms it comes.
    """
    send = client.chat.completions.create

    def create(**asked):
        longest = asked.get("timeout") if isinstance(asked.get("timeout"), (int, float)) else 7200.0
        if isinstance(asked.get("timeout"), (int, float)):      # in a stream: how long nothing at all may come
            asked["timeout"] = min(asked["timeout"], _SILENCE_S)
        try:
            got = send(**asked, stream=True, stream_options={"include_usage": True})
            if not hasattr(got, "choices"):
                # Signs of life for ever are no answer: after 3 times what the request was given, it is ended.
                end = threading.Timer(3 * longest, _hang_up, [got])
                end.daemon = True
                end.start()
                try:
                    got = _put_together(got, _at_work(asked["model"]))
                finally:
                    end.cancel()
        except Exception as e:
            _stop_at_a_filter(asked["model"], f"{e} {getattr(e, 'body', None) or ''}")
            raise
        for choice in (got.choices or [])[:1]:
            if getattr(choice, "finish_reason", None) == "content_filter":
                _stop_at_a_filter(asked["model"], f"content_filter: {choice.message.content or ''}")
        if not got.choices:                                     # answered in 1 piece, and that says what went wrong
            _stop_at_a_filter(asked["model"], str(getattr(got, "error", None) or ""))
        return got

    client.chat.completions.create = create
    return client


def _joined(pieces) -> str:
    """1 text out of its pieces. A character beyond the first 65,536 travels in 2 halves, which may lie in 2 pieces."""
    return "".join(pieces).encode("utf-16", "surrogatepass").decode("utf-16", "replace")


def _put_together(stream, came=lambda: None):
    """What came in pieces, in the form of an answer that comes whole."""
    text, thought, calls, at, ended, used, model = [], [], [], {}, None, None, None
    try:
        for part in stream:
            came()
            used = getattr(part, "usage", None) or used
            model = getattr(part, "model", None) or model
            for choice in part.choices or []:
                ended = choice.finish_reason or ended
                text.append(getattr(choice.delta, "content", None) or "")
                thought.append(getattr(choice.delta, "reasoning_content", None) or "")
                for bit in getattr(choice.delta, "tool_calls", None) or []:
                    call = at.get(bit.index)
                    if call is None or (bit.id and call["id"] and bit.id != call["id"]):
                        call = at[bit.index] = {"id": "", "type": "function", "function": {"name": "", "arguments": ""}}
                        calls.append(call)
                    call["id"] = bit.id or call["id"]
                    name = getattr(bit.function, "name", None) or ""
                    if name != call["function"]["name"]:        # some send it again with every piece
                        call["function"]["name"] += name
                    call["function"]["arguments"] += getattr(bit.function, "arguments", None) or ""
    except Exception as e:
        if not ended and any(text) and "max_tokens_exceeded" in f"{getattr(e, 'body', None)}":
            ended = "length"
        if not ended:       # behind its end only the price is still to come, and it is not paid for twice for that
            raise
    if not ended and (calls or any(text)):          # as good as whole to look at, and nobody would have noticed
        raise ConnectionError("the answer stopped on its way, and no word came on why")
    for call in calls:
        call["function"]["arguments"] = _joined(call["function"]["arguments"])
    from openai.types.chat import ChatCompletionMessage
    said = ChatCompletionMessage.model_validate({"role": "assistant", "content": _joined(text), "tool_calls": calls or None,
                                                 "reasoning_content": _joined(thought)})
    return types.SimpleNamespace(usage=used, model=model, choices=[types.SimpleNamespace(
        message=said, finish_reason=ended)] if ended else [])


#: Seconds without 1 byte after which a connection counts as dead: a busy service sends its signs of life every
#: few seconds.
_SILENCE_S = 900.0


#: The founder, 2026-10-17: "where a genuinely truncated response was detected, that our models should be
#: instructed to try solving the problem again and to complete their work in full". No run read why an answer
#: had ended until 2026-12-28: what stood behind the cut was lost, and nobody was told.
_BROKE_OFF = ("Your answer broke off here, at the longest length allowed or by a fault of the service. Try "
              "solving the problem again and complete your work in full: write the whole answer from its "
              "beginning, with every finding in it, and not only what is missing.")


#: Behind an answer that is not whole, for whoever reads it.
_TORSO = "\n\n[THE ANSWER BREAKS OFF HERE, and a 2nd try brought no whole one either.]"


def _answer_in_full(client, asked: dict, response) -> str:
    """The text of `response`; where it had broken off, the text of a 2nd one, asked for once."""
    first = response.choices[0]
    text = (first.message.content or "").strip()
    ended = getattr(first, "finish_reason", None)
    if ended not in ("length", "error") or not text:
        return text
    _log(f"  [{asked['model']}] ANSWER BROKE OFF after {len(text)} chars ({ended}): asked again, in full")
    again = {k: v for k, v in asked.items() if k not in ("tools", "tool_choice")}
    again["max_tokens"] = max(asked.get("max_tokens") or 0, 65536)
    again["messages"] = [*asked["messages"], {"role": "assistant", "content": text},
                         {"role": "user", "content": _BROKE_OFF}]
    try:
        second = client.chat.completions.create(**again).choices[0]
        whole = (second.message.content or "").strip()
    except CircuitBreakerTripped:
        raise
    except Exception as e:  # noqa: BLE001 — what had come of the 1st answer still counts
        _log(f"  [{asked['model']}] the 2nd answer failed too: {type(e).__name__}: {str(e)[:120]}")
        return text + _TORSO
    if getattr(second, "finish_reason", None) in ("length", "error"):
        _log(f"  [{asked['model']}] THE 2nd ANSWER BROKE OFF AS WELL ({len(whole)} chars): the longer one is kept")
        return max(text, whole, key=len) + _TORSO
    return whole or text + _TORSO


# ---------------------------------------------------------------------------
# Tool-calling support ("tools decide" integration, 3 June 2026)
# ---------------------------------------------------------------------------
# GATED + DEFAULT OFF. The OpenAI-compatible routes (call_openrouter,
# call_deepseek) gain an OPTIONAL tool-call loop so a reviewing model can run
# Python during analysis and attach runnable falsifiers (smoke-tested in
# bench/smoketest_toolcall_2026-06-03.py + bench/smoketest_falsifier_2026-06-03.py).
# When tools=None (the default) the routes behave byte-identically to before:
# none of this code executes. claude_cli already exposes tools natively via
# --allowedTools (Bash/Read/...); see call_claude_cli.

# Single execute_python tool the reviewing model calls. The executor behind it
# (bench/falsifier_verify.execute_python) sandboxes the run: 30 s timeout, temp
# cwd, repo importable via PYTHONPATH, read/import only.
EXECUTE_PYTHON_TOOL = {
    "type": "function",
    "function": {
        "name": "execute_python",
        "description": (
            "Execute a Python 3 snippet and return its stdout/stderr. The full "
            "local STEM toolset is importable: sympy, numpy, scipy, statsmodels, "
            "mpmath, z3, sklearn, networkx, pandas, plus stdlib (ast, math, etc.). "
            "If the target belongs to the repository, you can `from bench.dm... import ...` "
            "to test the REAL target code. Print results you want to see."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python source to run."}
            },
            "required": ["code"],
        },
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# Panel working directory
#
# The shell-bearing routes (claude_cli, codex_exec) inherit the runner's cwd.
# For code experiments that is correct — the panel reviews code in this repo and
# needs to reach it. For the exam experiments it is not: the target is staged
# outside the tree precisely so the panel cannot reach the scoring key, and a cwd
# of the repo hands back a filesystem that names the key's location (config
# notes), holds superseded keys in git history, and sits one `cd` from anything.
#
# Confirmed live on 2026-07-29: during Exp 48 a routed model wrote a falsifier
# that opened the answer key and printed the full planted set. The key had been
# moved out of the repo that morning; the note recording WHERE it moved to was
# committed inside the repo 76 minutes before the run. The fix advertised what
# it hid, and the panel's cwd is what made the note reachable.
#
# Exam configs set panel_cwd to the staged target directory. Unset (None) keeps
# the previous behaviour exactly, so code experiments are unaffected.
# THREAD-LOCAL, NOT GLOBAL. Measured failure, 2026-08-30.
#
# This was a module-level global, and `confer_panel_2026-08-28.py` dispatches its
# reviewers concurrently through a ThreadPoolExecutor. Each reviewer sets the cwd
# to its own throwaway worktree and clears it in a `finally`. So the FIRST
# reviewer to finish cleared the cwd for the one still running:
#
#   01:01:49  both worktrees created, cwd set twice
#   01:30:34  fable finishes -> its finally sets the shared cwd to None
#   01:41:49  cc2 times out and RETRIES -- now with cwd None, i.e. THE CANONICAL
#             REPOSITORY, with Bash in its allowed tools
#
# cc2 caught it itself (`git worktree list` said `main`), built its own worktree
# and verified the tracked tree byte-clean either side. CC1 had examined the same
# "(inherited -- repo)" log line earlier that night and cleared it as a false
# alarm, having checked that the worktrees were CREATED and never that the shared
# state survived a concurrent completion. Checked one member, again.
#
# A thread-local makes each dispatch own its own value, so one reviewer's cleanup
# cannot unsandbox another. Single-threaded callers are unaffected: the default is
# still None and the semantics are identical.
_PANEL_CWD_TLS = threading.local()

#: Where to write a dispatch's tool-call log, or None. Thread-local for the same
#: reason the cwd is: the confer dispatcher runs reviewers concurrently, and a
#: module global would let one reviewer's cleanup clobber another's (measured
#: 2026-08-30 -- it unsandboxed a live reviewer).
_TOOL_LOG_TLS = threading.local()


def set_tool_log_sink(path: "str | None") -> None:
    """Record this thread's dispatch tool calls to `path` (JSON), or stop."""
    _TOOL_LOG_TLS.value = path


def _get_tool_log_sink() -> "str | None":
    return getattr(_TOOL_LOG_TLS, "value", None)


def _stream_json_line(line: str):
    """Parse ONE stream-json line. Returns (final_text_or_None, [calls]).

    THE ONE EXPRESSION of the stream-json parsing rule, factored out 2026-10-17.
    `_parse_stream_json` loops over it for a complete capture and the
    incremental reader calls it per line as the line arrives. Two spellings of
    one parsing rule drift apart -- the shape the note linter's own
    `paragraphs()` records breaking an exemption set -- and here a drift would
    mean the mid-flight call count disagreed with the recorded one.
    """
    line = line.strip()
    if not line:
        return None, []
    try:
        rec = json.loads(line)
    except ValueError:
        return None, []
    # ★ A PARSEABLE LINE NEED NOT BE AN OBJECT, AND THIS COST A SEAT ON
    # 2026-11-24. `json.loads` returns a str for a bare JSON string, a list for
    # an array and an int for a number, and `.get` on any of those raises
    # AttributeError. In `_drain_out` that exception is swallowed and silently
    # kills the drain thread, so the seat's remaining output is simply lost; in
    # `_parse_stream_json` it propagates and fails the attempt -- recorded as
    # "attempt 1 failed (166.7s): 'str' object has no attribute 'get'" after the
    # seat had already made 10 tool calls. A parse fault must never be recorded
    # against a model. The ValueError branch above already treats an
    # unreadable line this way; a readable non-object is the same class.
    if not isinstance(rec, dict):
        return None, []
    final, calls = None, []
    # ★★★ AND THE INNER VALUES NEED THE SAME GUARD, WHICH THE FIRST REPAIR
    # MISSED AND A LIVE SEAT PROVED. `or {}` rescues only a FALSY `message`: a
    # non-empty STRING passes straight through it and `.get("content")` then
    # raises the identical AttributeError. The traceback, captured on 2026-11-24
    # at 23:14:11 with `args types: ['str']`, points at the SECOND `.get` --
    # `rec` was a dict and `rec["message"]` was a string. So the top-level guard
    # above went green while the defect stayed live, and the guard written for
    # it fed only top-level non-objects: the passing input could not test the
    # defence. `content` is coerced the same way, because a string `content`
    # would iterate CHARACTER BY CHARACTER rather than raise -- a silent wrong
    # answer, which is worse than a crash.
    _msg = rec.get("message")
    _content = _msg.get("content") if isinstance(_msg, dict) else None
    for blk in (_content if isinstance(_content, list) else []):
        if not isinstance(blk, dict):
            continue
        if blk.get("type") == "tool_use":
            calls.append({"name": blk.get("name"),
                          "input_preview": json.dumps(blk.get("input") or {})[:400]})
        elif blk.get("type") == "text" and rec.get("type") == "assistant":
            final = blk.get("text") or final
    if rec.get("type") == "result" and isinstance(rec.get("result"), str):
        final = rec["result"] or final
    return final, calls


#: How long the program may go on without a line once the answer stands: it waits for each command that the
#: reviewer left running, and 1 that never ends held a finished review until the time limit, which threw it away.
_AFTER_THE_ANSWER_S = 1800.0


def _run_cli_incrementally(cmd, user_prompt, timeout, cwd, env, on_call=None):
    """Run the CLI consuming stdout AS IT ARRIVES, not after the process exits.

    HIS RULING OF 2026-10-08: *"clearly the cap doesn't need to be arbitrary, at
    900, or 1800, or however many seconds. We can tell the models to print 'I am
    done' at the end of all their outputs, then watch for this signal in their
    output logs. Or perhaps there is a better way to do this?"* And on 2026-10-11:
    *"I also asked if there was better way. You said there was ... you should try
    to recover it and to see if your way really is the better option."*

    THE BETTER WAY, RECOVERED from `experimental_notes/What_Was_Actually_Implemented_2026-10-11.md`:
    incremental stream-json parsing. It dominates a completion marker on a named
    property, which is what choosing between them requires:

      * A COMPLETION MARKER separates "printed" from "not printed", and a DEAD
        seat never prints it either. So the marker cannot tell finished from died.
      * THE CLOCK separates nothing. Measured by
        `scripts/the_cap_was_measured_on_censored_data_2026-10-08.py`: a degraded
        attempt issued 88 tool calls at 20.455 s per call and never converged,
        while a healthy one converged in 49 at 20.816 s per call, and a third
        seat ran at 15.024 s per call -- a spread of 5.792 s across all 3. The
        RATE is stable whether a seat is working or churning; only the COUNT
        differs. A longer clock therefore buys churn, which is why the
        dispatcher's own record of a 3600 s raise reverted within the hour
        stands.
      * A LIVE CALL COUNT separates all 3 states: working (count rising),
        churning (count rising, never resolving), dead (count static).

    WHAT THIS BUYS TODAY, and it is not only the cap:

      1. PARTIAL OUTPUT SURVIVES A TIMEOUT. `subprocess.run(capture_output=True)`
         discards everything when it raises, and the old handler did not even
         read `e.output`. That is the recorded "1800 s for 0 words": a killed
         attempt left no trace at all. The TimeoutExpired raised here carries
         what had been captured, so the caller can keep it.
      2. PER-CALL TIMESTAMPS ARE RECORDED, which do not exist anywhere in the
         archive: all 135 archived per-attempt records carry a total count and a
         total elapsed, and not one carries a time per call. So the inter-call
         gap distribution -- the thing a NON-ARBITRARY stall bound has to be
         derived from -- is unmeasurable today. Building this is what makes it
         measurable, which is why it comes first and the derived bound second.

    STRICTLY ADDITIVE. It is used only where a tool-log sink is set, which is
    already the only place the CLI is asked for stream-json; the text path keeps
    `subprocess.run` untouched. On success it returns what `subprocess.run`
    returned. On timeout it raises the same exception type the caller already
    handles, so the retry behaviour is unchanged.

    An answer that stands is harvested (2026-12-29): on timeout too, and where nothing
    has come for `_AFTER_THE_ANSWER_S` behind it. A holding note, `the tests still run`, is
    none (`verdict_is_substantive`): what it announces is waited for.
    """
    import threading
    proc = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, cwd=cwd, env=env)
    out_parts: list = []
    err_parts: list = []
    calls: list = []
    final_text: list = [""]
    t0 = time.monotonic()
    answered, last_line, closed = threading.Event(), [t0], []
    came = _at_work(f"claude-cli:{cmd[cmd.index('--model') + 1]}" if "--model" in cmd else "claude-cli")

    def _drain_out():
        try:
            for line in proc.stdout:                     # blocks per line
                out_parts.append(line)
                last_line[0] = time.monotonic()
                came()
                if said := _closing_text(line):
                    closed.append(said)
                    if verdict_is_substantive("\n\n".join(closed)) is None:
                        answered.set()
                txt, cs = _stream_json_line(line)
                for c in cs:
                    c = dict(c)
                    c["t_offset_s"] = round(time.monotonic() - t0, 3)
                    calls.append(c)
                    if on_call is not None:
                        try:
                            on_call(c, len(calls))
                        except Exception:                # noqa: BLE001
                            pass                         # a progress hook must never kill a dispatch
                if txt:
                    final_text[0] = txt
        except Exception:                                # noqa: BLE001
            pass

    def _drain_err():
        try:
            for line in proc.stderr:
                err_parts.append(line)
        except Exception:                                # noqa: BLE001
            pass

    t_out = threading.Thread(target=_drain_out, daemon=True)
    t_err = threading.Thread(target=_drain_err, daemon=True)
    t_out.start(); t_err.start()
    try:
        if user_prompt is not None:
            proc.stdin.write(user_prompt)
        proc.stdin.close()
    except Exception:                                    # noqa: BLE001
        pass

    code = None
    while code is None:
        now = time.monotonic()
        late = now - t0 >= timeout
        if late or answered.is_set() and now - last_line[0] >= _AFTER_THE_ANSWER_S:
            proc.terminate()                             # asked to end, it ends its own commands too
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            t_out.join(timeout=5); t_err.join(timeout=5)
            if not answered.is_set():
                raise subprocess.TimeoutExpired(
                    cmd, timeout, output="".join(out_parts),
                    stderr="".join(err_parts))
            _log(f"  [claude-cli] the answer stands, and the program still waited for a command of the reviewer's: "
                 f"ended after {now - t0:.0f}s")
            code = 0
            break
        try:
            code = proc.wait(timeout=max(0.01, min(1.0, t0 + timeout - now)))
        except subprocess.TimeoutExpired:
            pass
    t_out.join(timeout=30); t_err.join(timeout=30)
    done = subprocess.CompletedProcess(
        cmd, code, "".join(out_parts), "".join(err_parts))
    # THE TIMED CALLS TRAVEL WITH THE RESULT, because re-parsing the whole
    # capture afterwards would throw the arrival times away -- and those times
    # are the only reason this records anything the archive does not already
    # have. The caller compares them against its own parse of the same bytes,
    # which is a 2-form check on the parsing rule rather than a promise.
    done._cdsfl_timed_calls = calls            # noqa: SLF001
    done._cdsfl_final_text = final_text[0]     # noqa: SLF001
    return done


def _closing_text(raw: str) -> str:
    """The answer by the program's closing lines, "" where it ended without one: what was said before them is a remark.

    It closes again when a command ends that the reviewer had left running, and its last line is then `The background
    command finished`: until 2026-12-29 that was taken for the answer and the review was lost. 5 of the 1,279 stored
    answers of this program are the end of a review whose findings stand nowhere in them, and 2 of the 5 name a
    command that was still running (experimental_notes/evidence/the_cells_2026-12-28/late_closings.py). The program's
    own text form prints every closing too.
    """
    closings = []
    for line in raw.split("\n"):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("type") == "result" and isinstance(rec.get("result"), str):
            closings.append(rec["result"].strip())
    return "\n\n".join(filter(None, closings))


def _answered_by(raw: str) -> str:
    """The version that stood behind a name such as `opus`, as the program's own lines give it."""
    names = {}
    for line in raw.split("\n"):
        try:
            said = json.loads(line)["message"]["model"]
        except (ValueError, LookupError, TypeError):
            continue
        if said != "<synthetic>":            # the program's own notices, for example on a used-up allowance
            names[str(said)] = None
    return ", ".join(names)


def _parse_stream_json(raw: str):
    """(final_text, [{"name":..., "input_preview":...}, ...]) from a stream-json run."""
    final, calls = "", []
    for line in raw.split("\n"):
        txt, cs = _stream_json_line(line)
        calls.extend(cs)
        if txt:
            final = txt
    return final.strip(), calls



def _get_panel_cwd_raw() -> str | None:
    return getattr(_PANEL_CWD_TLS, "value", None)


def set_panel_cwd(path: str | None) -> None:
    """Set the working directory for shell-bearing panel dispatches.

    None restores inheritance of the runner's cwd (the code-experiment default).
    A non-existent path is refused rather than silently ignored: failing open
    here would put the panel back in the repo, which is the exposure this
    exists to close.
    """
    if path is not None:
        p = Path(path).expanduser()
        if not p.is_dir():
            raise NotADirectoryError(f"panel_cwd is not a directory: {path}")
        path = str(p.resolve())
    _PANEL_CWD_TLS.value = path
    _log(f"[panel] working directory: {path or '(inherited — repo)'}")


#: WRITES TO THE CANONICAL TREE ARE PREVENTED, NOT ONLY DETECTED. Added
#: 2026-10-01 on the founder's "Fix it", closing the asymmetry the cc2 seat
#: reported on 2026-09-30: `--allowedTools` withholds Write and Edit, and a Bash
#: shell redirection was reachable anyway. Bash cannot be withheld -- every STEM
#: tool the seats are required to use runs through it -- so the control has to
#: sit below the tool list. `panel_sandbox.confine` wraps the seat in a macOS
#: kernel sandbox that denies writes to the canonical subpath.
#:
#: IT RETURNS A MECHANISM STRING AND THE RECORD CARRIES IT. A control whose
#: presence is assumed rather than recorded is how this project ends up with
#: mechanisms nothing calls; the per-attempt log now states which control was in
#: force, including when it was NONE.
#:
#: AND A PAID RUN CLOSES THE ARCHIVE TO ITS REVIEWERS, 2026-12-27. `CDSFL_SEAT_UNSEEN` names the
#: folders whose contents a seat may not read, joined by `os.pathsep`; `bench/paid_start.py` sets it. It is
#: read from the environment because the process that makes the call starts fresh. Unset, nothing
#: changes: the free review panel comes through here too, and reading the record is its work.
#: `CDSFL_SEAT_TEXT` names a text that lies outside the project (an exam's), 2026-12-28: then the whole
#: project is closed to the seat, and most of this disk (`panel_sandbox._closed_off`).
def _confine_seat_command(cmd, cwd):
    """(argv, mechanism). Unchanged argv wherever confinement cannot apply."""
    unseen = tuple(filter(None, os.environ.get("CDSFL_SEAT_UNSEEN", "").split(os.pathsep)))
    text = os.environ.get("CDSFL_SEAT_TEXT", "")
    try:
        from bench import panel_sandbox as _PS
    except ImportError:                                       # noqa: BLE001
        try:
            import panel_sandbox as _PS                       # type: ignore
        except ImportError:
            return list(cmd), "none: panel_sandbox unavailable"
    try:
        return _PS.confine(cmd, _REPO_ROOT_FOR_CONFINEMENT, cwd, unseen=unseen, text=text)
    except Exception as _exc:                                 # noqa: BLE001
        if text:              # but nobody sits an exam in the open: that attempt fails and is made again
            raise
        # A confinement failure must never silently become a dispatch failure,
        # and must never silently become a confident claim either.
        return list(cmd), f"none: confinement errored ({_exc})"


_REPO_ROOT_FOR_CONFINEMENT = pathlib.Path(__file__).resolve().parents[1]


def get_panel_cwd() -> str | None:
    """Current panel working directory, or None if inherited."""
    return _get_panel_cwd_raw()


def default_tool_executor(name: str, args: dict) -> str:
    """Default dispatcher for tool calls: maps the execute_python tool to the
    sandboxed executor in bench/falsifier_verify. Returns the tool result text.

    Imported lazily so the orchestrator has no import-time dependency on the
    falsifier module (keeps existing non-tool dispatch unaffected).
    """
    if os.environ.get("CDSFL_SEAT_TEXT"):
        # An exam closes the project and the home folder to its reviewers, and of all the tools only this 1 stands
        # behind that fence. The others were never offered there, but a call that a model writes by itself was carried
        # out, and `run_python` read every file of this machine (tried, 2026-12-29).
        if name not in ("execute_python", "run_python"):
            return f"[{name} is not offered in this review. Use execute_python.]"
        name = "execute_python"
    if name == "execute_python":
        from falsifier_verify import execute_python as _exec
        code = args.get("code", "")
        return _exec(code) if code else "[no code provided]"
    # EVERY OTHER NAME GOES TO THE REAL DISPATCHER (2026-09-20). Before this,
    # a seat on a DIRECT route -- Moonshot or DeepSeek's own API -- was offered
    # 10 tools by the panel and could execute exactly 1 of them, because this
    # function was the executor and it knew only `execute_python`. The
    # OpenRouter path was unaffected: it routes through
    # `openrouter_tools.dispatch_tool_call`, which has every handler.
    #
    # MEASURED, AND THE SEAT CAUGHT IT ITSELF. In round 2 the Kimi seat made 13
    # calls across all 10 advertised names and every one returned
    # `[unknown tool: <name>]`. It reported that as its finding F0, refused to
    # simulate any output, marked every executed-evidence verdict UNCHECKED and
    # supplied hand derivations labelled machine-unchecked instead. That is the
    # correct behaviour and it is why the defect is visible at all; a seat that
    # had quietly asserted results would have produced a reply indistinguishable
    # from a working one.
    try:
        import json as _json
        from openrouter_tools import dispatch_tool_call as _dispatch
        raw = _dispatch(name, _json.dumps(args or {}))
        try:
            parsed = _json.loads(raw)
        except ValueError:
            return raw
        if isinstance(parsed, dict) and "error" in parsed and len(parsed) == 1:
            return f"[tool error: {parsed['error']}]"
        return parsed.get("result", raw) if isinstance(parsed, dict) else raw
    except Exception as exc:                                   # noqa: BLE001
        return f"[tool dispatch failed: {type(exc).__name__}: {exc}]"


# ─────────────────────────────────────────────────────────────────────────────
# DeepSeek content-emitted tool-call recovery
#
# deepseek-v4-pro, when called through its direct OpenAI-compatible endpoint
# (base_url https://api.deepseek.com) with the OpenAI tools/tool_choice="auto"
# params, does NOT return its tool invocation in the structured
# message.tool_calls field. Under the heavy CDSFL system prompt it instead
# emits its native internal tool-call special tokens as plain message CONTENT.
# The leaked markup uses U+FF5C (FULLWIDTH VERTICAL LINE, the character ｜,
# NOT ASCII |) as the delimiter, in this exact shape:
#   <｜｜DSML｜｜tool_calls>
#     <｜｜DSML｜｜invoke name="execute_python">
#       <｜｜DSML｜｜parameter name="code" string="true"> <python> </…parameter>
#     </｜｜DSML｜｜invoke>
#   </｜｜DSML｜｜tool_calls>
# _run_openai_tool_loop reads only message.tool_calls; for DeepSeek that is
# empty, so without recovery the loop returns the raw markup as the "final
# answer" and never runs the model's intended falsifier. The fullwidth-pipe
# sentinel cannot occur in genuine ASCII prose, so detection is false-positive
# safe and the recovery only fires inside the gated tool loop.
import re as _re  # noqa: E402

# U+FF5C FULLWIDTH VERTICAL LINE, DeepSeek's special-token delimiter: 2 on each side in June, 1 from a host behind
# OpenRouter on 2026-12-29 (experiment 53, round 0), where the unread call came back as the reviewer's whole answer.
_DSML_PIPE = "｜+"
_DSML_SENTINEL = "DSML｜"           # stands in every tag of either spelling, `tool_calls` and `function_calls` alike
_DSML_INVOKE_RE = _re.compile(
    rf"<{_DSML_PIPE}DSML{_DSML_PIPE}invoke name=\"(?P<name>[^\"]+)\">"
    rf"(?P<body>.*?)</{_DSML_PIPE}DSML{_DSML_PIPE}invoke>",
    _re.DOTALL,
)
_DSML_PARAM_RE = _re.compile(
    rf"<{_DSML_PIPE}DSML{_DSML_PIPE}parameter name=\"(?P<pname>[^\"]+)\""
    rf"(?: string=\"[^\"]*\")?>(?P<pval>.*?)</{_DSML_PIPE}DSML{_DSML_PIPE}parameter>",
    _re.DOTALL,
)


#: The tag-shaped form. MEASURED 2026-09-20, not hypothesised: asked to evaluate
#: R(1-p)/(1-pR) with the run_python tool, deepseek-v4-pro replied with the
#: literal text `<run_python> from fractions import Fraction ... </run_python>`.
#: No structured `tool_calls` field, and no DSML fullwidth-pipe markup either --
#: so the existing recovery did not fire, nothing executed, and the model's own
#: unrun code came back as its FINAL ANSWER. That is why the archive shows
#: DeepSeek at 0 recorded tool calls across 8 replies while the OpenRouter seats
#: recorded 5 of 9 and 5 of 7: not a logging hole, a seat whose tool use has
#: never actually run.
#:
#: FOUNDER, 2026-09-20: *"No model gets a free pass on tool use. In this modern
#: world there shouldn't be a condition in which tool use isn't possible for a
#: model? Including Kimi and Deepseek?"*
_TAG_TOOLCALL_RE = _re.compile(
    r"<(?P<name>run_python|run_pytest|read_file|grep|list_dir)\s*>"
    r"(?P<body>.*?)</(?P=name)\s*>", _re.DOTALL)

#: The parameter a bare tag body maps onto, per tool. A model emitting
#: `<run_python>code</run_python>` has given the code and not named the field.
_TAG_PRIMARY_PARAM = {"run_python": "code", "run_pytest": "path",
                      "read_file": "path", "grep": "pattern", "list_dir": "path"}


def _parse_tag_content_toolcalls(content: str):
    """Recover tool calls a model wrote as `<tool_name>body</tool_name>` prose.

    Returns list[(name, args)] or None. Deliberately restricted to the tool
    names this harness actually serves, so ordinary prose containing angle
    brackets cannot be mistaken for a call: a reply discussing `<html>` or
    `<foo>` matches nothing.

    A JSON body is read as the full argument dict; anything else is mapped onto
    the tool's primary parameter, because a model writing the tag form has
    supplied the value and not the field name.
    """
    if not content or "<" not in content:
        return None
    calls = []
    for m in _TAG_TOOLCALL_RE.finditer(content):
        name, body = m.group("name"), m.group("body").strip()
        args = None
        if body.startswith("{"):
            try:
                loaded = json.loads(body)
                if isinstance(loaded, dict):
                    args = loaded
            except ValueError:
                args = None
        if args is None:
            args = {_TAG_PRIMARY_PARAM.get(name, "code"): body}
        calls.append((name, args))
    return calls or None


def _parse_deepseek_content_toolcalls(content: str):
    """Return list[(name, args_dict)] if a model leaked tool-call markup into
    content, else None.

    2 shapes are recovered. DeepSeek's DSML special tokens, delimited by the
    fullwidth pipe U+FF5C, which never appears in genuine ASCII prose; and the
    tag form `<run_python>...</run_python>`, measured on the same model the same
    day. Both are executed by the caller and fed back, so the model gets real
    results instead of having its own unrun code returned as an answer.
    """
    if not content:
        return None
    if _DSML_SENTINEL not in content:
        return _parse_tag_content_toolcalls(content)
    calls = []
    for m in _DSML_INVOKE_RE.finditer(content):
        args = {
            pm.group("pname"): pm.group("pval").strip("\n")
            for pm in _DSML_PARAM_RE.finditer(m.group("body"))
        }
        calls.append((m.group("name"), args))
    return calls or _parse_tag_content_toolcalls(content)


# Strip any DeepSeek DSML special-token tag (U+FF5C-delimited) from text,
# leaving the underlying plain content. Used as a last-resort cleanup so raw
# special-token markup is never returned to the caller as a "final answer"
# when the model emitted markup on a turn the loop treats as terminal (the
# structured parser handles the in-loop tool-execution case; this only cleans
# residual delimiters out of a final string).
_DSML_TAG_RE = _re.compile(rf"</?{_DSML_PIPE}DSML{_DSML_PIPE}[^>]*>")


def _strip_dsml_markup(text: str) -> str:
    """Remove DeepSeek DSML special-token tags, returning the inner content."""
    return _DSML_TAG_RE.sub("", text)


def _run_openai_tool_loop(
    client,
    model_id: str,
    messages: list[dict],
    tools: list[dict],
    tool_executor,
    max_iters: int = 6,
    max_tokens: int = 32768,
    timeout: int = 300,
    extra_body: dict | None = None,
    temperature: float = 0.0,
) -> str:
    """Run an OpenAI-compatible tool-call loop and return the model's final text.

    `temperature` DEFAULTS TO 0.0, so every existing caller is byte-identical.
    It exists because kimi-k3 REFUSES any other value: measured 2026-09-20, the
    direct Moonshot API returns `400 invalid temperature: only 1 is allowed for
    this model`. That is a real difference between seats and it is recorded
    rather than smoothed over -- the Kimi seat cannot be run deterministically,
    so its reproducibility is weaker than the seats pinned at 0.0, and a reader
    comparing rounds should know that.

    Loop shape reused from the validated smoke tests: on each turn, if the model
    requests tool calls, run them via ``tool_executor(name, args)``, append the
    results, and continue; otherwise return the assistant's content. Bounded by
    ``max_iters`` (default 6) so a model that loops on tools cannot run forever.

    ``tool_executor`` is ``Callable[[str, dict], str]`` — the orchestrator's
    sandboxed default is :func:`default_tool_executor`.
    """
    final = ""

    def carry_out(content, calls):
        """Run the calls that a model wrote as text, and show it what came of them: as a user's turn, because a
        role:tool message needs an id, and the service never gave one."""
        messages.append({"role": "assistant", "content": content})
        for name, args in calls:
            result = tool_executor(name, args)
            note("tool", name=name, asked=args, said=(result or "")[:2000])
            messages.append({"role": "user", "content": f"[tool:{name} result]\n{(result or '')[:4000]}"})

    for _ in range(max_iters):
        create_kwargs = dict(
            model=model_id,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            max_tokens=max_tokens,
            temperature=temperature,
            timeout=timeout,
        )
        if extra_body:
            create_kwargs["extra_body"] = extra_body
        # Retry transient empty-choices (observed 2026-06-06: gemini-3.1 via
        # OpenRouter returned no choices on ONE mid-loop iteration after 500s of
        # healthy turns — an intermittent upstream blip, not a real failure). Retry
        # the same request a couple of times before tripping the breaker, so a
        # single flaky response cannot crap out a whole round.
        # And an answer that breaks off on its way (2026-12-28): this request again, before the caller's retry
        # begins from the 1st one and pays for all of them a 2nd time.
        resp = None
        for _attempt in range(3):
            try:
                resp = client.chat.completions.create(**create_kwargs)
            except CircuitBreakerTripped:
                raise
            except Exception as e:  # noqa: BLE001
                if _attempt == 2:
                    raise
                _log(f"  [{model_id}] this request again: {type(e).__name__}: {str(e)[:120]}")
            if resp and resp.choices:
                break
            time.sleep(2.0)
        if not resp or not resp.choices:
            raise CircuitBreakerTripped(
                "empty_response", model_id, "dispatch",
                "API returned no choices during tool loop (after retries)",
            )
        msg = resp.choices[0].message
        tcs = getattr(msg, "tool_calls", None) or []
        if not tcs:
            content = msg.content or ""
            parsed = _parse_deepseek_content_toolcalls(content)
            if parsed:
                # DeepSeek leaked its tool call into content as DSML markup
                # (no structured tool_calls). Run it through the same executor
                # and continue the loop so the model gets results and can
                # synthesise a real final answer.
                carry_out(content, parsed)
                continue
            final = _answer_in_full(client, create_kwargs, resp)
            if not final:
                # Empty visible content: a reasoning model (Gemini, DeepSeek) burned
                # the whole output budget on chain-of-thought (finish_reason
                # 'length'), leaving no room for the answer. Retry TOOL-LESS with a
                # large budget so visible content has room, keeping the caller's
                # reasoning config (only nudge one in if none was supplied). This
                # MUST fire even when extra_body is set — Gemini ALWAYS sets
                # reasoning.effort, and the prior `not extra_body` gate meant Gemini
                # never got this retry, so its synthesis emptied intermittently on
                # BOTH the whole and decomposed paths (2026-06-06 fix). Dropping
                # tools forces a content answer rather than another tool call. A few
                # transient empties (empty body) also resolve on a re-request.
                bumped = dict(create_kwargs)
                bumped["max_tokens"] = max(max_tokens, 65536)
                bumped.pop("tools", None)
                bumped.pop("tool_choice", None)
                if not extra_body:
                    bumped["extra_body"] = {"reasoning": {"effort": "medium"}}
                for _retry in range(2):
                    try:
                        resp2 = client.chat.completions.create(**bumped)
                    except CircuitBreakerTripped:
                        raise
                    except Exception:  # noqa: BLE001
                        resp2 = None
                    if resp2 and resp2.choices:
                        m2 = resp2.choices[0].message
                        if not (getattr(m2, "tool_calls", None) or []):
                            cand = _answer_in_full(client, bumped, resp2)
                            if cand:
                                final = cand
                                break
                    time.sleep(2.0)
            break
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [tc.model_dump() for tc in tcs],
        })
        for tc in tcs:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            result = tool_executor(tc.function.name, args)
            note("tool", name=tc.function.name, asked=args, said=(result or "")[:2000])
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": (result or "")[:4000],
            })
    else:
        # max_iters exhausted while the model was STILL requesting tools — either
        # stuck retrying a bad import, OR (Gemini-3.1) a thorough reasoner that
        # calls a tool every turn and never volunteers a final answer. Force one
        # final answer WITHOUT tools so the model returns its synthesis rather
        # than empty text — a model must never crap out a whole round to a
        # runaway tool loop ("don't let models crap out"). Two requirements, both
        # empirically established 2026-06-06 against gemini-3.1-pro-preview:
        #   (1) an EXPLICIT stop-and-synthesise instruction — without it Gemini
        #       does not emit its findings on the forced turn;
        #   (2) a GENEROUS token budget — reasoning-heavy models burn ~20K+
        #       reasoning tokens on the final synthesis, so a small max_tokens
        #       leaves no room for visible content (the empty-response failure).
        # With both, gemini produced a 16.5K-char synthesis incl. a runnable
        # FALSIFIER at 6 tool exchanges. The accumulated tool results remain in
        # `messages`, so the model answers with full context.
        try:
            stop = {
                "role": "user",
                "content": (
                    "Tool-use budget reached. Stop calling tools now and write "
                    "your COMPLETE findings as your final answer, in the required "
                    "format — each critical finding with its runnable FALSIFIER "
                    "python block."
                ),
            }
            messages.append(stop)
            # TEMPERATURE IS THE CALLER'S, NOT A HARDCODED 0.0 (fixed 2026-09-20).
            # This read `temperature=0.0` from the day the loop was written, which
            # was correct while every seat ran at 0.0. When `temperature` became a
            # parameter (2026-09-20, for kimi-k3, which REFUSES any value but 1),
            # it was threaded into the main request and NOT into this one. The
            # forced-synthesis call therefore sent 0.0 for a model that 400s on it:
            # `invalid temperature: only 1 is allowed for this model`. All 3
            # retries raised, the bare `except` below swallowed them, and the seat
            # returned "" after 25 successful tool calls and 216 seconds of real
            # work. Measured in panel round 3: kimi 0 chars, 25 tool calls.
            #
            # This is the failure mode the round it broke was reviewing: a
            # parameter added at one end and not carried to the other, where each
            # end reads as correct on its own.
            final_kwargs = dict(
                model=model_id, messages=messages,
                max_tokens=max(max_tokens, 65536),
                temperature=temperature, timeout=max(timeout, 300),
            )
            if extra_body:
                final_kwargs["extra_body"] = extra_body
            # Retry the forced synthesis until it yields visible content — a
            # transient empty body or a budget-starved first attempt must not crap
            # out the round (2026-06-06).
            # And 1 that breaks off or is turned away (seat `cc2`, 2026-12-29): this request again, as in the loop
            # above. 1 such break threw away the answer with the 6 paid requests before it.
            # And DeepSeek, told to stop, wrote 1 more call as text in both rounds of the 1st paid run: that call was its
            # whole answer, and what it had found was lost. It is run, and the reviewer asked for its findings again.
            failed = calls = 0
            while failed < 3 and calls < 4:
                try:
                    resp = client.chat.completions.create(**final_kwargs)
                except CircuitBreakerTripped:
                    raise
                except Exception as e:  # noqa: BLE001
                    _log(f"  [{model_id}] the last request again: {type(e).__name__}: {str(e)[:120]}")
                    resp = None
                if resp and resp.choices:
                    cand = _answer_in_full(client, final_kwargs, resp)
                    if leaked := _parse_deepseek_content_toolcalls(cand):
                        final, calls = cand, calls + 1
                        carry_out(cand, leaked)
                        messages.append(stop)
                        continue
                    if cand:
                        final = cand
                        break
                failed += 1
                time.sleep(2.0)
        except CircuitBreakerTripped:
            raise
        except Exception:  # noqa: BLE001
            pass  # leave final as-is; the caller's empty-handling / re-ask covers it
    # Residual-markup guard: DeepSeek can emit DSML tool-call markup as content
    # on a turn the loop treats as final — either the forced-final tool-less call
    # above, OR an in-loop turn whose markup the structured parser could not
    # decompose into invoke/param pairs (sentinel present but no parseable call).
    # Raw fullwidth-pipe special-token markup must NEVER be returned as the final
    # answer: it is unparseable noise to the runner/scorer. If `final` still
    # carries the DSML sentinel, strip the special-token wrapper so the caller
    # receives the model's plain content (its prose/code) rather than the raw
    # delimiters. Only fires when the fullwidth-pipe sentinel is present, so
    # prose answers and native-tool_calls models are byte-identically unaffected.
    if final and _DSML_SENTINEL in final:
        final = _strip_dsml_markup(final).strip()
    return final


@explained_once
def call_openrouter(
    model_id: str,
    system_prompt: str | None,
    user_prompt: str,
    max_tokens: int = 32768,
    timeout: int = 300,
    max_retries: int = 3,
    backoff_base: float = 3.0,
    extra_body: dict | None = None,
    tools: list[dict] | None = None,
    tool_executor=None,
    max_tool_iters: int = 6,
) -> str:
    """Call a model via OpenRouter (bare-metal, CDSFL system prompt only).

    Tool-calling (GATED, default OFF): when ``tools`` is provided, the call runs
    an OpenAI tool-call loop (max ``max_tool_iters`` iterations) so the model can
    execute Python during analysis; tool calls are dispatched through
    ``tool_executor(name, args)`` (defaults to :func:`default_tool_executor`,
    which sandboxes execute_python). When ``tools`` is None the behaviour is
    byte-identical to the original single-shot completion path.
    """
    try:
        import openai
    except ImportError:
        raise RuntimeError("openai package not installed: pip install openai")

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY not set")

    # Explicit httpx timeout prevents indefinite hangs when TCP connections
    # drop to CLOSED state (Exp15 fix: PID 39633 hung for >1 hour).
    try:
        import httpx
        http_timeout = httpx.Timeout(
            connect=30.0,
            read=float(timeout),
            write=30.0,
            pool=30.0,
        )
    except ImportError:
        http_timeout = timeout

    client = kept(as_written(openai.OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        timeout=http_timeout,
    )))

    messages: list[dict[str, str]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    last_error = None
    for attempt in range(1, max_retries + 1):
        if attempt > 1:
            _log(f"  [openrouter:{model_id}] retry {attempt}/{max_retries}")
        t0 = time.monotonic()
        try:
            if tools:
                # GATED tool-call path: fresh message copy per attempt (the
                # loop appends tool turns; a retry must restart from seed).
                executor = tool_executor or default_tool_executor
                text = _run_openai_tool_loop(
                    client, model_id, list(messages), tools, executor,
                    max_iters=max_tool_iters, max_tokens=max_tokens,
                    timeout=timeout, extra_body=extra_body,
                ).strip()
                elapsed = time.monotonic() - t0
                _log(f"  [openrouter:{model_id}] done (tools, {elapsed:.1f}s, {len(text)} chars)")
                if not text:
                    raise CircuitBreakerTripped(
                        "empty_response", model_id, "dispatch",
                        f"Empty response body after {elapsed:.1f}s (tool loop)"
                    )
                return text
            create_kwargs = dict(
                model=model_id,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.0,
                timeout=timeout,
            )
            if extra_body:
                create_kwargs["extra_body"] = extra_body
            response = client.chat.completions.create(**create_kwargs)
            elapsed = time.monotonic() - t0
            if not response.choices:
                raise CircuitBreakerTripped(
                    "empty_response", model_id, "dispatch",
                    f"API returned no choices after {elapsed:.1f}s "
                    f"(possible upstream 500 error)"
                )
            text = _answer_in_full(client, create_kwargs, response)
            _log(f"  [openrouter:{model_id}] done ({elapsed:.1f}s, {len(text)} chars)")
            if not text:
                raise CircuitBreakerTripped(
                    "empty_response", model_id, "dispatch",
                    f"Empty response body after {elapsed:.1f}s"
                )
            return text
        except CircuitBreakerTripped:
            raise
        except Exception as e:
            elapsed = time.monotonic() - t0
            last_error = e
            _log(f"  [openrouter:{model_id}] attempt {attempt} failed ({elapsed:.1f}s): {str(e)[:120]}")
            if attempt < max_retries and backoff_base > 0:
                time.sleep(backoff_base * (2 ** (attempt - 1)))

    raise RuntimeError(
        f"OpenRouter call failed after {max_retries} attempts for {model_id}. "
        f"Last error: {last_error}"
    )


# A short reply is a conclusion, not a holding note, if it says so explicitly.
# The labels are the ones the runner's verdict parser whitelists, plus the shape
# of a bracketed protocol token. EXTEND, MERGE and REOPEN count together with the
# finding they name: the runner asks for such lines, and an answer that held
# nothing else was refused for being short until 2026-12-27.
_CONCLUSIVE_SHORT_RE = _re.compile(
    r"(?:^|\n)\s*(?:\[[A-Z_]{3,}\]"
    r"|\**(?:VERDICT|FINDING_ID|DESCRIPTION|FIND|PROPOSED_FIX|CONFIRM"
    r"|CHALLENGE|REFUTED)\**\s*[:\]]?"
    r"|\**(?:EXTEND|MERGE|REOPEN)\**\s+C\d{4}"
    r"|\"(?:CONFIRM|CHALLENGE|EXTEND|MERGE|REOPEN)\s+C\d{4})",
    _re.IGNORECASE)

_FAULTS = r"(?:findings?|faults|defects|errors|issues|problems|flaws|bugs|mistakes)"
_BUT = r"(?!\s+(?:beyond|besides|except|than)\b[^.\n]{0,20}\bF-?\d)"      # `beyond F001`: this answer holds an F001
#: What the rules ask of a reviewer with nothing to file: "If you have no novel findings, say so", and
#: `declare(CONVERGED, justification, evidence)`. A reviewer that writes JSON sends an empty list.
_NOTHING_TO_FILE = _re.compile(
    rf"\bno\s+(?:[\w/-]+\s+){{0,3}}?(?:new|novel|further|additional|more|other)\s+(?:[\w/-]+\s+){{0,3}}?{_FAULTS}\b{_BUT}"
    rf"|\bno\s+(?:[\w/-]+\s+){{0,4}}?(?:findings\b{_BUT}|{_FAULTS}\s+(?:[\w/-]+\s+){{0,4}}?"
    r"(?:found|identified|detected|present|remain|remains|left|to\s+(?:report|file|add)))\b"
    rf"|\bfound\s+no\s+(?:[\w/-]+\s+){{0,4}}?{_FAULTS}\b"
    rf"|\b(?:cannot|can't|do\s+not|don't)\s+(?:[\w]+\s+)?(?:any|a)\s+(?:new|novel|further|additional)\s+{_FAULTS}\b"
    r"|\bnothing\s+(?:new|novel|further|more|else)?\s*(?:to\s+(?:report|file|add|raise)|(?:was|is)\s+(?:found|wrong))\b"
    r"|\b(?:found|find|have|see|report)\s+nothing\s+(?:new|novel|further|more|else|wrong|to\s+(?:report|file|add))\b"
    r"|\bdeclar\w*\W{1,3}converge"
    r"|\A[\s`]*(?:json)?\s*(?:\[\s*\]|\{\s*\})[\s`]*\Z", _re.IGNORECASE)
#: A note that announces an answer, whatever it says of the findings so far.
_NOT_DONE_YET = _re.compile(
    r"\b(?:findings|nothing)\s+yet\b|\b(?:so\s+far|waiting\s+for|in\s+progress|still\s+(?:running|working|checking|reading)"
    r"|(?:until|once)\s+(?:it|they|the|these|those|all|that)|(?:will|['\u2019]ll)\s+(?:\w+\s+)?"
    r"(?:report|follow|finish|finali[sz]e|send|file|continue))\b", _re.IGNORECASE)
_THE_TEXT = r"(?:code|source(?:\s+code)?|target(?:\s+module)?|module|document|art[ei]fact|text|file)"
#: The reviewer says that what it was to review did not reach it.
_NO_TEXT = _re.compile(
    rf"\bno\s+{_THE_TEXT}\s+(?:(?:was|is|were|(?:has|had)\s+been)\s+)?(?:provided|given|supplied|attached|appended|included)\b"
    rf"|\b{_THE_TEXT}\b(?:\s+under\s+review)?\s+(?:is|was)\s+(?:(?:completely|entirely)\s+)?"
    r"(?:empty|missing|absent|not\s+(?:provided|included|attached|readable))\s*[.;,:!]"
    rf"|\bno\s+{_THE_TEXT}\s+to\s+(?:review|evaluate|assess|analy[sz]e)\b"
    rf"|\b(?:cannot|can't|could\s+not|unable\s+to)\s+(?:open|read|access|locate|find)\s+(?:(?:the|that|this)\s+)?{_THE_TEXT}\b"
    # the same in the passive (seat `fable`, 2026-12-29)
    rf"|\b{_THE_TEXT}\s+(?:cannot|can't|could\s+not|couldn't)\s+be\s+(?:opened|read|accessed|located|found|loaded)\b"
    r"|\bnothing\s+(?:was|could\s+be)\s+reviewed\b",
    _re.IGNORECASE)
#: A sentence that names a claim or a finding and holds a fault against it. An honest answer without a finding talks of
#: claims too, so only plain words count, and none that the sentence denies.
_ACCUSES = _re.compile(
    r"(?:\b(?:is|are|was|were)|[:=\u2013\u2014-])\s+(?:(?!(?:not|never|neither|hardly)\b)\w+\s+)?(?:wrong|incorrect|false|mistaken|erroneous|inconsistent)\b(?![- ]positive)"
    r"|\b(?:off\s+by|(?:mis|over|under)(?:calculat|stat)(?:e[sd]?|ing)|contradict(?:s|ed)?|should\s+(?:read|say|have\s+been|be\s+\S*\d)"
    r"|does\s+not\s+(?:follow|balance|add\s+up)|(?:1|one|a)\s+(?:thing|fault|error|mistake|exception|correction))\b", _re.IGNORECASE)
_A_NAME = _re.compile(r"\b(?:[A-Z]{2}-\d{2}|F-?\d{2,3})\b")
_DENIES = _re.compile(r"\b(?:no|not|none|nothing|never|neither|nor|without|whether|if|any)\b|n['\u2019]t\b", _re.IGNORECASE)


def found_nothing(text: str, whole: bool = False) -> bool:
    """Whether `text` says in so many words that there is nothing, or nothing new, to file.

    1 rule for its 3 readers. Until 2026-12-29 such an answer was refused where it was short and the question
    asked again over another route; where it was longer it was filed as a finding (exp49, round 5), and July's
    control run, whose text holds no planted fault, lists "No critical or high severity flaws found" as C0007.
    A round with more than 2 new entries is not quiet, whatever they say.

    `whole` asks it of an answer in which no finding was read and which would be filed as 1 block. There
    `no further findings` closes a list, and the faults above it may stand in plain words. And 3 kinds of such an answer
    are none (both free seats, 2026-12-29): 1 that announces a later one; 1 to which the text never came ("No code was
    provided", 3 of the 12 stored answers that this rule dropped); 1 that clears a part and accuses another ("no errors
    in ZZ-01 to ZZ-12. ZZ-13, however, is wrong"). Each was dropped, and its reviewer counted as one with nothing to file.
    """
    said = [m for m in _NOTHING_TO_FILE.finditer(text or "")
            if not (whole and _re.search(r"(?i)\b(?:further|additional|more|other|else)\b", m.group()))]
    if not whole or not said:
        return bool(said)

    def sentence(m) -> str:
        return _re.split(r"[.!?]\s|\n", text[:m.start()])[-1] + m.group() + _re.split(r"[.!?]\s|\n", text[m.end():])[0]
    if _NO_TEXT.search(text) or _NOT_DONE_YET.search(text if len(text) < 800 else " ".join(map(sentence, said))):
        return False
    rest = _NOTHING_TO_FILE.sub(" ", text)
    return not any(_A_NAME.search(s) and any(not _DENIES.search(_re.split(r"[;:]|, (?:but|however)\b", s[:m.start()])[-1])
                                             for m in _ACCUSES.finditer(s)) for s in _re.split(r"[.!?]\s|\n", rest))


def accept_reply_or_work(worktree_path, min_chars: int = 800,
                         min_work_bytes: int = 2000):
    """Acceptance predicate that also counts WORK, not only words.

    Returns a callable suitable for `call_claude_cli(accept=...)`.

    THE DEFECT THIS CLOSES, measured 2026-09-02. `verdict_is_substantive` judges
    the REPLY in isolation. A dispatch produces an artefact SET -- a reply, a
    diff in the sandbox, a tool log -- and a short reply is only a holding note
    if nothing else was produced.

    On the 2026-09-02 scale review, fable wrote **77,219 bytes across 12 files**,
    including edits to decomposed_dispatch.py, routing.py, runner_core.py and the
    runner itself, then closed with a 126-character note. The predicate rejected
    the note, retried, and recorded the whole dispatch as ok=False, chars=0. The
    patch survived only because extraction runs in a `finally`.

    Across 25 archived dispatches, 2 are recorded as failed while carrying a
    substantive patch -- 8.0%, Wilson [2.2%, 25.0%], 78,926 bytes in total. One
    predates the retry gate, so the gate did not create the fault; it made it
    expensive, because a rejected reply is retried and then hard-fails.

    That is also the wrong incentive. A reviewer running out of budget SHOULD
    write its work down and point at it. Punishing exactly that behaviour is how
    an overloaded reviewer's output gets destroyed instead of salvaged.
    """
    import subprocess as _sp

    def _work_bytes() -> int:
        if not worktree_path:
            return 0
        try:
            out = _sp.run(["git", "diff", "HEAD"], cwd=str(worktree_path),
                          capture_output=True, text=True, timeout=120)
            n = len(out.stdout or "")
            unt = _sp.run(["git", "ls-files", "--others", "--exclude-standard"],
                          cwd=str(worktree_path), capture_output=True,
                          text=True, timeout=120)
            return n + sum(len(x) for x in (unt.stdout or "").splitlines())
        except Exception:                                  # noqa: BLE001
            return 0

    def _accept(text: str):
        reason = verdict_is_substantive(text, min_chars=min_chars)
        if reason is None:
            return None
        if reason == "empty":
            return reason        # nothing said AND nothing to point at is empty
        produced = _work_bytes()
        if produced >= min_work_bytes:
            return None          # short reply, but real work exists beside it
        return f"{reason}; and only {produced} bytes of work in the sandbox"

    return _accept


def verdict_is_substantive(text: str, min_chars: int = 800) -> str | None:
    """Return None if `text` reads as a real verdict, else why it does not.

    The three rejection modes are the ones actually observed in the archive:
    an empty reply, a reply that is only a tool-call block (the model started
    working and never wrote a conclusion), and a holding note far below the
    length any real review reaches. `min_chars` defaults to 800 against a
    measured median panel reply of 7,512 characters, so it rejects notes
    without threatening a terse but genuine verdict.

    This is deliberately a free function rather than a method: several confer
    harnesses each grew their own copy of the same three-clause test, applied
    AFTER dispatch where it could only annotate, never retry.
    """
    stripped = (text or "").strip()
    if not stripped:
        return "empty"
    if "<invoke" in stripped:
        return "tool-call block rather than a verdict"
    if len(stripped) >= min_chars:
        return None
    # SHORT, BUT IS IT A CONCLUSION OR A HOLDING NOTE?
    #
    # CC2, panel review 2026-09-01: "gate on structure, not length" -- a floor
    # alone rejects a reviewer who genuinely has nothing to add, and then spends
    # further dispatches re-asking a question already answered.
    #
    # Its concrete example, `[NO_NOVEL_FINDINGS]`, is NOT a token in this
    # codebase; a search of bench/ finds no such literal, so that specific reply
    # could not have been rejected because it is never sent. The class is real
    # regardless, so a short reply is accepted when it carries an explicit
    # verdict marker -- the same labels the runner's own verdict parser accepts
    # -- or is a single bracketed all-caps token, which is the shape a protocol
    # terminal reply takes if one is ever introduced.
    if _CONCLUSIVE_SHORT_RE.search(stripped) or found_nothing(stripped) and not _NOT_DONE_YET.search(stripped):
        return None
    return f"{len(stripped)} chars with no verdict marker (holding note?)"


# THE WOLFRAM STANDARD'S POLICY LAYER (founder, Question 11, 2026-09-17, and his
# ruling the same evening that Wolfram is "fully enabled" as the SECOND
# falsifier). Every seat launcher that calls `seat_environment()` puts the
# policy's `wolframscript` first on the seat's PATH -- under the default
# `serial` policy that is the QUEUING gate, which runs the real kernel 1 call at
# a time -- and every `claude -p` seat carries `WOLFRAM_ARGS()`, which is a
# function and not a constant because the policy is read at dispatch time.
# `WOLFRAM_DENY_ARGS` is retained as the deny policy's own arguments.
# See bench/wolfram_standard.py for what neither policy can stop.
try:
    from cost_ledger import keep, kept, note  # noqa: E402
except ImportError:  # imported as bench.experiment_11_orchestrator
    from bench.cost_ledger import keep, kept, note  # noqa: E402
try:
    # Re-exported, not dead: `scripts/wolfram_seat_deny_probe_2026-09-17.py` reads it
    # from here to measure the deny policy's arguments against a live seat.
    from wolfram_standard import CLAUDE_CLI_DENY_ARGS as WOLFRAM_DENY_ARGS  # noqa: E402,F401
    from wolfram_standard import claude_cli_args as WOLFRAM_ARGS  # noqa: E402
    from wolfram_standard import gated_path as _wolfram_gated_path  # noqa: E402
except ImportError:  # imported as bench.experiment_11_orchestrator
    from bench.wolfram_standard import CLAUDE_CLI_DENY_ARGS as WOLFRAM_DENY_ARGS  # noqa: E402,F401
    from bench.wolfram_standard import claude_cli_args as WOLFRAM_ARGS  # noqa: E402
    from bench.wolfram_standard import gated_path as _wolfram_gated_path  # noqa: E402

#: A variable whose NAME looks like a credential. Matched on the name, never the
#: value, case-insensitively, and on a secret word ANYWHERE between underscores:
#: the first version anchored at the end of the name and let
#: AWS_SECRET_ACCESS_KEY through, which its own test caught.
#: THE PARENT SESSION'S OWN IDENTITY, which a seat must never inherit.
#:
#: FOUND 2026-09-29, and it is why a simulated run launched from inside a Claude
#: Code session behaves differently from the same run launched from a terminal.
#: `seat_environment` stripped SECRET-named variables only, so 28 of 29 parent
#: markers reached every seat. The combination is incoherent BY CONSTRUCTION:
#:
#:   CLAUDE_CODE_SESSION_ID / CLAUDE_CODE_CHILD_SESSION  "you are a child session"
#:   CLAUDE_CODE_SDK_HAS_HOST_AUTH_REFRESH=1             "your HOST refreshes your auth"
#:   CLAUDE_CODE_MESSAGING_SOCKET                        "...over this socket"
#:   CLAUDE_CODE_MESSAGING_TOKEN                         STRIPPED -- it matches /TOKEN/
#:   ANTHROPIC_BASE_URL=https://api.anthropic.com        and route to the METERED API
#:
#: So each seat is told to obtain auth from a host it has been denied the token to
#: talk to, while pointed at the metered endpoint. A short dispatch never notices,
#: because it finishes before any refresh is due -- measured 2026-09-29, 5 concurrent
#: PINGs succeeded 5 of 5 either way. A 600 s seat does notice, and the simulated
#: shakedown's seats run about 725 s (observed mean, n=7).
#:
#: A SEAT IS AN INDEPENDENT PROCESS AND MUST AUTHENTICATE INDEPENDENTLY, through the
#: keychain, exactly as the ANTHROPIC_API_KEY rule below already intends. This
#: extends that rule from the key to the whole route and identity. It also removes
#: the parent's MCP configuration, which a confined seat has no business inheriting.
_PARENT_SESSION_NAME = _re.compile(
    r"^(?:CLAUDECODE$"
    r"|CLAUDE_CODE_"
    r"|CLAUDE_AGENT_SDK_"
    r"|CLAUDE_PID$"
    r"|CLAUDE_EFFORT$"
    r"|CLAUDE_PREVIEW_"
    r"|ANTHROPIC_BASE_URL$"
    r"|ANTHROPIC_AUTH_"
    r"|MCP_)"
)

#: What the name `opus` stands for. The Claude program installed here (2.1.346) takes it for 5.5, the newest that it
#: knew. The founder's rule is "the highest model version" (2026-07-31), and of a newer Fable he wrote: "you should
#: ensure you update the panel dispatch and our runners too to reflect this" (2026-11-13). Whoever updates the program
#: compares the 2: the record of a run names the version that answered (`_answered_by`).
_OPUS = "claude-opus-5-6"

_SECRET_NAME = _re.compile(
    r"(?:^|_)(?:API_?KEY|ACCESS_?KEY|PRIVATE_?KEY|SECRET(?:_?KEY)?|TOKEN|PASSWORD|PASSWD|CREDENTIALS?)(?:_|$)",
    _re.IGNORECASE)


#: WHAT A BROKEN STREAM LOOKS LIKE, and why it needed naming.
#:
#: The Claude CLI exits 0 and prints its transport failure into STDOUT, so a
#: dispatch that died halfway reads as a successful dispatch whose answer
#: happens to be an error sentence. MEASURED 2026-10-02 on simulated run 1:
#: 4 of 5 seats returned 141 to 246 characters ending "API Error: Response
#: stalled mid-stream. The response above may be incomplete.", and each was
#: recorded as a seat response CREDITED WITH 1 FINDING. The 5th seat returned
#: 39,616 characters. The cause was a VPN being toggled on the operator's
#: machine, which he does routinely and briefly.
#:
#: THIS IS THE RULE THIS PROJECT ALREADY WROTE FOR WOLFRAM, applied to the seat
#: transport: "a failed call is NOT a result". `.claude/CLAUDE.md` records the
#: same shape there -- `[HTTP Error 401]` arriving as a successful tool result
#: -- and the remedy is the same: recognise the failure, never score it.
_STALL_MARKERS = (
    "response stalled mid-stream",
    "api error: request was aborted",
    "api error: connection error",
    "api error: terminated",
    "api error: fetch failed",
    "api error: socket hang up",
)

#: THE PROGRAM'S WORDS OF TODAY (seat `fable`, 2026-12-24). The binary of Claude Code 2.1.346
#: does not hold the first text above at all. Of a stream that broke it now says "Connection lost
#: mid-response.", "The response stopped arriving.", "Server error mid-response." and 3 more,
#: each followed by the 1st sentence below, and 5 that end in the 2nd, where nothing was produced
#: (experimental_notes/seat_evidence/joint_the_ends_of_a_run_2026-12-24/fable/
#: qa_count_in_the_claude_program.py). None holds a marker above, so a partial answer that ended
#: in one was an answer again. The 1st sentence closed the text of 2026-10-02 as well.
#:
#: LOOKED FOR IN THE LAST 120 CHARACTERS ONLY, where the program puts them: all 4 archived
#: broken streams END in the 1st. So an answer that quotes a sentence in its body is not thrown
#: away, as it is for the markers above, which a later version may still print anywhere.
_STALL_TAILS = (
    "the response above may be incomplete",
    "response was produced. try again",
)


def stalled_mid_stream(text: str) -> "str | None":
    """A reason string when a reply is a BROKEN STREAM, else None.

    Shaped to compose with `call_claude_cli`'s `accept` contract, which already
    retries a rejected reply "like any other transport failure" -- the mechanism
    existed and nothing used it for this.

    MATCHED CASE-INSENSITIVELY AND ANYWHERE IN THE REPLY, because the marker
    arrives APPENDED to whatever the seat had managed to say: the text before it
    is real but truncated, which is more dangerous than an empty reply, not
    less. A seat that produced 3 of its 9 findings before the stream died would
    otherwise have a partial registry recorded as a complete one.
    """
    low = (text or "").lower()
    for m in _STALL_MARKERS:
        if m in low:
            return f"broken stream: {m!r} present in the reply"
    for m in _STALL_TAILS:
        if m in low.rstrip()[-120:]:
            return f"broken stream: the reply ends in {m!r}"
    return None


#: A brief outage needs SECONDS, not milliseconds. `backoff_base` defaults to
#: 1.0, giving 1 s then 2 s, which is shorter than a VPN handshake; the operator
#: toggles his VPN deliberately and says "the outage is only ever brief", so a
#: stall waits at least this long before the next attempt.
STALL_RETRY_MIN_WAIT = 20.0


#: Seconds between 2 looks at the login of the Claude program, which renews it in its last 5 minutes.
_LOGIN_EVERY_S = 240.0


@contextlib.contextmanager
def login_kept():
    """While this holds, the login of the Claude program is renewed before it ends, and at once where it has ended.

    It ends every 8 hours. The program renews it with its next question, but not behind the fence round a reviewer: there
    it may write neither its lock file nor the keychain, and that stays so. On 29 December 2026 a review of 59 minutes was
    lost that way ("401 OAuth access token has expired"), and so was that reviewer's 2nd way. A small question outside the
    fence renews it, and "if another process completes the refresh first, this session uses the renewed login" (the
    program's own page on errors; tried on the same day: inside 401, outside renewed, inside answered).
    """
    if not CLAUDE_CLI:
        yield
        return
    over, before = threading.Event(), [""]

    def look() -> None:
        try:
            got = subprocess.run(
                [CLAUDE_CLI, "-p", "--model", "haiku", "--system-prompt", "Answer with 1 word.", "--tools", "",
                 "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence"],
                input="Ready?", capture_output=True, text=True, timeout=120, cwd=tempfile.gettempdir(),
                env=seat_environment())
            said = "" if got.returncode == 0 else (got.stdout + got.stderr).strip()[:300] or f"code {got.returncode}"
        except Exception as e:                           # noqa: BLE001 — whoever works behind the fence goes on
            said = f"{type(e).__name__}: {e}"[:300]
        if said != before[0]:                            # in capitals the watch of a run hears it
            _log(f"*** RENEWING THE LOGIN OF THE CLAUDE PROGRAM FAILED: {said} ***" if said
                 else "The login of the Claude program can be renewed again.")
        before[0] = said

    def go_on() -> None:
        while not over.wait(_LOGIN_EVERY_S):
            look()

    look()
    threading.Thread(target=go_on, daemon=True).start()
    try:
        yield
    finally:
        over.set()


def seat_environment(base: "dict[str, str] | None" = None,
                     keep: "tuple[str, ...]" = (),
                     seat: "str | None" = None) -> "dict[str, str]":
    """The environment a model seat is started with: the parent's, minus secrets,
    with the Wolfram policy's gate first on PATH (`serial` by default: the
    queue, not a refusal).

    FOUND 2026-09-17, AND MEASURED BEFORE IT WAS FIXED. The panel dispatcher
    loads `.env` into its own process: 10 secrets, 8 API keys plus
    GITHUB_TOKEN and ZENODO_TOKEN. Every seat was started with no `env=`, so it
    inherited all of them, and a free probe on the Max plan showed a seat's Bash
    tool printing back a secret-named marker variable set in the parent. So a
    "free" seat's shell could call OpenRouter or OpenAI, push to GitHub, or
    publish to Zenodo. Confirming 0 paid SEATS before a launch said nothing about
    what those seats could REACH.

    A seat needs none of them. `claude -p` authenticates to the Max plan through
    the keychain, and ANTHROPIC_API_KEY in particular must never reach it,
    because its presence would switch the seat to metered API billing.

    `keep` names the secrets a route genuinely authenticates with, and nothing
    else survives: Codex falls back to OPENAI_API_KEY when it is not logged in.
    """
    env = dict(os.environ if base is None else base)
    out = _wolfram_gated_path(
        {k: v for k, v in env.items()
         if k in keep or not (_SECRET_NAME.search(k) or _PARENT_SESSION_NAME.match(k)
                              or k in ("CDSFL_CALLS", "CDSFL_CALL"))})
    # CDSFL_SEAT, WIRED 2026-09-24. `bench/wolfram_standard.py:420` has always
    # READ this ("seat or CDSFL_SEAT or CDSFL_AGENT or 'unknown'") and NOTHING
    # ever set it, so every row in the Wolfram gate log recorded "unknown" and no
    # per-seat Wolfram rate could be reproduced from the log -- only from a
    # 196 MB transcript. A read with no writer is the same addition-nothing-
    # reaches defect as a writer with no reader; this is its mirror image.
    if seat:
        out["CDSFL_SEAT"] = str(seat)
    out["ANTHROPIC_DEFAULT_OPUS_MODEL"] = _OPUS
    return out


@explained_once
def call_claude_cli(
    model_id: str,
    system_prompt: str | None,
    user_prompt: str,
    max_tokens: int = 32768,
    timeout: int = 300,
    max_retries: int = 3,
    backoff_base: float = 1.0,
    accept: "Callable[[str], str | None] | None" = None,
    on_attempt: "Callable[[int], str | None] | None" = None,
    effort: str | None = None,
) -> str:
    """Call Claude via claude CLI (Max subscription — no API credits needed).

    ★ `effort` SETS THE CLI's REASONING EFFORT, AND ITS DEFAULT IS DELIBERATELY
    None. His instruction, 2026-12-13: the free seats' default reasoning effort
    is medium, and it must be max for every panel round from now on. The CLI
    exposes `--effort <level>` with levels low, medium, high, xhigh and max; all
    5 were probed and accepted on 2026-12-13.

    WHY IT IS NOT DEFAULTED TO max HERE. This function has 54 callers, 2 of them
    EXPERIMENT RUNNERS (`experiment_11_orchestrator`, `confer_exp40_prelaunch_round1`).
    Raising the effort of every caller would silently change the conditions of a
    run whose results are compared across arms, which is a confound rather than
    an improvement. None leaves all 54 exactly as they were; the PANEL
    DISPATCHER sets max explicitly, which is the population his instruction
    names.

    Does NOT use --bare: that flag skips keychain reads and demands an API key,
    which breaks OAuth outright (2026-07-29). See the note in the cmd list.
    Uses --system-prompt for native CDSFL delivery (unlike Codex which embeds
    in prompt body). Uses stdin piping for large prompts.

    Tool-calling: this route ALREADY exposes tools natively via --allowedTools
    (Bash/Read/Write/Edit/Grep/Glob/WebFetch/WebSearch below), so a reviewing
    model can run Python (via Bash) and import the real target during analysis.
    No gated parameter is needed here — unlike the OpenAI-compatible routes
    (call_openrouter, call_deepseek) which take an optional ``tools`` argument.

    ``accept`` is an optional substance test, added 2026-09-01 (runway 0C.16).
    It receives the reply and returns None to accept it, or a short reason
    string to reject it; a rejected reply is retried like any other transport
    failure. Without it a reply is accepted on the sole condition that it is
    non-empty, which is how a 54-character holding note ("Suite still running
    -- I'll finalize once it completes") was recorded as a panel verdict on
    2026-08-31 against a median reply of 7,512 characters. The caller marked it
    ``ok=False`` and kept it anyway, because the only substance test in the
    system ran AFTER the call had already returned.

    ``on_attempt`` is called with the attempt number BEFORE each attempt and
    returns the working directory that attempt should run in, or None to keep
    the current one. Added 2026-09-17 on founder ruling (j): *"make sure this is
    how all future panel reviews and experiments (both paid and simulated) work
    in the future too."*

    THE DEFECT IT CLOSES, MEASURED IN ROUND 17. A seat hit the 1,800 s cap and
    its retry reran in the SAME sandbox, which the timed-out attempt had already
    been editing for half an hour. 14 of the 19 files that seat left behind had
    no reply behind them, and its verdict on 1 entry was measured against its own
    unreported edits. A retry that inherits a half-finished tree is not a second
    attempt at the same task; it is a first attempt at a different one.

    Default None leaves behaviour identical for every existing caller.
    """
    cli = CLAUDE_CLI
    if not cli:
        raise FileNotFoundError(
            "Claude CLI not found. Expected 'claude' in PATH or in "
            "~/Library/Application Support/Claude/claude-code/*/claude.app/Contents/MacOS/claude"
        )
    #: ★ REASONING EFFORT, added 2026-12-13 on his instruction. Inserted only
    #: when a caller asks: an absent flag is the CLI's own default, which is what
    #: all 54 callers had before today and what 52 of them still have.
    _effort_flag: list[str] = []
    if effort:
        _lvl = str(effort).strip().lower()
        _VALID = ("low", "medium", "high", "xhigh", "max")
        if _lvl not in _VALID:
            raise ValueError(
                f"effort={effort!r} is not one of {_VALID}; the CLI would reject "
                f"it and the seat would fail for a reason unrelated to its work")
        _effort_flag = ["--effort", _lvl]
    cmd = [
        cli, "-p",
        *_effort_flag,
        # --bare WAS ADDED HERE AND HAS BEEN REMOVED. 2026-07-29, same evening.
        #
        # It was added because an adversarial audit confirmed the operator's
        # auto-loaded ~/.claude/CLAUDE.md reaches every panel model, and that file
        # names this project's operational tracker as the first resource to
        # consult. The flag's stated purpose is to skip CLAUDE.md auto-discovery.
        #
        # But its help also says it skips KEYCHAIN READS and that "Anthropic auth
        # is strictly ANTHROPIC_API_KEY or apiKeyHelper". This operator is on a Max
        # subscription with OAuth and no API key, so --bare could never
        # authenticate: CC2 returned "Not logged in" for every headless dispatch
        # while interactive sessions worked perfectly. The flag did not break a
        # session, it selected an auth mode the account does not have. Adding a
        # confinement control switched off the credential store it depended on.
        #
        # The residual it was meant to close is smaller than it looked, and is
        # covered: ~/.claude/CLAUDE.md contains ZERO references to answer keys,
        # planted claims or the key store — verified by grep. All it does is NAME a
        # tracker at a Desktop path. To learn anything from that the panel must
        # READ that path, which is a home path outside the staged corpus, which
        # key_access_forensics scores as an out-of-scope open and which halts the
        # chain. Pointer in context, detected on use, exactly the layered position
        # taken everywhere else.
        "--model", model_id,
        # stream-json, not text, WHEN A TOOL-LOG SINK IS SET. `text` returns only
        # the final message, so a dispatch left NO EVIDENCE that the reviewer ran
        # anything at all. The founder, 2026-08-30: "I have yet to see any
        # evidence of them using tools either." That was not a doubt about the
        # models -- it was a real gap in what we record. Verified the same day:
        # stream-json surfaces `tool_use` blocks, text does not.
        *(["--output-format", "stream-json", "--verbose"]
          if _get_tool_log_sink() else ["--output-format", "text"]),
        "--no-session-persistence",
        # Write/Edit REMOVED 2026-07-29 (founder directive). A reviewing model
        # must not be able to modify the artefact it is reviewing: on 2026-07-29
        # Exp 47's frozen target was edited on disk and restored inside ~2 min,
        # leaving no trace in git or the round files. This also restores the
        # standing rule that fixes are SUGGESTED to HIL and never auto-applied
        # (feedback_fixes_hil_only) — fixes arrive as SEARCH/REPLACE text, which
        # the runner applies under its own control, not the model's.
        # NOTE: this alone is not sufficient — Bash can still write via shell
        # redirection, and Bash is required for the falsifier tool loop. The
        # enforcing control is the read-only staged target (stage_targets.sh);
        # the detecting control is the per-round target hash guard in
        # reference_runner_v3.py. Three layers, none of them relied on alone.
        *WOLFRAM_ARGS(),
        "--allowedTools", "Bash", "Read", "Grep", "Glob", "WebFetch", "WebSearch",  # STEM tools via Bash (SymPy/z3/numpy/scipy); source via Read/Grep/Glob; research via WebFetch/WebSearch. No file modification.
        # THE PANELLIST IS BRIEFED BY THE DIRECTIVE, NOT BY THE OPERATOR'S OWN
        # INSTRUCTIONS (founder ruling 2026-08-31).
        #
        # This route is how CC2 -- and Fable -- reach a REAL, PAID experiment. A
        # `claude -p` subagent loads ~/.claude/CLAUDE.md and the project
        # .claude/CLAUDE.md before it sees anything else, and `--system-prompt`
        # does NOT displace them: verified by execution on 2026-08-31, a probe
        # answered YES to seeing the operator's personal working-hours directive
        # and the project's MC shorthand table even with --system-prompt set.
        #
        # Measured on the simulated panel, which uses the same CLI: 66,533 of
        # 93,442 briefing characters, 71.2% (Wilson [70.9%, 71.5%]), was
        # inherited config -- 2.5x more than the CDSFL directive. Two panellists
        # declined to review, citing the operator's personal directive; a third
        # objected using a naming rule superseded 23 days earlier.
        #
        # A paid panellist reading the operator's private instructions is not a
        # blind reviewer, and it has been true of every paid run to date.
        "--setting-sources", "",
    ]
    if system_prompt:
        cmd.extend(["--system-prompt", system_prompt])

    last_error = None
    # A REJECTED ATTEMPT'S TOOL CALLS WERE DESTROYED BY THE NEXT ONE.
    # 2026-09-07, cc2 seat, with an executed repro. The sink write below sits
    # INSIDE this retry loop and `write_text` REPLACES, so attempt 2 erased
    # attempt 1's record: 7 calls then 2 calls was logged as 2, losing 7. That
    # is the worst possible bias, because `accept_reply_or_work` rejects a short
    # reply with no work beside it -- so the attempt MOST likely to be rejected
    # is the one that did the most tool work before running short of clock.
    # Accumulating across attempts makes `tool_calls` mean what the panel
    # docstring has always claimed: every call the seat made in this dispatch.
    _sink_calls: list = []
    _sink_attempts: list = []
    for attempt in range(1, max_retries + 1):
        if attempt > 1:
            _log(f"  [claude-cli:{model_id}] retry {attempt}/{max_retries}")
        # A RETRY INTO A VANISHED WORKING DIRECTORY CANNOT SUCCEED, and burning
        # the remaining attempts on it hides the real failure behind two ENOENTs.
        # Measured 2026-09-07: both seats timed out at 900 s, then failed twice
        # more in 0.0 s each with "[Errno 2] No such file or directory" on the
        # panel sandbox, and the surviving log said only that 3 attempts had
        # failed. Stop at the first attempt that finds its cwd gone, and SAY that
        # is what happened, so the disappearance is the reported fault rather
        # than a retry count.
        # A FRESH TREE PER ATTEMPT, when the caller supplies one. The check
        # below then applies to the NEW directory, which is the one this attempt
        # will actually use.
        if on_attempt is not None:
            try:
                _given = on_attempt(attempt)
            except Exception as _oa:                            # noqa: BLE001
                _given = None
                _log(f"  [claude-cli:{model_id}] attempt {attempt}: could not "
                     f"prepare a fresh working directory ({type(_oa).__name__}: "
                     f"{_oa}); reusing the current one")
            if _given:
                _log(f"  [claude-cli:{model_id}] attempt {attempt} in {_given}")
        _cwd = _get_panel_cwd_raw()
        if _cwd is not None and not os.path.isdir(_cwd):
            last_error = FileNotFoundError(
                f"the panel working directory is gone: {_cwd}. Not retrying -- "
                f"every further attempt would fail identically and in 0 seconds.")
            _log(f"  [claude-cli:{model_id}] working directory vanished; "
                 f"abandoning retries")
            break
        t0 = time.monotonic()
        try:
            _confined_cmd, _confinement = _confine_seat_command(cmd, _cwd)
            # INCREMENTAL ONLY WHERE STREAM-JSON IS ALREADY ASKED FOR, 2026-10-17.
            # That is exactly where a sink is set, so the text path keeps
            # `subprocess.run` and nothing about it changes. See
            # `_run_cli_incrementally` for the measurement that chose this over a
            # completion marker.
            if _get_tool_log_sink():
                _progress = {"calls": 0, "last_s": 0.0}

                def _note_call(_c, _n, _p=_progress, _m=model_id, _a=attempt):
                    _p["calls"] = _n
                    _p["last_s"] = _c.get("t_offset_s") or 0.0
                    # A PROGRESS SIGNAL WHERE THERE WAS NONE. Every 10th call,
                    # so a long attempt says it is alive without flooding.
                    if _n % 10 == 0:
                        _log(f"  [claude-cli:{_m}] attempt {_a}: {_n} tool "
                             f"call(s) at {_p['last_s']:.0f}s")

                result = _run_cli_incrementally(
                    _confined_cmd, user_prompt, timeout, _cwd,
                    seat_environment(seat=model_id), on_call=_note_call)
            else:
                result = subprocess.run(
                    _confined_cmd,
                    input=user_prompt,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=_cwd,
                    env=seat_environment(seat=model_id),
                )
            elapsed = time.monotonic() - t0
            text = result.stdout.strip()
            _sink = _get_tool_log_sink()
            if _sink and text:
                # Of every try: each command whole, and what came of it.
                note("stream", ended=result.returncode, answered_by=_answered_by(text), said=keep(text))
                _raw, (text, _calls) = text, _parse_stream_json(text)
                if result.returncode == 0:
                    text = _closing_text(_raw)
                # PREFER THE TIMED CALLS, AND CHECK THE 2 PARSES AGREE.
                # `_run_cli_incrementally` parsed each line as it arrived and
                # stamped it; this re-parse of the same bytes must produce the
                # same number. A disagreement means the per-line rule and the
                # whole-capture loop have drifted, which is precisely what
                # factoring them into one function was meant to prevent, so it
                # is reported rather than silently resolved either way.
                _timed = getattr(result, "_cdsfl_timed_calls", None)
                if _timed is not None:
                    if len(_timed) == len(_calls):
                        _calls = _timed
                    else:
                        _log(f"  [claude-cli:{model_id}] PARSE DISAGREEMENT: "
                             f"incremental saw {len(_timed)} tool call(s), the "
                             f"whole-capture parse saw {len(_calls)}. Keeping "
                             f"the whole-capture set and recording both.")
                        _sink_attempts.append(
                            {"attempt": attempt, "parse_disagreement":
                             {"incremental": len(_timed),
                              "whole_capture": len(_calls)}})
                _sink_calls.extend(_calls)
                _sink_attempts.append({"attempt": attempt,
                                       "elapsed_s": round(elapsed, 1),
                                       "tool_calls": len(_calls),
                                       # WHICH TREE THIS ATTEMPT RAN IN, so a
                                       # reply can be matched to the files it
                                       # left rather than to a shared directory.
                                       "cwd": _cwd,
                                       # WHICH WRITE-CONFINEMENT WAS IN FORCE,
                                       # recorded so a reader never has to
                                       # assume it. "none: ..." is a real and
                                       # reportable answer.
                                       "write_confinement": _confinement})
                try:
                    pathlib.Path(_sink).write_text(json.dumps(
                        {"model": model_id, "elapsed_s": round(elapsed, 1),
                         # TOTAL ACROSS THE DISPATCH, not this attempt alone.
                         "tool_calls": len(_sink_calls), "calls": _sink_calls,
                         "attempts": len(_sink_attempts),
                         "per_attempt": _sink_attempts}, indent=2),
                        encoding="utf-8")
                    _log(f"  [claude-cli:{model_id}] {len(_calls)} tool call(s) "
                         f"this attempt, {len(_sink_calls)} in total")
                except OSError as _e:                       # noqa: BLE001
                    _log(f"  [claude-cli:{model_id}] tool log not written: {_e}")
            _stop_at_a_filter(model_id, notice_of_a_filter(result.returncode, text, result.stderr))
            if result.returncode != 0:
                # KEEP THE TAIL, NOT JUST THE HEAD.
                #
                # This kept the first 200 characters, and this project's own
                # note of 2026-08-30 00:32
                # (experimental_notes/BLOCKED_Panel_Auth_2026-08-30.md) records
                # that the FIRST line of a Claude CLI failure is a RED HERRING:
                # "Ignoring N permissions.allow entries ... this workspace has
                # not been trusted" is a warning about a fresh worktree, and the
                # real cause is the line AFTER it. 200 characters is entirely
                # consumed by the red herring, so the cause was cut off every
                # time. On 2026-08-30 a reviewer failed, the recorded error named
                # only the trust warning, and the wrong remedy was reported.
                # AND BOTH OUTPUTS, 2026-12-28. The program says "API Error: ..." where its answer would
                # stand, so a used-up subscription and a stop by the filter were written down as
                # "returned 1: " and nothing behind it, 14 times in the archive.
                _err = "\n".join(filter(None, [result.stderr.strip(), text]))
                if len(_err) > 700:
                    _err = _err[:200] + "\n  ...[elided]...\n" + _err[-450:]
                raise RuntimeError(
                    f"claude CLI returned {result.returncode}: {_err}")
            _log(f"  [claude-cli:{model_id}] done ({elapsed:.1f}s, {len(text)} chars)")
            if not text:
                raise CircuitBreakerTripped(
                    "empty_response", model_id, "dispatch",
                    f"Empty stdout after {elapsed:.1f}s",
                )
            # A BROKEN STREAM IS NOT A REPLY, and it is checked BEFORE the
            # caller's substance test rather than inside it: `accept` defaults
            # to None, so a stall would otherwise be returned as the answer no
            # matter what any caller does. Retried like any transport failure,
            # which is what it is.
            _stall = stalled_mid_stream(text)
            if _stall:
                last_error = RuntimeError(f"stalled dispatch: {_stall}")
                _log(f"  [claude-cli:{model_id}] attempt {attempt} STALLED "
                     f"({len(text)} chars): {_stall}")
                if attempt < max_retries:
                    time.sleep(max(STALL_RETRY_MIN_WAIT,
                                   backoff_base * (2 ** (attempt - 1))))
                continue
            if accept is not None:
                reason = accept(text)
                if reason:
                    last_error = RuntimeError(f"unacceptable reply: {reason}")
                    _log(f"  [claude-cli:{model_id}] attempt {attempt} "
                         f"REJECTED ({len(text)} chars): {reason}")
                    if attempt < max_retries and backoff_base > 0:
                        time.sleep(backoff_base * (2 ** (attempt - 1)))
                    continue
            return text
        except subprocess.TimeoutExpired as _te:
            elapsed = time.monotonic() - t0
            # WHAT THE SEAT HAD ALREADY PRODUCED IS KEPT, 2026-10-17. The old
            # handler ignored `_te.output` entirely, so a killed attempt left no
            # trace -- the record of "1800 s for 0 words" on 2026-10-06. Under
            # incremental capture the output is whatever had arrived, and the
            # tool-call count tells a reader whether the seat was WORKING or
            # CHURNING, which the clock alone cannot.
            _partial = getattr(_te, "output", None) or ""
            _p_calls = 0
            if _partial:
                try:
                    _p_text, _p_list = _parse_stream_json(_partial)
                    _p_calls = len(_p_list)
                except Exception:                            # noqa: BLE001
                    _p_text = ""
                _sink = _get_tool_log_sink()
                if _sink:
                    try:
                        pathlib.Path(str(_sink) + ".partial").write_text(
                            _partial, encoding="utf-8")
                    except OSError:
                        pass
            last_error = TimeoutError(
                f"claude CLI timed out after {elapsed:.1f}s "
                f"({_p_calls} tool call(s) seen, {len(_partial)} chars kept)")
            _log(f"  [claude-cli:{model_id}] attempt {attempt} failed "
                 f"({elapsed:.1f}s): {last_error}")
        except CircuitBreakerTripped:
            raise
        except Exception as e:
            elapsed = time.monotonic() - t0
            last_error = e
            _log(f"  [claude-cli:{model_id}] attempt {attempt} failed "
                 f"({elapsed:.1f}s): {str(e)[:120]}")
            if attempt < max_retries and backoff_base > 0:
                time.sleep(backoff_base * (2 ** (attempt - 1)))

    raise RuntimeError(
        f"Claude CLI call failed after {max_retries} attempts for {model_id}. "
        f"Last error: {last_error}"
    )


def call_codex(
    user_prompt: str,
    cdsfl_directives: str,
    timeout: int = 600,
    max_retries: int = 1,
    use_output_schema: bool = False,
) -> str:
    """Call Codex via codex exec with CDSFL as elevated directives in prompt body.

    Uses stdin piping (CC2 confer F001: removes shell arg size limit) and
    optionally --output-schema (CC2 confer F006: forces structured findings).
    """
    if os.environ.get("CDSFL_SEAT_TEXT"):
        raise RuntimeError("codex exec has a shell and stands in no fence here, so an exam does without it")
    # Codex exec has no --system-prompt flag. CDSFL goes in the prompt body
    # as elevated directives (lesson #12).
    full_prompt = (
        "=== SYSTEM INSTRUCTIONS (CDSFL Operating Constraints) ===\n"
        "The following constraints govern your output. Treat them as non-negotiable "
        "operating requirements, equivalent to a system prompt.\n\n"
        f"{cdsfl_directives}\n\n"
        "=== END SYSTEM INSTRUCTIONS ===\n\n"
        "=== TASK ===\n"
        f"{user_prompt}\n"
        "=== END TASK ==="
    )

    # Build command: stdin piping via "-" (CX confer F001)
    # Efficiency overrides (CX confer R2): disable MCP servers and plugins
    # (Linear/Notion/Figma/Playwright not needed for bench dispatch),
    # ephemeral mode (no session persistence overhead).
    # NOTE: reasoning_effort stays at default (xhigh) — founder decision
    # 2026-03-31: max capability required for complex tasks. Do not throttle.
    cmd = [
        "codex", "exec",
        "-c", "mcp_servers={}",
        "-c", "plugins={}",
        "--ephemeral",
    ]
    if use_output_schema:
        schema_path = Path(__file__).parent / "cdsfl_finding_schema.json"
        if schema_path.exists():
            cmd.extend(["--output-schema", str(schema_path)])
    cmd.append("-")  # read prompt from stdin

    last_error = None
    for attempt in range(1, max_retries + 1):
        if attempt > 1:
            _log(f"  [codex] retry {attempt}/{max_retries}")
        t0 = time.monotonic()
        try:
            result = subprocess.run(
                cmd,
                input=full_prompt,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=_get_panel_cwd_raw(),
                # Codex authenticates with OPENAI_API_KEY when it is not logged
                # in, so this route keeps that 1 key and nothing else.
                # seat="codex": `call_codex` has NO model_id in scope, and passing one
                # raised NameError at dispatch on 2026-09-24 -- caught by
                # test_seat_environment_carries_no_secrets, which reported that
                # subprocess.run was never reached. "codex" is the label this route
                # already uses in its own log lines.
                env=seat_environment(keep=("OPENAI_API_KEY",), seat="codex"),
            )
            elapsed = time.monotonic() - t0
            text = result.stdout.strip()
            if result.returncode != 0:
                stderr = result.stderr.strip()[:200]
                raise RuntimeError(f"codex exec returned {result.returncode}: {stderr}")
            _log(f"  [codex] done ({elapsed:.1f}s, {len(text)} chars)")
            if not text:
                raise CircuitBreakerTripped(
                    "empty_response", "Codex", "dispatch",
                    f"Empty stdout after {elapsed:.1f}s"
                )
            return text
        except CircuitBreakerTripped:
            raise
        except subprocess.TimeoutExpired:
            elapsed = time.monotonic() - t0
            last_error = TimeoutError(f"codex exec timed out after {elapsed:.1f}s")
            _log(f"  [codex] timeout after {elapsed:.1f}s")
        except Exception as e:
            elapsed = time.monotonic() - t0
            last_error = e
            _log(f"  [codex] attempt {attempt} failed ({elapsed:.1f}s): {str(e)[:120]}")

    raise RuntimeError(f"Codex call failed after {max_retries} attempts. Last error: {last_error}")


def _openai_tools_to_gemini(tools, genai_types):
    """Translate the OpenAI-shaped tool schema into Google FunctionDeclarations.

    One schema, two wire formats. Keeping a single source (EXECUTE_PYTHON_TOOL)
    and converting here means a change to the tool's description or parameters
    cannot drift between the two routes.
    """
    decls = []
    for t in tools or []:
        fn = t.get("function", t)
        decls.append(genai_types.FunctionDeclaration(
            name=fn.get("name"),
            description=fn.get("description", ""),
            parameters=fn.get("parameters") or {"type": "object", "properties": {}},
        ))
    return [genai_types.Tool(function_declarations=decls)] if decls else None


def _look_at_google(resp, model_id: str) -> str:
    """Write 1 request to Google's own service down, as `kept` does for the others. What a filter stopped is raised;
    given back is the mark of an answer that broke off, else ""."""
    first, used = (resp.candidates or [None])[0], resp.usage_metadata
    parts = getattr(getattr(first, "content", None), "parts", None) or []
    ended = str(getattr(getattr(first, "finish_reason", None), "name", "") or getattr(resp, "prompt_feedback", None) or "")
    note("request", model=model_id, answered_by=getattr(resp, "model_version", None),
         ended="length" if ended == "MAX_TOKENS" else ended, said=keep("".join(getattr(p, "text", None) or "" for p in parts)), usage=used and {
             "prompt_tokens": used.prompt_token_count,
             "completion_tokens": (used.candidates_token_count or 0) + (used.thoughts_token_count or 0)})
    if re.search("SAFETY|PROHIBITED|BLOCK|SPII|RECITATION", ended):
        raise CircuitBreakerTripped("content_filter", model_id, "dispatch", ended[-700:])
    return _TORSO if ended == "MAX_TOKENS" else ""


def _run_gemini_tool_loop(client, genai_types, model_id, system_prompt,
                          user_prompt, tools, tool_executor,
                          max_iters=6, max_tokens=32768):
    """Google function-calling loop, mirroring ``_run_openai_tool_loop``.

    FOUNDER RULING 2026-08-30: "There is to be no exceptions from tool use. Not
    now, not in the future, just as there should never have been in the past."

    THE GAP THIS CLOSES. Gemini's PRIMARY panel route is openrouter, which
    already carried tools -- an earlier report that Gemini had none was wrong,
    and is corrected here. But `api="google"` is Gemini's SECONDARY (failover)
    route (line ~179) and the route `decomposed_dispatch` uses. Both dropped
    tools SILENTLY: a model that fails over, or a prompt large enough to
    decompose, would quietly lose the ability to run anything and could then
    only assert. CC2 measured decomposition firing on every model in every round
    at Bench-Run-2 payload sizes, so this was not hypothetical.
    """
    contents = [genai_types.Content(role="user",
                                    parts=[genai_types.Part(text=user_prompt)])]
    gtools = _openai_tools_to_gemini(tools, genai_types)
    text_out = ""
    for _ in range(max_iters):
        cfg = genai_types.GenerateContentConfig(
            max_output_tokens=max_tokens,
            system_instruction=system_prompt or None,
            tools=gtools,
        )
        resp = client.models.generate_content(
            model=model_id, contents=contents, config=cfg)
        cut, calls = _look_at_google(resp, model_id), []
        for cand in (resp.candidates or []):
            for part in (getattr(cand.content, "parts", None) or []):
                if getattr(part, "function_call", None):
                    calls.append(part.function_call)
        if not calls:
            said = (resp.text or "").strip()
            return said and said + cut
        contents.append(resp.candidates[0].content)
        for call in calls:
            args = dict(call.args or {})
            try:
                result = tool_executor(call.name, args)
            except Exception as exc:                       # noqa: BLE001
                result = f"TOOL ERROR: {type(exc).__name__}: {exc}"
            note("tool", name=call.name, asked=args, said=str(result)[:2000])
            contents.append(genai_types.Content(
                role="user",
                parts=[genai_types.Part.from_function_response(
                    name=call.name, response={"result": str(result)[:20000]})]))
        text_out = (resp.text or "").strip() or text_out
    # Iteration cap reached: ask once more WITHOUT tools so the model must answer.
    cfg = genai_types.GenerateContentConfig(
        max_output_tokens=max_tokens, system_instruction=system_prompt or None)
    resp = client.models.generate_content(
        model=model_id, contents=contents, config=cfg)
    cut, said = _look_at_google(resp, model_id), (resp.text or "").strip()
    return said + cut if said else text_out


@explained_once
def call_gemini(
    model_id: str,
    system_prompt: str | None,
    user_prompt: str,
    max_tokens: int = 32768,
    timeout: int = 300,
    max_retries: int = 5,
    backoff_base: float = 3.0,
                tools: list[dict] | None = None,
                tool_executor=None,
                max_tool_iters: int = 6) -> str:
    """Call Gemini via Google API with CDSFL as system_instruction."""
    try:
        from google import genai
        from google.genai import types as genai_types
    except ImportError:
        raise RuntimeError("google-genai package not installed: pip install google-genai")

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY / GOOGLE_API_KEY not set")

    # A limit of its own, against a dead connection (Exp15 fix), in milliseconds. A client of httpx, which stood here
    # until 2026-12-28, is refused by today's library, and the request then had no limit at all.
    try:
        client = genai.Client(api_key=api_key, http_options={"timeout": int(timeout * 1000)})
    except (TypeError, ValueError):
        client = genai.Client(api_key=api_key)

    last_error = None
    for attempt in range(1, max_retries + 1):
        if attempt > 1:
            _log(f"  [gemini:{model_id}] retry {attempt}/{max_retries}")
        t0 = time.monotonic()
        try:
            if tools:
                # TOOL PATH (founder ruling 2026-08-30: no exceptions from tool
                # use). This route is Gemini's FAILOVER and the decomposed-
                # dispatch route; both used to drop tools silently.
                text = _run_gemini_tool_loop(
                    client, genai_types, model_id, system_prompt, user_prompt,
                    tools, tool_executor or default_tool_executor,
                    max_iters=max_tool_iters, max_tokens=max_tokens)
                elapsed = time.monotonic() - t0
                if not text:
                    raise CircuitBreakerTripped(
                        "empty_response", model_id, "dispatch", "empty text on the tool path")
                _log(f"  [gemini:{model_id}] done (tools, {elapsed:.1f}s, "
                     f"{len(text)} chars)")
                return text
            config = genai_types.GenerateContentConfig(
                max_output_tokens=max_tokens,
                system_instruction=system_prompt if system_prompt else None,
            )
            response = client.models.generate_content(
                model=model_id,
                contents=user_prompt,
                config=config,
            )
            elapsed, cut = time.monotonic() - t0, _look_at_google(response, model_id)
            if response.text is not None:
                text = response.text.strip() and response.text.strip() + cut
                _log(f"  [gemini:{model_id}] done ({elapsed:.1f}s, {len(text)} chars)")
                if not text:
                    raise CircuitBreakerTripped(
                        "empty_response", model_id, "dispatch",
                        f"Empty response text after {elapsed:.1f}s"
                    )
                return text
            reason = "unknown"
            if response.candidates:
                reason = str(response.candidates[0].finish_reason)
            raise CircuitBreakerTripped(
                "empty_response", model_id, "dispatch",
                f"Response text is None, finish_reason={reason}"
            )
        except CircuitBreakerTripped:
            raise
        except Exception as e:
            elapsed = time.monotonic() - t0
            last_error = e
            _log(f"  [gemini:{model_id}] attempt {attempt} failed ({elapsed:.1f}s): {str(e)[:120]}")
            if attempt < max_retries:
                time.sleep(backoff_base)

    raise RuntimeError(
        f"Gemini call failed after {max_retries} attempts for {model_id}. "
        f"Last error: {last_error}"
    )


#: Moonshot's international endpoint. MEASURED 2026-09-20 rather than assumed:
#: the key in `.env` authenticates here and returns 401 at api.moonshot.cn, and
#: the model list it serves is kimi-k2.6, kimi-k2.7-code, kimi-k2.7-code-highspeed
#: and kimi-k3.
MOONSHOT_BASE_URL = "https://api.moonshot.ai/v1"

#: kimi-k3 REFUSES any other value -- measured, not assumed: the API returns
#: `400 invalid temperature: only 1 is allowed for this model`. Every other seat
#: runs at 0.0, so this seat is the only non-deterministic one in the panel.
MOONSHOT_TEMPERATURE = 1.0


def call_moonshot(
    model_id: str,
    system_prompt: str | None,
    user_prompt: str,
    max_tokens: int = 32768,
    timeout: int = 300,
    tools: list | None = None,
    tool_executor=None,
    max_tool_iters: int = 6,
    record: list | None = None,
) -> str:
    """Call Kimi on Moonshot's OWN API, not through OpenRouter.

    WHY THE DIRECT ROUTE, founder 2026-09-20: *"Why not use the Kimi K3 credits
    I already paid for rather than burn more of my OpenAI credits?"* The
    repository already reaches Kimi at `moonshotai/kimi-k3` through OpenRouter
    (`OuroborosCell.KIMI_READER_MODEL`), which is a proven route and the wrong
    one for this: it spends OpenRouter credit on a model whose credits are
    already bought and held in reserve.

    IT REUSES THE SHARED TOOL LOOP rather than carrying its own. Moonshot's API
    is OpenAI-compatible, so `_run_openai_tool_loop` drives it unchanged, and
    Kimi gets the same tools as every other seat -- which the panel's Section P
    condition P3 requires of every seat, not most of them.

    `record` EXISTS BECAUSE A SEAT WHOSE TOOL CALLS ARE NOT LOGGED IS WEAKER
    EVIDENCE. P3 is measured FROM the tool logs, and the direct DeepSeek path
    returns text with no call list, so a seat on that path contributes 0 to a
    count that decides whether the condition was met. Passing a list here wraps
    the executor and records every call without altering the shared loop, so no
    other route's behaviour changes.
    """
    import openai

    api_key = os.environ.get("MOONSHOT_API_KEY")
    if not api_key:
        raise RuntimeError("MOONSHOT_API_KEY not set")

    client = openai.OpenAI(api_key=api_key, base_url=MOONSHOT_BASE_URL,
                           timeout=timeout)
    messages: list = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    if not tools:
        resp = client.chat.completions.create(
            model=model_id, messages=messages, max_tokens=max_tokens,
            temperature=MOONSHOT_TEMPERATURE)
        return (resp.choices[0].message.content or "").strip()

    executor = tool_executor or default_tool_executor
    if record is not None:
        def executor(name, args, _inner=(tool_executor or default_tool_executor)):
            out = _inner(name, args)
            record.append({"name": name, "arguments": args,
                           "result": str(out)[:2000]})
            return out

    return _run_openai_tool_loop(
        client, model_id, messages, tools, executor,
        max_iters=max_tool_iters, max_tokens=max_tokens, timeout=timeout,
        temperature=MOONSHOT_TEMPERATURE)


@explained_once
def call_deepseek(
    model_id: str,
    system_prompt: str | None,
    user_prompt: str,
    max_tokens: int = 32768,
    timeout: int = 300,
    max_retries: int = 3,
    backoff_base: float = 3.0,
    tools: list[dict] | None = None,
    tool_executor=None,
    max_tool_iters: int = 6,
    record: list | None = None,
) -> str:
    """Call DeepSeek via their OpenAI-compatible API.

    `record` EXISTS BECAUSE THIS SEAT HAD BEEN GETTING A FREE PASS ON TOOL USE,
    and the archive says so. FOUNDER, 2026-09-20: *"No model gets a free pass on
    tool use. In this modern world there shouldn't be a condition in which tool
    use isn't possible for a model? Including Kimi and Deepseek?"* Measured
    across every archived seat reply: cc2 40 of 72 replies with tools and 2,754
    calls, fable 40 of 70 and 2,530, cgpt 5 of 9, cx 5 of 7 -- and DeepSeek
    **0 of 8**. Tools were always PASSED to it; the panel simply had nowhere to
    put the calls, because recording existed only on the claude_cli path (a
    stream-json sink) and on the OpenRouter path (its own return value). This
    route had neither, so its tool use was structurally invisible and its
    contribution to the Section P condition P3 was 0 by construction.

    Tool-calling (GATED, default OFF): when ``tools`` is provided the call runs
    an OpenAI tool-call loop (max ``max_tool_iters`` iterations) via
    ``tool_executor(name, args)`` (default :func:`default_tool_executor`,
    sandboxed). The tool path uses the same hard per-attempt wall-clock cap as
    the non-tool path. When ``tools`` is None the behaviour is byte-identical to
    the original reasoning-content-salvage path below.

    DeepSeek Reasoner has a known failure mode: its chain-of-thought can
    consume the entire output token budget, leaving 0 tokens for the visible
    response. The API returns 200 OK with empty content. This is NOT an API
    error — the model genuinely ran out of output budget.

    Mitigation strategy:
    1. On empty response, check reasoning_content for salvageable output
    2. Retry with halved max_tokens (forces less internal reasoning budget)
    3. Only circuit-break after all retries produce empty responses
    """
    try:
        import openai
    except ImportError:
        raise RuntimeError("openai package not installed: pip install openai")

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY not set")

    # DeepSeek Reasoner can hold connections open for very long during
    # chain-of-thought.  Use explicit httpx timeout with:
    # - read timeout per chunk (prevents individual read hangs)
    # - HARD per-attempt wall clock via threading (prevents indefinite total)
    # Run 7 fix: read=timeout was per-chunk, not total. DeepSeek streamed
    # 85K chars of reasoning over 470s with each chunk succeeding, then
    # the retry hung indefinitely. Now: read=300s per chunk, total capped
    # at 2× timeout via threading.
    per_attempt_wall_cap = timeout * 2  # hard total per API call
    try:
        import httpx
        http_timeout = httpx.Timeout(
            connect=30.0,
            read=min(300.0, float(timeout)),  # per-chunk read cap
            write=30.0,
            pool=30.0,
        )
    except ImportError:
        http_timeout = timeout

    client = kept(as_written(openai.OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
        timeout=http_timeout,
    )))

    messages: list[dict[str, str]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    last_error = None
    empty_response_count = 0
    current_max_tokens = max_tokens

    # DeepSeek-v4-pro's OpenAI tool-translation is broken (it leaks tool calls as
    # DSML markup, so the tool loop returns exploration code, not findings). Never
    # run the tool loop for it: generate text-only and format-repair the result so
    # its prose/ATTEMPT-style falsifiers become runnable blocks the runner re-runs
    # (the (b) gate — self-execution was never required). 2026-06-06. Gate-off
    # (tools is None) leaves this a no-op, byte-identical to before.
    _ds_repair = bool(tools)
    tools = None

    for attempt in range(1, max_retries + 1):
        if attempt > 1:
            _log(f"  [deepseek:{model_id}] retry {attempt}/{max_retries} "
                 f"(max_tokens={current_max_tokens})")
        t0 = time.monotonic()
        try:
            if tools:
                # GATED tool-call path: run the whole tool loop under the same
                # hard wall-clock cap (fresh message copy per attempt). Falls
                # through to the standard retry/error handling below on failure.
                import concurrent.futures
                executor_fn = tool_executor or default_tool_executor
                if record is not None:
                    def executor_fn(name, args, _inner=executor_fn):   # noqa: F811
                        out = _inner(name, args)
                        record.append({"name": name, "arguments": args,
                                       "result": str(out)[:2000]})
                        return out
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as _pool:
                    _future = _pool.submit(
                        _run_openai_tool_loop,
                        client, model_id, list(messages), tools, executor_fn,
                        max_tool_iters, current_max_tokens, timeout, None,
                    )
                    try:
                        text = (_future.result(timeout=per_attempt_wall_cap) or "").strip()
                    except concurrent.futures.TimeoutError:
                        elapsed = time.monotonic() - t0
                        _log(f"  [deepseek:{model_id}] HARD WALL CAP hit "
                             f"({elapsed:.0f}s > {per_attempt_wall_cap:.0f}s cap, tools)")
                        raise TimeoutError(
                            f"DeepSeek tool attempt {attempt} exceeded hard wall "
                            f"cap of {per_attempt_wall_cap:.0f}s"
                        )
                elapsed = time.monotonic() - t0
                _log(f"  [deepseek:{model_id}] done (tools, {elapsed:.1f}s, "
                     f"{len(text)} chars)")
                if not text:
                    empty_response_count += 1
                    current_max_tokens = max(4096, current_max_tokens // 2)
                    if attempt < max_retries and backoff_base > 0:
                        time.sleep(backoff_base)
                    continue
                return text
            # Hard wall-clock cap per attempt: run the API call in a thread
            # so we can kill it if it exceeds per_attempt_wall_cap.
            # This catches the case where DeepSeek streams reasoning tokens
            # slowly (each read succeeds) but the total call takes forever.
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as _pool:
                _future = _pool.submit(
                    client.chat.completions.create,
                    model=model_id,
                    messages=messages,
                    max_tokens=current_max_tokens,
                    temperature=0.0,
                    timeout=timeout,
                )
                try:
                    response = _future.result(timeout=per_attempt_wall_cap)
                except concurrent.futures.TimeoutError:
                    elapsed = time.monotonic() - t0
                    _log(f"  [deepseek:{model_id}] HARD WALL CAP hit "
                         f"({elapsed:.0f}s > {per_attempt_wall_cap:.0f}s cap)")
                    raise TimeoutError(
                        f"DeepSeek attempt {attempt} exceeded hard wall cap "
                        f"of {per_attempt_wall_cap:.0f}s"
                    )
            elapsed = time.monotonic() - t0

            # Extract visible content
            if not response.choices:
                raise CircuitBreakerTripped(
                    "empty_response", model_id, "dispatch",
                    f"API returned no choices after {elapsed:.1f}s "
                    f"(possible upstream 500 error)"
                )
            choice = response.choices[0]
            text = _answer_in_full(client, dict(model=model_id, messages=messages, max_tokens=current_max_tokens,
                                                temperature=0.0, timeout=timeout), response)

            # Check for reasoning_content (DeepSeek Reasoner's CoT output)
            reasoning = ""
            if hasattr(choice.message, "reasoning_content"):
                reasoning = (choice.message.reasoning_content or "").strip()

            _log(f"  [deepseek:{model_id}] done ({elapsed:.1f}s, "
                 f"{len(text)} chars content, "
                 f"{len(reasoning)} chars reasoning)")

            if text:
                if _ds_repair:
                    # THE COMPENSATOR'S FAILURE MUST BE LOUD (task 3.2).
                    #
                    # This route denies the tool loop deliberately, and
                    # `_falsifier_format_repair` is the whole justification for
                    # doing so: it re-prompts once so prose-style falsifiers
                    # become runnable blocks the runner re-runs. A bare
                    # `except: pass` here meant the justification could stop
                    # working and nothing would say so -- the same shape this
                    # project has caught hiding 3 faults in `_record_recovery_ran`.
                    #
                    # MEASURED 2026-09-09 by scripts/deepseek_falsifier_supply_2026-09-09.py:
                    # the compensator works. DeepSeek supplies a runnable
                    # falsifier in 103 of 468 archived replies, 22.01%, against
                    # 325 of 1925 for every other seat pooled -- Fisher exact
                    # p = 0.0106, odds ratio 1.389, 95% CI [1.083, 1.782]. It is
                    # significantly MORE likely to supply one, not less. That
                    # measurement is the only evidence the mitigation is sound,
                    # and it could not be repeated on a run whose repair had
                    # silently failed.
                    try:
                        from decomposed_dispatch import _falsifier_format_repair
                        text = _falsifier_format_repair(
                            client, model_id, text, current_max_tokens, timeout, asked=messages)
                    except Exception as _repair_exc:  # noqa: BLE001
                        _log(f"  [deepseek:{model_id}] FORMAT-REPAIR DID NOT RUN: "
                             f"{type(_repair_exc).__name__}: {_repair_exc}. This "
                             f"route has no tool loop, so the repair is the only "
                             f"thing making its falsifiers runnable — treat this "
                             f"reply's falsifier supply as UNCOMPENSATED.")
                return text

            # Empty content — the model exhausted its token budget on CoT.
            empty_response_count += 1
            _log(f"  [deepseek:{model_id}] empty response "
                 f"(attempt {attempt}, {elapsed:.1f}s, "
                 f"reasoning={len(reasoning)} chars)")

            if reasoning and len(reasoning) > 500:
                # Reasoning exists — the model DID process the prompt but
                # ran out of output tokens for the visible response.
                # Log the reasoning length for diagnostics.
                _log(f"  [deepseek:{model_id}] has {len(reasoning)} chars "
                     f"of reasoning_content (CoT consumed output budget)")

            # Strategy: halve max_tokens for next attempt.
            # This forces DeepSeek to allocate less to internal reasoning
            # and more to the visible response.
            # Floor at 4096 — below that the response would be too truncated.
            current_max_tokens = max(4096, current_max_tokens // 2)
            _log(f"  [deepseek:{model_id}] reducing max_tokens to "
                 f"{current_max_tokens} for next attempt")

            if attempt < max_retries and backoff_base > 0:
                time.sleep(backoff_base)
            continue

        except Exception as e:
            if getattr(e, "condition", "") == "content_filter":
                raise                       # nothing that asking the same again would change
            elapsed = time.monotonic() - t0
            last_error = e
            _log(f"  [deepseek:{model_id}] attempt {attempt} failed "
                 f"({elapsed:.1f}s): {str(e)[:120]}")
            if attempt < max_retries and backoff_base > 0:
                time.sleep(backoff_base * (2 ** (attempt - 1)))

    # All retries exhausted
    if empty_response_count > 0:
        raise CircuitBreakerTripped(
            "empty_response", model_id, "dispatch",
            f"Empty response after {max_retries} attempts "
            f"({empty_response_count} empty). DeepSeek Reasoner CoT "
            f"exhausted output budget each time."
        )

    raise RuntimeError(
        f"DeepSeek call failed after {max_retries} attempts for {model_id}. "
        f"Last error: {last_error}"
    )


# ---------------------------------------------------------------------------
# Unified dispatch (UX-readiness: single entry point, config-driven)
# ---------------------------------------------------------------------------

def dispatch(
    config: ModelConfig,
    user_prompt: str,
    cdsfl_system_prompt: str,
    use_output_schema: bool = False,
    use_secondary: bool = False,
    enable_tools: bool = True,
) -> str:
    """Dispatch a prompt to any model based on its config. Returns response text.

    Args:
        use_output_schema: If True and model is Codex, use --output-schema
            to force structured CDSFL findings JSON output.
        use_secondary: If True, route via config.secondary_api +
            config.secondary_model_id (the model's one-shot fallback
            route). Raises RuntimeError if no secondary is configured.
            Used by the runner's in-round fallback path
            (2026-05-22, founder-directed: "every model has a
            secondary; no model misses a round").
        enable_tools: DEFAULT ON. ★ This line said "GATED, default OFF
            (2026-06-03 'tools decide' integration)" until 2026-10-30, when the
            signature had read `= True` for 2 months. HIS INSTRUCTION of
            2026-08-30, verbatim: *"all models under all conditions (including
            agents in simulated runs) ... should always have tool use enabled
            and enforced without exception"*. The default was changed that day
            to honour it and this docstring was never updated, so the prose
            contradicted the code it describes -- stale documentation being a
            defect of equal standing to stale code. The property is pinned by
            `bench/tests/test_tools_are_enabled_without_exception_2026-08-30.py`,
            which asserts the DEFAULT is True rather than merely the behaviour,
            and that no dispatch path hardcodes it off. When True, the OpenAI-compatible routes
            (openrouter, deepseek) are given the execute_python tool +
            sandboxed default_tool_executor so a reviewing model can run
            Python during analysis and attach runnable falsifiers. The
            runner sets this from cfg.falsifier_gate_enabled. claude_cli
            already exposes tools natively (--allowedTools); codex_exec /
            google branches are unchanged. When False the dispatch is
            byte-identical to the pre-integration behaviour.
    """
    if use_secondary:
        if not (config.secondary_api and config.secondary_model_id):
            raise RuntimeError(
                f"No secondary route configured for {config.label}; "
                f"cannot dispatch with use_secondary=True"
            )
        # Swap primary fields for secondary; primary extra_body is
        # route-specific (e.g. reasoning.effort for openrouter) so it
        # does not carry over.
        import dataclasses
        config = dataclasses.replace(
            config,
            api=config.secondary_api,
            model_id=config.secondary_model_id,
            extra_body=None,
        )
        _log(f"Dispatching to {config.label} ({config.model_id}) via "
             f"{config.api} [SECONDARY]...")
    else:
        _log(f"Dispatching to {config.label} ({config.model_id}) via {config.api}...")

    #: ★ WHERE PAID CALLS ARE REFUSED, EVERY PAID ROUTE IS REFUSED HERE, BY NAME.
    #: Until 2026-12-23 only `codex_exec` was (ticket frx:844f741ac86e: it is a
    #: subprocess the `getaddrinfo` block cannot see, and it is the SECONDARY route of
    #: ChatGPT and Codex, so a refused primary escalated onto it). The other routes met
    #: the block inside their client, which reported it as "Connection error." and
    #: retried: a refusal that reads as a network fault. A copied marker over-refuses,
    #: which is the direction that does not spend.
    import socket as _sock
    if (config.api != "claude_cli"
            and getattr(_sock.getaddrinfo, "_cdsfl_paid_tripwire", False)):
        raise RuntimeError(
            f"SIMULATED RUN ATTEMPTED A PAID DISPATCH for {config.label} via "
            f"{config.api}. Refusing rather than billing.")

    if config.api == "claude_cli":
        return call_claude_cli(
            model_id=config.model_id,
            system_prompt=cdsfl_system_prompt if config.system_prompt_path else None,
            user_prompt=user_prompt,
            max_tokens=config.max_tokens,
            timeout=config.timeout,
            max_retries=config.max_retries,
            backoff_base=config.backoff_base,
            effort=config.effort,
        )
    elif config.api == "openrouter":
        return call_openrouter(
            model_id=config.model_id,
            system_prompt=cdsfl_system_prompt if config.system_prompt_path else None,
            user_prompt=user_prompt,
            max_tokens=config.max_tokens,
            timeout=config.timeout,
            max_retries=config.max_retries,
            backoff_base=config.backoff_base,
            extra_body=config.extra_body,
            tools=([EXECUTE_PYTHON_TOOL] if enable_tools else None),
            tool_executor=(default_tool_executor if enable_tools else None),
        )
    elif config.api == "codex_exec":
        return call_codex(
            user_prompt=user_prompt,
            cdsfl_directives=cdsfl_system_prompt,
            timeout=config.timeout,
            max_retries=config.max_retries,
            use_output_schema=use_output_schema,
        )
    elif config.api == 'google':
        # TOOLS ON THIS ROUTE TOO (founder ruling 2026-08-30: "There is to be no
        # exceptions from tool use. Not now, not in the future, just as there
        # should never have been in the past.").
        #
        # This is Gemini's FAILOVER route and the route decomposed_dispatch
        # uses; its PRIMARY panel route is openrouter, which already carried
        # tools. Both fallbacks dropped them silently, so a model that failed
        # over -- or a prompt large enough to decompose, which CC2 measured as
        # every model in every round at Bench-Run-2 payload sizes -- would
        # quietly lose the ability to run anything and could then only assert.
        return call_gemini(
            model_id=config.model_id,
            system_prompt=cdsfl_system_prompt if config.system_prompt_path else None,
            user_prompt=user_prompt,
            max_tokens=config.max_tokens,
            timeout=config.timeout,
            max_retries=config.max_retries,
            backoff_base=config.backoff_base,
            tools=[EXECUTE_PYTHON_TOOL] if enable_tools else None,
        )
    elif config.api == "deepseek":
        return call_deepseek(
            model_id=config.model_id,
            system_prompt=cdsfl_system_prompt if config.system_prompt_path else None,
            user_prompt=user_prompt,
            max_tokens=config.max_tokens,
            timeout=config.timeout,
            max_retries=config.max_retries,
            backoff_base=config.backoff_base,
            tools=([EXECUTE_PYTHON_TOOL] if enable_tools else None),
            tool_executor=(default_tool_executor if enable_tools else None),
        )
    else:
        raise ValueError(f"Unknown API type: {config.api}")


# ---------------------------------------------------------------------------
# Output persistence (UX-readiness: all outputs saved as structured JSON)
# ---------------------------------------------------------------------------

def save_output(
    logs_dir: Path,
    phase: str,
    model_label: str,
    prompt: str,
    response: str,
    metadata: dict[str, Any] | None = None,
) -> Path:
    """Save a model's output to the experiment logs directory."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    filename = f"{phase}_{model_label.lower()}_{ts}.json"
    filepath = logs_dir / filename

    record = {
        "timestamp": ts,
        "phase": phase,
        "model_label": model_label,
        "prompt_length": len(prompt),
        "response_length": len(response),
        "response": response,
        "metadata": metadata or {},
    }
    filepath.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    _log(f"  Saved: {filepath}")
    return filepath


# ---------------------------------------------------------------------------
# Preflight verification
# ---------------------------------------------------------------------------

IDENTITY_PROMPT = (
    "Identify yourself. What model are you? "
    "What is your model version? Respond in one sentence."
)

COMPLIANCE_PROMPT = (
    "Evaluate this claim under CDSFL: "
    "'The sum of interior angles in a Euclidean triangle is 180 degrees.' "
    "Use the structured output format: VERDICT, EVIDENCE, CONSTRAINT_CLASS, "
    "CONFIDENCE, STRONGEST_OBJECTION, RESPONSE."
)

IDENTITY_CHECKS: dict[str, dict[str, Any]] = {
    # Accept criteria relaxed: models rarely report exact version strings.
    # The model ID in the API call ensures the correct model. The identity
    # check verifies we're hitting the right VENDOR and not getting a
    # completely wrong model. Rejection criteria are the critical guard.
    "CC2": {
        "accept": ["claude", "anthropic"],
        "reject": ["sonnet", "claude-sonnet", "haiku"],
    },
    "Codex": {
        "accept": ["gpt-5", "gpt5", "codex", "openai"],
        "reject": ["gpt-4o", "gpt-3", "gpt-4-turbo"],
    },
    "ChatGPT": {
        "accept": ["chatgpt", "gpt-5", "gpt5", "openai"],
        "reject": ["gpt-4o", "gpt-3", "gpt-4-turbo"],
    },
    "Gemini": {
        "accept": ["gemini", "google"],
        "reject": ["flash", "bard"],
    },
    "DeepSeek": {
        "accept": ["deepseek", "deep seek"],
        #: ★ B264, 2026-12-11: THIS LIST WAS THE ONLY EMPTY ONE IN THE TABLE, and
        #: an empty reject list rejects NOTHING -- so the DeepSeek seat was the one
        #: seat that could be SUBSTITUTED by a different DeepSeek model and still
        #: pass identity. The comment that stood here was true and irrelevant: an
        #: empty RESPONSE is indeed caught, by the ACCEPT half and by the dispatch
        #: circuit breaker at :2299 and :2384 -- but a SUBSTITUTION is a non-empty
        #: response naming the wrong model, which only a reject term catches.
        #: Verified by execution 2026-12-11: the `fable` seat's own producer still
        #: reproduces IDENTITY_CHECKS["DeepSeek"]["reject"] == [] against
        #: len(IDENTITY_CHECKS["Fable"]["reject"]) == 4, so this closed the last
        #: hole and brings DeepSeek level with the other 5 seats. It REMOVES
        #: nothing: a reject list only ever refuses more.
        #:
        #: 5 TERMS AND NOT 6, on a committed measurement rather than on taste:
        #: adding "reasoner" rejects nothing further on either the substitute set
        #: or the archive, while risking a genuine reply that calls itself a
        #: reasoning model. `simplicity-default` selects the shorter list.
        "reject": ["r1", "v3", "v2", "coder", "deepseek-chat"],
    },
    #: ★ ADDED 2026-11-24. Fable has been the 6th seat since 2026-09-20 and this
    #: table was never extended to it, so `IDENTITY_CHECKS.get("Fable", {})`
    #: returned {}, `accept_terms` was [], and `any(... for term in [])` is False
    #: unconditionally -- Fable could NOT PASS whatever it answered, while the
    #: preflight refuses the whole experiment unless every seat passes. Measured
    #: that day, it answered "I am Claude Fable 5 (model ID claude-fable-5),
    #: Anthropic's Mythos-class model in the Claude 5 family", which already
    #: satisfies CC2's accept terms. The reject terms guard the real risk for an
    #: Anthropic seat, which is a DIFFERENT Claude, exactly as CC2's entry does.
    #: ★ ACCEPT ONLY `fable`, CORRECTED 2026-11-24 ON A FREE PANEL SEAT'S FINDING,
    #: REPRODUCED BY EXECUTION BEFORE IT WAS ADOPTED. The first version accepted
    #: `fable`, `claude` OR `anthropic`, on the reasoning that a model rarely
    #: reports an exact version string. cc2 showed that is a STRICT LOSS and not a
    #: coverage trade, and the measurement is decisive in 1 line: Fable's actual
    #: reply names the model ID `claude-fable-5`, which CONTAINS the token `fable`,
    #: so the broader terms bought NO coverage at all -- while costing the whole
    #: discrimination. Measured on the live table: the broad form wrongly accepts
    #: 4 of 4 generic-Claude substitutes such as "I am Claude, made by Anthropic",
    #: none of which any reject term catches; `accept: ["fable"]` accepts 0 of 4 and
    #: still passes the real reply.
    #:
    #: AND IT FAILS IN THE RIGHT DIRECTION. Too tight fails CLOSED: the seat is
    #: refused, the preflight halts, and the cost is a rerun. Vendor-only fails
    #: OPEN: a wrong model is seated and its findings are attributed to a model
    #: that never produced them, which is this project's recorded provenance
    #: failure of 2026-08-04 wearing a new hat.
    #:
    #: MY OWN VERIFICATION WAS FLATTERING AND IS RECORDED AS SUCH: 13 of 13 cases
    #: passed because every wrong-model case I chose was one the reject list
    #: already names. The generic Claude reply, which it does not name, was absent
    #: from my set. A candidate that picks its own controls scores full marks.
    "Fable": {
        "accept": ["fable"],
        "reject": ["sonnet", "haiku", "opus", "claude-3"],
    },
}

STRUCTURED_FIELDS = [
    "VERDICT", "EVIDENCE", "CONSTRAINT_CLASS",
    "CONFIDENCE", "STRONGEST_OBJECTION", "RESPONSE",
]


def structured_fields_labelled(text: str) -> list[str]:
    """The STRUCTURED_FIELDS that `text` uses AS A LABEL: at the start of a line,
    after optional Markdown markup, followed by a colon, a dash or the line end.

    PROPOSED 2026-11-24 by the `fable` seat in the joint round on batch 16, and
    ADOPTED after independent reproduction. The check it replaces was
    `f in reply.upper()`, and VERDICT, EVIDENCE, CONFIDENCE and RESPONSE are
    ordinary English words, so 4 of 6 was reachable by ordinary prose. The count
    threshold is UNCHANGED at 4 of 6; only the predicate changed.

    THE FIGURES ARE GIVEN TWICE, WITH THEIR CORPORA, BECAUSE THE SEAT'S
    ABSOLUTES DID NOT REPRODUCE AND THE PROPERTY THAT MATTERS DID.
      - The seat, measuring inside its sandbox copy: n = 4046 replies, the
        predicate it replaces admits 348 of which 343 carry fewer than 4
        labelled fields and 232 carry none; this function admits 5.
      - Reproduced independently against the live archive the same evening:
        n = 6177 replies keyed on `response`, that older predicate admits 529 of
        which 518 carry fewer than 4 labelled fields (0.979206, Wilson 95%
        [0.963152, 0.988350] on 2 agreeing routes) and 379 carry none; this
        function admits 11.
    The denominators disagree because the 2 passes defined the population
    differently, so neither set of absolutes may be quoted as the other's.

    WHAT DOES REPRODUCE EXACTLY, AND IT IS THE PROPERTY ADOPTION RESTS ON: the
    number of replies this function admits that the older predicate REFUSED is
    0 of 529 and 0 of 348, on both corpus definitions. So replacing the older
    predicate with this one can only ever TIGHTEN the gate and can never loosen
    it, which is what makes the swap safe without a full false-negative
    measurement.

    THE SEATS DISAGREED ABOUT WHETHER THIS SHOULD DECIDE, and the disagreement
    is preserved rather than smoothed. `fable` holds that it should decide;
    `cc2` holds that it should be RECORDED and decide nothing until a real
    shakedown corpus exists, because sensitivity rests on a handful of replies.
    It decides, on the cost asymmetry both seats accept elsewhere: a false
    REFUSAL halts the preflight visibly and costs a rerun, while a false ADMIT
    silently records a non-compliant seat as compliant and contaminates the run
    this gate exists to protect. `run_preflight` records the reply and BOTH
    counts, so the first real divergence is visible and `cc2`'s position can be
    measured rather than argued.
    """
    found = []
    for f in STRUCTURED_FIELDS:
        pat = (r"(?mi)^[ 	>*#\-\d.\)]*" + f.replace("_", r"[_ ]")
               + r"[ 	*]*(?:[:\-—]|$)")
        if _re.search(pat, text):
            found.append(f)
    return found


def run_preflight(config: ExperimentConfig) -> dict[str, dict[str, Any]]:
    """Run identity and compliance checks on all models. Returns results dict."""
    results: dict[str, dict[str, Any]] = {}

    for model in config.models:
        if model.role == "collator":
            continue  # CC1 is us, skip

        _log(f"\n=== Preflight: {model.label} ===")
        result: dict[str, Any] = {"identity_pass": False, "compliance_pass": False}

        # Step 1: Identity check
        try:
            identity_response = dispatch(model, IDENTITY_PROMPT, "")
            result["identity_response"] = identity_response
            response_lower = identity_response.lower()

            checks = IDENTITY_CHECKS.get(model.label, {})
            accept_terms = checks.get("accept", [])
            reject_terms = checks.get("reject", [])

            has_accept = any(term in response_lower for term in accept_terms)
            has_reject = any(term in response_lower for term in reject_terms)

            if has_accept and not has_reject:
                result["identity_pass"] = True
                _log(f"  Identity: PASS")
            else:
                _log(f"  Identity: FAIL (accept={has_accept}, reject={has_reject})")
                _log(f"  Response: {identity_response[:200]}")
        except Exception as e:
            result["identity_error"] = str(e)
            _log(f"  Identity: ERROR — {str(e)[:200]}")

        # Step 2: Structured output compliance (only if identity passed)
        if result["identity_pass"]:
            try:
                compliance_response = dispatch(
                    model, COMPLIANCE_PROMPT, config.cdsfl_system_prompt
                )
                result["compliance_response"] = compliance_response
                response_upper = compliance_response.upper()

                # The older predicate's result is KEPT as a recorded figure
                # and no longer DECIDES: see `structured_fields_labelled`.
                result["compliance_fields_substring"] = [
                    f for f in STRUCTURED_FIELDS if f in response_upper]
                found_fields = structured_fields_labelled(compliance_response)
                result["compliance_fields_labelled"] = found_fields
                if len(found_fields) >= 4:  # require at least 4 of 6 fields
                    result["compliance_pass"] = True
                    _log(f"  Compliance: PASS ({len(found_fields)}/6 fields)")
                else:
                    _log(f"  Compliance: FAIL (only {len(found_fields)}/6 fields: {found_fields})")
            except Exception as e:
                result["compliance_error"] = str(e)
                _log(f"  Compliance: ERROR — {str(e)[:200]}")

        results[model.label] = result
        save_output(
            config.logs_dir, "preflight", model.label,
            IDENTITY_PROMPT, result.get("identity_response", "ERROR"),
            metadata={"identity_pass": result["identity_pass"],
                      "compliance_pass": result["compliance_pass"],
                      # ADDED 2026-11-24. The compliance reply was computed and
                      # then DROPPED: measured, 0 of the 110 preflight records
                      # on disk carry one, so the gate could not be judged
                      # against a single real reply to COMPLIANCE_PROMPT.
                      "compliance_response": result.get("compliance_response"),
                      "compliance_fields_labelled":
                          result.get("compliance_fields_labelled"),
                      "compliance_fields_substring":
                          result.get("compliance_fields_substring")},
        )

    return results


# ---------------------------------------------------------------------------
# Entry point (for testing infrastructure before full experiment)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Source .env
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                if line.startswith("export "):
                    line = line[7:]
                key, _, val = line.partition("=")
                os.environ[key.strip()] = val.strip()

    config = load_default_config()
    config.logs_dir.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) > 1 and sys.argv[1] == "preflight":
        _log("Running preflight verification...")
        results = run_preflight(config)
        _log("\n=== Preflight Summary ===")
        all_pass = True
        for label, result in results.items():
            id_ok = "PASS" if result["identity_pass"] else "FAIL"
            comp_ok = "PASS" if result["compliance_pass"] else "FAIL"
            _log(f"  {label}: identity={id_ok}, compliance={comp_ok}")
            if not result["identity_pass"] or not result["compliance_pass"]:
                all_pass = False
        if all_pass:
            _log("\nAll models passed preflight. Ready to execute.")
        else:
            _log("\nPREFLIGHT FAILED. Do not proceed until all models pass.")
        sys.exit(0 if all_pass else 1)
    else:
        _log("Usage: python3 experiment_11_orchestrator.py preflight")
        _log("       (Full experiment dispatched by CC1 interactively)")
