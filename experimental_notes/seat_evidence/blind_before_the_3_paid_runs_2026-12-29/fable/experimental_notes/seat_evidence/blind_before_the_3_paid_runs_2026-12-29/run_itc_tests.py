# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 17288537d754c1e9dc25c9100cbede3068a7c2e158df310a00159b4042593823
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call the tests of TestAnAnswerIsNoFailure by hand (no pytest), with the repaired runner or the one before."""
import os, sys, importlib, inspect
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import pytest
mod = importlib.import_module("bench.tests.test_itc_gamma_gate")
T = mod.TestAnAnswerIsNoFailure
ok = bad = 0
for name in ("test_nothing_new_is_an_answer", "test_a_short_answer_is_judged_by_what_it_says",
             "test_a_reply_that_holds_no_answer_or_an_unread_finding_is_a_failure"):
    fn = getattr(T, name)
    for mark in fn.pytestmark:
        if mark.name != "parametrize":
            continue
        for case in mark.args[1]:
            args = case if isinstance(case, tuple) else (case,)
            mod._itc_model_state.clear() if hasattr(mod, "_itc_model_state") else None
            try:
                fn(T(), *args); ok += 1
            except AssertionError as e:
                bad += 1; print("FAILED", name, repr(args)[:90])
print(f"passed {ok}, failed {bad}")
