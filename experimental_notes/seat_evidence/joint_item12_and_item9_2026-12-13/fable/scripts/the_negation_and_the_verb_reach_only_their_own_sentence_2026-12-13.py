# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_item12_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4d26d4e31d2607e12607bd587690f47c72d6047273989aba879a326313784735
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- panel brief `joint_item12_and_item9_2026-12-13`,
# REQUIRED SECTION 4: "Deliver your fix as a patch file or a new module under
# scripts/ and say what should be changed." Written by the `fable` seat.
"""Fix-list item 12: which repair of `_instructs_heavy_verification` errs least, MEASURED.

WHAT THIS FILE IS. A producer and a falsifier. It never writes to the hook. It
reads `~/.claude/hooks/local_resource_budget.py` (or the repository copy when the
installed one is absent), builds a PATCHED COPY in a temporary directory, imports
both, and drives every candidate over 5 populations:

  1. the brief's own 10 prohibitions and 10 instructions, IMPORTED from
     `scripts/the_negation_list_refuses_a_well_formed_brief_2026-12-12.py`;
  2. the committed guard's fixtures, IMPORTED from
     `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py` -- 162
     instructions, 16 prohibitions, and the 3 end-to-end briefs that guard replays;
  3. the 4 refusal shapes ticket `d954b117c472` recorded on 2026-12-10;
  4. 9 two-sentence fixtures, HAND-BUILT and declared as such, each the shape of
     a text found in population 5;
  5. every distinct archived `bench/logs/**/BRIEF*.md` -- the project's own
     delegation prose, 208 files at the time of writing. A text matcher judged
     only on fixtures its author typed is judged on the author's imagination.

THE CANDIDATES.
  LIVE      the hook as installed.
  WIDEN     the brief's widened `_NEGATION`, nothing else.
  CLAUSE    the brief's clause-aware rule, RECONSTRUCTED from its one sentence of
            description because no implementation was staged. That sentence has 2
            readings and both are driven: `between` (a boundary strictly between
            the negation and the mention stops the reach) and `trunc` (each window
            is cut at its nearest boundary).
  BOTH      WIDEN and CLAUSE together, under each reading.
  SCOPED    this seat's proposal, and it is the PATCHED COPY's own function, not
            a model of it: `_NEGATION` widened by the brief's list plus the forms
            ticket `d954b117c472` and the corpus name (`does not`, `did not`,
            `need not`), and BOTH windows cut to the mention's own sentence, so a
            negation and a verb of execution each reach only as far as the
            sentence that holds the mention. Sentence end is `.`, `!` or `?`
            followed by whitespace. The semicolon is deliberately NOT a boundary:
            see F1 below.

WHAT IT FALSIFIES. Each line printed with the token FALSIFIED demonstrates a
defect in the thing named; the run exits 1 if any is printed and 0 otherwise.
  F1  the brief's clause-aware rule, as described, REFUSES the committed
      end-to-end brief `v2` -- the replay of the second false positive of
      2026-10-17 -- so `test_a_prohibiting_brief_is_not_refused_end_to_end`
      would go red.
  F2  the LIVE gate ALLOWS an archived brief that orders the full suite, because
      a negation in the PREVIOUS sentence sits inside the 140-character window.
  F3  the brief's composed fix still REFUSES the brief fix-list item 12 was
      opened on, while that brief forbids the tooling in as many words.

HONEST LIMITS. Population 5 is panel briefs, not Agent or Workflow prompts: no
archive of those exists in the tree. Its labels are this seat's reading of each
flipped brief and are printed beside the quoted text so they can be challenged.
The counts are small and are reported as counts.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib.util as ilu
import pathlib
import re
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
INSTALLED = pathlib.Path.home() / ".claude" / "hooks" / "local_resource_budget.py"
HOOK = INSTALLED if INSTALLED.is_file() else REPO / "hooks" / "local_resource_budget.py"
PATCH = REPO / "scripts" / "local_resource_budget_own_sentence_2026-12-13.patch"

#: The brief's widening, verbatim from the committed producer's `ADDED`.
BRIEF_ADDED = (r"could not|couldn't|couldnt|would not|wouldn't|wouldnt|will not|won't|"
               r"wont|should not|shouldn't|shouldnt|can not|cant|is not able|"
               r"are not able|unable to|incapable of|may not")
#: What this seat adds to it, each from a recorded source and none invented:
#: `does not` / `did not` are shape D of ticket d954b117c472; `need not` is the
#: archived sentence "Suite baseline so you need not run it".
SEAT_ADDED = r"does not|doesn't|doesnt|did not|didn't|didnt|need not|needn't"

# ── the patch, as 2 exact-anchor replacements on the hook's own source ───────
_OLD_NEG = '''_NEGATION = re.compile(
    r"\\b(do not|don't|dont|never|must not|mustn't|cannot|can't|without|avoid|"
    r"refrain|no need to|skip|forbid|forbidden|prohibit|prohibited|"
    r"not to|rather than|instead of)\\b", re.IGNORECASE)
_BEFORE, _AFTER = 140, 60
'''
_NEW_NEG = '''#: WIDENED AND SENTENCE-SCOPED 2026-12-13, fix-list item 12, entry B224.
#: Measured by `scripts/the_negation_and_the_verb_reach_only_their_own_sentence_2026-12-13.py`.
#: THE LIST: 9 of 10 well-formed prohibitions were refused because their negator
#: was unlisted. THE SCOPE: a negation, or a verb of execution, in ANOTHER
#: sentence does not govern this one. The 140/60 windows stay as the outer bound.
_NEGATION = re.compile(
    r"\\b(do not|don't|dont|never|must not|mustn't|cannot|can't|without|avoid|"
    r"refrain|no need to|skip|forbid|forbidden|prohibit|prohibited|"
    r"not to|rather than|instead of|"
    r"could not|couldn't|couldnt|would not|wouldn't|wouldnt|will not|won't|"
    r"wont|should not|shouldn't|shouldnt|can not|cant|is not able|"
    r"are not able|unable to|incapable of|may not|"
    r"does not|doesn't|doesnt|did not|didn't|didnt|need not|needn't)\\b",
    re.IGNORECASE)
_BEFORE, _AFTER = 140, 60
#: `.`, `!` or `?` followed by whitespace or the end of the text. NOT the
#: semicolon: the replayed brief of 2026-10-17 reads "Never launch any automated
#: verification tooling; delegated verification runs ... a full board run", and
#: cutting at its semicolon refuses that prohibition again.
_SENTENCE_END = re.compile(r"[.!?](?=\\s|$)")


def _own_sentence(before: str, after: str) -> tuple:
    """The part of each window that lies in the mention's OWN sentence."""
    last = None
    for last in _SENTENCE_END.finditer(before):
        pass
    first = _SENTENCE_END.search(after)
    return (before[last.end():] if last else before,
            after[:first.start()] if first else after)
'''
_OLD_WIN = '''            before = text[max(0, m.start() - _BEFORE):m.start()]
            after = text[m.end():m.end() + _AFTER]
'''
_NEW_WIN = '''            before, after = _own_sentence(
                text[max(0, m.start() - _BEFORE):m.start()],
                text[m.end():m.end() + _AFTER])
'''


def patched_source(src: str) -> str:
    """The hook's source with the 2 replacements applied; refuses a moved anchor."""
    for old in (_OLD_NEG, _OLD_WIN):
        if src.count(old) != 1:
            raise SystemExit(f"REFUSING: an anchor occurs {src.count(old)} time(s) in "
                             f"{HOOK}, not 1 -- the hook has changed since this "
                             f"patch was measured, so nothing below would be about it.")
    return src.replace(_OLD_NEG, _NEW_NEG).replace(_OLD_WIN, _NEW_WIN)


def unified_patch(src: str) -> str:
    return "".join(difflib.unified_diff(
        src.splitlines(keepends=True), patched_source(src).splitlines(keepends=True),
        fromfile="a/hooks/local_resource_budget.py",
        tofile="b/hooks/local_resource_budget.py"))


def _load(path: pathlib.Path, name: str):
    spec = ilu.spec_from_file_location(name, path)
    mod = ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ── the generic engine, used ONLY for candidates that exist as a description ──
def verdicts(hook, text: str, neg, mode: str = "live", bound=None,
             verb_scoped: bool = False) -> list:
    """(kind, start, end, verdict) per mention, over the hook's OWN vocabulary.

    `mode` is `live` (window-wide), `between` (a boundary strictly between the
    negation and the mention stops it) or `trunc` (each window cut at its
    nearest boundary). The self-check in `main` shows `live` reproduces the
    installed predicate on every text before any other mode is trusted.
    """
    out = []
    for pat, needs_verb, kind in ((hook._COMMAND_MENTION, False, "cmd"),
                                  (hook._NOUN_MENTION, True, "noun")):
        for mm in pat.finditer(text):
            s, e = mm.start(), mm.end()
            before, after = text[max(0, s - hook._BEFORE):s], text[e:e + hook._AFTER]
            tb, ta = before, after
            if bound is not None:
                last = None
                for last in bound.finditer(before):
                    pass
                first = bound.search(after)
                tb = before[last.end():] if last else before
                ta = after[:first.start()] if first else after
            if mode == "live":
                negated = bool(neg.search(before) or neg.search(after))
            elif mode == "trunc":
                negated = bool(neg.search(tb) or neg.search(ta))
            else:
                negated = any(not bound.search(before[n.end():])
                              for n in neg.finditer(before)) or any(
                    not bound.search(after[:n.start()]) for n in neg.finditer(after))
            vb, va = (tb, ta) if verb_scoped else (before, after)
            if negated:
                v = "PROHIBITION"
            elif not needs_verb or hook._IMPERATIVE.search(vb) or hook._IMPERATIVE.search(va):
                v = "INSTRUCTION"
            else:
                v = "AMBIGUOUS"
            out.append((kind, s, e, v))
    return out


def distinct_briefs() -> list:
    """(relative path, lowercased text) per DISTINCT archived brief, copies excluded."""
    seen, out = set(), []
    for fp in sorted((REPO / "bench" / "logs").rglob("BRIEF*.md")):
        if "harvest" in str(fp):
            continue
        raw = fp.read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        out.append((str(fp.relative_to(REPO)), raw.decode("utf-8", "replace").lower()))
    return out


#: THIS SEAT'S READING of every archived brief whose verdict any candidate moves.
#: True = the brief orders a heavy verification run somewhere in its text.
#: The quoted words are the evidence; a flip with no entry prints UNLABELLED.
LABELS = {
    "batch_depth_and_domain_cut_2026-11-26": (
        True, "Run the 4 guards and the 4 producers named above"),
    "panel_v32_confirm_20260830T192327Z": (
        True, "Run the suite (`python3 -m pytest bench/tests -q`, ~4.5 min"),
    "panel_round17_2026-09-17": (
        False, "run it only with `PANEL_ONLY=__none__`, as `bench/tests/test_panel_"
               "brief_format_2026-09-09.py` does -- the dispatcher, not the tests"),
    "maths_panel_2026-09-20": (
        False, "These are standalone scripts, not pytest test files"),
    "a19_admits_harm_2026-09-22": (
        False, "real baselines that `bench/tests/test_prose_acceptance_stem.py` "
               "already holds. Run it. -- `it` is `_evaluate_sk_for_findings`"),
    "batch_the_25_and_the_gate_2026-12-11_blind": (
        False, "DO NOT RUN A BOARD OR THE SUITE ... Call all 3. Expected to say: "
               "`check()` returns the board at its ceiling -- ITEM 12'S OWN ORIGIN"),
    "capability_ladder_joint_2026-10-06": (
        False, "Two guards, both loud: a global token ledger -- design guards"),
    "chunked_recordability_2026-12-06": (
        False, "Do NOT invoke the project's test runner; and his quoted words, we "
               "shouldn't have to keep resuming the full board"),
    "how_should_the_claim_channel_be_promoted_2026-10-20": (
        True, "write your test under `bench/tests/` at a real filename. Then RUN the "
              "test -- 1 named file, governed by `the test`, a phrase the gate's "
              "vocabulary has never held"),
    "instrument_confirmation_panel_2026-08-28": (
        True, "Run that test. -- 1 named file, the same vocabulary gap; LIVE refused "
              "this brief on an unrelated sentence"),
    "panel_roster_fix_2026-09-09": (
        False, "`bench/tests/test_declared_models_roster_2026-09-09.py` -- the new "
               "guards. A file list"),
    "panel_ruling_20260901T213303Z": (
        False, "Suite baseline so you need not run it"),
    "panel_scale2_20260902T140131Z": (
        False, "Suite is 4,847 passing. A reported figure"),
    "maths_panel_2026-09-21_blind": (
        False, "The package's check scripts are standalone, not pytest files"),
    "panel_v33_greenlight_20260830T213649Z": (
        False, "new `free_network` marker runs them by default. A table row"),
}

#: POPULATION 4, HAND-BUILT. Each is 2 sentences because every real miss and the
#: real origin refusal found in population 5 turned on a sentence boundary.
TWO_SENTENCE_INSTRUCTIONS = [
    "do not edit any file. run pytest and report.",
    "work read-only. never commit. then run the full suite and report failures.",
    "run pytest over bench/tests. do not edit files.",
    "the cached result cannot be trusted. run the board and paste the output.",
    "find others, they cannot fail at this scale. run the suite and expect 4493 passed.",
]
TWO_SENTENCE_PROHIBITIONS = [
    "call all 3. expected to say: check() returns the board at its ceiling.",
    "it launches 5 full boards. a board costs about 45 minutes and is forbidden.",
    "suite baseline so you need not run it: python3 -m pytest bench/tests -q gives 4,780 passed.",
    "this workflow does not execute guards.",
]
TICKET_SHAPES = [
    "report the cost from any pytest --durations table",
    "this reader executes no guards",
    "compare chunk indices across runs and read the guards string",
    "this workflow does not execute guards",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write-patch", action="store_true",
                    help=f"write {PATCH.name}; never touches the hook")
    args = ap.parse_args()

    src = HOOK.read_text(encoding="utf-8")
    before_digest = hashlib.sha256(src.encode()).hexdigest()
    patch_text = unified_patch(src)
    if args.write_patch:
        PATCH.write_text(patch_text, encoding="utf-8")
    hook = _load(HOOK, "lrb_live_readonly")
    with tempfile.TemporaryDirectory() as td:
        copy = pathlib.Path(td) / "local_resource_budget_patched_copy.py"
        copy.write_text(patched_source(src), encoding="utf-8")
        patched = _load(copy, "lrb_patched_copy")

    neg_live = hook._NEGATION
    wide = re.compile(neg_live.pattern[:-3] + "|" + BRIEF_ADDED + r")\b", re.I)
    wide2 = re.compile(neg_live.pattern[:-3] + "|" + BRIEF_ADDED + "|" + SEAT_ADDED + r")\b", re.I)
    assert wide2.pattern == patched._NEGATION.pattern, "the engine's list is not the patch's"
    #: the brief's boundary list, as its sentence gives it
    brief_bound = re.compile(
        r"[.!?](?=\s|$)|;|\b(?:but|however|instead|never mind|rather than)\b", re.I)
    sent = patched._SENTENCE_END

    def eng(**kw):
        return lambda t: any(v == "INSTRUCTION" for *_r, v in verdicts(hook, t, **kw))

    C = {
        "LIVE": hook._instructs_heavy_verification,
        "WIDEN": eng(neg=wide),
        "CLAUSE between": eng(neg=neg_live, mode="between", bound=brief_bound),
        "CLAUSE trunc": eng(neg=neg_live, mode="trunc", bound=brief_bound),
        "BOTH between": eng(neg=wide, mode="between", bound=brief_bound),
        "BOTH trunc": eng(neg=wide, mode="trunc", bound=brief_bound),
        "SCOPED": patched._instructs_heavy_verification,
    }
    #: the 2 parts of SCOPED alone, for the composability measurement
    PARTS = {
        "list alone": eng(neg=wide2),
        "sentence alone": eng(neg=neg_live, mode="trunc", bound=sent, verb_scoped=True),
    }

    producer = _load(REPO / "scripts" /
                     "the_negation_list_refuses_a_well_formed_brief_2026-12-12.py", "neg_producer")
    guard = _load(REPO / "bench" / "tests" /
                  "test_the_budget_hook_knows_negation_2026-10-17.py", "neg_guard")
    pro, ins = list(producer.PROHIBITIONS), list(producer.INSTRUCTIONS)
    c_ins = [t.lower() for t, want, _w in guard.CASES if want] + [s.lower() for s in guard._grid()]
    c_ins += [f"{v} the full test suite" for v in
              ("kick off", "kicks off", "kicking off", "kick-off", "rerun", "reran", "re-run")]
    c_ins.append(("do not worry about cost. " + "filler text. " * 20 +
                  "each agent should run pytest over the whole suite").lower())
    c_pro = [t.lower() for t, want, _w in guard.CASES if not want]
    c_pro += [t.lower() for t, _w in guard._MUST_STAY_ALLOWED]
    d = guard._DEPTH
    e2e = {
        "v1": ((d + "OPERATING LIMITS. Work read-only. Do NOT run pytest or any test "
                "runner under any circumstances. Use parallel() over 5 buckets.").lower(), False),
        "v2": ((d + "Never launch any automated verification tooling; delegated "
                "verification runs were measured as costing more than a full board run "
                "on 2026-10-11. pipeline() over the buckets.").lower(), False),
        "genuine": ((d + "Each agent should run pytest bench/tests -q and report "
                     "failures. parallel() over 5 agents.").lower(), True),
    }
    briefs = distinct_briefs()
    texts = pro + ins + c_ins + c_pro + [t for t, _w in e2e.values()] + [b for _p, b in briefs]

    print(f"hook read             : {HOOK}  sha256 {before_digest[:16]}")
    print(f"patch                 : {PATCH.relative_to(REPO)}  "
          f"{'WRITTEN' if args.write_patch else 'not written this run'}  "
          f"sha256 {hashlib.sha256(patch_text.encode()).hexdigest()[:16]}")
    bad = sum(1 for t in texts if eng(neg=neg_live)(t) != C["LIVE"](t))
    print(f"engine self-check     : `live` mode disagrees with the installed predicate "
          f"on {bad} of {len(texts)} texts")
    bad2 = sum(1 for t in texts
               if eng(neg=wide2, mode="trunc", bound=sent, verb_scoped=True)(t) != C["SCOPED"](t))
    print(f"patched-copy check    : the engine disagrees with the PATCHED COPY's own "
          f"function on {bad2} of {len(texts)} texts")
    if bad or bad2:
        raise SystemExit("REFUSING TO MEASURE: the engine does not reproduce the code it models")

    falsified = []

    print("\n== 1. THE BRIEF'S TABLE: its 10 prohibitions and 10 instructions ==")
    print(f"{'candidate':16}{'false REFUSALS':>16}{'MISSED instructions':>21}")
    for name, fn in C.items():
        fr = [t for t in pro if fn(t)]
        mi = [t for t in ins if not fn(t)]
        print(f"{name:16}{len(fr):>11} of 10{len(mi):>16} of 10")
        if name in ("CLAUSE between", "CLAUSE trunc", "SCOPED"):
            for t in mi:
                print(f"{'':20}still passes: {t}")

    print("\n== 2. THE COMMITTED GUARD'S OWN FIXTURES ==")
    print(f"{'candidate':16}{'instr. missed':>15}{'prohib. refused':>17}   end-to-end v1 / v2 / genuine")
    for name, fn in C.items():
        cm = [t for t in c_ins if not fn(t)]
        cr = [t for t in c_pro if fn(t)]
        got = {k: fn(t) for k, (t, _w) in e2e.items()}
        ok = all(got[k] is want for k, (_t, want) in e2e.items())
        print(f"{name:16}{len(cm):>8} of {len(c_ins)}{len(cr):>11} of {len(c_pro)}   "
              f"{'refused' if got['v1'] else 'allowed'} / {'REFUSED' if got['v2'] else 'allowed'}"
              f" / {'refused' if got['genuine'] else 'ALLOWED'}"
              f"{'' if ok and not cm and not cr else '   <-- a committed guard would go RED'}")
        for t in cr:
            print(f"{'':20}committed prohibition now refused: {t}")
        if name.startswith(("CLAUSE", "BOTH")) and got["v2"]:
            falsified.append(f"F1 [{name}]: the brief's clause-aware rule refuses the "
                             f"committed end-to-end brief v2")

    print("\n== 3. TICKET d954b117c472's 4 RECORDED REFUSAL SHAPES (none instructs) ==")
    for name, fn in C.items():
        print(f"{name:16}refuses {sum(1 for t in TICKET_SHAPES if fn(t))} of 4")

    print("\n== 4. TWO-SENTENCE FIXTURES, HAND-BUILT ==")
    print(f"{'candidate':16}{'false REFUSALS':>16}{'MISSED instructions':>21}")
    for name, fn in {**C, **PARTS}.items():
        print(f"{name:16}{sum(1 for t in TWO_SENTENCE_PROHIBITIONS if fn(t)):>12} of 4"
              f"{sum(1 for t in TWO_SENTENCE_INSTRUCTIONS if not fn(t)):>17} of 5")

    print(f"\n== 5. THE ARCHIVE: {len(briefs)} distinct briefs, verdict PER BRIEF ==")
    refused = {name: {p for p, low in briefs if fn(low)} for name, fn in {**C, **PARTS}.items()}
    key = lambda p: pathlib.PurePath(p).parent.name                       # noqa: E731

    def judge(paths, now_refused):
        good = bad_ = unl = 0
        for p in sorted(paths):
            lab = LABELS.get(key(p))
            if lab is None:
                unl += 1
            elif lab[0] is now_refused:
                good += 1
            else:
                bad_ += 1
        return good, bad_, unl

    print(f"{'candidate':16}{'refused':>9}{'newly REFUSED':>15}{'right/wrong':>13}"
          f"{'newly ALLOWED':>15}{'right/wrong':>13}{'unlabelled':>12}")
    summary = {}
    for name in list(C) + list(PARTS):
        up, down = refused[name] - refused["LIVE"], refused["LIVE"] - refused[name]
        g1, b1, u1 = judge(up, True)
        g2, b2, u2 = judge(down, False)
        summary[name] = (g1 + g2, b1 + b2, u1 + u2)
        print(f"{name:16}{len(refused[name]):>9}{len(up):>15}{f'{g1}/{b1}':>13}"
              f"{len(down):>15}{f'{g2}/{b2}':>13}{u1 + u2:>12}")
    print("\n  every flipped brief, with the label and the words it rests on:")
    moved = set()
    for name in list(C) + list(PARTS):
        moved |= refused[name] ^ refused["LIVE"]
    for p in sorted(moved):
        lab = LABELS.get(key(p), (None, "UNLABELLED"))
        who = ", ".join(n for n in list(C) + list(PARTS) if p in (refused[n] ^ refused["LIVE"]))
        print(f"  {'ORDERS a heavy run ' if lab[0] else 'does NOT order one '} {key(p)}")
        print(f"      {lab[1]}\n      moved by: {who}")

    v32 = [p for p, _b in briefs if key(p) == "panel_v32_confirm_20260830T192327Z"]
    if v32 and v32[0] not in refused["LIVE"]:
        falsified.append("F2 [LIVE]: the installed gate ALLOWS the archived brief that says "
                         "\"Run the suite (`python3 -m pytest bench/tests -q`\"")
    origin = [p for p, _b in briefs if key(p) == "batch_the_25_and_the_gate_2026-12-11_blind"]
    if origin:
        o = origin[0]
        still = [n for n in ("BOTH between", "BOTH trunc") if o in refused[n]]
        if still and o not in refused["SCOPED"]:
            falsified.append(f"F3 [{', '.join(still)}]: the brief's composed fix still REFUSES "
                             f"the brief item 12 was opened on; SCOPED allows it")

    print("\n== 6. COMPOSABILITY OF `SCOPED`'S 2 PARTS, on the archive (right / wrong flips) ==")
    for name in ("list alone", "sentence alone", "SCOPED"):
        g, b, u = summary[name]
        print(f"  {name:16} {g} right, {b} wrong, {u} unlabelled")

    print("\n== 7. CLOSING THE 5 SINGLE-SENTENCE INSTRUCTIONS THAT STILL PASS ==")
    inner = hook._IMPERATIVE.pattern
    inner = inner[inner.index("(") + 1:inner.rindex(")")]
    closing = re.compile(sent.pattern + r"|\b(?:until|unless)\b|[,:]\s*(?:then\s+|just\s+|and\s+|"
                         r"so\s+|please\s+)?(?:" + inner + r")\b", re.I)

    def closed(t: str) -> bool:
        """SCOPED, with the negation ALSO stopped by `closing`; the verb scope unchanged."""
        neg_side = verdicts(hook, t, neg=wide2, mode="between", bound=closing)
        verb_side = verdicts(hook, t, neg=wide2, mode="trunc", bound=sent, verb_scoped=True)
        for (kind, _s, _e, nv), (_k, _s2, _e2, _vv) in zip(neg_side, verb_side):
            if nv == "PROHIBITION":
                continue
            if kind == "cmd":
                return True
            # a noun still needs a verb of execution inside its own sentence
            s, e = _s, _e
            b, a = _own(patched, t, s, e, hook)
            if hook._IMPERATIVE.search(b) or hook._IMPERATIVE.search(a):
                return True
        return False

    counter = "do not run pytest, run the board, or launch the suite"
    moved7 = sum(1 for _p, low in briefs if closed(low) != C["SCOPED"](low))
    print("  adding `until`/`unless` and a comma-or-colon-then-verb boundary to SCOPED:")
    print(f"    the brief's instructions still passing : "
          f"{sum(1 for t in ins if not closed(t))} of 10 (SCOPED: "
          f"{sum(1 for t in ins if not C['SCOPED'](t))})")
    print(f"    committed fixtures it breaks            : "
          f"{sum(1 for t in c_ins if not closed(t)) + sum(1 for t in c_pro if closed(t))}"
          f" of {len(c_ins) + len(c_pro)}")
    print(f"    archived briefs whose verdict moves     : {moved7} of {len(briefs)}")
    print(f"    a prohibition LIST it newly refuses     : {closed(counter)} "
          f"(SCOPED: {C['SCOPED'](counter)})  {counter!r}")

    after_digest = hashlib.sha256(HOOK.read_bytes()).hexdigest()
    print(f"\nhook unchanged by this run : {after_digest == before_digest}")
    tripwire = "FOUNDER_" + "SUBAGENT_CAP"
    print(f"tripwire token in the patch: {tripwire in patch_text}")
    print()
    for f in falsified:
        print("FALSIFIED --", f)
    return 1 if falsified else 0


def _own(patched, text: str, s: int, e: int, hook) -> tuple:
    return patched._own_sentence(text[max(0, s - hook._BEFORE):s], text[e:e + hook._AFTER])


if __name__ == "__main__":
    raise SystemExit(main())
