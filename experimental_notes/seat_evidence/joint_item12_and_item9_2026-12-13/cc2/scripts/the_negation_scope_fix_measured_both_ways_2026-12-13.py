# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_item12_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b3901e8e0dc255aba254e1f57061348a1df836a5e0d3ca0cc86ef173b6e501d0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- fix-list item 12 / F9, joint round
# `joint_item12_and_item9_2026-12-13`, seat `fable`. Measures; changes no gate.
"""Item 12: the budget hook's negation repair, measured on 3 populations rather than 1.

WHAT IT TESTS. The founder's composed fix for `_instructs_heavy_verification` in
`hooks/local_resource_budget.py` -- WIDEN `_NEGATION` and make it CLAUSE-AWARE -- was
reported on 10 prohibitions and 10 instructions only. Its code was not delivered with
the round, so this producer builds the design FROM ITS DESCRIPTION, in both readings
of "no break lies BETWEEN the negation and the mention", and measures every variant on:

  1. the founder's 20 fixtures (`scripts/the_negation_list_refuses_a_well_formed_brief_2026-12-12.py`);
  2. every fixture of the committed board guard
     `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py` (179 inputs);
  3. every distinct sentence mentioning pytest, a suite, a board, the guards or
     `bench/tests` in the project's own briefs (`bench/logs/*/BRIEF.md` and
     `experimental_notes/panel_briefs/**/*.md`), so a rule is charged for what it
     does to text this project actually writes, not only to text written to test it.

HOW. Every variant is the LIVE HOOK'S OWN SOURCE with exact anchors replaced, written
to a temporary directory and imported. The live hook is READ ONLY: it shares an inode
with the installed PreToolUse gate. The `live` copy is asserted equal to the real
module on every input before anything is reported, so the harness is not testing a
paraphrase. `FOUNDER_SUBAGENT_CAP` never appears in the proposed patch (B113 tripwire).

`--write-patch` regenerates `scripts/local_resource_budget_negation_scope_2026-12-13.patch`,
the proposed change, from the same source this producer measures.

FALSIFIED is printed for each claim the measurement refutes. Exit 0 either way: a
finding about the world is not a broken producer.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib.util
import pathlib
import re
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "local_resource_budget.py"
PATCH = REPO / "scripts" / "local_resource_budget_negation_scope_2026-12-13.patch"
GUARD = REPO / "bench" / "tests" / "test_the_budget_hook_knows_negation_2026-10-17.py"
FIXTURES = REPO / "scripts" / "the_negation_list_refuses_a_well_formed_brief_2026-12-12.py"

#: The forms the committed census found unlisted, taken verbatim from FIXTURES.
ADDED = (r"could not|couldn't|couldnt|would not|wouldn't|wouldnt|will not|won't|"
         r"wont|should not|shouldn't|shouldnt|can not|cant|is not able|"
         r"are not able|unable to|incapable of|may not")
#: The clause breaks AS DESCRIBED in the brief: sentence end, semicolon, and the
#: contrastive conjunctions it names.
BRK_DESCRIBED = r"[.!?](?=\s|$)|;|\b(?:but|however|instead|never mind|rather than)\b"
#: The proposed rule: only a subordinating `until` or `unless` opens a new clause.
BRK_PROPOSED = r"\b(?:until|unless)\b"
CALL_OLD = "if _NEGATION.search(before) or _NEGATION.search(after):"
CALL_NEW = "if _negation_reaches(before, \"before\") or _negation_reaches(after, \"after\"):"


def _src() -> str:
    return HOOK.read_text(encoding="utf-8")


def _neg_block(src: str) -> str:
    return src[src.index("_NEGATION = re.compile("):src.index("_BEFORE, _AFTER = 140, 60")]


def _live_alts(src: str) -> str:
    blk = _neg_block(src).replace('"\n    r"', "")
    return re.search(r'r"\\b\((.*?)\)\\b", re\.IGNORECASE', blk, re.S).group(1)


def variant_source(src: str, *, widen: bool, brk: str | None,
                   from_start: bool = False, never_mind_idiom: bool = False) -> str:
    """The hook's source with `_NEGATION` and its 1 call site replaced."""
    alts = _live_alts(src) + ("|" + ADDED if widen else "")
    if never_mind_idiom:
        alts = alts.replace("never|", r"never(?!\s+mind\b)|", 1)
    neg = f'_NEGATION = re.compile(r"\\b({alts})\\b", re.IGNORECASE)\n'
    if brk is None:
        return src.replace(_neg_block(src), neg)
    gap = ("window[n.start():] if side == \"before\" else window[:n.end()]" if from_start
           else "window[n.end():] if side == \"before\" else window[:n.start()]")
    helper = (
        neg
        + "#: A negation governs only its own clause: a break between it and the\n"
        + "#: mention means it does not reach. Item 12, 2026-12-13.\n"
        + f"_CLAUSE_BREAK = re.compile({brk!r}, re.IGNORECASE)\n\n\n"
        + "def _negation_reaches(window: str, side: str) -> bool:\n"
        + "    \"\"\"True iff a negation in `window` reaches the mention with no clause break between.\"\"\"\n"
        + "    for n in _NEGATION.finditer(window):\n"
        + f"        gap = {gap}\n"
        + "        if not _CLAUSE_BREAK.search(gap):\n"
        + "            return True\n"
        + "    return False\n\n\n")
    out = src.replace(_neg_block(src), helper)
    assert out.count(CALL_OLD) == 1
    return out.replace(CALL_OLD, CALL_NEW)


def proposed_source(src: str) -> str:
    """The proposed change: widen, `never mind` is an idiom, `until`/`unless` open a clause.

    ★ THE SPLIT FORM, NOT A HELPER FUNCTION, 2026-12-13. The first delivery added a
    `_negation_reaches` function. Splitting each window at the clause break and
    searching the near piece is the same predicate with 1 named construct fewer, and
    that was MEASURED rather than argued: the 2 forms give the same verdict on all
    1,431 inputs this producer reads (0 differ). The helper form is still built by
    `variant_source(..., brk=BRK_PROPOSED)`, so every other row of the table is
    unchanged.
    """
    out = variant_source(src, widen=True, brk=None, never_mind_idiom=True)
    i = out.index("_NEGATION = re.compile(r")
    j = out.index("\n", i) + 1
    out = (out[:j]
           + "#: `until` and `unless` open a new clause: a negation before one does not\n"
           + "#: reach a mention after it. Fix-list item 12, 2026-12-13.\n"
           + f"_CLAUSE_BREAK = re.compile({BRK_PROPOSED!r}, re.IGNORECASE)\n"
           + out[j:])
    assert out.count(CALL_OLD) == 1
    return out.replace(CALL_OLD,
                       "if (_NEGATION.search(_CLAUSE_BREAK.split(before)[-1])\n"
                       "                    or _NEGATION.search(_CLAUSE_BREAK.split(after)[0])):")


def _import(body: str, name: str):
    d = pathlib.Path(tempfile.mkdtemp(prefix=f"lrb_{name}_"))
    p = d / f"lrb_{name}.py"
    p.write_text(body, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(f"lrb_{name}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def committed_fixtures() -> list[tuple[str, bool, str]]:
    g = _load(GUARD, "guard_negation")
    out = [(t, w, "CASES") for t, w, _ in g.CASES]
    out += [(t, False, "MUST_STAY_ALLOWED") for t, _ in g._MUST_STAY_ALLOWED]
    out += [(s, True, "GRID") for s in g._grid()]
    out += [(f"{v} the full test suite", True, "VERBS")
            for v in ("kick off", "kicks off", "kicking off", "kick-off", "rerun", "reran", "re-run")]
    out += [("do not worry about cost. " + "filler text. " * 20
             + "each agent should run pytest over the whole suite", True, "FAR_NEGATION")]
    out += [(g._DEPTH + "OPERATING LIMITS. Work read-only. Do NOT run pytest or any test "
             "runner under any circumstances. Use parallel() over 5 buckets.", False, "E2E_v1"),
            (g._DEPTH + "Never launch any automated verification tooling; delegated "
             "verification runs were measured as costing more than a full board run "
             "on 2026-10-11. pipeline() over the buckets.", False, "E2E_v2"),
            (g._DEPTH + "Each agent should run pytest bench/tests -q and report failures. "
             "parallel() over 5 agents.", True, "E2E_instruction")]
    return out


def real_sentences() -> list[str]:
    files = sorted(set(REPO.glob("bench/logs/*/BRIEF.md"))
                   | set(REPO.glob("experimental_notes/panel_briefs/**/*.md")))
    heavy = re.compile(r"\bpytest\b|\bsuite\b|\bboard\b|\bguards\b|bench/tests", re.I)
    split = re.compile(r"(?<=[.!?])\s+|\n+")
    seen, out = set(), []
    for fp in files:
        for s in split.split(fp.read_text(encoding="utf-8", errors="replace")):
            s = s.strip()
            if 8 <= len(s) <= 600 and heavy.search(s) and s.lower() not in seen:
                seen.add(s.lower())
                out.append(s)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write-patch", action="store_true",
                    help=f"write the proposed change to {PATCH.relative_to(REPO)}")
    a = ap.parse_args()
    src = _src()
    print(f"hook: {HOOK.relative_to(REPO)}  sha256 {hashlib.sha256(src.encode()).hexdigest()[:16]}")
    fx = _load(FIXTURES, "founder_fixtures")
    P, I = list(fx.PROHIBITIONS), list(fx.INSTRUCTIONS)
    C, R = committed_fixtures(), real_sentences()
    real = _load(HOOK, "lrb_real")
    V = {
        "live": _import(variant_source(src, widen=False, brk=None), "live"),
        "widen only": _import(variant_source(src, widen=True, brk=None), "widen"),
        "clause only, as described": _import(variant_source(src, widen=False, brk=BRK_DESCRIBED), "clause"),
        "both, as described": _import(variant_source(src, widen=True, brk=BRK_DESCRIBED), "both"),
        "both, break from the negation's start": _import(
            variant_source(src, widen=True, brk=BRK_DESCRIBED, from_start=True), "bothstart"),
        "both, as described, no semicolon": _import(variant_source(
            src, widen=True, brk=r"[.!?](?=\s|$)|\b(?:but|however|instead|never mind|rather than)\b"), "bothnosemi"),
        "PROPOSED": _import(proposed_source(src), "proposed"),
        "proposed scope rules WITHOUT widening": _import(variant_source(
            src, widen=False, brk=BRK_PROPOSED, never_mind_idiom=True), "scopeonly"),
    }
    f = lambda m, t: m._instructs_heavy_verification(t.lower())  # noqa: E731
    everything = P + I + [c[0] for c in C] + R
    assert all(f(real, t) == f(V["live"], t) for t in everything), "the live copy is not the hook"
    #: anti-vacuity: the described break set must break where it says it does
    assert f(V["clause only, as described"], "do not worry. run pytest") is True
    assert f(V["live"], "do not worry. run pytest") is False
    #: THE SPLIT FORM IS THE HELPER FORM. `proposed_source` says so; this asserts it on
    #: every run rather than leaving it to a check that ran once outside the tree.
    _helper = _import(variant_source(src, widen=True, brk=BRK_PROPOSED,
                                     never_mind_idiom=True), "proposed_helper_form")
    _d = [t for t in everything if f(_helper, t) != f(V["PROPOSED"], t)]
    assert not _d, f"split and helper forms disagree on {len(_d)} input(s): {_d[:3]}"
    print(f"split form == helper form on all {len(everything)} inputs")
    print(f"live copy == real hook on all {len(everything)} inputs; the described break set is live")
    print(f"populations: {len(P)} prohibitions + {len(I)} instructions (founder), "
          f"{len(C)} committed guard fixtures, {len(R)} real brief sentences\n")
    rows = {}
    print(f"{'variant':40}{'false refusals':>16}{'missed':>8}{'committed broken':>18}{'real flips vs widen':>21}")
    for name, m in V.items():
        fr = sum(f(m, t) for t in P)
        mi = [t for t in I if not f(m, t)]
        br = [(s, t) for t, w, s in C if f(m, t) is not w]
        fl = sum(f(m, t) != f(V["widen only"], t) for t in R)
        rows[name] = (fr, len(mi), br, fl, mi)
        print(f"{name:40}{fr:>13}/10{len(mi):>5}/10{len(br):>18}{fl:>21}")
        for s, t in br:
            print(f"{'':6}BREAKS committed {s}: {t[-120:]!r}")
    print("\nstill missed by PROPOSED:")
    for t in rows["PROPOSED"][4]:
        print(f"  {t}")

    # ── the claims this round was asked to check, each refuted or not ──────────
    print()
    d = rows["both, as described"]
    if d[1] > 3:
        print(f"FALSIFIED: the brief's 'both -> 3 of 10 missed'. The described rule, read "
              f"literally, leaves {d[1]} of 10 missed; clause-awareness alone fixes "
              f"{5 - rows['clause only, as described'][1]} of the 5 misses, not 2.")
    if any(s == "E2E_v2" for s, _ in d[2]):
        print("FALSIFIED: the composed fix is safe for the committed board guard. With ';' "
              "as a break it refuses the real 2026-10-17 brief pinned in "
              "test_a_prohibiting_brief_is_not_refused_end_to_end.")
    w, ns = rows["widen only"], rows["both, as described, no semicolon"]
    if (ns[0], ns[1], len(ns[2]), ns[3]) == (w[0], w[1], len(w[2]), 0):
        print("FALSIFIED: 'the composed fix DOMINATES either part alone'. Without ';' the "
              "described clause rule changes 0 verdicts on all 3 populations, so it "
              "adds nothing to widening; with ';' it is worse than widening alone.")
    st = rows["both, break from the negation's start"]
    if st[2]:
        print(f"FALSIFIED: the other reading of 'between' as a safe repair. It leaves "
              f"{st[1]} of 10 missed but breaks {len(st[2])} committed fixture(s).")
    p, so = rows["PROPOSED"], rows["proposed scope rules WITHOUT widening"]
    dominates = (p[0] <= w[0] and p[1] < w[1] and len(p[2]) == 0 and p[3] == 0
                 and p[0] < so[0] and p[1] <= so[1])
    print(f"\nPROPOSED vs each part alone, measured: widen only {w[0]}/{w[1]}, scope rules "
          f"only {so[0]}/{so[1]}, composed {p[0]}/{p[1]} (false refusals/missed), "
          f"{len(p[2])} committed broken, {p[3]} real-text flips. Composition justified: {dominates}")
    if a.write_patch:
        new = proposed_source(src)
        assert "FOUNDER_SUBAGENT_CAP" not in new
        diff = difflib.unified_diff(src.splitlines(keepends=True), new.splitlines(keepends=True),
                                    "a/hooks/local_resource_budget.py",
                                    "b/hooks/local_resource_budget.py")
        PATCH.write_text("".join(diff), encoding="utf-8")
        print(f"wrote {PATCH.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
