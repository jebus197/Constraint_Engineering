"""Does a finding's proposed fix actually cure the defect its OWN falsifier demonstrates?

WHY THIS EXISTS
===============
Founder question, 2026-08-29: *"is there genuinely nothing that can be utilised to
detect when a fix is genuinely 'inadmissible', and when such a condition is
detected, feed it back to the model/s and require them to build a better fix? We
should already have much of this machinery. Why isn't it being used?"*

The founder is right that the machinery exists. What runs today is:

  * `bugzilla_loop.attempt_close` applies a proposed fix to a SANDBOX COPY and
    verifies it -- live, in flight, called from `_update_finding_statuses`.
  * but `run_verification` runs ruff, mypy, bandit and the experiment's GENERIC
    `test_cmd`. It asks "did this fix break anything". It never asks "does this
    fix cure the defect THIS finding claims".

That second question is the `FIX_INEFFECTIVE` condition, and **16 of the 48
undecided similarity pairs are exactly it**. It is invisible to the live loop.

THE OBSTACLE, AND WHY THE OBVIOUS FIX FAILS
===========================================
A sandbox copy at a different path does not work. Measured on exp44: **57 of 70
falsifiers reach their target by IMPORTING the module**, not by reading a path.
Those imports resolve to the ORIGINAL module, so the fix is invisible and every
probe would report "ineffective" -- wrong, and wrong in the confident direction.

`scripts/adjudicate_by_repair.py` sidesteps this by writing the patched text to
the LIVE target and restoring in a `finally`. That is fine for an offline batch
on a checkout and unacceptable in flight: the runner hashes the target every
round and raises TARGET INTEGRITY WARNING on change, and a kill between write and
restore corrupts the article under review.

WHAT THIS MODULE DOES INSTEAD: REUSE, NOT INVENTION
===================================================
The discrimination control already solved this exact problem on 2026-08-22 and
the solution was never reused. `_build_discrimination_overlay` builds a throwaway
repo root, symlink-mirrored, identical to the real one except for ONE file, so
imports resolve through it and the real tree is never touched. `_retarget_falsifier`
handles the minority that use absolute paths.

Critically, the control does not TRUST the overlay -- it MEASURES that the
overlay is load-bearing, with a tripwire, and yields a distinct INDETERMINATE
outcome rather than a verdict when it is not. This module inherits that property
verbatim, because the failure it protects against is the one measured above: a
falsifier that never reads the target would otherwise mint a false verdict
against a sound fix.

WHAT IT DELIBERATELY DOES NOT DO
================================
It decides nothing. It cannot close, open, merge or refute a finding. It returns
a reading. Whether that reading should feed the model-facing feedback channel, and
whether it should ever gate anything, is a founder ruling and is not taken here.
"""
from __future__ import annotations

import dataclasses
import pathlib
import shutil
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

#: Outcomes. Deliberately NOT collapsible to a boolean -- "the fix did not cure
#: it" and "the instrument could not look" must never be the same value, which
#: is the distinction the whole project keeps having to relearn.
FIX_CURES = "FIX_CURES_ITS_OWN_FALSIFIER"
FIX_INEFFECTIVE = "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"
#: ★ CORRECTED 2026-12-09, comment AND rendered string. Both said "the
#: falsifier never read the target", which is an apparatus limitation
#: reported as a property of the falsifier. In fact the CONTROL did not intercept a read; this does NOT mean the falsifier read nothing -- measured 2026-12-09, 36 of 36 parseable falsifiers in severity_bounds_validation_20261102T004713Z DO read a file, Wilson [0.903581, 1.000000]. Producer: scripts/do_the_falsifiers_read_their_target_2026-12-09.py.
NOT_INTERCEPTED = "INDETERMINATE_NOT_INTERCEPTED"   # the probe did not intercept a read
NO_BASELINE = "INDETERMINATE_NO_BASELINE"           # falsifier does not reproduce
NO_FIX = "INDETERMINATE_NO_APPLICABLE_FIX"          # fix did not apply
#: The finding carries a fix but NO falsifier, so there is nothing to run the
#: fix against. Recorded rather than skipped: measured 2026-08-30, the probe
#: reached 0 of 19 entries and left NO TRACE of why, so "the probe is wired"
#: and "the probe is unreachable" looked identical in the artefact.
NO_FALSIFIER = "NOT_PROBED_NO_FALSIFIER"
INDETERMINATE = "INDETERMINATE_OTHER"
#: THE FIX BROKE THE PROBE, AND THAT IS NOT THE SAME AS THE PROBE BEING ABSENT.
#: Found by the fable seat in the free panel round of 2026-09-21 and reproduced
#: before being acted on. Until now this case returned plain `INDETERMINATE`,
#: which `compute_sk`'s `e1_efficacy` gate drops from the weighted mean -- and
#: dropping it CREATES A GRADIENT THAT PAYS FOR DESTROYING THE INSTRUMENT.
#: Measured: letting the falsifier run and fail scores sk = 0.6; crashing it
#: scores sk = 1.0, a premium of +0.4000, and downstream `compute_rk(0.5, 0.3)`
#: turns risk-UP 0.516729 into risk-DOWN 0.441176.
#:
#: It is a DISTINCT CONSTANT rather than a detail-string match because parsing
#: has repeatedly cost this project real defects, and a name cannot be misread
#: the way a sentence can.
#:
#: IT IS NOT SCORED 0, WHICH WOULD BLAME THE FIX. All 18 archived records of
#: this case read "falsifier returned ERROR on the patched target", which does
#: not distinguish a patch that broke the test from a timeout that broke it, so
#: 0 would assert something unmeasured. `compute_sk` returns ESCALATE instead:
#: no verdict, no reward, and a human looks. That also honours T04 -- an
#: equipment failure may not write a TERMINAL status, and ESCALATE is not one.
PROBE_BROKEN_AFTER_BASELINE = "INDETERMINATE_PROBE_BROKEN_AFTER_BASELINE"

#: EVERY OUTCOME WITH ITS MEANING INLINE, added 2026-10-01 on the founder's
#: ruling "Add it".
#:
#: THE DEFECT IT CLOSES, found by the cc2 seat in the free panel of 2026-09-30.
#: A fix MEASURED and found not to cure its own falsifier appeared NOWHERE in
#: the exported finding catalogue -- `export_finding_catalogue` carried
#: `demonstrated` and `falsifier_verdict`, both about whether the DEFECT was
#: shown, and no field at all about whether the proposed FIX worked. Measured
#: on bench/logs/commissioning_arm1_panel_20260921T215405Z: all 69 registry
#: entries carry a `fix_efficacy` dict, 16 of them reading
#: FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER, and not one of those 16 was visible to
#: anyone reading the exported record. The founder's standing ruling is that
#: wrong fixes and failures be recorded and open to HIL inspection, and the
#: data was on the entry the whole time.
#:
#: THE MEANINGS LIVE HERE, BESIDE THE CONSTANTS, for the reason the status
#: vocabulary gives: a reader of one exported record must not need a second
#: file to interpret it, and a meaning kept anywhere but next to its constant
#: is a second description free to drift from the first.
OUTCOME_MEANINGS = {
    FIX_CURES: "The fix was applied and its own falsifier then passed: measured, and it worked.",
    FIX_INEFFECTIVE: "The fix was applied and its own falsifier still fired: measured, and it did NOT work.",
    NOT_INTERCEPTED: ("Indeterminate: the falsifier said the same of the target, of the repaired one and of one that only raises, so the probe did not intercept a read of the target and cannot say whether the fix changed anything. This is a limit of the PROBE and not a finding about the falsifier: measured 2026-12-09, 36 of 36 parseable falsifiers in severity_bounds_validation_20261102T004713Z do read a file."),
    NO_BASELINE: "Indeterminate: the falsifier does not reproduce the defect on the UNMODIFIED target, so there was no baseline to improve on.",
    NO_FIX: "Indeterminate: the proposed fix did not apply to the target.",
    NO_FALSIFIER: "Not probed: the finding carries a fix but no falsifier, so there was nothing to run the fix against.",
    INDETERMINATE: "Indeterminate for a reason not covered by the named cases; read the detail string.",
    PROBE_BROKEN_AFTER_BASELINE: "Indeterminate: the falsifier reproduced the defect and then errored on the PATCHED target, so the fix may have broken the instrument. Escalated rather than scored.",
}

#: The outcomes on which the probe actually reached a verdict about the fix.
#: Everything else is the instrument failing to look, which is NOT the same
#: thing and must never be merged with it.
CONCLUSIVE_OUTCOMES = (FIX_CURES, FIX_INEFFECTIVE)

ALL_OUTCOMES = tuple(OUTCOME_MEANINGS)


@dataclasses.dataclass(frozen=True)
class FixEfficacyResult:
    outcome: str
    detail: str = ""

    @property
    def is_a_verdict(self) -> bool:
        """Only two outcomes are verdicts. Everything else is equipment."""
        return self.outcome in (FIX_CURES, FIX_INEFFECTIVE)


def _overlay_verdict(target_rel: str, content: str, falsifier_code: str,
                     repo_root: pathlib.Path, timeout: int) -> tuple[str, int]:
    """Run `falsifier_code` against an overlay whose target holds `content`.

    Returns (verdict, path_substitutions). The second value is how many absolute
    repo paths `_retarget_falsifier` rewrote.

    THE TEST RUNS IN THE OVERLAY, 2026-12-26. In a folder of its own, the ordinary
    check lays the reviewed text out by its path and by its bare name
    (`falsifier_verify._materialize_target_into`), from the ORIGINAL, so a test that
    opened it by one of them never saw the repair. The control on corrected copies
    had the same fault until pf:7ca26b9f538c. Both names now lead to `content`.
    """
    from reference_runner_v3 import _build_discrimination_overlay, _retarget_falsifier
    from falsifier_verify import reverify_falsifier

    overlay = _build_discrimination_overlay(repo_root, target_rel, content)
    try:
        if not target_rel.endswith((".py", ".pyi")):
            (overlay / pathlib.Path(target_rel).name).write_text(content, encoding="utf-8")
        code, n = _retarget_falsifier(falsifier_code, repo_root, overlay)
        return reverify_falsifier(code, repo_root=str(overlay), timeout=timeout,
                                  cwd=str(overlay)), n
    finally:
        shutil.rmtree(overlay, ignore_errors=True)


def probe(finding: dict, target_rel: str, *,
          repo_root: pathlib.Path | None = None,
          timeout: int = 20) -> FixEfficacyResult:
    """Three passes, in the order that makes a wrong answer impossible to reach.

    1. TRIPWIRE  -- the target is replaced by a file that raises on import. If
       neither it nor the fix changes what the falsifier says, nothing shows that
       it reads the target, and no verdict on the fix would mean anything.
       NOT_INTERCEPTED.
    2. BASELINE  -- the ORIGINAL target, through the same apparatus. The
       falsifier must still demonstrate the defect. If it does not, the probe has
       no starting point to improve on. NO_BASELINE.
    3. PATCHED   -- the fix applied. Still demonstrating means the fix does not
       cure it; quiet means it does.

    The order matters: 1 and 2 are the two ways a sound fix could be falsely
    condemned, and both are checked BEFORE any verdict can be produced.
    """
    from reference_runner_v3 import DISC_TRIPWIRE_BODY, DISC_TRIPWIRE_TOKEN
    from endocrine import _apply_fix_to_source

    root = repo_root or REPO_ROOT
    code = (finding.get("falsifier_code") or "").strip()
    fix = finding.get("proposed_fix") or ""
    if not code:
        return FixEfficacyResult(INDETERMINATE, "no falsifier attached")
    original = (root / target_rel).read_text(encoding="utf-8")

    # 1 -- is the overlay load-bearing for THIS falsifier?
    #
    # There are TWO ways a falsifier reaches its target and they need DIFFERENT
    # interception evidence. This was found by this module's own test, which
    # failed on the first version: the tripwire is an `import` that raises, so a
    # falsifier that READS THE FILE AS TEXT sees only the raising source, finds
    # nothing it is looking for, and exits clean. The first version read that as
    # "never reads the target" and would have refused a verdict on every
    # path-reading falsifier in the corpus.
    #
    #   import-based  -> the tripwire fires, and its token appears in the verdict
    #   path-based    -> its verdict changes with the content of the file, see below
    #
    # Neither present means that nothing shows it to read its target, and no
    # verdict is available.
    tw, _ = _overlay_verdict(target_rel, DISC_TRIPWIRE_BODY, code, root, timeout)
    intercepted_by_import = DISC_TRIPWIRE_TOKEN in tw or tw == "ERROR"

    # 2 -- does the falsifier still reproduce, through this same apparatus?
    base, _ = _overlay_verdict(target_rel, original, code, root, timeout)

    # A PATH SUBSTITUTION PROVES THE PATH WAS MENTIONED, NOT THAT IT WAS READ.
    #
    # An earlier version accepted `tw_subs > 0` as interception on its own. It is
    # not enough, and cross-verification caught it: exp47 C0010 was scored
    # FIX_CURES here while the independent target-substitution probe measured it
    # as reading nothing at all (CONFIRMED against a file sharing nothing with
    # its target). Its absolute path was merely rewritten, so the weak check
    # passed and a verdict was minted on a falsifier that never looks.
    #
    # The strong form: if the verdict is IDENTICAL against a target that only
    # raises and against the real target, the falsifier is not sensitive to the
    # target's content by any route, whatever paths it happens to name.
    # BASELINE FIRST. A falsifier that is simply quiet on the real target gives
    # the same verdict against the tripwire, and diagnosing that as "not reading
    # the target" would be less true than "it never demonstrated the defect".
    if base != "CONFIRMED":
        return FixEfficacyResult(
            NO_BASELINE,
            f"falsifier returned {base} on the UNMODIFIED target, so it does not "
            f"demonstrate the defect it accuses; there is nothing for a fix to cure")

    # 3 -- apply the fix and ask again.
    patched = _apply_fix_to_source(original, fix)
    if not patched or patched == original:
        return FixEfficacyResult(NO_FIX, "the proposed fix did not apply to the target")
    after, _ = _overlay_verdict(target_rel, patched, code, root, timeout)

    # IT READS THE FILE WHERE ANOTHER CONTENT CHANGES ITS VERDICT, 2026-12-26, be it the
    # raising one or the repaired one. A test that shows what a text LEAVES OUT says
    # CONFIRMED to the raising one as well, and falls silent once the repair puts it in.
    # A path that was rewritten used to be asked for besides, which refused every test
    # that opens the file by a short path. Measured on the archive:
    # experimental_notes/evidence/the_10_repairs_2026-12-26/trials_of_text_files.py
    if not intercepted_by_import and tw == after == base:
        return FixEfficacyResult(
            NOT_INTERCEPTED,
            f"falsifier returned {tw} against the real content, the repaired one and one "
            f"that only raises, so nothing shows that it reads the target; no verdict is "
            f"available")

    if after == "CONFIRMED":
        return FixEfficacyResult(
            FIX_INEFFECTIVE,
            "the fix applies cleanly and the finding's own falsifier still "
            "demonstrates the defect afterwards")
    if after == "REFUTED":
        return FixEfficacyResult(
            FIX_CURES, "the finding's own falsifier goes quiet once the fix is applied")
    # POST-BASELINE. Reaching here means the baseline CONFIRMED and the overlay
    # intercepted, so the instrument was working until the fix touched the
    # target. That is a different fact from "there is no falsifier" (line 136
    # above), and it now carries its own name so the scorer cannot reward it.
    return FixEfficacyResult(
        PROBE_BROKEN_AFTER_BASELINE,
        f"falsifier returned {after} on the patched target")


#: The model-facing line, for the feedback channel that already exists in
#: `build_feedback_sections`. NOT wired here -- wiring is a founder ruling.
FEEDBACK_LINE = (
    "YOUR FIX DOES NOT CURE YOUR OWN FALSIFIER. It was applied to a disposable "
    "copy of the target and your own test was re-run against it; the test still "
    "demonstrates the defect. Either the fix is incomplete, or the test does not "
    "test what the finding claims. Send a fix that makes your own test go quiet, "
    "or a test that actually exercises the defect you are describing."
)


# --------------------------------------------------------------------------- #
# Pair adjudication, on the overlay                                            #
# --------------------------------------------------------------------------- #
#: Two findings are the SAME defect when each one's fix silences BOTH falsifiers.
PAIR_SAME = "SAME"
PAIR_DIFFERENT = "DIFFERENT"
PAIR_INCONCLUSIVE = "INCONCLUSIVE_EQUIPMENT"


def _one_direction(fixer: dict, other: dict, target_rel: str,
                   original: str, root: pathlib.Path, timeout: int):
    """Apply `fixer`'s fix on an overlay; report what happens to BOTH falsifiers."""
    from endocrine import _apply_fix_to_source

    patched = _apply_fix_to_source(original, fixer.get("proposed_fix") or "")
    if not patched or patched == original:
        return PAIR_INCONCLUSIVE, "no applicable fix"
    v_self, _ = _overlay_verdict(target_rel, patched, fixer.get("falsifier_code") or "",
                                 root, timeout)
    if v_self == "CONFIRMED":
        return PAIR_INCONCLUSIVE, "self=CONFIRMED (fix ineffective)"
    v_other, _ = _overlay_verdict(target_rel, patched, other.get("falsifier_code") or "",
                                  root, timeout)
    d = f"self={v_self} other={v_other}"
    # A verdict requires legs that can carry it. An ERRORed leg is an equipment
    # failure, not evidence -- the defect fixed in adjudicate_by_repair on
    # 2026-08-28, where SAME was the FALL-THROUGH so an error PRODUCED a verdict
    # rather than merely contaminating one. 40 of 178 directions were affected.
    if v_self != "REFUTED" or v_other not in ("REFUTED", "CONFIRMED"):
        return PAIR_INCONCLUSIVE, d
    return (PAIR_DIFFERENT if v_other == "CONFIRMED" else PAIR_SAME), d


def probe_pair(a: dict, b: dict, target_rel: str, *,
               repo_root=None, timeout: int = 20) -> FixEfficacyResult:
    """Are two findings the same defect? Counterfactual repair, BOTH directions.

    This is `scripts/adjudicate_by_repair.py`'s question asked through the
    overlay, instead of by writing to the live target and restoring in a
    `finally`. That difference is what makes it usable DURING a run, which is the
    obstacle CC2 identified on 2026-08-28:

      * the runner hashes the reviewed article every round and raises
        TARGET INTEGRITY WARNING on any change, which write-and-restore trips
        on every single adjudication;
      * a kill between the write and the restore corrupts the article under
        review, permanently.

    Both directions must agree. Disagreement is reported as disagreement and is
    never resolved by preferring one side.

    SAME is the evidence the `MERGED` status requires -- and `MERGED` is
    TERMINAL, with no `REOPENED` exit, unlike REFUTED and CLOSED. A wrong merge
    deletes findings permanently. Nothing here writes a status; that wiring is a
    founder ruling and is not taken by this module.
    """
    root = repo_root or REPO_ROOT
    original = (root / target_rel).read_text(encoding="utf-8")
    fwd, d1 = _one_direction(a, b, target_rel, original, root, timeout)
    rev, d2 = _one_direction(b, a, target_rel, original, root, timeout)
    detail = f"{d1} | {d2}"
    if fwd == rev and fwd in (PAIR_SAME, PAIR_DIFFERENT):
        return FixEfficacyResult(fwd, detail)
    if PAIR_INCONCLUSIVE in (fwd, rev):
        return FixEfficacyResult(PAIR_INCONCLUSIVE, f"{fwd}/{rev}: {detail}")
    return FixEfficacyResult(PAIR_INCONCLUSIVE, f"directions disagree ({fwd}/{rev}): {detail}")
