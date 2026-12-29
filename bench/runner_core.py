"""Canonical shared runner infrastructure for CDSFL experiments.

This module is the SINGLE SOURCE OF TRUTH for:
  - Finding parser (JSON, tuple, marker, bare, fallback formats)
  - Model dispatch with multiprocessing watchdog
  - Model specifications and initial fingerprints
  - Finding context formatting with windowing
  - Environment loading
  - Experiment numbering

ALL experiment runners import from here. Fixes applied once propagate
to every experiment. Created 1 April 2026 after Run 5 lost 29 ChatGPT
findings to a parser bug that had been fixed in one script but not
carried forward to new ones.

Usage:
    from runner_core import (
        parse_findings,
        dispatch_to_model,
        format_findings_for_context,
        source_env,
        build_model_specs,
        build_task_prompt,
        next_experiment_number,
        INITIAL_FINGERPRINTS,
        MODEL_SPECS,
        CONVERGENCE_EXCLUDED_MODELS,
    )
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import warnings
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Path setup
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "bench"))

from experiment_11_orchestrator import (
    dispatch,
    _log,
    ExperimentConfig,
    ModelConfig,
    found_nothing,
    get_panel_cwd,
    set_panel_cwd,
    set_tool_log_sink,
)
from cost_ledger import current_call, keep, note, quiet_for, recorded, take_over
from live_dispatch_policy import install_paid_tripwire, paid_tripwire_installed
from dynamic_management import (
    ModelSpec,
    CapabilityFingerprint,
    Finding,
)
#: ★ C18's SECOND CLAUSE, APPLIED TO THE TABLES IT MISSED, 2026-10-29.
#: `routing.resolve_or_alarm` RECORDS a capability lookup answered by a default
#: and still returns the default, so behaviour is unchanged and only the silence
#: is removed -- C18's own deliberate trade, on the ground that raising would
#: turn a degradation into a dead run. It reached 4 live sites
#: (`reference_runner_v3:12369`, `composer:765`, `composer:1833`,
#: `composer:1899`) and NOT the 3 in this file, which is why `Fable` runs on a
#: hardcoded fingerprint with nothing recording it. The dual-path import is the
#: shape `reference_runner_v3:179` already uses; `routing` imports only the
#: standard library, so there is no cycle.
try:                                                               # pragma: no cover
    from bench import routing as _cap_identity
except ImportError:                                                # pragma: no cover
    import routing as _cap_identity

from field_envelope import (
    _FIELD_ALIASES,
    CANONICAL_FIELDS,
    FIELD_BEGIN_PREFIX,
    extract_field_envelopes,
    fields_by_owner,
    scalar as _envelope_scalar,
    NUMBER_FIRST_RE,
    VERDICT_LINE_RE,
    verdict_lines,
    verdicts_from_fields,
)


# ─────────────────────────────────────────────────────────────────────────────
# Model configuration
# ─────────────────────────────────────────────────────────────────────────────

# Initial fingerprints from Experiment 11 Phase 2 observations.
# These are estimates based on output characteristics — the management
# layer will update them from actual performance in each round.
INITIAL_FINGERPRINTS = {
    # ★ Fable ADDED 2026-11-02. PROVENANCE: inherited from CC2/opus_4_6 2026-11-02;
    # NOT MEASURED.
    # Fable 5.1 reaches the harness by the same route as CC2 -- Claude, CLI piped mode, the same Max subscription -- and MODEL_SPECS['Fable'] already inherits from CC2 on the same grounds with its own _provenance field.
    # Inheriting is this project's existing convention for an unmeasured sibling;
    # inventing values would not be.
    # These are CC2's 4 values exactly. A fingerprint is a PRIOR that the run
    # updates from observed behaviour, so an inherited prior is corrected by
    # evidence; a MISSING one substituted silently, which this file's own
    # comment at line 385 already records as a defect of that shape.
    "Fable": CapabilityFingerprint(D_decay=0.10, v_bar=0.90, A=0.85, C=0.80),
    "CC2": CapabilityFingerprint(D_decay=0.10, v_bar=0.90, A=0.85, C=0.80),
    "ChatGPT": CapabilityFingerprint(D_decay=0.15, v_bar=0.85, A=0.80, C=0.75),
    "Gemini": CapabilityFingerprint(D_decay=0.20, v_bar=0.80, A=0.75, C=0.70),
    "DeepSeek": CapabilityFingerprint(D_decay=0.25, v_bar=0.75, A=0.80, C=0.65),
    "Codex": CapabilityFingerprint(D_decay=0.20, v_bar=0.80, A=0.85, C=0.70),
}

#: 4 more instances of CC2, for the arm that asks 1 model 5 times (experiment 56, 2026-12-28). Each
#: has a name of its own in the registry, the quorum and the ladder, and is CC2 everywhere else.
CC2_COPIES = ("CC2b", "CC2c", "CC2d", "CC2e")


def _spec_key(label) -> str:
    """The table key of a label: without ``-SIM`` (founder ruling 2026-08-08), and CC2 for a copy.

    Found by Fable in second-pass review 2026-08-30: an exact lookup gives any other label {} and
    with it L=inf, so its context-budget gate is lost without a word."""
    lab = str(label or "")
    lab = lab[:-4] if lab.endswith("-SIM") else lab
    return "CC2" if lab in CC2_COPIES else lab


# L = input context window minus 32K reserved for output generation.
# This is the token budget available for the PROMPT (system + user).
MODEL_SPECS = {
    "CC2": {"tau": 400.0, "L": 168000.0, "c": 0.015, "L_std": 0.0},
    "ChatGPT": {"tau": 200.0, "L": 96000.0, "c": 0.02, "L_std": 0.0},
    "Gemini": {"tau": 350.0, "L": 968000.0, "c": 0.01, "L_std": 0.0},
    "DeepSeek": {"tau": 200.0, "L": 99000.0, "c": 0.01, "L_std": 0.0},
    "Codex": {"tau": 600.0, "L": 96000.0, "c": 0.02, "L_std": 10000.0},
    # INHERITED FROM CC2, NOT MEASURED. Fable is the sixth panel member and has
    # never had an entry, so every lookup returned {} and it silently ran with
    # default params and L=inf -- no context-budget gate at all (Fable, 2026-08-30).
    #
    # These are CC2's values because Fable is the same vendor family, and they
    # are marked here rather than presented as measurement: nobody has profiled
    # Fable's tau, L or c. An inherited default that is STATED is safe; an empty
    # dict that silently disables a gate is not. Replace with measured values
    # when they exist.
    "Fable": {"tau": 400.0, "L": 168000.0, "c": 0.015, "L_std": 0.0,
              "_provenance": "inherited from CC2 2026-08-30; not measured"},
}

# Models excluded from convergence calculations (e.g. always decomposed,
# so their vocabulary growth follows a different trajectory).
CONVERGENCE_EXCLUDED_MODELS = {"DeepSeek"}

# Context pressure threshold (characters) at which a model is switched to
# decomposed dispatch.
DECOMPOSITION_CONTEXT_THRESHOLD = {
    "DeepSeek": 0,
    "Codex": 60000,
    "ChatGPT": 80000,
    "Gemini": 200000,
    "CC2": 120000,
}

# WP4b: Per-model context character budget CEILINGS for findings relay.
# These are maximum allowed budgets — the actual operating budget is
# computed dynamically by get_effective_context_budget() using fingerprint
# data when available. No model operates above its ceiling regardless of
# fingerprint data. Values are conservative starting points, NOT derived
# from vendor context window claims.
CONTEXT_CHAR_BUDGET_CEILING = {
    "CC2": 30_000,
    "ChatGPT": 60_000,
    "Gemini": 60_000,
    "DeepSeek": 30_000,
    "Codex": 60_000,
}
# Conservative default for models not in the ceiling table.
_DEFAULT_BUDGET_CEILING = 40_000



#: ★ FORWARD NORMALISATION OF A MODEL-SUPPLIED IDENTIFIER — HIS RULING, 2026-10-16.
#:
#: His words: *"We normalise going forward, since recording vendor names is purely
#: a recording statistic and has no impact on capability, or how our experiments
#: work."*
#:
#: THE DEFECT. A seat is dispatched under a label carrying the mandatory
#: simulation suffix, and the composition below prefixes that label to whatever
#: identifier the model chose for itself. A model that names its own finding
#: `GEMINI_F004` therefore produces `Gemini-SIM_GEMINI_F004`, and a reader
#: grepping identifiers meets a BARE vendor name. The seat label is correct; the
#: bare name arrives inside the model's own text.
#:
#: MEASURED 2026-10-16 over the archive: 38 instances across 2 distinct
#: identifiers, `Gemini-SIM_GEMINI_F004` and `_F005`, all of them in free run 2
#: of 2026-10-15. Leg 3 carries 0, because the format was the model's own
#: non-deterministic choice rather than anything the runner did. The master task
#: list records 64 under a different predicate; this figure is the one this
#: function's own producer reproduces.
#:
#: FORWARD ONLY. No recorded artefact is rewritten, which is the half of his
#: ruling that matters: rewriting run 2's findings would be falsifying
#: experimental evidence, and that was refused explicitly.
#:
#: NO VENDOR TABLE IS CONSULTED. The only tokens stripped are the seat's own
#: label and that label minus the mandatory simulation suffix, both derived from
#: the `model_id` argument. So adding or removing a model needs no edit here,
#: and nothing in this function is keyed on a table of model names.
#: The mandatory simulation suffix (founder ruling 2026-08-08). Declared here
#: rather than imported, because `runner_core` is the lower-level module and
#: must not depend on the runner that imports it.
_SIM_SUFFIX = "-SIM"


def _strip_redundant_vendor_prefix(finding_id: str, model_id: str) -> str:
    """Drop a leading bare vendor token the model put in its own identifier.

    `GEMINI_F004` under seat `Gemini-SIM` becomes `F004`. An identifier that
    does not open with a vendor token is returned unchanged, and so is one whose
    remainder would be empty -- a finding called exactly `GEMINI` keeps its name
    rather than becoming anonymous.
    """
    # ★ ONLY THE SEAT'S OWN VENDOR TOKEN IS STRIPPED, AND THAT NARROWING IS
    # LOAD-BEARING. An earlier version of this function took its candidates from
    # the whole of `MODEL_SPECS`, so under seat `CC2-SIM` the identifier
    # `GEMINI_F004` -- a CC2 reply REFERRING to Gemini's finding -- stripped to
    # `F004` and composed to `CC2-SIM_F004`, which can resolve to CC2's OWN
    # F004. That is a cross-model mis-attribution, and `lookup_alias_any`'s
    # docstring records the 2026-08-30 defect of exactly that shape. Measured
    # over the roster-wide form: the added candidates were new in 36 of 48
    # key/seat pairs (75.0000%, Wilson [61.2156%, 85.0794%]), so the hazard was
    # reachable rather than theoretical.
    #
    # Restricting to the seat's own token loses NOTHING measured: both archived
    # instances are `Gemini-SIM` emitting a `GEMINI` prefix, i.e. a seat
    # prefixing its own name, which is the only case the defect ever took.
    #
    # It also removes this function's dependency on the roster entirely, so no
    # behaviour here is keyed on a table of model names -- which sits better
    # with his ruling of 2026-10-07 than deriving the set from `MODEL_SPECS` did.
    #
    # The seat label is LONGER than the vendor token inside it, so sorting
    # longest-first makes `Gemini-SIM` win over `Gemini` by construction.
    #
    # ★ THE SCOPE OF THAT GUARANTEE, CORRECTED 2026-10-16 ON CC2'S FINDING. This
    # comment claimed unconditionally that an already-composed identifier "is not
    # shortened to `SIM_F004`". It is not unconditional: the guarantee holds when
    # `model_id` carries the simulation suffix, and under a BARE seat label it
    # does not. Executed -- `STRIP("CC2-SIM_F004", "CC2")` returns `SIM_F004`,
    # while `STRIP("CC2-SIM_F004", "CC2-SIM")` returns `F004`.
    #
    # It is unreachable in a live run, because a seat is dispatched under one
    # label and a bare label never receives a `-SIM`-composed identifier, and
    # `SIM_F004` resolves to nothing in either case. So it is recorded rather
    # than repaired -- but the claim as written was false, and a false statement
    # in a comment is a defect in this project whether or not it is reachable.
    mid = str(model_id)
    base = mid[:-len(_SIM_SUFFIX)] if mid.endswith(_SIM_SUFFIX) else mid
    candidates = sorted({mid, base}, key=len, reverse=True)
    low = finding_id.lower()
    for tok in candidates:
        if not low.startswith(tok.lower()):
            continue
        rest = finding_id[len(tok):]
        if rest[:1] not in ("_", "-", ":"):
            continue
        rest = rest[1:]
        if not rest:
            return finding_id
        return rest
    return finding_id


def _plain_name(fid: str) -> str:
    """The name as 1 plain word: `D-F004` is D_F004, and backticks round it are no part of it.

    43 whole findings in 14 archived replies were dropped for a hyphen or a backtick in their
    name, 5 of them since September, and only the log said so
    (experimental_notes/evidence/the_10_repairs_2026-12-26/names_with_a_hyphen.py). Touched is
    a name that holds a number and has nothing behind it (`CC2-R2-F001 (canonical C0028)` tells
    of an older finding). It may stand apart from the F, `F-CC1-001`, or need none,
    `MY-EVID-001`, or have 1 digit, `F-1`. But `V-C0013` tells of C0013, and another seat's
    full name (`CC2-SIM_F009`) is a quotation. DeepSeek writes a longer hyphen.
    """
    bare = re.sub("[\u2010-\u2014]", "-", fid.strip("` []"))
    if _SIM_SUFFIX in bare or not re.fullmatch(
            r"[\w-]*F\d{2,4}[\w-]*|(?!.*C\d{4})[\w-]*\d{2,4}[\w-]*|F-?\d", bare):
        return fid
    return bare.replace("-", "_")


#: ★ ONE COMPOSITION SITE, BECAUSE THERE WERE SIX AND THEY COULD DIVERGE.
#:
#: `_structurally_valid_fid`'s own docstring records five model-supplied paths --
#: JSON array, JSON object, tuple, marker and bare -- and each carried its OWN
#: copy of the two-line compose, with a sixth copy on the verdict-owner path.
#: Applying the vendor strip to the marker path alone would have left the others
#: still producing `Gemini-SIM_GEMINI_F004`, so the strip is applied here, once.
#:
#: WHAT IS *NOT* CLAIMED FOR THIS UNIFICATION, having been checked rather than
#: assumed. The heading fallback also builds a title lookup keyed on the composed
#: identifier, and an earlier draft of this comment claimed that a strip applied
#: in the parser but not in that key would make every lookup miss. THAT CLAIM IS
#: FALSE and is withdrawn. `_MD_HDR` constrains its captured token to
#: `F\d{2,4}`, so the token can never carry a vendor name and the strip is
#: provably INERT at that site: measured over all 15 tokens the capture admits
#: against 9 seat labels, 0 of 135 pairs change. A heading written as
#: `## GEMINI_F004` does not match the header pattern at all. The key is routed
#: through this function for uniformity, not to repair a live defect there.
#:
#: So six copies are replaced by one function. This is the `simplest sufficient`
#: form: strictly less code than six copies, and one place where composition can
#: change rather than six that can disagree.
def _compose_finding_id(finding_id: str, model_id: str) -> str:
    """Compose the canonical finding identifier from a model-supplied one.

    Strips a redundant bare vendor token, then prefixes the seat label unless it
    is already there. Idempotent: composing a composed identifier returns it
    unchanged.
    """
    fid = _plain_name(_strip_redundant_vendor_prefix(finding_id, model_id))
    return fid if fid.startswith(f"{model_id}_") else f"{model_id}_{fid}"


def model_context_ceiling(model_config) -> float:
    """The STATIC context ceiling `L` for a model, announcing an absent spec.

    ★ EXTRACTED AS A NAMED FUNCTION 2026-10-29, and the reason is the measuring
    script rather than this one. The lookup lived inline inside
    `dispatch_to_model`, which has 48 production call sites and cannot be
    invoked by an instrument without dispatching. So
    `scripts/how_many_places_must_change_to_add_a_model_2026-10-16.py`
    RE-IMPLEMENTED it as a bare dict get, and went on reporting this step SILENT
    after the live site had been taught to announce. 1 function with 2 callers
    removes the second form rather than keeping them in step by hand, which is
    `execute-do-not-grep` applied to the thing being measured.

    THE WORST OF THE SILENT DEFAULTS, which is why it is routed through the
    recording resolver: an unregistered model took `L -> inf`, an INFINITE
    ceiling, so no truncation bound applied and a prompt could be assembled with
    nothing stopping it. A registered model takes 168000.0. Behaviour is
    UNCHANGED -- the default is still returned, as C18 deliberately chose, and
    only the silence is removed.
    """
    spec = _cap_identity.resolve_or_alarm(
        MODEL_SPECS, _spec_key(model_config.label),
        "context-budget ceiling (model spec)", default={},
    )
    return spec.get("L", float("inf"))


def get_effective_context_budget(
    model_label: str,
    fingerprints: Optional[Dict[str, Dict]] = None,
) -> int:
    """Compute relay budget from measured fingerprint data.

    Priority: 1. If fingerprint has prompt_chars_history with >= 3 entries,
       use the 80th percentile of successful prompt sizes as the budget
       (capped at the static ceiling). This adapts to measured performance.
    2. Otherwise, use the static ceiling as a starting point until
       enough data accumulates.

    No model gets a budget above its ceiling. No model gets a budget
    based on vendor claims — only measured data or conservative defaults.
    """
    ceiling = CONTEXT_CHAR_BUDGET_CEILING.get(
        "CC2" if model_label in CC2_COPIES else model_label, _DEFAULT_BUDGET_CEILING)

    if not fingerprints:
        return ceiling

    fp = fingerprints.get(model_label, {})
    history = fp.get("prompt_chars_history", [])

    if len(history) < 3:
        # Not enough data — use ceiling as starting point.
        return ceiling

    # 80th percentile of observed successful prompt sizes.
    sorted_h = sorted(history)
    p80_idx = int(len(sorted_h) * 0.8)
    p80 = sorted_h[min(p80_idx, len(sorted_h) - 1)]

    # Budget = p80 * 0.9 (10% below 80th percentile for safety margin),
    # but never above the ceiling and never below 10K (floor to prevent
    # the degradation ladder from collapsing to summary-only too early).
    effective = max(10_000, int(p80 * 0.9))
    return min(effective, ceiling)


# Backward-compatible alias — code that reads CONTEXT_CHAR_BUDGET directly
# gets the ceiling values. New code should call get_effective_context_budget().
CONTEXT_CHAR_BUDGET = CONTEXT_CHAR_BUDGET_CEILING


# ─────────────────────────────────────────────────────────────────────────────
# Environment and setup
# ─────────────────────────────────────────────────────────────────────────────

def source_env() -> None:
    """Load .env file from repo root into os.environ."""
    env_path = REPO_ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                if line.startswith("export "):
                    line = line[7:]
                key, _, val = line.partition("=")
                os.environ[key.strip()] = val.strip()


def build_model_specs(exp_config: ExperimentConfig) -> List[ModelSpec]:
    """Build ModelSpec list for DynamicManager from experiment config."""
    specs = []
    for mc in exp_config.models:
        if mc.role == "collator":
            continue
        #: MEASURED 2026-10-29: `Fable` has a MODEL_SPECS entry and no
        #: INITIAL_FINGERPRINTS entry, so this substituted silently -- and the
        #: substitute is worse than EVERY measured seat on all 3 capability
        #: axes (v_bar 0.7 against a measured floor of 0.75, A 0.7 against
        #: 0.75, C 0.5 against 0.65). Its sibling table records a borrowed
        #: value: MODEL_SPECS['Fable'] carries
        #: `_provenance: inherited from CC2 2026-08-30; not measured`. The
        #: discipline reached 1 of the 2 tables; this is the other.
        fp = _cap_identity.resolve_or_alarm(
            INITIAL_FINGERPRINTS, "CC2" if mc.label in CC2_COPIES else mc.label,
            "initial capability fingerprint",
            default=CapabilityFingerprint(0.2, 0.7, 0.7, 0.5),
        )
        params = _cap_identity.resolve_or_alarm(
            MODEL_SPECS, _spec_key(mc.label), "model spec", default={})
        # Underscore-prefixed keys are METADATA, not ModelSpec fields. Added
        # 2026-08-31 after `_provenance` on the Fable entry -- a note recording
        # that its values are inherited rather than measured -- was splatted
        # into ModelSpec(**params) and killed the run in its first 55 seconds.
        # A spec table that cannot carry a note about itself invites the note to
        # be dropped instead, which is how provenance gets lost.
        params = {k: v for k, v in params.items() if not k.startswith("_")}
        specs.append(ModelSpec(
            model_id=mc.label,
            fingerprint=fp,
            **params,
        ))
    return specs


def next_experiment_number() -> str:
    """Auto-increment: scan bench/logs/experiment_* and return max+1."""
    logs_root = REPO_ROOT / "bench" / "logs"
    max_num = 0
    if logs_root.exists():
        for d in logs_root.iterdir():
            m = re.match(r'experiment_(\d+)$', d.name)
            if m:
                max_num = max(max_num, int(m.group(1)))
    return str(max_num + 1)


def build_task_prompt(task_description: str) -> str:
    """Build the P-pass prompt for distributed review."""
    return (
        "You are participating in a distributed compute P-pass under CDSFL.\n\n"
        "Your task: review the following artifact and produce structured findings.\n"
        "For each finding, provide:\n"
        "  FINDING_ID: unique identifier (e.g., F001)\n"
        "  SEVERITY: 0.0 to 1.0 (1.0 = critical)\n"
        "  FLAW_CLASS: integer category (1=logic, 2=interface, 3=notation, "
        "4=completeness, 5=correctness, 6=edge-case, 7=performance, 8=documentation)\n"
        "  ABSTRACTION_INDEX: 0.0 to 1.0 (0=surface, 1=architectural)\n"
        "  DESCRIPTION: what is wrong and why it matters\n"
        "  PROPOSED_FIX: how to fix it\n"
        "  VERIFIED: TRUE if you have a proof/test, FALSE if this is an assertion\n\n"
        "Produce ALL findings you can identify. Do not hold back for subsequent "
        "rounds — give everything in this round.\n\n"
        "=== ARTIFACT UNDER REVIEW ===\n\n"
        f"{task_description}\n\n"
        "=== END ARTIFACT ===\n\n"
        "Produce your findings now."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Finding parser
# ─────────────────────────────────────────────────────────────────────────────

# Flaw class mapping: both the prompt taxonomy (1=logic, 2=interface, etc.)
# and area-based names that models may use. Sorted by key length descending
# for longest-match-first semantics (CC2 recommendation).
_FLAW_CLASS_MAP = {
    # Prompt taxonomy terms (CX catch: models use these, not area names)
    "documentation": 8, "performance": 7, "edge-case": 6, "edge_case": 6,
    "correctness": 5, "completeness": 4, "notation": 3, "interface": 2,
    "logic": 1,
    # Area-based names models may use
    "convergence_detection": 1, "convergence detection": 1, "convergence": 1,
    "failure_handling": 2, "failure handling": 2, "failure": 2, "error": 2,
    "role_assignment": 3, "role assignment": 3, "role": 3, "allocation": 3,
    "load_balancing": 4, "load balancing": 4, "load": 4, "balance": 4,
    "round_progression": 5, "round progression": 5, "round": 5, "fsm": 5,
    "state_machine": 5, "state machine": 5,
    "diminishing_returns": 6, "diminishing returns": 6, "diminishing": 6, "stop": 6,
    "api": 7, "integration": 7,
    "mathematical": 8, "invariant": 8, "formal": 8,
    "resource_leak": 7, "resource leak": 7,
}


def _parse_flaw_class(text: str) -> int:
    """Parse flaw class from text or integer.

    Handles three formats (CX catch):
    1. Bare integer: "5"
    2. Integer with label: "5 (correctness)"
    3. Text label: "convergence_detection"

    For unknown text, uses deterministic hash (Gemini recommendation)
    to ensure consistent mapping without corrupting metrics.
    """
    text = text.strip().strip("*").strip()
    # Try bare integer first
    try:
        return max(1, min(8, int(text)))
    except ValueError:
        pass
    # A number at the start is the class, whatever follows: `5 (correctness)`, `6 – edge-case`,
    # or the next field on the same line, `5 · ABSTRACTION_INDEX: 0.35`. The class is what the
    # remaining risk is kept by, and 51 archived findings that stated theirs got 1 by chance
    # instead, 43 of them since September (`what_the_reader_lost.py`).
    leading_int = re.match(r'\W*(\d+)', text)
    if leading_int:
        return max(1, min(8, int(leading_int.group(1))))
    # Text matching — longest match first (CC2 recommendation)
    key = text.lower().strip()
    for map_key in sorted(_FLAW_CLASS_MAP.keys(), key=len, reverse=True):
        if map_key in key:
            return _FLAW_CLASS_MAP[map_key]
    # An unknown word keeps 1 class, in every process. Until 2026-12-27 it came from `hash()`,
    # another number in each (seat `fable`; ChatGPT had said so on 13 April, in a reply whose
    # findings were lost, see `_json_findings`).
    return sum(key.encode()) % 8 + 1


_TARGET_FILE_RE = re.compile(
    r'(?:^|[\s`\'"])(\S+\.(?:py|js|ts|toml|yaml|json|rs|go|c|cpp|h|java))\b',
)


def _infer_target_file(description: str, proposed_fix: str,
                       explicit: str = "") -> str:
    """P4 fix: infer target file from finding text when not explicit.

    Priority: explicit TARGET_FILE > chevron file hint > first .py reference
    in description > first .py reference in proposed_fix.
    """
    if explicit:
        return explicit.strip()
    for text in (description, proposed_fix):
        m = _TARGET_FILE_RE.search(text)
        if m:
            return m.group(1)
    return ""


# Regex for detecting unevaluated f-string templates in finding IDs.
# Models echo source code like f"{model_id}_UNSTRUCTURED" as literal JSON
# values. This pattern matches the f-string envelope so we can extract and
# evaluate the intended value.
_FSTRING_TEMPLATE_RE = re.compile(
    r'^f["\']'           # f-string prefix: f" or f'
    r'\{model_id\}'      # literal {model_id} placeholder
    r'(.+?)'             # the suffix (e.g. _UNSTRUCTURED)
    r'["\'],?$'          # closing quote and optional trailing comma
)


def _sanitize_fstring_id(fid: str, model_id: str) -> str:
    """Resolve unevaluated f-string templates in finding IDs.

    When a model echoes parser source code as a finding, the FINDING_ID
    field may contain the literal text 'f"{model_id}_UNSTRUCTURED"' instead
    of the evaluated value 'DeepSeek_UNSTRUCTURED'. Detect this pattern
    and substitute the actual model_id.
    """
    m = _FSTRING_TEMPLATE_RE.match(fid.strip())
    if m:
        return f"{model_id}{m.group(1)}"
    return fid


# Exp 40 fix 1a (post-continuation 15 May 2026): structural finding-ID
# validation. Live evidence from the 15 May continuation run surfaced
# finding IDs drawn from arbitrary code fragments (e.g. `f for f in
# findings}` from a Python dict-comprehension, single-backtick literals,
# multi-token descriptive text). The Exp 39 leakage guards
# (`_CODE_LEAK_VARNAMES`, parens, f-string markers) only caught Python
# variable-name leaks. The structural rule catches the broader class:
# a finding ID is a single token of [A-Za-z0-9_] characters only. Every
# legitimate ID in the project's registry conforms — F001, CC2_F001,
# C0144_VERDICT_CONFIRM, IM_F001, UNSTRUCTURED, LB_R2_F001, etc.
# Anomaly captured in
# `experimental_notes/Exp40_Continuation_Postmortem_2026-05-15.md` §2.
# The panel that produced the mangled IDs ALSO independently diagnosed
# the underlying defect (`{f.finding_id: f for f in findings}` silently
# overwriting on shared finding_id) — making the panel's own analysis
# the design reference.
_VALID_FID_STRUCTURE = re.compile(r'^[A-Za-z0-9_]+$')


def _structurally_valid_fid(fid: str) -> bool:
    """Return True iff `fid` matches the canonical structural pattern.

    Strict: a finding ID is a single token of alphanumeric characters
    and underscores only. Whitespace, braces, backticks, hyphens,
    operators, and any other punctuation are rejected. A seat's own full
    name (`CC2-SIM_`) is taken off by the callers first: its hyphen is ours.

    All five model paths (JSON array, JSON object, tuple, marker, bare)
    must call this on the candidate ID after `_sanitize_fstring_id` and
    after the model_id-prefix application. Block-level fallbacks (e.g.
    the UNSTRUCTURED sentinel) bypass this check by construction since
    their IDs are runner-generated, not model-supplied.
    """
    if not fid:
        return False
    # Exp 40 fix 1a P-pass hardening (15 May 2026): a pathological
    # all-alphanumeric id (e.g. 5000 chars) is structurally "valid"
    # but degenerate — no real finding id exceeds ~40 chars
    # (longest observed: C0144_VERDICT_CONFIRM = 21). Bound the length
    # so a model echoing a huge token cannot register a giant phantom
    # canonical key. 128 is generous headroom over any legitimate id.
    if len(fid) > 128:
        return False
    return bool(_VALID_FID_STRUCTURE.match(fid))


#: Names of variables in the parser's own source (Exp 39): a reviewer that quotes
#: `findings.append(Finding(finding_id=full_id, ...))` declares no finding `full_id`.
_CODE_LEAK_VARNAMES = {
    "full_id", "finding_id", "description", "target_file",
    "proposed_fix", "model_id", "round_idx", "severity",
    "flaw_class", "abstraction", "verified", "fid", "raw_fid", "str",
}


#: A name with a number at the head of a line, and behind it nothing, a bracket, a dash or the
#: next field.
_NAME_1ST = re.compile(
    r"[\[`*]*(?=[\w-]*(?:F-?\d|\d\d))([\w-]+)(?![\w-])(?:[\]`*.:]*(?:\s*$|\s+[(\[\u2013\u2014])"
    r"|[\]`*.:\s,;|/\u00b7_#-]*(?=[A-Z])"
    r"(?i:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX|DESCRIPTION|FIND)\b)")


def _name_given(rest: str, model_id: str) -> str:
    """The name that the `rest` of a line `FINDING_ID:` gives, or "" where it is code.

    The 1st word tells. Until 2026-12-28 a bracket anywhere on the line made it code:
    `C0005 (re-filed with ...)` and 18 more archived names were passed over, and nothing said
    so. A name of the register keeps the words behind it: it is no new finding, as before, but
    it ends the one above it, and `_say_what_began_none` names it.
    """
    raw = _plain_name(_strip_redundant_vendor_prefix(rest.strip().strip("* "), model_id))
    # P2 fix (Exp 38): only the F-number, not the text that follows it on the line.
    number = re.match(r"([A-Z0-9_]*F\d{2,4})", raw)
    if not number and (word := _NAME_1ST.match(raw)):
        return raw if re.search(r"C\d{4}", raw) else _plain_name(word.group(1))
    name = number.group(1) if number else raw
    code = (name.endswith(",") or re.search(r"[()]", name)
            or name.startswith(("f\"", "f'", "\"", "'"))
            or name.rstrip(",;)]} ").lower() in _CODE_LEAK_VARNAMES)
    return "" if code else name


_FINDING_ID = (r'\*{0,2}[Ff][Ii][Nn][Dd][Ii][Nn][Gg][\s_-]*'
               r'[Ii][Dd]\*{0,2}\s*[:=\-]\s*')


@lru_cache(maxsize=4)       # several steps ask it about the same reply, as they do the 2 below
def _names_in(text: str, model_id: str) -> List[Tuple[int, str, bool]]:
    """Every `FINDING_ID: name` in `text`: (its place, the name, does it begin a finding).

    A name inside a sentence is a quotation, and begins none (2026-12-26). `C0018 is a
    malformed entry ("FINDING_ID: F003, sev 0.50" with no description` was filed as a new
    finding, the next reviewers quoted that 1 in turn, and 12 of the 38 entries of 1 run of
    October 2026 are nothing else. And `finding_id: ` in the code of a repair cut the finding
    off there (experimental_notes/evidence/the_10_repairs_2026-12-26/names_in_sentences.py).

    It begins one at the head of its line, where `New finding`, `Finding 1:` or `a)` may stand
    before it, and right behind the mark that ends a model's thinking, `｜>` or `</think>`.
    Behind other words it does where a field of a finding follows on the next line, or its
    words on its own line, unless it is quoted or stands on a line of DESCRIPTION or FIND: no
    archived reply has that form, and both seats of the joint round showed that every finding
    of such a reply was lost.
    `as my round-1 finding (FINDING_ID: F003, SEVERITY: 0.6)` begins none: F003 took the rest
    of the finding that said so, its repair too (seat `cc2`, 2026-12-27). Nor does it where the
    next line states the severity of the finding that says so (2026-12-29). A line with a field
    behind a bar, or with nothing but fields behind the name, is a heading all the same,
    `[NEW] FINDING_ID: F016 | SEVERITY: 0.7`: closing that case had lost it (both seats).
    """
    fields = r"(?:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX|DESCRIPTION|FIND)"
    number = r"(?:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX)\W*[:=]"
    heading = (rf"(?i)\S+(?:\s*[|\u00b7]\s*{number}.*"
               rf"|(?:\W+{number}\W*[\w.]*\w(?:\s*\([^()\n]*\))?)+[\s|*]*)")
    found = []
    for m in re.finditer(rf'{_FINDING_ID}(?=(.*)\s*(.*))', text):
        if name := _name_given(m.group(1), model_id):
            before = text[text.rfind("\n", 0, m.start()) + 1:m.start()]
            begins = (re.fullmatch(r"(?i)(?:.*(?:[|\uff5c]|</\w+)>)?\W*"
                                   r"(?:(?:new|finding|discovery|\d+|[a-z](?=\)))\b(?![^\w\n]*\([^\w\n]*$)\W*){0,3}", before)
                      or (re.match(rf"(?i)\W*{'(?!SEVERITY)' if re.search(number, m.group(1)) else ''}{fields}\b", m.group(2))
                          or re.search(r"(?i)\b(?:DESCRIPTION|FIND)\W*[:=]", m.group(1))
                          or re.fullmatch(heading, m.group(1)))
                      and not re.search(
                          r"(?i)(?:[\"'`\u201c]|^\W*(?:DESCRIPTION|FIND)\W*[:=.\u2013\u2014-].*)$", before))
            found.append((m.start(), name, bool(begins)))
    return found


#: What tells a finding from a name in a list: the severity beside the name or below it (its
#: number is the 1st group), the label of another number field, or a field mark.
_NUMBERS = (r"[^\w\n\"']*(?:(?i:SEVERITY)\b[^\w\n\"']*(?:[A-Za-z]+[^\w\n]+)?(\d?\.\d+|[01])\b"
            r"|(?:FLAW.CLASS|ABSTRACTION.INDEX|CDSFL_FIELD field=\w+ id)\b[^\w\n]*[:=])")
#: A severity that a title states, in brackets or behind a dash: `F001 \u2014 CRITICAL (Severity 1.0)`. Its
#: number is the 1st group, its level the 2nd.
_IN_THE_TITLE = re.compile(
    r"(?i)(?:^|[(\[|]|[\u2013\u2014-][ \t]+)[^\w\n]*SEVERITY\b[^\w\n]*(?:[a-z]+[^\w\n]+)?(\d?\.\d+\b|[01]\b)([ \t]*\([^()\n]*\))?")
#: The label of any field.
_FIELD = (r"[^\w\n]*(?:(?i:SEVERITY)|FLAW.CLASS|ABSTRACTION.INDEX|DESCRIPTION|FIND|FOLLOW"
          r"|ANALY[SZ]E|(?:PROPOSED.)?FIX|TARGET.FILE|VERIFIED|FALSIFI\w+|CORROBORATION)\b")
#: A line that begins with a name: behind FINDING or DISCOVERY any 1 with a number, else 1 with
#: an F. `F001 is the same fault.` is a sentence, and heads nothing without a `#` or bold marks
#: around the whole line.
_NAME_LINE = re.compile(
    r"(?m)^(?=([^\w\n]*#|\*\*[^\n*]+\*\*[ \t]*$)?)[^\w\n\"'|{}]*(?:\d+[.)][^\w\n]*)?"
    r"(?:(?i:NEW)\b[^\w\n]*)?(?:(?i:FINDING(?!\W+C\d{4})|DISCOVERY)\b[^\w\n]*((?:\w[\w-]*)?\d)"
    r"|((?:\w[\w-]*)?F-?\d{1,4}))\b"
    r"(?(1)|(?![ \t*]*(?:\([^()\n]*\)[ \t*]*)?(?<=[ \t*])(?!severity)[a-z]))([^\n]*)")
#: What stands behind the name of an entry that is judged or taken back, or before the label:
#: also its number in the register right behind the name, or nothing but how it stands now.
#: `F101 — DISCOVERY / CHALLENGE C0043` is new all the same (Codex-SIM, 22 September 2026).
_NO_NEW_ONE = re.compile(
    r"\A(?![^\w\n]*(?:NEW|DISCOVERY)\b)(?:.*\W)?"
    r"(?:CONFIRM|CHALLENGE|EXTEND|MERGE|REOPEN)(?:S|E?D)?\W+(?:[\w-]+_)?C\d{4}"
    r"|\u2192\s*C\d{4}|\b(?:WITHDRAWN|DUPLICATE)\b|(?i:near-duplicate of|FINDING[\s_-]*ID\W{0,4}[:=])|\A[^\w\n]*C\d{4}\b"
    r"|\A[^\w\n]*(?i:(?:round \d+)?[^\w\n]*(?:withdrawn|retracted|taken back|dropped|fixed|closed|resolved|refuted"
    r"|confirmed|lowered|raised|unchanged|as before|(?:still )?(?:open|stands|holds)))[^\w\n]*\Z")
#: What a line of a list says of an older finding: `- F901 (severity 0.6): fixed in the target.`
_STANDS_NOW = re.compile(
    r"(?i)\A[^\w\n]*(?:(?:now|still|was|is|has been|already|since)[ \t]+)*"
    r"(?:fixed|repaired|corrected|withdrawn|retracted|taken back|dropped|closed|resolved|refuted|confirmed|lowered|raised"
    r"|unchanged|open|stands|holds|merged|superseded|(?:a[ \t]+)?duplicate)"
    r"(?=[ \t*]*(?:$|[^\w \t*]|(?:in|by|to|as|at|since|with|from|of|per|after|because|again|now|and)\b))")
#: The name of a reviewer inside the name of a finding: `CODEX_F12` in an answer of Gemini is
#: a finding of Codex.
_SEATS_NAME = re.compile(rf"(?i)(?<![^\W_])(?:{'|'.join(MODEL_SPECS)})[a-f]?(?:-?SIM)?(?![^\W_])")
#: The name that stands behind the number of a heading: `### Finding 1 (F007): title`.
_NAME_BEHIND = re.compile(
    r"[ \t*]*[(\u2013\u2014-][ \t*]*((?:\w[\w-]*)?F-?\d{1,4})(?=[ \t*]*(?:[):\u2013\u2014-]|$))[ \t*)]*(.*)")


#: What stands right below the head of a finding, and what a finding has at its end.
_OWN_FIELDS_BELOW = re.compile(r"\n(?:[ \t]*\n){0,2}[^\w\n]*(?:(?i:SEVERITY)|FLAW.CLASS|ABSTRACTION.INDEX|DESCRIPTION|FIND)\b")
_REPAIR_OR_TEST = re.compile(r"(?m)^[^\w\n]*(?:(?:PROPOSED.)?FIX|FALSIFI\w+)\b")


def _severity_in_title(title: str, body: str) -> str:
    """The line `SEVERITY: 0.8 (7-8 high)`, where the title of a finding states it and no line of `body` does.

    5 findings of 1 archived reply (DeepSeek, 6 June 2026) were filed at 0.5, whatever their titles said, and
    `**F010: the sum is off (severity 0.8)**` was no finding at all: of 224 made-up replies with such titles the
    reader before 28 December 2026 read none whole (experimental_notes/evidence/the_cells_2026-12-28/title_severities.py).
    """
    stated = None if re.search(r"(?im)^[^\w\n]*SEVERITY\b", body) else _IN_THE_TITLE.search(title)
    return f"SEVERITY: {stated.group(1)}{stated.group(2) or ''}\n" if stated else ""


def _goes_on(reply: str, head, declares: bool, below_a_head: bool) -> bool:
    """Whether the line `head` only goes on with the sentence of the line above it.

    `... not the same fault as`, and below it `F003 (severity 0.6), which concerned the reader.`
    The finding above lost its repair and its test to F003 (a refuter, 2026-12-28; no archived
    reply has the form). In a reply that `declares` findings with the label no line right below
    running text begins 1 by its name alone, so that a list of older ones stays what it is.
    """
    if head.group(1) or below_a_head or re.match(r"\W*(?:NEW\W+)?(?:FINDING|DISCOVERY)\b", head.group()):
        return False
    above = reply[:head.start()].rpartition("\n")[0].rpartition("\n")[2].strip()
    if above.startswith("#") or not re.search(r"\w\W+\w+\W+\w", above):
        return False
    return bool(declares or re.match(r"[^\n]*?\d\W*,\s+[a-z]", head.group(4))
                or not re.search(r"[.:!?][\"'`*)\]]*$", above) and not re.match(r"[ \t]*[-*+\u2022][ \t]", head.group()))


@lru_cache(maxsize=4)
def _headed_by_name(reply: str, model_id: str,
                    field: str = _NUMBERS) -> List[Tuple[int, int, str, str, bool]]:
    """Each line of `reply` that begins with a name, without the label FINDING_ID, and has a
    `field` beside the name, right below, or a severity in its title above the finding's own fields: (its place, its end, the name, what stands behind
    the name, does it begin a finding).

    `**FINDING DS_F001**`, `DISCOVERY F012`, `**F001: title**`, `- **F001** (severity 0.90)`:
    57 findings of 16 archived replies were read by no reader, most for want of the label, and
    43 of them were paid for
    (experimental_notes/evidence/the_cells_2026-12-28/heads_read_again.py). A name that the
    reply also declares with the label is left to that. What stands in a fence or in a repair
    is quoted, unless the whole reply stands in 1 fence.

    A name that stands between field marks only heads a finding too, if the marks state its
    severity (Codex-SIM, 28 October 2026: 0.85 and 0.9, the words outside the marks). Under a
    heading that names an entry of the register it is that entry, filed again. A severity of 0
    takes a finding back.

    `- F060 (severity 0.6): the reader drops a row` in the words of a finding that has neither
    its repair nor its test yet tells of another one, and what follows is still the finding's own.
    """
    declared = {_compose_finding_id(name, model_id)
                for _, name, begins in _names_in(reply, model_id) if begins}
    begun = [at for at, _, begins in _names_in(reply, model_id) if begins]
    own = re.sub(rf"(?m){_BLOCK_AS_WRITTEN}", "", _FENCED_RE.sub("", reply).strip() or reply)
    lines = {line.strip() for line in own.split("\n")}
    below = re.compile(rf"\n(?:[ \t]*\n){{0,2}}{field}")
    found = []
    for m in _NAME_LINE.finditer(reply):
        name, behind = m.group(2) or m.group(3), m.group(4)
        if m.group(2) and (own_name := _NAME_BEHIND.match(behind)):
            name, behind = own_name.groups()
        name = f"F{int(name):03d}" if name.isdecimal() else name
        # `0.55`, `1.1` and `UTF-8` name nothing.
        if (re.match(r"\.\d", behind) or re.fullmatch(r"(?i)UTF-?\d+", name)
                or _goes_on(reply, m, bool(declared), bool(found) and found[-1][1] == m.start() - 1)):
            continue
        # `- F001: the same fault` right above the numbers of a finding belongs to its words.
        if (number := re.match(field, behind) or (
                None if re.match(r"[ \t]*[-+\u2022][ \t]+\w", m.group()) else below.match(reply, m.end())
                or _OWN_FIELDS_BELOW.match(reply, m.end()) and _IN_THE_TITLE.search(behind))) and (
                m.group().strip() in lines and _compose_finding_id(name, model_id) not in declared):
            if not m.group(1) and not m.group(2) and re.match(field, behind) and not _OWN_FIELDS_BELOW.match(reply, m.end()):
                above = max((at for at in begun if at < m.start()), default=None)
                if above is not None and not _REPAIR_OR_TEST.search(reply, above, m.start()):
                    continue
            else:
                begun.append(m.start())
            found.append((m.start(), m.end(), name, behind, not (
                _NO_NEW_ONE.search(behind) or number.group(1) and not float(number.group(1))
                or _SEATS_NAME.search(_strip_redundant_vendor_prefix(name, model_id)))))
    declared |= {_compose_finding_id(name, model_id) for _, _, name, *_ in found}
    marks = extract_field_envelopes(reply)[0]
    grave = {mark.owner for mark in marks if mark.field == "SEVERITY"}
    judged = {mark.owner for mark in marks if mark.field == "VERDICT"}       # an entry, and no new finding
    for mark in marks:
        if mark.field == "FINDING_ID" and not declared & {
                _compose_finding_id(name.strip(), model_id) for name in (mark.owner, mark.payload)}:
            begins = mark.owner not in judged and (
                mark.owner in grave or below.match(reply, mark.end)) and not re.search(
                r"(?m)^[^\w\n]*#.*C\d{4}.*\s*\Z", reply[:mark.start])
            found.append((mark.start, mark.end, mark.owner, "", bool(begins)))
    return sorted(found)


def _say_dropped(fid: str, model_id: str) -> None:
    """Say that a declared finding was thrown away because of its name.

    2026-12-24: the hyphen in `-SIM` is the harness's own, and a stand-in seat
    that wrote its full name (`CC2-SIM_F009`) lost the finding without a word.
    The callers now take the seat's own name off first; what is still refused
    is said here. Only a name that holds a finding number is a finding: the
    labelled arm also meets prose such as "finding ID-dependent operations".
    """
    if re.search(r"F\d{2,4}\b", fid):
        _log(f"  finding DROPPED [{model_id}]: its name {fid[:60]!r} "
             f"is not 1 plain word")


def _json_findings(text: str, model_id: str, round_idx: int) -> Tuple[List[Finding], int]:
    """The findings that the JSON in `text` holds, and the place where they begin.

    Read are lists of objects and, where there is none, objects of objects (Gemini:
    {"F001": {...}, "F002": {...}}). Python's own reader finds where a value ends. Until
    2026-12-27 brackets were counted, those inside a sentence too, and 1 interval such as
    `[0, 1)` lost every finding of the reply. Of 409 archived replies that hold their findings
    as JSON 60 gave none, for this or because Python cannot read them (`_json_as_lines`)
    (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py).

    A reply may hold several lists: verdicts and then findings, or 1 list for each grade. The
    1st one ended the reading, and where that was the verdicts, 3 empty findings were filed and
    the 3 real ones lost (ChatGPT, 13 April 2026, 0.71 to 0.82; both seats of the closing round
    named the form). Now every list with words counts, and the 1st list where none has words. A
    later one adds what it gives a name of its own.
    """
    for opening in (r'\[\s*\{', r'\{\s*"[^"]+"\s*:\s*\{'):
        lists: List[Tuple[int, List[Tuple[Any, Finding]]]] = []
        end = 0
        for place in re.finditer(opening, text):
            if place.start() < end:                 # inside a list that has been read
                continue
            try:
                value, after = json.JSONDecoder(strict=False).raw_decode(text, place.start())
            except ValueError:
                continue
            rows = [{str(k).upper().replace(" ", "_"): v for k, v in row.items()}
                    for row in (value if isinstance(value, list) else value.values())
                    if isinstance(row, dict)]
            # The 2 keys tell findings from other JSON, the steps of a repair for instance.
            if not any({"FINDING_ID", "SEVERITY"} & set(row) for row in rows):
                continue
            end = after
            found = []
            for row in rows:
                if f := _finding_from_json(row, len(found) + 1, model_id, round_idx):
                    found.append((row.get("FINDING_ID"), f))
            if found:
                lists.append((place.start(), found))
        worded = [(place, found) for place, found in lists
                  if any(f.description.strip() for _, f in found)] or lists[:1]
        if worded:
            findings = [f for _, f in worded[0][1]]
            for _, found in worded[1:]:
                had = {f.finding_id for f in findings}
                findings += [f for name, f in found if name and f.finding_id not in had]
            return findings, worded[0][0]
    return [], -1


def _finding_from_json(row: dict, place: int, model_id: str,
                       round_idx: int) -> Optional[Finding]:
    """The finding that 1 JSON object states, or None.

    An odd value costs its own field and not the finding: until 2026-12-27 a severity
    written as "high" lost that finding and every one after it.
    """
    def number(key: str, default: float) -> float:
        stated = "" if row.get(key) is None else str(row[key]).strip().lower()
        stated = _counted(stated) if key == "SEVERITY" else stated
        found = re.search(r'-?\d*\.?\d+(?:e[-+]?\d+)?', _WORD_SEVERITY.get(stated, stated))
        return float(found.group()) if found else default

    fid = _sanitize_fstring_id(str(row.get("FINDING_ID") or f"F{place:03d}"), model_id)
    fid = _plain_name(_strip_redundant_vendor_prefix(fid.strip(), model_id))
    if "_FOLLOW" in fid.upper():        # a companion of another entry (ChatGPT)
        return None
    if not _structurally_valid_fid(fid):
        _say_dropped(fid, model_id)
        return None
    # FIND and FIX are the words the reviewers are asked for. FIND was read since 27 July
    # 2026, FIX only since 27 December: every JSON finding since May had lost its repair.
    description = str(row.get("DESCRIPTION") or row.get("FIND") or row.get("FINDING")
                      or row.get("DESC") or "")
    description = _without_bold(description)
    if "VERDICT" in row and not description.strip():
        _log(f"  no finding [{model_id}]: a verdict written as JSON, {str(row)[:80]}")
        return None
    sent = str(row.get("PROPOSED_FIX") or row.get("FIX") or "")
    repair, repair_file = _repair_to_store(sent, fid, model_id)
    finding = Finding(
        finding_id=_compose_finding_id(fid, model_id),
        model_id=model_id,
        round_idx=round_idx,
        flaw_class=_parse_flaw_class(str(row.get("FLAW_CLASS") or 1)),
        severity=max(0.0, min(1.0, number("SEVERITY", _SEVERITY["unstated"]))),
        abstraction_index=max(0.0, min(1.0, number("ABSTRACTION_INDEX", 0.5))),
        description=description,
        proposed_fix=repair or sent,
        target_file=_infer_target_file(
            description, sent, str(row.get("TARGET_FILE") or repair_file)),
        verified=str(row.get("VERIFIED")).upper() == "TRUE",
        origin_type="model",
    )
    # Its test stands inside a string: `"FALSIFICATION": "FALSIFIER:\n```python..."`. Until
    # 2026-12-27 none was read; 6 of the 14 JSON findings on record since May brought one.
    # Its name stands before each field, because the field above may tell of another finding.
    return _attach_falsifiers([finding], "\n".join(
        f"FINDING_ID: {fid}\n{key}: {value}" for key, value in row.items()))[0]


def _json_as_lines(text: str) -> str:
    """JSON that Python cannot read as the labelled lines a reviewer is asked for: a list
    that breaks off in its last finding, `TRUE` in capitals, 1 object by itself. ChatGPT,
    Codex, Gemini and DeepSeek each sent some, and the whole reply was filed as 1 unreadable
    block. A backslash that JSON does not know (`\\d` in a pattern) stands for itself.

    A quotation mark that is not escaped is the commonest damage. It ends neither the value nor
    its line: `"FIND": "it prints "x" and stops"` was stored as `it prints `, and a repair that
    holds `{"status": "ok", "count": n}` was taken apart (seat `fable`, 2026-12-27).
    """
    def line(m: re.Match) -> str:
        key, value, below = m.group(1).upper().replace(" ", "_"), m.group(2), ""
        if value.startswith('"'):
            try:
                read, end = json.JSONDecoder(strict=False).raw_decode(value)
                if value[end:].strip(" \t\r,}]"):       # that mark stands inside the value
                    raise ValueError
                value = str(read)
            except ValueError:      # an escape JSON does not know, or it goes on below
                said = re.sub(r'"[\s,}\]]*$', '', value[1:])
                below = m.group(3) if said == value[1:] else ""
                value = re.sub(r'\\(["\\/nt])', lambda c: {"n": "\n", "t": "\t"}.get(
                    c.group(1), c.group(1)), said)
        else:
            value = value.rstrip(" \t\r,{}[]")
        value = _counted(value) if key == "SEVERITY" else value
        return f"{key}: {_plain_name(value) if key == 'FINDING_ID' else value}{below}"
    # 1 key on a line, but none that a value holds between its own marks. Where the marks of a
    # line do not pair, they do not tell: there only the name of a field begins a line.
    names = "|".join((*CANONICAL_FIELDS, *_FIELD_ALIASES, "FOLLOW", "TITLE")).replace("_", "[_ ]")

    def keys(row: re.Match) -> str:
        paired = len(re.findall(r'(?<!\\)"', row.group())) % 2 == 0
        inside, key = (r'"(?:[^"\\]|\\.)*"', "[A-Za-z_ ]+") if paired else ("$^", names)
        return re.sub(rf'(?i)(?<=[{{,])[ \t]*(?="(?:{key})"\s*:)|({inside})',
                      lambda m: m.group(1) or "\n", row.group())
    text = re.sub(r"(?m)^.+$", keys, text)
    return re.sub(r'(?m)^[\s{\[,]*"([A-Za-z_ ]+)"\s*:[ \t]*(.*)([\s{}\[\],]*)$', line, text)


def _json_or_labelled(from_json: List[Finding], place: int, model_id: str,
                      round_idx: int, reply: str) -> List[Finding]:
    """The findings a reply declares, when it holds JSON that looks like findings.

    2026-12-24: the JSON arms run first and used to win outright, so a reply that
    QUOTED findings as test data (`[{"id": "F002", "severity": 0.8}]`) was read as
    that example, and the findings it declared on labelled lines were lost without
    a word. Whichever holds more findings with words in them is the reply's own
    list; on a tie it is the one that begins first, or 1 finding whose test quotes 1
    row of JSON is replaced by that row (seat `cc2`, 2026-12-27).
    """
    labelled = [f for f in _with_those_headed_by_name(
                    model_id, round_idx, reply, _parse_findings_core(model_id, round_idx, reply, json_arms=False))
                if f.finding_id != f"{model_id}_UNSTRUCTURED"]

    def worded(findings: List[Finding]) -> int:
        return sum(bool((f.description or "").strip()) for f in findings)
    more = worded(labelled) - worded(from_json)
    if more < 0 or more == 0 and not any(
            begins and at < place for at, *_, begins in (
                *_names_in(reply, model_id), *_headed_by_name(reply, model_id))):
        return from_json
    _log(f"  reply [{model_id}]: {len(from_json)} finding(s) quoted as JSON set "
         f"aside for the {len(labelled)} it declares on labelled lines")
    return labelled


#: 1 block of a repair as a reviewer writes it: its file, the old text, the new.
#: The new text may be empty: a block that only deletes lines was passed over, and
#: took the block after it with it, in 18 archived replies.
#: The opening line ends at its own line end, and SEARCH or OLD on it is a label, not a
#: file (seat `cc2`, 2026-12-26): a bare `<<<< SEARCH` was stored as a repair of the file
#: SEARCH that never applied to anything
#: (experimental_notes/evidence/the_10_repairs_2026-12-26/repairs_read_again.py).
_REPAIR_BLOCK = re.compile(
    r'^<{4,}[ \t]*(?:(?:SEARCH|OLD)\b[ \t]*)?([^\n]*?)[ \t]*$'
    r'\n(.*?)\n^={4,}[^\n]*$\n(.*?)\n?^>{4,}[^\n]*$',
    re.DOTALL | re.MULTILINE)

#: A fence round the whole old text and the whole new one is no part of the file, or stands
#: there on both sides of the change: the repair fits without it either way.
_FENCED_PART = re.compile(r'`{3,}\w*[ \t]*\n(.*?)\n?[ \t]*`{3,}', re.DOTALL)

#: A line that begins something else: another field, a verdict, a heading.
_NOT_THE_REPAIR = re.compile(
    r'\W{0,8}(?:FALSIF|CORROB|VERIF|FIND|CORRECTED|ALTERNATIVE|PROPOSED_FIX'
    r'|CONFIRM|CHALLENGE|EXTEND|MERGE)|\s*#|.*CDSFL_FIELD', re.IGNORECASE)


#: The line that sends a repair for a finding of the register, as the request asks
#: (`bench/dm/_sk_format.py:build_reformat_requests`), or the same as an envelope.
_SENT_FOR = re.compile(
    r"^[^\w\n]*(?:CDSFL_FIELD[^\w\n]+field=)?PROPOSED_FIX[^\w\n]+(?:id=)?"
    r"((?:C\d{4,}[^\w\n]+(?:and[^\w\n]+)?)*C\d{4,})[^\w\n]*$", re.MULTILINE)

_PLAIN_FIX = re.compile(r"^[^\w\n]*(?:PROPOSED_)?FIX\b[^\n]*$", re.MULTILINE)


#: A block of a repair as it is written, from its 1st mark to its last. It is looked for only
#: where a row of `<` begins: 12 rows of 80 in 1 reply took 24 s to read (seat `fable`).
_BLOCK_AS_WRITTEN = r'(?<!<)<{4,}(?!<)(?:(?!^<{4,})[\s\S])*?^>{4,}[^\n]*$'


def _outside(kept: str, pattern: str, change: Any, reply: str) -> str:
    """`reply` with `change` made where `pattern` matches, but not in a repair or in `kept`."""
    return re.sub(rf"(?m)({_BLOCK_AS_WRITTEN}{kept})|{pattern}",
                  lambda m: m.group(1) or change(m), reply)


def _without_bold(text: str) -> str:
    """`text` without markdown's bold marks. The 2 stars of a power, `n**2` or `x ** 2`, and
    those in `code` are none: until 2026-12-27 `z**2/(4*n**2)` in the words of a finding was
    stored as `z2/(4*n2)` (experimental_notes/evidence/the_10_repairs_2026-12-26/
    what_the_reader_lost.py).
    """
    return _outside(r"|`[^`\n]+`|(?<=[\w)\]])\*\*(?=-?[\d(])|(?<=\d)\*\*(?=-?[A-Za-z_])|(?<=[\w)\]] )\*\*(?= [\w(-])",
                    r"\*{2,}", lambda m: "", text)


def _without_marks(reply: str) -> str:
    """`reply` without markdown's bold marks (CC2 writes **SEVERITY:**) and fence lines
    (Gemini wraps its answer in ```text), the blocks of a repair left as they were written.

    Until 2026-12-27 `f(**kw)` in a repair became `f(kw)`, and bold words and listings in the
    old text of a repair lost their marks. The gate on repairs refused 119 archived repairs of
    reviewed texts because their old text was not in the file; in 118 it had been changed here
    (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py).
    """
    reply = _without_bold(reply)
    for fence in (r'^\s*```\w*\s*\n?', r'^\s*```\s*$'):
        reply = _outside("", fence, lambda m: "", reply)
    return reply


def _same_repair(between: str) -> bool:
    """Does the block after these lines belong to what stands before them?"""
    lines = [ln for ln in between.split("\n")       # a fence, ```python too, is no words
             if ln.strip(" \t\r`") and not re.match(r"\s*`{3,}", ln)]
    return len(lines) <= 1 and not any(map(_NOT_THE_REPAIR.match, lines))


def repair_of(text: str) -> Tuple[str, str, int, int]:
    """The repair that begins with the 1st block in `text`: (as it is stored,
    its file, blocks written, blocks kept).

    A repair may change several places, each in a block of its own. Until
    2026-12-26 the 1st was stored and no line said that there were more
    (pf:e6d2c7da85dd, found by the orchestrator of the bounded run). 1,406 of
    6,607 archived findings with a block wrote several. Since September a repair
    of which only the 1st block was stored failed its own test in 57 of 82
    trials, against 31 of 271 for the others; tried again on the files that
    still stand as they were, 9 of 12 such repairs pass once they are whole
    (experimental_notes/evidence/the_10_repairs_2026-12-26/repair_blocks.py).

    A later block belongs to the same repair when at most 1 line of words stands
    between them, and none that begins another field: an ALTERNATIVE, a block
    that a test quotes and the next finding's stand further off or behind a
    label. It ends at a block for lines that an earlier one changes, because the
    steps that apply a repair take all of it or nothing.
    """
    # A block may begin on the line of its label, `FIX: <<<< SEARCH a.py`.
    text = re.sub(r'(?im)^(\W*(?:PROPOSED[\s_-]*)?FIX\b[^\n<`]*)(?=<{4,})', r'\1\n', text, count=1)
    found = list(_REPAIR_BLOCK.finditer(text))
    kept: List[Tuple[str, str, str]] = []
    end = 0
    for block in found:
        old, new = (re.sub(r"\A(?:[ \t]*\n)+|\s+\Z", "", part) for part in block.group(2, 3))
        # The blanks before both 1st lines go; what 1 has more is part of the change.
        both = os.path.commonprefix([re.match(r"[ \t]*", part).group()
                                     for part in (old, new or old)])
        old, new = old.removeprefix(both), new.removeprefix(both)
        fenced = [_FENCED_PART.fullmatch(part) for part in (old, new)]
        if all(fenced):
            old, new = (part.group(1).strip() for part in fenced)
        if kept and (not _same_repair(text[end:block.start()])
                     or any(old in o or o in old for _, o, _ in kept)):
            break
        kept.append(((block.group(1) or "").strip(), old, new))
        end = block.end()
    # Without a file it is for the file under review, and is stored in the same form: the
    # steps that apply a repair do not read `<<<< OLD`, the form it had until 2026-12-26.
    return ("\n".join(
        f"{f'<<<< SEARCH {where}'.rstrip()}\n{old}\n==== REPLACE\n{new}\n>>>>"
        for where, old, new in kept),
        next((where for where, _, _ in kept if where), ""), len(found), len(kept))


def _repair_to_store(text: str, name: str, model_id: str) -> Tuple[str, str]:
    """`repair_of(text)` as (what is stored, its file); says so when blocks are left out."""
    repair, where, written, kept = repair_of(text)
    if kept < written:
        _log(f"  repair of {name} [{model_id}]: {written} blocks written, the first {kept} kept")
    return repair, where


def _repair_under(label: re.Match, text: str) -> str:
    """The repair that begins right below the line `label` of `text`, or ""."""
    block = _REPAIR_BLOCK.search(text, label.end())
    if block and _same_repair(text[label.end():block.start()]):
        return repair_of(text[block.start():])[0]
    return ""


def repair_sent_for(cid: str, reply: str) -> str:
    """The repair that `reply` sends for the finding `cid` of the register, or ""."""
    found = (_repair_under(label, reply) for label in _SENT_FOR.finditer(reply)
             if cid in re.findall(r"C\d+", label.group(1)))
    return next(filter(None, found), "")


def _repair_beside_the_marks(owner: str, reply: str, model_id: str) -> str:
    """The repair that stands under a plain FIX behind a field mark of `owner`, or "".

    All 12 archived findings that were made of marks and had none for the repair had
    written it so, and it was lost (pf:104fc2f654a0, found by the orchestrator of the
    bounded run;
    experimental_notes/evidence/the_10_repairs_2026-12-26/repairs_beside_marks.py).

    The text behind its last mark runs to the end of the reply, so a FIX counts only until
    the reply turns to another finding. The repair of the next one, or 1 sent for a finding
    of the register, was filed under this one as well (both seats, joint round of 2026-12-26).
    """
    mine = _plain_name(_strip_redundant_vendor_prefix(owner, model_id)).upper()
    marks = extract_field_envelopes(reply)[0]
    ends = [mark.start for mark in marks[1:]] + [len(reply)]
    for mark, end in zip(marks, ends):
        text = reply[mark.end:end] if mark.owner == owner else ""
        turns = [place for place, name, begins in _names_in(text, model_id)
                 if begins and name.upper() != mine]
        turns += [line.start() for rule in (_SENT_FOR, VERDICT_LINE_RE, NUMBER_FIRST_RE)
                  for line in rule.finditer(text)]
        for label in _PLAIN_FIX.finditer(text, 0, min(turns, default=len(text))):
            repair = _repair_under(label, text)
            if repair and not re.search(r"\bC\d{4,}\b", label.group()):
                return repair
    return ""


def _parse_findings_core(model_id: str, round_idx: int, response: str, *,
                         json_arms: bool = True) -> List[Finding]:
    """Extract structured findings from model response.

    Parser priority (first match wins):
      1. JSON array    — ChatGPT GPT-5.4 format: [{"FINDING_ID": ...}, ...]
      2. Tuple format  — Gemini/ChatGPT: (F001, 0.9, 5, 0.8, "desc", "fix", TRUE)
      3. Marker format — CC2/Codex: FINDING_ID: F001\\nSEVERITY: 0.9\\n...
      4. Bare ID       — ChatGPT: F001\\nSEVERITY: 0.9\\n...
      5. Fallback      — Single unstructured finding from raw text

    Handles:
    - Markdown bold markers (**FINDING_ID**: ...)
    - Underscores/hyphens (Finding_ID, Finding-ID, finding_id)
    - Text flaw classes mapped to integers
    - Various separator styles (: vs = vs -)
    - Triple-backtick code fences (Gemini)
    - _FOLLOW companion entries (ChatGPT FFF) — filtered from JSON

    No model is penalised for format variation.
    """
    findings: List[Finding] = []
    _reply = response       # as it came: `_json_or_labelled` reads it again

    # PANEL REPAIR 2026-09-01: keep the pre-strip text. The fence strip below
    # promotes a heading written INSIDE a ``` fence to a top-level heading, so
    # arm 4b must be able to tell the two apart.
    _unfenced_src = re.sub(r'\*{2,}', '',
                           re.sub(r'```.*?```', '', response, flags=re.S))

    # The lines that head a finding by its name alone (`_with_those_headed_by_name` reads it).
    # Each ends the one above: a finding that stated no severity had taken that of the next
    # one (54 of 15,000 made-up replies,
    # experimental_notes/evidence/the_cells_2026-12-28/made_up_replies_again.txt).
    named = {_without_bold(response[at:end]).strip()
             for at, end, *_ in _headed_by_name(response, model_id)}

    def headed_by_name() -> List[int]:
        return [m.start() for m in re.finditer(r"(?m)^.+", response) if m.group().strip() in named]

    response = _without_marks(response)

    # Exp 40 fix 1B.3: DeepSeek often emits findings as markdown H3 headers
    # of the form '### Finding N: Title' followed by FIND/FOLLOW/ANALYSE/FIX
    # blocks without explicit FINDING_ID/SEVERITY/FLAW_CLASS markers. Parse
    # this by converting the header into synthetic marker lines that the
    # downstream marker-format parser (Format 3 below) recognises. Default
    # severity 0.7 (above CRITICAL threshold so the finding isn't lost to
    # autoimmune filtering), default flaw_class 1 (generic).
    #
    # Since 2026-12-27 the defaults stand only for what the reviewer did not state: the
    # first SEVERITY of a finding is the one that is read, so 0.88 under such a heading was
    # filed as 0.7. And a finding with a name of its own, in the heading or below it,
    # is filed under that name alone: Gemini and DeepSeek write both, and each such finding
    # was filed a 2nd time as F001, at 0.7, with nothing but its title
    # (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py).
    numbered = re.compile(r'^###\s+Finding\s+(\d+)\s*:\s*(.+?)$', re.MULTILINE | re.IGNORECASE)
    names = [place for place, _, begins in _names_in(response, model_id) if begins]
    names += [at for at in headed_by_name() if not numbered.match(response, at)]
    ends = sorted([*names, *(h.start() for h in numbered.finditer(response)), len(response)])
    titles: Dict[str, str] = {}         # of the findings that say more below their heading

    def _deepseek_header_adapter(m: 're.Match') -> str:
        end = next(end for end in ends if end > m.start())
        body = response[m.end():end]
        words = re.search(r"(?im)^\W*(?:DESCRIPTION|FIND)\b\W*\w", body)
        if end in names and not words and not re.search(
                r"(?im)^\W*(?:SEVERITY|FLAW.CLASS|ABSTRACTION.INDEX|(?:PROPOSED.)?FIX)\b", body):
            return m.group()
        name, title = f"F{int(m.group(1)):03d}", m.group(2).strip()
        if words:
            titles[name] = title

        def stated(label: str, default: str, value: str = r"\d*\.?\d+") -> str:
            line = re.search(rf"(?im)^\W*{label}\W*[:=\-]\W*({value})", body)
            return line.group(1) if line else default
        return (f"\nFINDING_ID: {name}\n"
                + (_severity_in_title(title, body) or f"SEVERITY: {stated('severity', '0.7')}\n")
                + f"FLAW_CLASS: {stated('flaw.?class', '1', '.+')}\n"
                f"ABSTRACTION_INDEX: {stated('abstraction.?index', '0.6')}\n"
                + ("" if words else f"DESCRIPTION: {title}\n"))
    response = numbered.sub(_deepseek_header_adapter, response)

    # ── 1. JSON ──────────────────────────────────────────────────────
    # Must run FIRST: the quotes around its keys break every other pattern (run 5 lost 29
    # findings of ChatGPT). Every list is looked at, not only the 1st: Codex writes lists of
    # messages before its findings (Exp 30).
    if json_arms:
        findings, place = _json_findings(_reply, model_id, round_idx)
        if findings:
            return _json_or_labelled(findings, place, model_id, round_idx, _reply)

    # ── 2. Tuple-format parser ───────────────────────────────────────
    # (F001, 0.9, 5, 0.8, "description", "fix", TRUE)
    # or with prefixed IDs: (LB_R2_F001, 0.88, 5, 0.42, "desc", "fix", "TRUE")
    # CX P-pass: DOTALL removed — tuples are single-line.
    tuple_pattern_quoted = re.compile(
        r'\(([A-Z0-9_]*F\d{2,4}),\s*'
        r'([\d.]+),\s*'
        r'(\d+),\s*'
        r'([\d.]+),\s*'
        r'"([^"]*(?:\\"[^"]*)*)"\s*,\s*'
        r'"([^"]*(?:\\"[^"]*)*)"\s*,\s*'
        r'"(TRUE|FALSE|True|False|true|false)"\s*\)',
    )
    tuple_pattern_bare = re.compile(
        r'\(([A-Z0-9_]*F\d{2,4}),\s*'
        r'([\d.]+),\s*'
        r'(\d+),\s*'
        r'([\d.]+),\s*'
        r'"([^"]*(?:\\"[^"]*)*)"\s*,\s*'
        r'"([^"]*(?:\\"[^"]*)*)"\s*,\s*'
        r'(TRUE|FALSE|True|False|true|false)\s*\)',
    )
    tuple_matches = list(tuple_pattern_quoted.finditer(response))
    if not tuple_matches:
        tuple_matches = list(tuple_pattern_bare.finditer(response))
    if tuple_matches:
        for m in tuple_matches:
            fid = m.group(1).strip()
            severity = max(0.0, min(1.0, float(m.group(2))))
            flaw_class = max(1, min(8, int(m.group(3))))
            abstraction = max(0.0, min(1.0, float(m.group(4))))
            description = m.group(5).replace('\\"', '"')
            proposed_fix = m.group(6).replace('\\"', '"')
            target_file = _infer_target_file(description, proposed_fix)
            verified = m.group(7).upper() == "TRUE"
            full_id = _compose_finding_id(fid, model_id)
            findings.append(Finding(
                finding_id=full_id,
                model_id=model_id,
                round_idx=round_idx,
                flaw_class=flaw_class,
                severity=severity,
                abstraction_index=abstraction,
                description=description,
                proposed_fix=proposed_fix,
                target_file=target_file,
                verified=verified,
                origin_type="model",
            ))
        return findings

    # ── 3/4. Marker and bare ID parsers ──────────────────────────────
    heads = [h.start() for h in numbered.finditer(response)]     # each ends the finding above
    for place, name, begins in _names_in(response, model_id):
        if begins:
            heads.append(place)
        elif re.search(r"F\d{2,4}", name):
            _log(f"  no new finding [{model_id}]: {name} is named inside a line")
    heads = sorted([*heads, *headed_by_name()])
    blocks = [response[a:b] for a, b in zip([0, *heads], [*heads, len(response)])]

    # If no FINDING_ID markers, try bare F### format
    matched_primary = [
        b for b in blocks
        if b.strip() and re.match(_FINDING_ID, b.strip())
    ]
    use_bare = False
    if len(matched_primary) == 0:
        bare_blocks = [part for b in blocks for part in re.split(
            r'(?m)(?=^\*{0,2}F\d{2,4}\*{0,2}\s*:?\s*$)', b
        )]
        matched_bare = [
            b for b in bare_blocks if b.strip()
            and re.match(
                r'\*{0,2}F\d{2,4}\*{0,2}\s*:?\s*',
                b.strip().split('\n')[0],
            )
        ]
        if len(matched_bare) > 0:
            blocks = bare_blocks
            use_bare = True

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        first_line = block.split('\n')[0].strip()
        if use_bare:
            bare_match = re.match(
                r'\*{0,2}(F\d{2,4})\*{0,2}\s*:?\s*$', first_line
            )
            if not bare_match:
                continue
        else:
            if not re.match(_FINDING_ID, block):
                continue
            bare_match = None

        fid_match = re.search(rf'{_FINDING_ID}(.+?)(?:\n|$)', block)
        if not fid_match and bare_match:
            fid_match = bare_match
        # A number, and not `[\d.]+`: `SEVERITY: 0.9.` and `severity=...` were no number to
        # `float`, the error left this function, and the runner threw the whole reply away
        # and asked again (DeepSeek, 2026-04-03, bench/logs/baseline_confer_run9_20260403).
        # And the number, or its label, may stand in backticks, as in 16 findings of Codex, or
        # behind its word, `HIGH (0.75)` (CC2): 0.5 is no answer to that (`what_the_reader_lost.py`).
        # Only a word of severity: behind any word `severity = min(1.0, s)` in a repair gave 1.0
        # to a finding that states none (seat `cc2`, 2026-12-27).
        # And none of what a bracket says of another finding, `(FINDING_ID: F003, SEVERITY: 0.6)`.
        own = re.sub(rf"\([^()\n]*{_FINDING_ID}[^()\n]*\)", "", block)
        sev_match = re.search(
            r'\*{0,2}[Ss][Ee][Vv][Ee][Rr][Ii][Tt][Yy]\*{0,2}'
            rf'\s*[:=\-][\s*`]*(?:(?:(?i:{"|".join(_WORD_SEVERITY)})[^\w\n]{{0,3}})+(?=\d?\.\d))?'
            r'(\d*\.?\d+)', own
        )
        fc_match = re.search(
            r'\*{0,2}[Ff][Ll][Aa][Ww][\s_-]*[Cc][Ll][Aa][Ss][Ss]\*{0,2}'
            r'\s*[:=\-]\s*(.+?)(?:\n|$)', own
        )
        ai_match = re.search(
            r'\*{0,2}[Aa][Bb][Ss][Tt][Rr][Aa][Cc][Tt][Ii][Oo][Nn][\s_-]*'
            r'[Ii][Nn][Dd][Ee][Xx]\*{0,2}\s*[:=\-][\s*`]*(\d*\.?\d+)', own
        )
        # DESCRIPTION or FIND (CC2 uses FIND: instead of DESCRIPTION:)
        #
        # REPAIRED 2026-08-17. The previous form fired the `block[:200]` fallback
        # at line ~814 on 844 of 5592 archived finding blocks (15.1%), and that
        # fallback does not truncate a description — it SUBSTITUTES the raw schema
        # header for it, so the stored "description" is `FINDING_ID: F006\nSEVERITY:
        # 0.80\nFIND: <first ~130 chars>`. Every downstream consumer then reads
        # metadata as though it were the claim, including the location-keyed
        # convergence count (reference_runner_v3.py:4288) and the CC2 verification
        # prompt (:6271).
        #
        # THREE INDEPENDENT CAUSES, each fixed by one clause below.
        #
        # 1. THE `|$` BRANCH WAS UNREACHABLE. `block = block.strip()` above is the
        #    only assignment to `block` before this point, and the lookahead spelled
        #    `\n\s*$`: a newline, then whitespace, then end. `strip()` has already
        #    removed every trailing newline, so no such position can exist. The
        #    author's intent — "or the description runs to the end of the block" —
        #    never once executed. `\Z` replaces it and needs no preceding newline.
        #
        # 2. THE SEPARATOR CLASS WAS `[:=\-]`. CC2 writes `FIND.` and `FIND —`.
        #    Widened to include the full stop and both dashes.
        #
        # 3. MARKDOWN HEADING STYLE HAD NO SEPARATOR AT ALL. Gemini and Codex emit
        #    `## FIND` / `#### FIND` on its own line, then the claim. The label is
        #    now allowed to be followed by a newline instead of a separator — but
        #    ONLY when it starts a line, optionally behind `#`/`*` markers. That
        #    line anchor is load-bearing: without it, the word "find" in ordinary
        #    prose would start a match.
        #
        # THE TERMINATOR SET GAINS EXACTLY TWO LABELS — FALSIFIER and TARGET_FILE —
        # and nothing else. Both are separate schema fields extracted elsewhere
        # (`_FALSIFIER_BLOCK_RE`, and the TARGET_FILE search below), so text after
        # them was never part of the claim. Without them, `\Z` runs the description
        # straight through the falsifier's Python: 190 archived descriptions ended
        # up containing their own falsifier source, whose import lines and symbol
        # names then feed `finding_locations` and manufacture locations the finding
        # never claimed. With them, that falls to 44.
        #
        # TWO WIDER CANDIDATES WERE REJECTED ON MEASUREMENT, not taste. Ending the
        # description at ANY following ALL-CAPS label recovered the same 312 blocks
        # but SHORTENED 870 that parse correctly today — `EVIDENCE:` and `IMPACT:`
        # are part of the claim in this corpus, not the next field. Ending it at a
        # code fence shortened 834.
        #
        # MEASURED over every archived finding block the parser accepts (5592, after
        # this function's own `_structurally_valid_fid` and code-leak guards):
        # matches rise 4748 -> 5060 (84.9% -> 90.5%), 312 recovered, ZERO blocks
        # that matched before now fail. Of the 4748 matching both ways, 4734 are
        # byte-identical, 9 gain text — two from a previously EMPTY capture, 0 ->
        # 966 and 0 -> 3989 chars — and 5 shrink: two because the un-anchored old
        # pattern had begun matching inside a fenced code sample and swallowed 5439
        # characters of Python, three because it had swallowed a FALSIFIER section.
        # All five are corrections.
        desc_match = re.search(
            r'(?:^|\n)[ \t]*[#*]{0,4}[ \t]*'
            r'(?:[Dd][Ee][Ss][Cc][Rr][Ii][Pp][Tt][Ii][Oo][Nn]'
            r'|[Ff][Ii][Nn][Dd])\*{0,2}'
            r'[ \t]*(?:[:=–—.\-][ \t]*|\n)\s*(.+?)'
            # Until 2026-12-29 any line that began with `prop`, `veri`, `foll` or `find` ended the words: 134 of the
            # 12,666 stored findings lost the rest of theirs at `finding = ...`, `verified += 1`, `propagates to`.
            r'(?=\n\s*\*{0,2}(?:PROP|VERI|FOLL|FIND|(?i:FALSIFIER|TARGET[_ ]FILE'
            r'|(?:PROPOSED[\s_-]*FIX|VERIFIED|FOLLOW|FIND(?:ING[\s_-]*ID)?)\*{0,2}[ \t]*(?:[:\u2013\u2014-]|\n)))|\Z)',
            block, re.DOTALL
        )
        ver_match = re.search(
            r'\*{0,2}[Vv][Ee][Rr][Ii][Ff][Ii][Ee][Dd]\*{0,2}'
            r'\s*[:=\-]\s*(TRUE|FALSE|true|false|True|False)', block
        )
        # Extract PROPOSED_FIX — try chevron format first, then freeform
        # CC2 uses labels: <<<< OLD / ==== NEW / >>>>
        # Up to a repair for a finding that is on record already: that one is
        # not this finding's (`repair_sent_for` reads it).
        own = _SENT_FOR.split(block, maxsplit=1)[0]
        repair, repair_file = _repair_to_store(
            own, fid_match.group(1) if fid_match else "a finding", model_id)
        # PROPOSED_FIX or FIX (CC2 uses FIX: instead of PROPOSED_FIX:). FIX begins a line, or a sentence in capitals: until
        # 2026-12-29 it counted anywhere, so "the fix-evaluation pipeline", "pre-fix: wrong" and `mktemp(suffix=".json")`
        # began a repair (evidence/the_cells_2026-12-28/heads_read_again.py).
        fix_match = re.search(
            r'(?:(?m:^)(?:[^\n]*\|)?[^\w\n"\']*(?:\d+[.)]?[^\w\n"\']*)?|(?<=[.!?)] )(?=\**FIX\b)|(?=[Pp][Rr][Oo][Pp][Oo][Ss][Ee][Dd]))'
            r'\*{0,2}(?:[Pp][Rr][Oo][Pp][Oo][Ss][Ee][Dd][\s_-]*)?'
            r'[Ff][Ii][Xx]\*{0,2}\s*[:=\-]\s*(.+?)'
            r'(?=\n\s*(?:\*{0,2}(?:[Vv][Ee][Rr][Ii]|[Ff][Ii][Nn][Dd]|'
            r'[Ff][Aa][Ll][Ss][Ii]|[Cc][Oo][Rr][Rr][Oo])|$)|\Z)',      # \Z: the last words of an answer (2026-12-29)
            own, re.DOTALL
        )

        finding_id = (_name_given(fid_match.group(1), model_id) if fid_match
                      else f"F{len(findings)+1:03d}")
        if not finding_id:
            continue

        # Exp 40 fix 1a (post-continuation 15 May 2026): structural
        # finding-ID validation. See `_structurally_valid_fid` helper at
        # module top for rationale + the four other parser paths that
        # call the same helper. Mangled-ID class documented in
        # `experimental_notes/Exp40_Continuation_Postmortem_2026-05-15.md`
        # Anomaly 2.
        if not _structurally_valid_fid(finding_id):
            _say_dropped(finding_id, model_id)
            continue
        severity = float(sev_match.group(1)) if sev_match else _severity_unstated(finding_id, model_id, block)
        flaw_class = _parse_flaw_class(fc_match.group(1)) if fc_match else 1
        abstraction = float(ai_match.group(1)) if ai_match else 0.5
        description = (desc_match.group(1).strip() if desc_match
                       else _bounded_description(block))
        if finding_id in titles:
            description = f"{titles[finding_id]}\n{description}"
        # Chevron format preferred: captures old→new as structured diff
        # P4: extract TARGET_FILE from block (explicit field or chevron hint)
        tf_match = re.search(
            r'[Tt][Aa][Rr][Gg][Ee][Tt][\s_-]*[Ff][Ii][Ll][Ee]\s*[:=\-]\s*(\S+)',
            block
        )
        explicit_tf = tf_match.group(1).strip() if tf_match else ""

        if repair:
            proposed_fix = repair
            # Chevron file hint is target_file if no explicit field
            if not explicit_tf and repair_file:
                explicit_tf = repair_file
        elif fix_match:
            proposed_fix = fix_match.group(1).strip()
        else:
            proposed_fix = ""
        target_file = _infer_target_file(description, proposed_fix, explicit_tf)
        verified = (
            ver_match.group(1).upper() == "TRUE" if ver_match else False
        )

        severity = max(0.0, min(1.0, severity))
        abstraction = max(0.0, min(1.0, abstraction))
        flaw_class = max(1, min(8, flaw_class))

        # P3 fix (Exp 38): skip findings whose description is actually a
        # verdict declaration (Gemini produces "CONFIRM C0042 — ..." as a
        # finding). Check if description starts with a verdict keyword +
        # canonical ID — that's a verdict, not a new finding.
        _VERDICT_AS_FINDING = re.match(
            r'\s*(?:CONFIRM|CHALLENGE|EXTEND|MERGE|REOPEN)\s+C\d{4}',
            description
        )
        if _VERDICT_AS_FINDING:
            continue

        full_id = _compose_finding_id(finding_id, model_id)
        findings.append(Finding(
            finding_id=full_id,
            model_id=model_id,
            round_idx=round_idx,
            flaw_class=flaw_class,
            severity=severity,
            abstraction_index=abstraction,
            description=description,
            proposed_fix=proposed_fix,
            target_file=target_file,
            verified=verified,
            origin_type="model",
        ))

    # ── 4b. Markdown-header findings (PANEL REVISION) ────────────────
    # Rewrite `### F001 — title` into the marker form the arms above
    # already parse, then re-enter the parser. This reuses the PROVEN
    # extraction (DESCRIPTION/FIND, FLAW_CLASS, ABSTRACTION_INDEX,
    # PROPOSED_FIX incl. chevrons, TARGET_FILE inference, VERIFIED)
    # instead of re-implementing a lossy subset of it.
    if not findings:
        # DISCOVERY, NEW FINDING and the seat's own name, since 2026-12-24: the
        # archived stand-in seats head whole findings that way.
        _MD_HDR = re.compile(
            r'^[ \t]{0,3}#{1,6}[ \t]*'
            r'(?:(?i:(?:NEW[ \t]+)?(?:FINDING|DISCOVERY))[ \t]*[\u2014\u2013:\-]?[ \t]*)?'
            r'([\w:\-]*F\d{2,4})\b'
            r'[ \t]*[\u2014\u2013:.\-]?[ \t]*(.*)$', re.M)
        _hits = [h for h in _MD_HDR.finditer(response)
                 if h.group(0).strip() in _unfenced_src
                 and re.fullmatch(r'F\d{2,4}', _strip_redundant_vendor_prefix(
                     h.group(1), model_id))]
        # Same guard the fallback applies: a round-review/summary that cites
        # canonical registry ids is not a new finding (exp43 C0040).
        if _hits:
            _parts, _prev = [], 0
            _seen = set()
            for _i, _m in enumerate(_hits):
                _fid = _strip_redundant_vendor_prefix(_m.group(1), model_id)
                _title = (_m.group(2) or "").strip()
                _end = _hits[_i + 1].start() if _i + 1 < len(_hits) else len(response)
                _end = min([_end, *(at for at in headed_by_name() if at > _m.start())])
                _body = response[_m.end():_end]
                # A WITHDRAWAL IS NO FINDING (seat `fable`, 2026-12-24). The stand-in
                # seats head one with their own full name, `### Codex-SIM_F201 (C0022)
                # — WITHDRAWN`, and since that name is a heading here it was read as
                # a finding: 3 of the 145 names the archive gained, each registered a
                # 2nd time beside the finding it withdrew, 1 with the words and the
                # falsifier of the `CONFIRM C0009` section below it. It still ends the
                # finding above it; it only mints nothing.
                # Since 2026-12-28 the words that `_headed_by_name` goes by tell it here as well,
                # `### F003 / C0012 — CONFIRMED` or `### F003 — fixed` for instance.
                if _NO_NEW_ONE.search(_title):
                    _log(f"  not read as a finding [{model_id}]: {_fid}, headed {_title[:60]}")
                    continue
                # PER-HEADING CONTENT TEST (CC2, panel round 2, 2026-09-01).
                # The reply-level review guard was the wrong instrument at the
                # wrong granularity: measured over 5,698 archived replies it was
                # the SOLE suppressor exactly once, and that one case was a
                # genuine blind first-pass review it deleted. The unit here is a
                # HEADING, so the question must be asked of a heading.
                #
                # It also closes a defect no guard variant touched: `#{1,6}`
                # matches a PYTHON COMMENT, so a pasted tool transcript
                # containing `# F001: Check the pruning logic` minted spurious
                # sev-0.5 findings -- 12 of them across two
                # falsifier_matrix_2026-06-06 replies, real models, June 2026.
                # A filed finding always carries a schema field in its body; a
                # recap line and a code comment carry none.
                if not re.search(
                        r'(?:^|\n)[ \t]*[#*]{0,4}[ \t]*'
                        r'(?:SEVERITY|FLAW_CLASS|ABSTRACTION_INDEX|DESCRIPTION'
                        r'|FIND|FOLLOW|ANALYSE|ANALYZE|FIX|PROPOSED_FIX'
                        r'|TARGET_FILE|VERIFIED|FALSIFIER)\b',
                        _body, re.I):
                    continue
                if _fid in _seen:          # a summary table repeating a heading
                    continue               # must not mint a second finding
                _seen.add(_fid)
                _has_desc = re.search(
                    r'(?:^|\n)[ \t]*[#*]{0,4}[ \t]*(?:DESCRIPTION|FIND)\b',
                    _body, re.I)
                _parts.append(
                    f"\nFINDING_ID: {_fid}\n"
                    + _severity_in_title(_title, _body)
                    + ("" if _has_desc else f"DESCRIPTION: {_title}\n")
                    + _body)
            if _parts:
                _synth = "".join(_parts)
                if "FINDING_ID:" in _synth:
                    _md = _parse_findings_core(model_id, round_idx, _synth)
                    # Title carries the claim when the body's own field is thin; its words stay behind it.
                    # Keyed through the SAME composition the parser used, or
                    # every lookup misses once a vendor token is stripped.
                    _tmap = {_compose_finding_id(m.group(1), model_id): (m.group(2) or "").strip()
                             for m in _hits}
                    import dataclasses as _dc
                    for _f in _md:
                        _t = _tmap.get(_f.finding_id, "")
                        if _t and len(_f.description) < len(_t):
                            _f = _dc.replace(_f, description=_bounded_description(
                                _t if _f.description in _t else f"{_t}\n{_f.description}"))
                        findings.append(_f)

    # ── 4c. JSON that Python cannot read ─────────────────────────────
    # Its row begins a line or follows `[` or `:`, with no backtick before it on that line. Code
    # that builds 1, `rows.append({"finding_id": "F001", "severity": 0.9`, quoted by a reply that
    # declares no finding, was filed at 0.9 (seat `cc2`, 2026-12-27).
    if not findings and json_arms and re.search(
            r'(?im)^(?:[^`\n]*[\[:])?[\s\[,]*\{[^{}]*"finding_id"\s*:[^{}]*,\s*"severity"\s*:', _reply):
        lines = re.sub(r"(?ms)^FINDING_ID: \w*_FOLLOW.*?(?=^FINDING_ID: |\Z)", "",
                       _json_as_lines(_reply))             # a companion of another entry (ChatGPT)
        findings = _attach_falsifiers(
            [f for f in _parse_findings_core(model_id, round_idx, lines, json_arms=False)
             if not f.finding_id.endswith("_UNSTRUCTURED")
             and not f.description.startswith("FINDING_ID:")], lines)  # cut off before its words
        _log(f"  reply [{model_id}]: JSON that breaks off or holds an error, "
             f"{len(findings)} finding(s) read line by line")

    # ── 5. Fallback ──────────────────────────────────────────────────
    # Suppress fallback if the response contains verdict lines — verdict-only
    # responses are valid in star/blackboard topology adaptive rounds. The same
    # reader as the run's own, so a reply cannot count as verdicts in 1 place and
    # as an unread finding in the other.
    _has_verdicts = bool(verdict_lines(response))
    # FIX 3 (Exp 43 C0040, 2026-07-22): also suppress fallback for
    # registry-referential prose — a round-review/summary that cites
    # canonical registry IDs (C0040-class leak: DeepSeek's "Round 8
    # Review" cross-referencing C0019/C0020/... registered as a finding
    # at sev 0.3 with no falsifier, then blocked the gate as "contested").
    # A genuine unstructured NEW finding describes a defect; it does not
    # cite canonical C-ids (models use local F-ids) and is not headed
    # "Round N Review"/"Review Summary". Findings with the proper schema
    # are unaffected — this touches only the last-resort fallback.
    # Adversarial-pass repair (2026-07-27): scan for C-ids only OUTSIDE fenced
    # code — a genuine unstructured finding may quote patch code containing
    # C-id comments (proven historical case: exp36 r43 Codex evidence-tampering
    # finding, later CONFIRMED as C0211, carries C-ids only inside ``` fences).
    # (fences may already be unwrapped by earlier normalisation, leaving the
    # quoted patch code inline — so also drop comment-style lines, where quoted
    # C-id references live in the historical case.)
    _prose_only = "\n".join(
        _l for _l in re.sub(r'```.*?```', '', response, flags=re.S).splitlines()
        if not _l.lstrip().startswith(('#', '//')))
    _is_registry_prose = bool(
        re.search(r'\bC\d{4}\b', _prose_only)
        # Same Summary-anchored trigger as arm 4b (Fable, round 2). Measured:
        # fixing this branch's `**` blind spot alone changed NOTHING across
        # 2,505 replies, and deleting the branch entirely changed exactly one
        # reply -- it was suppressing debris created by the other guard's own
        # mistake. The C-id prose branch below is what fired on exp43 C0040.
        or re.search(r'^\s*(?:[#*]+\s*)?(?:(?:Round\s+\d+\s+)?Review\s+Summary'
                     r'|Summary\s+of\s+Round\s+\d+|Round\s+\d+\s+Summary)\b',
                     response.strip()[:80], re.IGNORECASE)
    )
    # A reply that says it found nothing files nothing, unless a line of it begins with a field,
    # or it says so of the rest only: `No further findings.` below faults in plain words.
    _unread = (not findings and not _has_verdicts and not _is_registry_prose
               and len(response.strip()) > 50)
    if _unread and found_nothing(response, whole=True) and not re.search(rf"(?m)^{_FIELD}", response):
        _log(f"  reply [{model_id}]: files nothing, it says it has nothing to file")
    elif _unread:
        findings.append(Finding(
            finding_id=f"{model_id}_UNSTRUCTURED",
            model_id=model_id,
            round_idx=round_idx,
            flaw_class=1,
            severity=0.3,
            abstraction_index=0.3,
            description=_bounded_description(response),
            verified=False,
            origin_type="model",
        ))

    # ── Falsification gate ───────────────────────────────────────────
    # Findings without falsification evidence are marked unverified and
    # flagged. The FALSIFICATION section must contain a concrete attempt
    # to disprove the claim — not just "VERIFIED: TRUE".
    _FALSIF_MARKERS = re.compile(
        r'(?:FALSIF(?:ICATION|IER|IED)'
        r'|ATTEMPT(?:ED)?[\s_-]*TO[\s_-]*(?:BREAK|DISPROVE[DN]?|REFUTE[DN]?)'
        r'|DISPROVE[DN]?\s+by|REFUTE[DN]?\s+by'
        r'|COUNTER[\s_-]*EXAMPLE|WOULD[\s_-]*(?:BREAK|FAIL|DISPROVE)'
        r'|EDGE[\s_-]*CASE[\s_-]*(?:TEST|CHECK)'
        r'|BOUNDARY[\s_-]*(?:CONDITION|CHECK|TEST))',
        re.IGNORECASE
    )
    # ── Corroboration gate (independent of falsification) ─────────
    # R_k numerical computation markers. The CORROBORATION section must
    # contain quantitative self-assessment, not qualitative-only claims.
    _CORROB_MARKERS = re.compile(
        r'(?:CORROBORATION\s*:'
        r'|R_k\s*[=≈≤≥<>]'
        r'|R_old\s*[=≈]'
        r'|R_(?:det|base)\s*[=≈]'
        r'|[ηη]\s*[·*×]\s*d\s*[·*×]\s*p'
        r'|q\s*=\s*[ηη]'
        r'|residual\s+risk)',
        re.IGNORECASE
    )
    for f in findings:
        combined_text = f.description + (f.proposed_fix or "")
        has_falsif = bool(_FALSIF_MARKERS.search(combined_text))
        has_corrob = bool(_CORROB_MARKERS.search(combined_text))
        object.__setattr__(f, 'falsification_present', has_falsif)
        object.__setattr__(f, 'corroboration_present', has_corrob)
        # Downgrade confidence — unfalsified findings get lower priority
        if f.verified and not has_falsif:
            object.__setattr__(f, 'verified', False)  # Self-certification without falsification

    return findings


# ─────────────────────────────────────────────────────────────────────────────
# Falsifier extraction ("tools decide" integration, 3 June 2026)
# ─────────────────────────────────────────────────────────────────────────────

# A FALSIFIER block is a per-finding fenced Python snippet:
#
#   FINDING: <one-line description>            (or  FINDING_ID: <id>)
#   FALSIFIER:
#   ```python
#   <runnable code that RAISES/prints FALSIFIED iff the defect is real>
#   ```
#
# The runner re-runs each block independently (see bench/falsifier_verify.py);
# the re-run result, not the model's prose, decides the verdict. Extraction is
# additive: a response with no FALSIFIER block leaves findings byte-identical.
# ── Closing fence must be ON ITS OWN LINE (fix, 12 August 2026) ──────────────
# The terminator was a bare ``` with a non-greedy capture, so extraction stopped
# at the FIRST triple-backtick anywhere in the block — including one inside the
# falsifier's own source. A falsifier that opens a markdown target and parses its
# fenced code blocks MUST mention the fence delimiter, so it truncated itself.
#
# Measured on the 2026-08-01 control run: five criticals (C0013-C0017) each
# carried a falsifier cut to exactly 134 characters, ending mid-literal at
# `re.findall(r'`, every one failing with "unterminated string literal" and
# recorded as ERROR. That is 5 of 22 criticals, 23%, silently lost.
#
# The selection pressure is the wrong way round: a falsifier that correctly opens
# and parses the target is destroyed, while one that pastes an inline copy of the
# code survives. The Exp 48-54 targets are all markdown, so this bites hardest
# exactly where the arc is going.
#
# Requiring the closing fence to sit alone on its line distinguishes a real fence
# from one quoted mid-line inside a string. Non-greedy is retained so that a
# response containing several FALSIFIER blocks still splits at the right places.
#: Counts the LABEL, wherever it appears -- the denominator a recovery rate needs.
#: Deliberately looser than the block patterns: a label with no fence at all is
#: still a label the model wrote and the parser did not turn into a falsifier.
_FALSIFIER_LABEL_COUNT_RE = re.compile(r"FALSIFIER:", re.IGNORECASE)

_FALSIFIER_BLOCK_RE = re.compile(
    r"FALSIFIER:\s*```(?:python|py)?[ \t]*\n(.*?)\n[ \t]*```[ \t]*(?=\r?\n|$)",
    re.DOTALL | re.IGNORECASE,
)
# TOLERANT COMPANION, added 2026-09-09. It is an ADDITION, not a replacement:
# results are UNIONED with _FALSIFIER_BLOCK_RE's, so it cannot lose a block the
# existing pattern already captures. Replacing the pattern outright was tried
# first and MEASURED WORSE -- a widened single regex recovered 4,867 blocks
# against the current 5,295, a net loss of 428 -- which is why this is a union.
#
# WHAT IT RECOVERS AND WHY. The existing pattern requires the fence to follow
# `FALSIFIER:` with nothing but whitespace between. Measured across 6,727
# archived reply files: of 6,363 labels with a fenced block within 3 lines, 5,282
# were captured and 1,081 missed, a 16.99% miss rate, Wilson [16.09%, 17.93%] --
# and 1,066 of those misses carry a DESCRIPTION between the label and the fence,
# which is the whole of the loss.
#
# WHY THE GAP IS CONSTRAINED. A looser version recovered 507 additional blocks of
# which 4 were the label appearing INSIDE test code (`assert "FALSIFIER:" not in
# minimal`), a 0.8% false-positive rate, Wilson [0.3%, 2.0%]. A false falsifier is
# worse than a missing one because the harness EXECUTES it. So the gap must open
# with a letter or bracket and carry no quote or backtick: a description, not a
# code fragment. That recovers 492 and excludes all 4, at a cost of 11 genuine
# blocks out of 6,363 (0.17%).
_FALSIFIER_BLOCK_DESCRIBED_RE = re.compile(
    r"FALSIFIER:[ \t]*(?P<gap>[A-Za-z(*\[][^\n`\"']{0,160})\n+[ \t]*"
    r"```(?:python|py)?[ \t]*\n(?P<code>.*?)\n[ \t]*```[ \t]*(?=\r?\n|$)",
    re.DOTALL | re.IGNORECASE,
)
# Captures the finding key (id or description text) that precedes a falsifier,
# so multiple falsifiers in one response can be matched to the right finding.
_FALSIFIER_LABELLED_RE = re.compile(
    r"(?:FINDING_ID|FINDING)\s*[:=]\s*(?P<key>.+?)\s*?\n"
    r".*?FALSIFIER:\s*```(?:python|py)?[ \t]*\n(?P<code>.*?)\n[ \t]*```[ \t]*(?=\r?\n|$)",
    re.DOTALL | re.IGNORECASE,
)


def extract_falsifiers(response: str) -> "tuple[dict, list]":
    """Pull FALSIFIER code blocks out of a raw model response.

    Returns ``(by_key, ordered)`` where:
      * ``by_key`` maps a normalised finding key (lowercased id or the first
        ~60 chars of the finding description) to its falsifier code, for
        id/description-aware association.
      * ``ordered`` is the list of falsifier code strings in document order,
        used as a positional fallback when key matching does not resolve.

    Pure text operation — no code is executed here.
    """
    by_key: dict = {}
    for m in _FALSIFIER_LABELLED_RE.finditer(response):
        key = (m.group("key") or "").strip().strip("`*\"' ").lower()
        code = (m.group("code") or "").strip()
        if key and code and key not in by_key:
            by_key[key[:60]] = code
    # UNION, ordered by position in the document so the positional fallback still
    # aligns with the order the findings were written in. A dict keyed on the
    # match start deduplicates the overlap between the 2 patterns.
    found: dict = {}
    for m in _FALSIFIER_BLOCK_RE.finditer(response):
        found[m.start()] = m.group(1).strip()
    for m in _FALSIFIER_BLOCK_DESCRIBED_RE.finditer(response):
        found.setdefault(m.start(), (m.group("code") or "").strip())
    ordered = [found[k] for k in sorted(found) if found[k]]
    return by_key, ordered


# ── Whose test is it? Its place in the reply says so (25 December 2026) ──────
#
# THE FAULT. The stand-in orchestrator found it on its first trial: a reviewer's
# test often went to another finding, or to none. `_FALSIFIER_LABELLED_RE` runs
# from a finding's first line to the NEXT label with a fence directly below it,
# also over the edge into the following finding, and it does not know a label
# that carries a description. A finding that is judged by another finding's test
# gets a wrong verdict, and nothing says so.
#
# THE REPAIR. A labelled block belongs to the finding named directly after its
# label, else to the finding whose opening line stands last above it. The 3 older
# steps stay as the fallback and hand out only what has no owner by its place.
#
# MEASURED by `scripts/where_each_test_went_2026-12-25.py`, over the archive and
# against 165 blocks that 6 readers had assigned without seeing either answer.

_PYTHON_TAGS = ("python", "py", "python3")
#: A fenced block that holds no line beginning with a fence, so that 1 stray
#: fence higher up cannot turn all later blocks inside out.
_FENCED_RE = re.compile(
    r"(?m)^[ \t]*```([^\n`]*)\n((?:(?![ \t]*```).*\n)*)[ \t]*```[ \t]*$")
#: The label in capitals near the start of a line, with or without a colon or a
#: description. Prose that mentions a falsifier has small letters before it.
_TEST_LABEL_RE = re.compile(r"(?m)^[^a-z\n]*FALSIFIER\b(.*)$")
#: The label written as the first line INSIDE the fence, in the 3 forms the
#: archive holds. Read as part of the test, it is a syntax error.
_LABEL_IN_FENCE_RE = re.compile(
    r"(?m)^([ \t]*```[^\n`]*\n)[ \t]*(FALSIFIER(?::[^\n]*|[ \t]*))\n"
    r"(?:(?:[ \t]*```[ \t]*\n)?\s*(?P<next>(?=```[A-Za-z]))|(?!\s*```))")
_ID_TOKEN = r"(?:[\w.-]+_)?[A-Z]{1,3}-?\d{2,4}(?!\w)"
#: The lines that open a finding's section: a field envelope, a FINDING_ID or
#: FINDING line, a heading that names an id, and a paragraph that begins with a
#: registry entry in bold. Reviewers answer entries below their own findings, and
#: the test in such a paragraph went to the last of these. A list item or a
#: sentence that names an entry opens nothing: 2 archived findings do that above
#: their own test.
_SECTION_OPENS_RE = re.compile(
    r"(?m)^<<<CDSFL_FIELD[^\n]*?\bid=[\"']?([\w.-]+)"
    r"|^[^\n]{0,24}?\bFINDING_ID\W{1,6}([\w.-]+)"
    r"|^(?:[^\n]{0,24}?\bFINDING\W{1,6}|#{1,6}[^\n]*?\b)(" + _ID_TOKEN + r")"
    r"|^\*\*(C\d{4})(?:\b[^\n*]{0,40}\*\*)?[ \t]*[—–:]")
#: Only DIRECTLY after the label is an id an address. Further on it is part of
#: the description, where the archive has rule codes such as F401 and CH-35.
_LABEL_NAMES_RE = re.compile(r"\W{0,8}(" + _ID_TOKEN + r")")


def _is_python(code: str) -> bool:
    """True when `code` compiles. Nothing is executed."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            compile(code, "<falsifier>", "exec")
        return True
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return False


def _label_before_its_fence(response: str) -> str:
    """The reply with every label that stands inside its fence put before it."""
    return _LABEL_IN_FENCE_RE.sub(
        lambda m: m.group(2) + "\n"
        + ("" if m.group("next") is not None else m.group(1)), response)


def _tests_by_place(ids: List[str], seat: str,
                    response: str) -> List[Tuple[str, str, bool]]:
    """``(id, code, literal)`` for every labelled block whose owner is known.

    `ids` are the reply's own findings without the seat's name; an owner that is
    not among them is a registry entry, or a finding the parser did not keep.
    `literal` says that the label stands alone on its line, as reviewers are asked
    to write it. Left out is a block that is no Python, and one without `assert`
    and without FALSIFIED: the checker could only ever read that as REFUTED.
    """
    def owner(token: str) -> str:
        token = _plain_name(_strip_redundant_vendor_prefix(token, seat)).upper()
        return next((i for i in ids
                     if re.match(re.escape(i) + r"(?![A-Z0-9])", token)), token)

    fences = list(_FENCED_RE.finditer(response))
    code_at = [f.span() for f in fences
               if f.group(1).strip().lower() in _PYTHON_TAGS]
    # Some reviewers put a finding's fields into a plain fence, so those count.
    # A line that begins with # inside any fence is a comment, not a heading.
    every_fence = [f.span() for f in fences]

    def counts(m) -> bool:
        spans = every_fence if m.group(0).startswith("#") else code_at
        return not any(a <= m.start() < b for a, b in spans)

    # `finding (FINDING_ID: F003, SEVERITY: 0.6), seen from g.` speaks of another finding.
    spoken_of = [at for at, name, begins in _names_in(response, seat)
                 if not begins and not re.match(r"C\d{4}", name)]
    opens = sorted([
        *((m.start(), next(filter(None, m.groups())))
          for m in _SECTION_OPENS_RE.finditer(response)
          if counts(m) and not (m.group(2) and any(m.start() <= at < m.end() for at in spoken_of))),
        *((at, name) for at, _, name, *_ in _headed_by_name(response, seat))])
    labels = [m for m in _TEST_LABEL_RE.finditer(response) if counts(m)]
    out: List[Tuple[str, str, bool]] = []
    unnamed: List[Tuple[int, int]] = []     # (place in `out`, start of the opening line above)
    for f in fences:
        label = next((m for m in reversed(labels) if m.end() <= f.start()), None)
        tag, code = f.group(1).strip().lower(), f.group(2).strip()
        if label is None or not ("assert" in code.lower() or "FALSIFIED" in code):
            continue
        gap = response[label.end():f.start()]
        if "```" in gap or len(gap.strip().splitlines()) > 3:
            continue
        if tag not in _PYTHON_TAGS and (tag or not _is_python(code)):
            continue
        named = _LABEL_NAMES_RE.match(label.group(1))
        above = [(at, name) for at, name in opens if at <= label.start()]
        who = named.group(1) if named else above[-1][1] if above else ""
        if who:
            if not named:
                unnamed.append((len(out), above[-1][0]))
            out.append((owner(who), code, not label.group(1).strip(" \t:*_`")))
    # THE TESTS STAND TOGETHER BELOW THE LAST FINDING: 2 or more different ones that name nobody,
    # while another finding of the reply has none at all. Their place then says that they follow
    # the last finding, not whose they are, and the first of them went to the last finding. A
    # wrong test gives a wrong verdict and nothing shows it; a missing one is counted and asked
    # for again. So nobody gets them, and they stay in the list so that the older steps hand them
    # to nobody either. No archived reply is written so: 0 of 1,984 with a label and a finding.
    # A registry entry answered below the tests has the last opening line, but is no finding.
    last = [at for at, name in opens if owner(name) in ids][-1:]
    tail = [i for i, at in unnamed if [at] == last]
    if len({out[i][1] for i in tail}) > 1 and set(ids) - {who for who, _, _ in out}:
        for i in tail:
            out[i] = ("", *out[i][1:])
    return out


def _falsifiers_by_key_or_position(findings: List[Finding],
                                   response: str) -> List[str]:
    """The reader as it stood until 25 December 2026: 1 text per finding.

    Association order: (1) exact finding-id match, (2) description-prefix match,
    (3) positional fallback (i-th finding gets the i-th falsifier block) only
    when block and finding counts line up well enough to be unambiguous.
    """
    by_key, ordered = extract_falsifiers(response)
    out: List[str] = []
    for idx, f in enumerate(findings):
        # (1) finding-id match — strip the model_id prefix the parser may add.
        fid = f.finding_id.lower()
        bare_fid = fid.split(f"{f.model_id.lower()}_", 1)[-1]
        code = by_key.get(fid) or by_key.get(bare_fid) or ""
        # (2) description-prefix match.
        if not code and f.description:
            code = by_key.get(f.description.strip().lower()[:60], "")
        # (3) positional fallback — only if labelled matching found nothing
        #     and the block count is not larger than the finding count (so we
        #     do not misalign a single finding against many stray blocks).
        if (not code and not by_key and len(ordered) <= len(findings)
                and idx < len(ordered)):
            code = ordered[idx]
        out.append(code)
    return out


def _attach_falsifiers(findings: List[Finding], response: str) -> List[Finding]:
    """Return findings enriched with any falsifier code found in ``response``.

    Each finding gets the test that stands in its own section or names it. Of
    several, 1 that is Python and stands directly under a bare label goes first.
    A finding with none by its place gets what the older steps find for it,
    unless the place says that this block is somebody else's.

    Frozen-safe, and no undeclared mark of the finding is lost. No-op when the
    reply carries no label.
    """
    if not findings or "FALSIFIER" not in response.upper():
        return findings

    response = _label_before_its_fence(response)
    seat = findings[0].model_id
    ids = [_strip_redundant_vendor_prefix(f.finding_id, seat).upper()
           for f in findings]
    placed = _tests_by_place(ids, seat, response)
    own: Dict[str, str] = {}
    for who, code, _ in sorted(
            placed, key=lambda p: (not _is_python(p[1]), not p[2])):
        own.setdefault(who, code)
    owned = {code for _, code, _ in placed}

    out: List[Finding] = []
    for f, me, older in zip(findings, ids,
                            _falsifiers_by_key_or_position(findings, response)):
        code = own.get(me) or ("" if older in owned else older)
        out.append(_replace_preserving_extras(f, falsifier_code=code)
                   if code else f)
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Field-label normalisation before parsing
#
# A model that emits `**FINDING_ID:** F001` instead of `FINDING_ID: F001`, or a
# word severity instead of a number, does not fail to parse — it parses as
# UNSTRUCTURED and silently takes the fallback defaults (severity 0.3, flaw
# class 1). That is worse than failing: a finding the model called CRITICAL is
# recorded at 0.3, below the 0.7 critical threshold, so it never enters the
# critical series that drives convergence. The finding is kept; its weight is
# lost, and nothing announces it.
#
# Measured 2026-07-31: 2 of 293 findings across the six completed experiments
# took that path, so historical impact is negligible. But Kimi K3 took it in one
# of two test dispatches, which is the concrete cost of a model that cannot be
# pinned to temperature 0 — the answer is stable, the FORMAT of the answer is not.
#
# Normalising here rather than widening every field regex keeps one place to
# look, and helps every model rather than one.
# Two orderings occur in the wild: `**LABEL:**` (colon inside the emphasis, which
# is what Kimi K3 produced) and `**LABEL**:` (colon outside). Match either.
_MD_LABEL = r"^[ \t]*\*{1,3}[ \t]*([A-Z][A-Z_]{2,19})[ \t]*:?[ \t]*\*{1,3}[ \t]*:?[ \t]*"
_WORD_SEVERITY = {
    "critical": "0.9", "severe": "0.9", "high": "0.75", "major": "0.75",
    "medium": "0.5", "moderate": "0.5", "low": "0.25", "minor": "0.2",
    "trivial": "0.1", "informational": "0.1", "info": "0.1", "none": "0.0",
}
_SEV_LINE = r"^(?i:(\s*SEVERITY\s*:\s*)([A-Za-z]+)\s*)$"
#: Where a line states a severity, at its head, behind a bar, below its heading or beside the name of a finding, and
#: the words that state it: they end at a comma, a dash, a full stop, or the bracket that is not theirs. What stands
#: inside field marks is read with them (`_envelope_field_changes`).
_SEV_STATED = (r"^((?:[^\n]*\|)?[^\w\n\"']*(?i:SEVERITY)\b[^\w\n\"':=]*[:=](?![^\w\n]*CDSFL_FIELD)[^\w\n\"'.]*"
               r"|[ \t]*#{1,6}[ \t]*(?i:SEVERITY)[ \t:]*\n\s*"
               r"|[^\w\n]*(?:\w+\W+)?[\w-]*\d[^\w\n]*\([^\w\n]*(?i:SEVERITY)\b[^\w\n\"'.]*)"
               r"((?:[^\n|;,.()\u2013\u2014-]|\.(?=\d)|(?<=\w)[\u2013-](?=\w)|\((?:[^()\n]|\([^()\n]*\))*\))+)")
#: How the run reads a severity (`count_severities_by`), and what a finding that states none is filed at.
_SEVERITY: Dict[str, Any] = {"counts_as": None, "unstated": 0.5}


class Unstated(float):
    """The level that a finding counts at while it states none. A number that carries this along: whatever puts a stated
    severity in its place takes the mark away with it (seat `cc2`, 2026-12-29)."""
    stated = False


def count_severities_by(counts_as: Any = None, unstated: float = 0.5) -> None:
    """Set how severities are read from now on: `counts_as(words)` gives the number that the words count as on the
    run's scale, or None where they mean no level of it. Without it every one is read as before 2026-12-28, when
    "8 (AIAG-VDA FMEA)" counted as 1.0 and "Grade 3 (CTCAE v6.0)" as 0.5, the value of a finding that states none.
    """
    _SEVERITY.update(counts_as=counts_as, unstated=Unstated(unstated) if counts_as else unstated)
    _normalise_field_labels.cache_clear()


def _counted(words: str) -> str:
    """The words that state a severity, with the number they count as in front, unless it stands there already."""
    counts = _SEVERITY["counts_as"](words) if _SEVERITY["counts_as"] else None
    first = re.match(r"\s*(\d*\.?\d+)", words)
    return words if counts is None or first and float(first.group(1)) == counts else f"{counts:g} {words}"


def _on_the_scale(m: re.Match) -> str:
    """A place that `_SEV_STATED` found, in the numbers of the run's scale; as it stands where these are its own."""
    said = _counted(m.group(3))
    return m.group() if said == m.group(3) else ("SEVERITY: " if "\n" in m.group(2) else m.group(2)) + said


def _severity_unstated(name: str, model_id: str, block: str = "") -> float:
    if _SEVERITY["counts_as"] and "field=SEVERITY" not in block:
        _log(f"  finding [{model_id}]: {name} states no severity that the run's scale knows, and counts as "
             f"{_SEVERITY['unstated']:g} until it is worked out")
    return _SEVERITY["unstated"]
_LABELS = "(FINDING_ID|SEVERITY|FLAW_CLASS|ABSTRACTION_INDEX)"
#: 4 other ways to write the fields of a finding, each with the lines it stands for (`\2` is its
#: 1st group, see `_outside`): the row of a table, a heading over its value, FIND_ID, and a
#: whole finding in 1 pair of brackets, `(F001, 0.95, 5, 0.38, DESCRIPTION: ..., VERIFIED: TRUE)`.
#: 38 archived findings are written so: 20 were never read, and 18 were filed at 0.5 whatever
#: they said (experimental_notes/evidence/the_cells_2026-12-28/heads_read_again.py).
_OTHER_FORMS = (
    (rf"^[ \t]*\|[ \t*`]*{_LABELS}[ \t*`]*\|[ \t*`]*(?![ \t*`])([^|\n]*)\|[ \t]*$", r"\2: \3"),
    (rf"^[ \t]*#{{1,6}}[ \t]*{_LABELS}[ \t:]*\n\s*([^\s#|]*\d[^\n]*)$", r"\2: \3"),
    (r"^([^\w\n]*)FIND_ID(?=[^\w\n]*[:=])", r"\2FINDING_ID"),
    (r"^\((?=.*VERIFIED:[ \t]*\w+\)[ \t]*$)(?:FINDING_ID:[ \t]*)?(\w*\d),[ \t]*"
     r"(?:SEVERITY:[ \t]*)?(\d?\.\d+|[01]),[ \t]*(?:FLAW_CLASS:[ \t]*)?(\d),[ \t]*"
     r"(?:ABSTRACTION_INDEX:[ \t]*)?(\d?\.\d+),[ \t]*(DESCRIPTION:.*?),?[ \t]*(PROPOSED_FIX:.*?),?[ \t]*"
     r"(VERIFIED:[ \t]*\w+)\)[ \t]*$",
     r"FINDING_ID: \2\nSEVERITY: \3\nFLAW_CLASS: \4\nABSTRACTION_INDEX: \5\n\6\n\7\n\8"),
)


@lru_cache(maxsize=4)
def _normalise_field_labels(response: str) -> str:
    """Strip markdown emphasis from field labels and map word severities.

    Idempotent, and a no-op on a response that already uses the plain form, so
    every previously-parsed response parses byte-identically.
    """
    if not response:
        return response
    # `**WARNING:**` in the old text of a repair stays: without its marks the text was not in
    # the file any more (seat `cc2`, 2026-12-27). So does what a test in Python holds.
    python = r"|^[ \t]*```py(?:thon)?\b[\s\S]*?^[ \t]*```"
    out = _outside(python, _MD_LABEL, lambda m: f"{m.group(2)}: ", response)
    for form, lines in _OTHER_FORMS:
        if re.search(form, out, re.MULTILINE):
            # The head of a table, `| FINDING_ID | STATUS |`, names no finding, nor does the card of 1 declared before.
            named = {name for _, name, begins in _names_in(out, "") if begins}
            out = _outside(python, form, lambda m: m.group() if m.group(2) == "FINDING_ID" and (
                not re.search(r"\d", m.group(3)) or _name_given(m.group(3), "") in named) else m.expand(lines), out)
    if _SEVERITY["counts_as"]:
        out = _outside(python, _SEV_STATED, _on_the_scale, out)
    return _outside(python, _SEV_LINE, lambda m: m.group(2) + _WORD_SEVERITY.get(
        m.group(3).lower(), m.group(3)), out)


#: Registration caps a description at 2,000 characters
#: (reference_runner_v3.py:1572), so keeping more here would be lost anyway.
_DESCRIPTION_LIMIT = 2000


def _bounded_description(text: str, limit: int = _DESCRIPTION_LIMIT) -> str:
    """Keep the whole description, and SAY SO on the rare occasion it is cut.

    FOUNDER RULING 2026-08-30: "Fix it now fully... Truncation has been the bane
    of this project from the outset. If this is a new route to, or a new kind of
    truncation, it should not be allowed to persist."

    THE TWO CUTS THIS REPLACES, both measured live on 2026-08-31 by running the
    parser rather than reading it:

      * ``block[:200]``    fired when a finding block carries no DESCRIPTION
                           field. 714 of 2,286 archived descriptions are exactly
                           200 characters.
      * ``response[:500]`` fired when a whole reply failed to parse at all.
                           661 are exactly 500.

    Together that is 1,375 of 2,286 -- 60.2%, Wilson CI [58.1%, 62.2%] -- sitting
    exactly on a cut. Both are FALLBACK paths, which is what makes them worst:
    they fire precisely when a model's reply did not match the expected shape,
    so the finding we understand least is the one we recorded least of.

    A well-formed DESCRIPTION field was never truncated here and still is not:
    verified at 900 characters in and 900 out.

    KNOWN AND ACCEPTED CONSEQUENCE: this changes how replies are parsed mid-arc.
    Experiments 40-49 were recorded under the cut and later ones will not be, so
    any measure derived from description TEXT is not comparable across that line.
    The founder took that trade deliberately.
    """
    t = (text or "").strip()
    if len(t) <= limit:
        return t
    return (t[:limit]
            + f" [...TRUNCATED at {limit:,} of {len(t):,} characters]")


def falsifier_intake_telemetry(response: str) -> dict:
    """What the intake parser SAW against what it RECOVERED, for one reply.

    TASK 9.3. His ruling: "Study the parser behaviour in the next simulated run
    and report." The parser could not be studied by a run, because it returned
    blocks and kept no record of what it passed over -- a recovery rate needs a
    denominator and there was none.

    `labels_seen` counts `FALSIFIER:` labels in the raw text. `blocks_recovered`
    counts what `extract_falsifiers` returns. Their difference is the drop, per
    reply, and it is the quantity every figure in task 2.1 is made of: 26 of 69
    across a run, 1 of 9 in the round that halted.

    PURE TEXT, NO EXECUTION, AND IT DECIDES NOTHING. No gate reads it and no
    status turns on it; it only records what was already happening unobserved.

    SINCE 25 DECEMBER 2026 THE DIFFERENCE IS AN UPPER BOUND ON THE DROP. The
    reader looks at a test's place in the reply first (`_tests_by_place`) and so
    also hands over blocks that `extract_falsifiers` does not know.
    """
    text = response or ""
    labels = len(_FALSIFIER_LABEL_COUNT_RE.findall(text))
    # THE FAIR DENOMINATOR, and the raw one alone would overstate the drop.
    # `FALSIFIER:` occurs in prose too -- a directive quoting the word, a model
    # writing "FALSIFIER: none". Those are labels nobody could recover a block
    # from. The 2.1 measurement used labels with a fenced block WITHIN 3 LINES,
    # and that is the population a recovery rate is honestly over. Both are
    # reported: the raw count bounds the drop above, this one measures it.
    _lines = text.splitlines()
    _fenced = 0
    for _i, _l in enumerate(_lines):
        if "falsifier:" not in _l.lower():
            continue
        # LOOK AHEAD, BUT STOP AT THE NEXT LABEL. A bare `FALSIFIER: none`
        # sitting immediately above a fenced one would otherwise borrow that
        # fence and be counted as recoverable, inflating the fair denominator
        # and understating recovery. Found by a test that constructed exactly
        # that adjacency; on real replies the 2 are usually separated by prose,
        # which is why it survived the archive measurement unnoticed.
        for _j in range(_i, min(_i + 4, len(_lines))):
            if _j > _i and "falsifier:" in _lines[_j].lower():
                break
            if "```" in _lines[_j]:
                _fenced += 1
                break
    by_key, ordered = extract_falsifiers(response or "")
    strict = len({m.start() for m in _FALSIFIER_BLOCK_RE.finditer(response or "")})
    tolerant = len({m.start() for m in
                    _FALSIFIER_BLOCK_DESCRIBED_RE.finditer(response or "")})
    recovered = len(ordered)
    return {
        "labels_seen": labels,
        "labels_with_a_fence_within_3_lines": _fenced,
        "blocks_recovered": recovered,
        "dropped": max(0, labels - recovered),
        "recovery_rate_over_raw_labels": (recovered / labels) if labels else None,
        "recovery_rate_over_fenced_labels": (
            (recovered / _fenced) if _fenced else None),
        "by_pattern": {"strict": strict, "tolerant_companion": tolerant},
        # The tolerant companion was ADDED, never substituted, so a block it
        # alone recovers is a block the strict pattern lost. That number is the
        # 2026-09-09 widening's own effect size, per reply.
        "recovered_only_by_the_companion": max(0, recovered - strict),
        "keyed": len(by_key),
        "_decides_nothing": True,
    }


# ─────────────────────────────────────────────────────────────────────────────
# FIELD ENVELOPE OVERLAY — the unambiguous reader, consulted first (2026-10-04)
# ─────────────────────────────────────────────────────────────────────────────
#
# WHY IT IS AN OVERLAY AND NOT A SIXTH PARSER ARM. The 5 arms above are
# first-match-wins: a JSON reply returns before the marker arm runs. A field
# envelope is not a rival FORMAT, it is an unambiguous DELIMITER that a seat may
# put around any field of any shape -- so a reply can be a JSON array whose
# CORROBORATION arrives in an envelope, or a markdown reply with 2 findings in
# prose and a 3rd in envelopes. Making it a 6th arm would force a choice between
# the two and lose whichever lost. Overlaying keeps both.
#
# THE RULE, in one line: an enveloped field WINS, and nothing else is touched.
# A field the envelope did not supply keeps exactly the value the arms above
# computed, and a finding the envelope never mentions is byte-identical. Measured
# over 326 archived seat replies, none of which carry an envelope: 326 of 326
# parse identically with this overlay in place
# (`scripts/field_envelope_measurement_2026-10-04.py`, section 3).

#: `dataclasses.replace` rebuilds through `__init__` and therefore DROPS any
#: attribute set by `object.__setattr__` -- which is how `corroboration_present`
#: is stored, since it is not a declared field of `Finding`. Overlaying with a
#: bare `replace` would silently clear it, and a flag that disappears when an
#: unrelated field is edited is the shape of defect this project keeps finding.
_FINDING_DECLARED_FIELDS = frozenset(
    f.name for f in __import__("dataclasses").fields(Finding))


def _replace_preserving_extras(f: Finding, **changes: Any) -> Finding:
    """`dataclasses.replace`, plus the undeclared attributes it would lose."""
    import dataclasses as _dc
    extras = {k: v for k, v in vars(f).items()
              if k not in _FINDING_DECLARED_FIELDS}
    out = _dc.replace(f, **changes)
    for k, v in extras.items():
        object.__setattr__(out, k, v)
    return out


def _norm_fid(value: Any) -> str:
    """The same normalisation `validate_round_rk` uses to pair ids."""
    return re.sub(r'[^a-z0-9]', '', str(value or '').lower())


def _envelope_field_changes(
    fields: Dict[str, str],
) -> Tuple[Dict[str, Any], List[str]]:
    """Turn one owner's enveloped fields into `Finding` keyword changes.

    Returns ``(changes, rejected)``. A SCALAR THAT DOES NOT PARSE IS REJECTED
    RATHER THAN COERCED: a severity of `high` or `<0.0 to 1.0>` leaves the
    severity the arms above computed and is named in `rejected`, because an
    envelope that silently wrote 0.0 would be worse than no envelope at all.
    `_normalise_field_labels` already maps the WORD severities this project has
    actually observed (critical/high/medium/low), so a word reaching here is one
    nothing recognises.
    """
    changes: Dict[str, Any] = {}
    rejected: List[str] = []

    if "SEVERITY" in fields:
        try:
            stated = _envelope_scalar(fields["SEVERITY"])
            if _SEVERITY["counts_as"]:              # `0.7 (7-8 high)`, as the question shows it
                stated = _counted(stated).partition(" ")[0]
            changes["severity"] = max(0.0, min(1.0, float(stated)))
        except (TypeError, ValueError):
            rejected.append("SEVERITY")
    if "FLAW_CLASS" in fields:
        changes["flaw_class"] = max(
            1, min(8, _parse_flaw_class(_envelope_scalar(fields["FLAW_CLASS"]))))
    if "ABSTRACTION_INDEX" in fields:
        try:
            changes["abstraction_index"] = max(0.0, min(1.0, float(
                _envelope_scalar(fields["ABSTRACTION_INDEX"]))))
        except (TypeError, ValueError):
            rejected.append("ABSTRACTION_INDEX")
    if "DESCRIPTION" in fields:
        changes["description"] = _bounded_description(fields["DESCRIPTION"])
    if "PROPOSED_FIX" in fields:
        changes["proposed_fix"] = fields["PROPOSED_FIX"].strip()
    if "CONSTRAINT_CLASS" in fields:
        #: ★ REJECTED, NEVER COERCED, which is this function's own stated
        #: discipline applied to a 2-valued field. The directive admits exactly
        #: HARD and SOFT (`cdsfl_operational.md` section 11); anything else is a
        #: seat saying something the vocabulary has no room for, and writing
        #: "" or guessing HARD would be worse than recording nothing. A rejected
        #: value is NAMED so the reply can be inspected.
        _cc = _envelope_scalar(fields["CONSTRAINT_CLASS"]).strip().upper()
        if _cc in ("HARD", "SOFT"):
            changes["constraint_class"] = _cc
        else:
            rejected.append("CONSTRAINT_CLASS")
    if "VERIFIED" in fields:
        word = _envelope_scalar(fields["VERIFIED"]).upper()
        if word in ("TRUE", "FALSE"):
            changes["verified"] = word == "TRUE"
        else:
            rejected.append("VERIFIED")
    if "TARGET_FILE" in fields:
        changes["target_file"] = _envelope_scalar(fields["TARGET_FILE"])
    return changes, rejected


def _apply_field_envelopes(
    model_id: str, round_idx: int, response: str, findings: List[Finding],
) -> List[Finding]:
    """Overlay enveloped fields onto parsed findings; mint the ones nothing found.

    Three things happen, and each is additive:

    1. OVERLAY. An envelope whose `id=` identifies a finding the arms above
       already produced replaces that finding's enveloped fields and no others.
    2. MINT. An envelope set that carries a DESCRIPTION and matches no parsed
       finding becomes a new finding. DESCRIPTION is the bar because a finding is
       a CLAIM: an owner carrying only, say, a CORROBORATION envelope is an
       enrichment for a finding stated in prose, not a finding of its own, and
       minting one would manufacture a claim the seat never made.
    3. THE UNSTRUCTURED FALLBACK STANDS DOWN when the envelope read something.
       That fallback's own precondition is `not findings` -- it exists for a reply
       that parsed into nothing -- and the existing code already stands it down
       when the reply carries regex verdicts. Extending the same stand-down to
       enveloped findings and enveloped verdicts applies its intent rather than
       withdrawing it: without this, a reply written ENTIRELY in envelopes would
       be recorded twice, once correctly and once as a severity-0.3 blob of its
       own raw text.

    `falsification_present` and `corroboration_present` are raised to True by a
    non-empty FALSIFICATION or CORROBORATION envelope and NEVER lowered, so the
    marker scan in `_parse_findings_core` cannot lose a positive it already found.
    """
    if not response or FIELD_BEGIN_PREFIX not in response:
        return findings
    by_owner = fields_by_owner(response)
    if not by_owner:
        # Headers present but all refused. `envelope_telemetry` carries the
        # reasons; a run that logs them tells the seat what to correct.
        return findings

    # Index the parsed findings by id, and by id with the model prefix removed,
    # because a seat writes `F001` while the parser mints `CC2_F001`. An
    # AMBIGUOUS key is not an identification, so a key reached by more than 1
    # finding is dropped rather than guessed -- the rule `validate_round_rk`
    # adopted on 2026-10-03 after positional pairing validated the wrong
    # arithmetic.
    counts: Dict[str, int] = {}
    index: Dict[str, int] = {}
    for i, f in enumerate(findings):
        fid = str(getattr(f, "finding_id", "") or "")
        bare = fid[len(model_id) + 1:] if fid.startswith(f"{model_id}_") else fid
        for key in {_norm_fid(fid), _norm_fid(bare)}:
            if not key:
                continue
            counts[key] = counts.get(key, 0) + 1
            index.setdefault(key, i)
    ambiguous = {k for k, n in counts.items() if n > 1}

    out = list(findings)
    minted = declared = 0
    for owner, fields in by_owner.items():
        changes, rejected = _envelope_field_changes(fields)
        if rejected:
            # EVERY REFUSAL IS LOUD, which is the convention the corrected-copy
            # section set and the reason this return value is read rather than
            # discarded: a rejection list nothing consumes is an addition nothing
            # reaches. The seat wrote an envelope correctly and put something
            # unreadable inside it, and that is exactly the case worth saying out
            # loud, because the envelope was supposed to remove the guesswork.
            _log(f"  field envelope: {model_id} {owner} -- payload not readable "
                 f"for {', '.join(rejected)}; the value from the prose parse "
                 f"stands")
        if "VERDICT" in fields and not verdicts_from_fields({owner: fields}):
            _log(f"  no verdict read [{model_id}]: {owner} says "
                 f"{_envelope_scalar(fields['VERDICT'])[:40]!r}, and that is none of "
                 f"the 5 keywords or names no finding of the registry")
        has_falsif = bool((fields.get("FALSIFICATION") or "").strip())
        has_corrob = bool((fields.get("CORROBORATION") or "").strip())
        key = _norm_fid(owner)
        if key not in index:        # `id=GEMINI_F004` under a heading `Gemini-SIM_F004`
            name = owner if "description" in changes else fields.get("FINDING_ID") or owner
            key = _norm_fid(_compose_finding_id(name, model_id))
        idx = None if key in ambiguous else index.get(key)

        if idx is not None:
            target = out[idx]
            if changes:
                # TARGET_FILE is re-inferred when the envelope changed the text
                # it is inferred FROM, so an enveloped description does not keep
                # a file guessed off the prose it replaced.
                if "target_file" not in changes and (
                        "description" in changes or "proposed_fix" in changes):
                    changes["target_file"] = _infer_target_file(
                        changes.get("description", target.description),
                        changes.get("proposed_fix", target.proposed_fix),
                        target.target_file)
                target = _replace_preserving_extras(target, **changes)
                out[idx] = target
            if has_falsif:
                object.__setattr__(target, "falsification_present", True)
            if has_corrob:
                object.__setattr__(target, "corroboration_present", True)
            continue

        if "description" not in changes:
            continue
        # A DECLARED CONVERGENCE IS NO FINDING (seat `fable`, 2026-12-24, the panel
        # round after the one below). A seat that finds nothing material says CONVERGED
        # and why, as its directive asks, and the stand-in seats put that into a
        # DESCRIPTION envelope under a name of their own making: `R1_CONVERGED`,
        # `CODEXSIM_CONVERGENCE`, `CC_CONVERGED`, `C_round4_convergence`, the 4
        # archived. Each is 1 plain word, so each was minted at severity 0.5 and
        # registered OPEN in the round its seat said nothing was new; 2 ended
        # CONFIRMED and 2 CORROBORATED. The name cannot tell them apart from a
        # finding, and neither can the first word (2026-12-26): 2 seats of the
        # orchestrator run wrote CONVERGENCE DECLARATION and CONVERGENCE DECLARED,
        # which were filed, and a finding that began `CONVERGED flag is set` would
        # have been thrown away. What the envelope lacks can: a finding says how
        # grave it is, how to test it or how to repair it, and a declaration none of
        # the 3. It stands the fallback down like a minted finding: the envelope
        # read something.
        if (re.search(r"\bCONVERG", " ".join(changes["description"].split()[:3]), re.I)
                and "SEVERITY" not in fields and not has_falsif
                and not (fields.get("PROPOSED_FIX") or "").strip()):
            _log(f"  not read as a finding [{model_id}]: {owner}, a declaration of "
                 f"convergence with no severity, test or repair")
            declared += 1
            continue
        # THE SAME STRUCTURAL GATE THE 5 ARMS APPLY, mirrored rather than
        # skipped. `_structurally_valid_fid` is called on the MODEL-WRITTEN id in
        # every one of arms 1, 1b, 2, 3 and 4 before the prefix is added, and a
        # mint that bypassed it would be a 6th route to the mangled-id class
        # documented in `Exp40_Continuation_Postmortem_2026-05-15.md` Anomaly 2.
        # The OVERLAY path above is deliberately not gated: matching an existing
        # finding creates no id, so a seat writing a prefixed alias such as
        # `Fable-SIM_F609` can still enrich a finding that already exists.
        # The seat's own name is taken off only in front of a finding number (seat
        # `fable`, 2026-12-24). Taken off any owner, `id=CC2-SIM-CONVERGE`, a seat's
        # declaration that the review has CONVERGED, became the finding `CONVERGE`:
        # registered OPEN and counted as new in the round the seat said nothing was.
        _bare = _plain_name(_strip_redundant_vendor_prefix(owner, model_id))
        if not (_structurally_valid_fid(owner) or (
                _structurally_valid_fid(_bare) and re.search(r"\d{2}|F_\d", _bare))):
            _say_dropped(owner, model_id)
            continue
        fid = _compose_finding_id(owner, model_id)
        # AND NEVER MINT A SECOND FINDING UNDER AN ID THAT IS ALREADY TAKEN.
        # It can only happen when `idx` came back None because the key was
        # AMBIGUOUS -- 2 parsed findings normalising to the same key -- and
        # minting then would put a third row under a colliding `finding_id`.
        # `{f.finding_id: f for f in findings}` silently overwriting on a shared
        # id is a defect this project has already paid for (Exp 40 continuation,
        # 2026-05-15), and the panel that produced it also diagnosed it.
        if any(str(getattr(f, "finding_id", "")) == fid for f in out):
            continue
        verified = bool(changes.get("verified", False))
        if not changes.get("proposed_fix"):
            changes["proposed_fix"] = _repair_beside_the_marks(owner, response, model_id)
        new = Finding(
            finding_id=fid,
            model_id=model_id,
            round_idx=round_idx,
            flaw_class=changes.get("flaw_class", 1),
            severity=changes["severity"] if "severity" in changes else _severity_unstated(fid, model_id),
            abstraction_index=changes.get("abstraction_index", 0.5),
            description=changes["description"],
            proposed_fix=changes.get("proposed_fix", ""),
            target_file=changes.get("target_file") or _infer_target_file(
                changes["description"], changes.get("proposed_fix", "")),
            # SAME RULE AS THE ARMS ABOVE: self-certification without a
            # falsification attempt does not count as verified.
            verified=verified and has_falsif,
            origin_type="model",
        )
        object.__setattr__(new, "falsification_present", has_falsif)
        object.__setattr__(new, "corroboration_present", has_corrob)
        out.append(new)
        minted += 1

    # ONE EXTRACTION, NOT TWO. `by_owner` is already in hand, so the verdict
    # check reads it rather than re-scanning the reply -- 2 scans of 1 text
    # are 2 representations of 1 truth with no comparator.
    if minted or declared or verdicts_from_fields(by_owner):
        out = [f for f in out
               if str(getattr(f, "finding_id", "")) != f"{model_id}_UNSTRUCTURED"]
    return out


def _with_those_headed_by_name(model_id: str, round_idx: int, response: str,
                               findings: List[Finding]) -> List[Finding]:
    """`findings`, and those of `response` that are headed by their name alone.

    Each gets its label and is read like any other. A line `- F001 (severity 0.9): words` with
    no field below is a finding only where the whole reply would be filed as 1 unreadable
    block: beside others it tells of an older one, or sums up. `withdrawn` for words does so too.
    """
    heads = _headed_by_name(response, model_id)
    ends = sorted([*(at for at, _, begins in _names_in(response, model_id) if begins),
                   *(at for at, *_ in heads), len(response)])
    read = {f.finding_id for f in findings} - {f"{model_id}_UNSTRUCTURED"}
    more: List[Finding] = []
    whole, lines = [], []
    for at, end, name, behind, begins in heads:
        if not begins or _compose_finding_id(name, model_id) in read:
            continue
        # The fields may be written as a list, `- **FIND**: ...` (DeepSeek, 13 April 2026).
        body = _outside("", r"^[ \t]*[-*\u2022][ \t]+(?=\**[A-Z_]{3,}\**[ \t]*:)", lambda m: "",
                        response[end:next(p for p in ends if p > at)])
        beside = re.match(_NUMBERS, behind)
        severity = f"SEVERITY: {beside.group(1)}\n" if beside and beside.group(1) else ""
        behind = behind[beside.end():] if severity else behind
        in_title = "" if severity else _severity_in_title(behind, body)
        title = behind.lstrip(" \t*:;,.|)\u2014\u2013-").rstrip(" \t*:|")
        if re.search(r"FLAW.CLASS|ABSTRACTION.INDEX", behind):      # no title, but more numbers
            severity, title = f"{severity}{behind}\n", ""
        words = re.search(
            r"(?im)^[^\w\n]*(?:DESCRIPTION|FIND)\**[ \t]*(?:[:=.\u2013\u2014-]|$)", body)
        text = "".join((f"FINDING_ID: {name}\n{severity or in_title}",
                        "" if words else f"DESCRIPTION: {title}", body))
        # With the severity beside the name it needs its words and a field right below: the fields further
        # down belong to something else, and `- F902 (severity 0.5): withdrawn.` is a line of a list.
        if re.search(rf"(?m)^{_FIELD}", body) and (
                not severity or words and re.match(rf"\n(?:[ \t]*\n){{0,2}}{_FIELD}", body)):
            whole.append((name, title if words else "", text))
        elif re.match(r"[\s)\]*]*[:\u2014\u2013-]", behind) and not _STANDS_NOW.match(title):
            lines.append((name, "", text))
    for name, title, text in whole or (lines if findings and not read and FIELD_BEGIN_PREFIX not in response else []):
        for f in _parse_findings_core(model_id, round_idx, text, json_arms=False):
            if f.finding_id == _compose_finding_id(name, model_id) and f.finding_id not in read:
                read.add(f.finding_id)
                more.append(_replace_preserving_extras(f, description=_bounded_description(
                    f"{title}\n{f.description}")) if title else f)
    return [f for f in findings if f.finding_id in read] + more if more else findings


def _say_what_began_none(model_id: str, response: str, findings: List[Finding]) -> None:
    """Name in 1 line of the log what looks like the head of a finding and began none.

    A name behind the label, or 1 at the head of a line with a field beside or below. Many
    head a verdict, which is read elsewhere; the rest is lost, and until 2026-12-28 nothing
    said so.
    """
    read = {f.finding_id for f in findings}
    heads = [(at, name) for at, name, begins in _names_in(response, model_id)
             if begins and re.search(r"\d", name)]
    heads += [(at, name) for at, _, name, *_ in _headed_by_name(
        response, model_id, field=f"(?:{_FIELD}|{_NUMBERS})")]
    lines = dict.fromkeys(
        re.sub("<<<CDSFL_FIELD[^>]*>>>", "", response[response.rfind("\n", 0, at) + 1:].split(
            "\n", 1)[0]).strip()[:60]
        for at, name in sorted(heads) if _compose_finding_id(name, model_id) not in read)
    if lines:
        _log(f"  begins no finding [{model_id}], though it looks like the head of one: "
             + "; ".join(map(repr, lines)))


def severities_stated(reply: str) -> int:
    """How many severities `reply` states: at the head of a line, behind a name there, or in JSON.

    The round holds it against the number of findings it read (`_say_if_fewer_read` in
    reference_runner_v3.py). What stands in a repair or in a Python listing does not count.
    """
    reply = re.sub(rf"(?m){_BLOCK_AS_WRITTEN}", "", _normalise_field_labels(reply))
    reply = _FENCED_RE.sub(
        lambda m: "" if m.group(1).strip().lower() in _PYTHON_TAGS else m.group(), reply)
    reply = re.sub(r"<<<CDSFL_FIELD(?:[^>\n]* field=(\w+)[^>\n]*|_END)>>>", r"\1: ", reply)
    name = r"(?i:NEW\W+)?(?i:FINDING\W+|DISCOVERY\W+)?(?:\w[\w-]*)?\d"
    lines = re.findall(rf"(?m)^(?:[^\w\n\"']*{name})?{_NUMBERS}", reply)
    return max(sum(map(bool, lines)), len(re.findall(r'"(?i:severity)"\s*:\s*"?\d', reply)))


#: The name of a claim of a text, with a hyphen that no name of a claim holds. DeepSeek writes U+2011 there in every run on
#: a text. Such a name named no place, and a finding without a place counts as a new one although it accuses the same claim
#: again (experimental_notes/evidence/the_cells_2026-12-28/claim_names_with_another_hyphen.py).
_CLAIM_WITH_ANOTHER_HYPHEN = re.compile("(?<![A-Za-z0-9])([A-Z]{2,3})[\u2010-\u2015\u2212\ufe58\ufe63\uff0d](?=\\d{2}(?!\\d))")


#: The words of an entry that takes an older finding back.
_TAKES_BACK = re.compile(
    r"(?i)\A[^\w\n]*(?:(?:DESCRIPTION|FIND|STATUS)\W{1,6})?(?:WITHDRAW(?:N|ING)?|RETRACT(?:ED|ING)?)\b(?:[^\w\n]*"
    r"(?:(?:my|this|the|own|finding)[ \t]+){0,3}(?:[\w-]+_)?[CF]-?\d|[ \t*]*(?:[.,;:|\u2013\u2014-]|$|by\b|as\b|per\b|since\b))")
#: What stands behind PROPOSED_FIX where nothing is to be repaired.
_NO_REPAIR = re.compile(r"(?i)\W*(?:none|n/?a|nil|nothing|not?|withdr[ae]w\w*|retract\w*)\b|\W*\Z"
                        r"|\W*(?:see|same|merged?|covered|handled|duplicate)\b[^\n]{0,40}\b[CF]-?\d")
#: What stands behind FINDING_ID where there is none.
_NO_NAME = re.compile(r"(?i)(?:.*_)?(?:NONE|NIL|NULL|N/?A|NO_?(?:NEW|NOVEL)?_?FINDINGS?)")


def _as_filed(model_id: str, findings: List[Finding]) -> List[Finding]:
    """`findings` without the entries that name no fault, the names of claims in their words written as the text does.

    No fault names 1 that takes an older finding back, 1 whose name is NONE, and at severity 0.1 or less (on no scale
    more than "no effect") 1 that says there is no fault.

    Each was listed as a new finding: 76 withdrawals in the stored answers, up to 7 in 1 (Gemini, exp42), and "No
    critical or high severity flaws found" in July's control run. With more than 2 new entries a round is not quiet, and
    6 archived rounds had that many only for such entries. The log names them
    (experimental_notes/evidence/the_cells_2026-12-28/quiet_answers.py).

    An entry with a repair of its own accuses something, whatever its 1st word: "Withdrawing my F001: the sum is right,
    but the unit is wrong", or "Retracted by 5 mm, the bolt no longer clears the flange" (both free seats). Only what
    takes a finding back at severity 0 stays out: 7 stored ones carry a block "to satisfy the schema parser".
    """
    kept, empty = [], []
    for f in findings:
        words = (f.description or "")[:300]
        back = _TAKES_BACK.search(words) or f.severity <= 0.1 and re.search(r"(?i)\b(?:withdr[ae]w|retract)", words)
        none = back or _NO_NAME.fullmatch(f.finding_id) or f.severity <= 0.1 and found_nothing(words)
        if none and not (back and f.severity <= 0.1):
            none = _NO_REPAIR.match(f.proposed_fix or "")
        (empty if none else kept).append(f)
    if empty:
        _log(f"  files nothing [{model_id}]: {len(empty)} entries take a finding back or name no fault: "
             + "; ".join(f"{f.finding_id} {' '.join((f.description or '').split())[:60]!r}"
                         for f in empty[:6]))
    return [_replace_preserving_extras(f, description=_CLAIM_WITH_ANOTHER_HYPHEN.sub(r"\1-", f.description))
            if _CLAIM_WITH_ANOTHER_HYPHEN.search(f.description or "") else f for f in kept]


def parse_findings(model_id: str, round_idx: int, response: str) -> List[Finding]:
    """Public finding parser: structured extraction plus falsifier attachment.

    Thin wrapper over :func:`_parse_findings_core` (the multi-format parser).
    After findings are parsed, any per-finding ``FALSIFIER:`` fenced Python
    block in the response is attached to ``finding.falsifier_code``. Behaviour
    is byte-identical to the core parser when the response carries no falsifier
    blocks, so existing experiments are unaffected.

    `_apply_field_envelopes` then overlays any `<<<CDSFL_FIELD ...>>>` envelope
    the reply carried. It returns the list unchanged when there is none, so a
    seat that never adopts the envelope is parsed exactly as it was before.

    Before it `_with_those_headed_by_name` adds the findings that are headed by their name
    without the label, and after it the log names what looks like the head of a finding and
    began none (2026-12-28). Then `_as_filed` leaves out the entries that name no fault, and
    names a claim as the text does (2026-12-29).
    """
    response = _normalise_field_labels(response)
    findings = _parse_findings_core(model_id, round_idx, response)
    findings = _with_those_headed_by_name(model_id, round_idx, response, findings)
    findings = _apply_field_envelopes(model_id, round_idx, response, findings)
    _say_what_began_none(model_id, response, findings)
    return _attach_falsifiers(_as_filed(model_id, findings), response)


# ─────────────────────────────────────────────────────────────────────────────
# Dispatch
# ─────────────────────────────────────────────────────────────────────────────

def _dispatch_worker(model_config, prompt, cdsfl_text, result_queue,
                     enable_tools=True, refuse_paid=False, panel_cwd=None, call=""):
    """Worker function for multiprocessing watchdog.

    ``enable_tools`` (GATED, default OFF) is forwarded to ``dispatch`` so the
    OpenAI-compatible routes get the execute_python tool loop when the
    falsifier gate is on. Default False keeps behaviour byte-identical.

    ``refuse_paid`` is the PARENT's answer to "am I refusing paid hosts?". This is
    the process that makes the call, and it starts fresh, so it must install the
    same block itself. Inside the ``try`` on purpose: a block that cannot be
    installed is reported as a failed call, never as permission to make one.

    ``panel_cwd`` is the PARENT's folder for the reviewers, for the same reason: it is
    kept per thread, and this process starts with none. Until 2026-12-27 it was not
    handed over, so the Claude seat of every paid run worked in the live repository,
    without the write protection, while the run's report named the staged folder.

    ``call`` is the PARENT's number of this call in the record of calls (`cost_ledger`): what this
    process sends and runs is written down under it.
    """
    try:
        if refuse_paid:
            install_paid_tripwire()
        if panel_cwd:
            set_panel_cwd(panel_cwd)
        if call:
            set_tool_log_sink(take_over(call))
        response = dispatch(model_config, prompt, cdsfl_text,
                            enable_tools=enable_tools)
        note("said", text=keep(response))       # here, or an answer refused as hollow is kept nowhere
        result_queue.put(("ok", response))
    except Exception as e:
        result_queue.put(("error", e))


def under_cdsfl(system: str, question: str) -> Tuple[str, str]:
    """(system prompt, question), with the full CDSFL text as the system prompt every time.

    The review hands it over itself. The calls beside it, which write a test, sweep, check or arbitrate, have a line of
    their own, or nothing: that line then opens the question.
    """
    folder = Path(__file__).parent / "directives" / "universal"
    core = (folder / "cdsfl_core_formal.md").read_text(encoding="utf-8")
    if core.split("\n", 1)[0] in (system or ""):
        return system, question
    operational = (folder / "cdsfl_operational.md").read_text(encoding="utf-8")
    return f"{core}\n\n{operational}", f"{system}\n\n{question}" if system else question


@recorded
def dispatch_to_model(
    model_config: ModelConfig,
    prompt: str,
    cdsfl_text: str,
    wall_clock_limit: float = 0,
    enable_tools: bool = True,
    require_substance: bool = False,
) -> tuple[str, float]:
    """Dispatch prompt to model, return (response_text, elapsed_seconds).

    Two-layer resilience (CX finding 5):
    Layer 1: httpx timeouts on each API client (already applied).
    Layer 2: multiprocessing watchdog — if the process exceeds wall_clock_limit
    seconds, it is forcibly terminated. Catches stuck sockets, GIL-holding
    C-extension blocks, and any other failure that httpx timeouts miss.
    Default wall_clock_limit = model timeout * 2.

    ``require_substance`` (GATED, default OFF) applies the SAME substance test the review
    panels apply, `experiment_11_orchestrator.verdict_is_substantive`. HIS RULING, 2026-10-07,
    repeated verbatim on each of 4 panel lessons: *"We should use it. Wire it in all simulated
    and real runners going forward."* His reasoning, in his own words: *"the panel refuses a
    reply that is merely non empty, because an error string, a usage notice or a holding note
    is answering without answering the question."*

    THE RISK WAS MEASURED BEFORE THIS WAS WIRED, not asserted away. Across **2,582 archived
    runner replies**, the predicate rejects **26, a proportion of 0.0101, Wilson [0.0069,
    0.0147]** -- and **20 of the 26 are EMPTY**, which are already failures rather than
    answers. Exactly 1 archived reply would be rejected while carrying a finding: 191
    characters with 1 finding, which is the holding-note case the test exists to catch. So this
    is not a convergence hazard, and saying it might be was overstated caution standing in for
    a measurement.

    IT RAISES RATHER THAN RETURNING A SENTINEL, because this function ALREADY raises on a
    timeout and on a process that exits without a result. A hollow reply is the same class of
    event -- the dispatch did not produce an answer -- so it belongs on the same path rather
    than on a new one. 13 of the 14 call sites in this repository sit inside `try/except`;
    the 14th, `_arb_dispatch` in reference_runner_v3.py:16152, is a closure invoked indirectly
    and is DELIBERATELY left on the default. That is why the parameter is opt-in: a default of
    True would change a path whose handling could not be traced statically.

    ``enable_tools`` (GATED, default OFF, 2026-06-03 "tools decide") is passed
    through the mp watchdog worker to ``dispatch``; when True the
    OpenAI-compatible routes run the execute_python tool loop. The nested
    subprocess (the execute_python sandbox) therefore launches from INSIDE this
    daemon worker process — the integration smoke test exercises exactly that
    path. Default False => byte-identical to prior behaviour.
    """
    import multiprocessing as mp

    # Pre-dispatch context validation — hard gate against model L budget
    estimated_chars = len(prompt) + len(cdsfl_text)
    estimated_tokens = estimated_chars / 3.5  # conservative chars-per-token
    model_L = model_context_ceiling(model_config)
    if estimated_tokens > model_L:
        raise ValueError(
            f"{model_config.label}: estimated {estimated_tokens:,.0f} tokens "
            f"exceeds context budget L={model_L:,.0f} tokens "
            f"(prompt={len(prompt):,} chars, system={len(cdsfl_text):,} chars, "
            f"total≈{estimated_chars:,} chars). "
            f"Burst decomposition required."
        )

    if wall_clock_limit <= 0:
        wall_clock_limit = model_config.timeout * 2

    t0 = time.monotonic()
    result_queue = mp.Queue()
    proc = mp.Process(
        target=_dispatch_worker,
        args=(model_config, prompt, cdsfl_text, result_queue, enable_tools,
              paid_tripwire_installed(), get_panel_cwd(), current_call()),
        daemon=True,
    )
    proc.start()
    # Only that process writes. While this one kept a write end of its own, no end of file could
    # come, and a process killed while it wrote its answer (by the watch's memory limit, or by
    # macOS) left the loop below reading for ever. 2026-12-27. A test's stand-in has no such end.
    write_end = getattr(result_queue, "_writer", None)
    if write_end is not None:
        write_end.close()
    # THE ANSWER IS FETCHED WHILE THE PROCESS STILL LIVES, 2026-12-27. A pipe holds 65,536
    # bytes and the process cannot end before its answer is taken, so waiting for its end
    # first lost every longer answer, and only after the whole limit.
    answer, ended = None, False
    while answer is None and not ended:
        left = wall_clock_limit - (time.monotonic() - t0)
        if (left <= 0 and proc.is_alive() and quiet_for(current_call()) < model_config.timeout
                and time.monotonic() - t0 < 2 * wall_clock_limit):
            left = 1.0      # its last request is still within its own time; at most twice the limit in all
        ended = left <= 0 or not proc.is_alive()      # asked first: then 1 last look below
        if not result_queue.empty():
            try:
                answer = result_queue.get_nowait()
            except (EOFError, OSError):               # its end came first: half an answer, or none
                proc.join(timeout=5)
                ended = True
        elif not ended:
            proc.join(timeout=min(left, 1.0))
    elapsed = time.monotonic() - t0

    if answer is None and proc.is_alive():
        _log(
            f"  {model_config.label}: WATCHDOG — process exceeded "
            f"{wall_clock_limit:.0f}s wall clock, terminating"
        )
        proc.terminate()
        proc.join(timeout=5)
        if proc.is_alive():
            proc.kill()
            proc.join(timeout=2)
        raise TimeoutError(
            f"{model_config.label} dispatch exceeded wall-clock limit "
            f"({wall_clock_limit:.0f}s). Process forcibly terminated."
        )

    if answer is None:
        raise RuntimeError(
            f"{model_config.label} dispatch process exited without result "
            f"(exit code {proc.exitcode})"
        )

    proc.join(timeout=5)
    status, payload = answer
    if status == "error":
        raise payload
    if require_substance:
        try:
            from experiment_11_orchestrator import verdict_is_substantive
        except ImportError:                                  # pragma: no cover
            from bench.experiment_11_orchestrator import verdict_is_substantive
        why = verdict_is_substantive(payload if isinstance(payload, str) else "")
        if why:
            raise RuntimeError(
                f"{model_config.label} answered without answering: {why}. "
                f"The reply was not substantive, so it is reported as a failed dispatch "
                f"rather than parsed as findings (his ruling of 2026-10-07)."
            )
    return payload, elapsed


# ─────────────────────────────────────────────────────────────────────────────
# Context formatting
# ─────────────────────────────────────────────────────────────────────────────

def format_findings_for_context(
    findings: List[Finding],
    max_findings: int = 150,
    recency_rounds: int = 3,
) -> str:
    """Format findings as text for inclusion in next round's prompt.

    Context windowing: instead of dumping ALL findings (which grows linearly
    and exceeds context windows), include:
    1. All findings from the most recent `recency_rounds` rounds
    2. Top-severity findings from earlier rounds, up to `max_findings` total

    This prevents context bloat while preserving the most valuable signal:
    recent findings (for duplication avoidance) and high-severity findings
    (for quality benchmarking).
    """
    if not findings:
        return "(No findings from prior rounds.)"

    if len(findings) <= max_findings:
        selected = findings
    else:
        max_round = max(f.round_idx for f in findings)
        recent_cutoff = max(0, max_round - recency_rounds + 1)

        recent = [f for f in findings if f.round_idx >= recent_cutoff]
        older = [f for f in findings if f.round_idx < recent_cutoff]

        remaining_slots = max(0, max_findings - len(recent))
        older_sorted = sorted(older, key=lambda f: f.severity, reverse=True)
        selected = recent + older_sorted[:remaining_slots]

    lines = [
        f"(Showing {len(selected)} of {len(findings)} total findings: "
        f"most recent rounds + highest severity from earlier rounds)\n"
    ]
    for f in selected:
        lines.append(
            f"FINDING_ID: {f.finding_id}  [source: {f.model_id}]\n"
            f"  SEVERITY: {f.severity:.2f}\n"
            f"  FLAW_CLASS: {f.flaw_class}\n"
            f"  ABSTRACTION: {f.abstraction_index:.2f}\n"
            f"  VERIFIED: {'TRUE' if f.verified else 'FALSE'}\n"
            f"  DESCRIPTION: {f.description[:300]}\n"
        )
    return "\n".join(lines)
