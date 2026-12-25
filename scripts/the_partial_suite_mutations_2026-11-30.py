#!/usr/bin/env python3
"""Mutate both halves of the partial-suite fix and count what goes RED.

★ WHY. `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`
passed first time, and a guard that passes first time has not been shown to be
able to FAIL. This harness reverts the fix 6 ways and reports which mutations
the guard catches. A mutation nothing catches names a hole.

★ THE ANCHORS ARE DERIVED FROM THE SUBJECT, NOT TYPED. Each mutation locates
its target by reading the live file and asserting the anchor resolves EXACTLY
once before substituting. An anchor that resolves 0 times is reported as
UNRESOLVED rather than silently skipped -- on 2026-11-29 a harness in this
project pinned a sentence carrying a count, the count moved, and the anchor
resolved 0 times while the harness reported success.

★ IT RESTORES THE TREE. Every mutation is applied to a COPY of the file's bytes
and the original is written back in a `finally`, including on an exception or a
keyboard interrupt. Both files are then compared against the bytes read before
the first mutation, and an inequality raises rather than printing a warning.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

#: ★ DERIVED FROM `__file__`, NOT TYPED. BOTH FREE SEATS REFUSED TO RUN THIS
#: HARNESS because of the literal that used to be here, and they were right.
#: `scripts/<this file>` sits one level under the repository, so the parent of
#: the parent is the checkout this copy belongs to -- whichever copy that is.
#:
#: WHAT THE TYPED PATH DID. A seat working in its own sandbox would have
#: mutated the FOUNDER'S live tree instead of the copy it was given, and a run
#: killed between a mutation and its restore strands that change in the live
#: checkout. That happened to 4 tracked files on 2026-11-30. Worse, a verdict
#: like "6 of 6 mutations caught" would describe the live tree while claiming to
#: describe the sandbox, so the number would be attached to the wrong subject.
#: The `fable` seat also noted the concurrency hazard: 2 blind seats running
#: such a harness at once could each "restore" the other's mutated bytes.
#:
#: MEASURED THE SAME DAY: 41 scripts under `scripts/` carry this literal and 13
#: of them are mutation harnesses. This fixes 1 of the 13; the rest are B293's
#: backlog and are NOT silently left unmentioned.
REPO = pathlib.Path(__file__).resolve().parent.parent
RECORDER = REPO / "scripts" / "suite_record.py"
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
GUARD = REPO / "bench" / "tests" / "test_a_partial_suite_cannot_be_recorded_2026-11-30.py"

#: (name, file, anchor-that-must-resolve-once, replacement, what-it-reverts)
MUTATIONS = [
    ("recorder: drop the refusal entirely", RECORDER,
     "    if declares_itself_partial(log_text):",
     "    if False and declares_itself_partial(log_text):",
     "the recorder half -- a declared partial log records again"),

    ("recorder: predicate always says complete", RECORDER,
     "    return PARTIAL_SENTINEL in log_text",
     "    return False",
     "the predicate, leaving the call site intact but inert"),

    ("recorder: check moved AFTER the parse", RECORDER,
     "    if declares_itself_partial(log_text):",
     "    _ = parse(log_text)\n    if declares_itself_partial(log_text):",
     "the ordering, so an unparseable partial blames the parse"),

    ("runner: spell its own divergent sentinel", RUNNER,
     #: ★ ANCHOR MOVED TO A STABLE SITE, 2026-12-06, AFTER IT BROKE TWICE.
     #: It pinned the IMPORT BLOCK, which gained the ledger names once and
     #: GitUnavailable again, and each time the harness reported "this mutation
     #: tested NOTHING". The property is unchanged -- the runner must not spell
     #: its own divergent sentinel -- but `aggregate_lines` is where the
     #: sentinel actually reaches the log, so the anchor now sits at the point
     #: of USE, which no import change can move.
     "    out = [PARTIAL_SENTINEL if partial else COMPLETE_SENTINEL]",
     '    out = ["CDSFL_PARTIAL=1" if partial else "CDSFL_PARTIAL=0"]',
     "the single definition -- 2 files, 2 spellings"),

    #: ★ THESE 2 ANCHORS WERE RE-DERIVED ON 2026-11-30 AFTER A FIRST RUN
    #: REPORTED THEM UNRESOLVED. They pointed at inline `emit(...)` calls at the
    #: foot of `main()`; closing the 3 holes this harness found moved both lines
    #: into `aggregate_lines`, so the old anchors resolved 0 times. The harness
    #: SAID SO rather than reporting success, which is the whole reason an
    #: unresolved anchor is a distinct outcome here.
    ("runner: pytest-shaped tail on a partial run", RUNNER,
     '        out.append(f"{parts}; elapsed {total_el:.2f} seconds")',
     '        out.append(f"{parts} in {total_el:.2f}s")',
     "the producer half -- the parseable tail returns"),

    ("runner: always declare complete", RUNNER,
     "    out = [PARTIAL_SENTINEL if partial else COMPLETE_SENTINEL]",
     "    out = [COMPLETE_SENTINEL]",
     "the statement, so a partial run claims full coverage"),

    #: ★ ADDED AFTER THE PANEL. The `fable` seat showed by execution that
    #: a run whose chunks ABORTED emitted COMPLETE and recorded ~16,000
    #: passes as a green full suite. This mutation reverts the repair.
    #: ★ RETARGETED 2026-12-06, AND THE REASON IS A FINDING IN ITS OWN RIGHT.
    #: This mutation used to set `_unknown = bool(aborted) or ...` to False, and
    #: that anchor NO LONGER BITES: under his order of 2026-12-06 partiality is
    #: decided by the coverage ledger, and the unknown flag now travels on each
    #: CHUNK's row, derived from a before/after snapshot of the abort, hung and
    #: memory-bound lists. `_unknown` survives only as fallback reason text, so
    #: reverting it changes no decision and the guard would have stayed green --
    #: a mutation reporting a HOLE where the protection had simply MOVED. That
    #: is `a mutation harness must derive its anchors` applied to the harness
    #: itself. The property probed is unchanged; the anchor now carries it.
    ("runner: ignore aborted/hung/memory-bound chunks", RUNNER,
     "                unknown=unknown_outcome(\n"
     "                    _snap, (len(aborted), len(hung), len(membound)))\n"
     "                or _straddled,",
     "                unknown=False,",
     "the unknown-outcome half -- an aborted chunk counts as covered"),

    ("runner: ignore a chunk that STRADDLED a source change", RUNNER,
     "                or _straddled,",
     "                or False,",
     "the straddle term -- a chunk measured across 2 trees reads consistent"),

    ("runner: the unknown seam always says KNOWN", RUNNER,
     "    return tuple(before) != tuple(after)",
     "    return False",
     "the seam's body, leaving the call site intact but inert"),

    ("runner: unknown by TRUTHINESS instead of the snapshot", RUNNER,
     "    return tuple(before) != tuple(after)",
     "    return bool(after[0]) or bool(after[1]) or bool(after[2])",
     "the snapshot -- 1 abort poisons every later chunk's coverage"),

    #: ──── HIS ORDER OF 2026-12-06: COVERAGE DECIDES, NOT INVOCATION SHAPE ────
    ("runner: decide partiality from the INVOCATION again", RUNNER,
     "        _partial = bool(_why)",
     "        _partial = bool(_ONLY) or START > 1 or bool(_LIMIT)",
     "the whole fix -- a resume is stamped partial though coverage is complete"),

    ("runner: compute the stitch and DISCARD it", RUNNER,
     '                _parts = ", ".join(f"{v} {k}" for k, v in sorted(_st.items()))',
     "                pass",
     "the summed tail -- a 2-chunk final leg declares itself the full suite"),

    ("runner: let the 2 ledger reads disagree", RUNNER,
     "            if not _st or _covered != len(chunks):",
     "            if False:",
     "the agreement requirement between the gap and the stitched read"),

    ("runner: accept an UNKNOWN source state", RUNNER,
     "        _why = _nodigest or _gap or _trunc",
     "        _why = _gap or _trunc",
     "the fail-closed refusal when git cannot answer"),

    ("runner: report the PEAK count as the chunk count", RUNNER,
     "        for _line in aggregate_lines(_parts, _el, _legs_ran,",
     "        for _line in aggregate_lines(_parts, _el, len(peaks),",
     "the top-level leg counter -- bisection inflates the declared count"),

    ("runner: ignore CDSFL_CHUNK_LOGDIR for the log path", RUNNER,
     '_OUT_DIR = os.environ.get("CDSFL_CHUNK_LOGDIR", "").strip()',
     '_OUT_DIR = ""',
     "the parameterised log path -- a guard clobbers a live sweep's log"),

    ("runner: stop writing coverage rows", RUNNER,
     "            append_coverage(",
     "            None and append_coverage(",
     "the ledger itself -- nothing records that a chunk succeeded"),

    ("recorder: gap ignores MISSING chunks", RECORDER,
     "    missing = sorted(wanted - set(here))",
     "    missing = []",
     "the missing-chunk half -- 1 chunk of 169 reads as a full suite"),

    ("recorder: gap ignores the SOURCE STATE", RECORDER,
     '    here = {r["index"]: r for r in mine if r.get("digest") == digest}',
     '    here = {r["index"]: r for r in mine}',
     "the same-source-state rule -- a stitch spans 2 different trees"),

    ("recorder: gap ignores UNKNOWN outcomes", RECORDER,
     '    unknown = sorted(i for i, r in here.items() if r.get("unknown"))',
     "    unknown = []",
     "the unknown-outcome refusal at full coverage"),

    ("recorder: gap ignores the POPULATION", RECORDER,
     '            if r.get("population") == population\n'
     '            and r.get("chunk_size") == chunk_size\n'
     '            and r.get("n_chunks") == n_chunks]',
     '            if r.get("chunk_size") == chunk_size\n'
     '            and r.get("n_chunks") == n_chunks]',
     "the population identity -- a board's coverage satisfies the suite"),

    ("recorder: gap ignores the CHUNK SIZE", RECORDER,
     '            if r.get("population") == population\n'
     '            and r.get("chunk_size") == chunk_size\n'
     '            and r.get("n_chunks") == n_chunks]',
     '            if r.get("population") == population\n'
     '            and r.get("n_chunks") == n_chunks]',
     "the chunk-size identity -- index 3 of 6 reads as index 3 of 8"),

    #: ★ BOTH DIRECTIONS OF THE ROW SELECTOR, 2026-12-06. The anchor here was
    #: `if idx in seen: continue`, which no longer exists: z3 and an exhaustive
    #: enumeration showed that selecting the FIRST row disagrees with
    #: `coverage_gap`'s own dict-comprehension selection on 815 of 1296
    #: gap-empty states, so the function now takes the LAST row per index.
    ("recorder: select the FIRST row per index again", RECORDER,
     '        sel[r["index"]] = r',
     '        sel.setdefault(r["index"], r)',
     "the last-row rule -- a re-run no longer supersedes an aborted attempt"),

    ("recorder: count a re-run chunk TWICE", RECORDER,
     '        sel[r["index"]] = r',
     "        sel[len(sel)] = r",
     "the once-per-index rule -- a double-checked chunk doubles its passes"),

    ("recorder: admit unparsable ledger rows", RECORDER,
     '        if isinstance(row, dict) and isinstance(row.get("index"), int):',
     "        if True:",
     "fail-closed reading -- a corrupt ledger yields phantom coverage"),

    ("recorder: put the ledger where git can see it", RECORDER,
     'os.environ.get("CDSFL_CHUNK_LOGDIR") or REPO / ".cdsfl_tmp")',
     'os.environ.get("CDSFL_CHUNK_LOGDIR") or REPO)',
     "the git-ignored default -- the ledger dirties the tree it digests"),

    ("recorder: drop HEAD from the source digest", RECORDER,
     '    acc.update(head.stdout.strip().encode() + b"\\n")',
     '    acc.update(b"")',
     "the HEAD half -- a checkout between legs becomes invisible"),

    #: ──── THE 2026-12-06 ADVERSARIAL PASS: 1 ROOT CAUSE, 6 DEFECTS ────
    ("recorder: strip the porcelain output again (THE root cause)", RECORDER,
     '    fields = r.stdout.split("\\0")',
     '    fields = r.stdout.strip().split("\\0")',
     "the no-strip read -- the FIRST path loses a character and hashes ABSENT"),

    ("recorder: stop expanding untracked directories", RECORDER,
     '"status", "--porcelain=v1", "-z", "-uall"',
     '"status", "--porcelain=v1", "-z"',
     "-uall -- a new directory collapses to 1 row and hides every file in it"),

    ("recorder: ignore git's exit code on HEAD", RECORDER,
     "    if head.returncode != 0:",
     "    if False:",
     "fail-closed -- an unknown tree collapses to a shared constant"),

    ("recorder: drop the rename's ORIGINAL path", RECORDER,
     '        if status[0] in "RC" or status[1] in "RC":',
     "        if False:",
     "rename handling -- the original path is misread as the next status row"),

    ("recorder: sort the population again", RECORDER,
     "    for r in paths:",
     "    for r in sorted(paths):",
     "order sensitivity -- 2 orderings share 1 identity, chunk 7 differs"),

    ("recorder: delimit the population with a newline", RECORDER,
     '        acc.update(r.encode() + b"\\0")',
     '        acc.update(r.encode() + b"\\n")',
     "the NUL delimiter -- a path containing a newline collides"),

    #: ★ 1 MUTATION RETIRED HERE, 2026-12-06, AND NOT SILENTLY. It reverted a
    #: length prefix in `population_digest` and the harness reported it as a
    #: GREEN HOLE. The right question was whether a test was POSSIBLE, and it
    #: was not: over 155 lists of LEGAL paths, NUL-joining gives 0 collisions
    #: WITH and WITHOUT the prefix, so no legal input can distinguish it. The
    #: prefix was an addition nothing could reach, `additive-standard` refuses
    #: those, and it was REMOVED rather than given a test that cannot fail.
    #: Producer: `scripts/is_the_population_length_prefix_reachable_2026-12-06.py`.
    #: The NUL-delimiter mutation below is genuine (24 collisions under a
    #: newline even with the prefix) and keeps its test.

    ("recorder: drop the index-range guard", RECORDER,
     '        if not 1 <= r["index"] <= n_chunks:',
     "        if False:",
     "the range guard -- an out-of-range row inflates the recorded counts"),

    ("recorder: stop digesting out-of-tree inputs", RECORDER,
     "    for d in OUT_OF_TREE_INPUTS:",
     "    for d in ():",
     "the out-of-tree half -- a guard's input changes invisibly"),

    ("recorder: treat a MISSING out-of-tree dir as empty", RECORDER,
     '            acc.update(str(d).encode() + b":NO-SUCH-DIR\\n")',
     "            pass",
     "the absent marker -- a deleted folder agrees with an empty one"),

    ("recorder: digest the GENERATED paths too", RECORDER,
     "        if not rel or rel.startswith(SOURCE_EXCLUDE):",
     "        if not rel:",
     "the exclusion list -- a run's own output refuses its own stitch"),
    #: ──── THE FREE PANEL'S 2 CRITICAL FINDINGS, 2026-12-06 ────
    #: ★ ANCHOR REPAIRED 2026-12-06, 2nd time. It pinned the exit-code term as
    #: the LAST line of the condition; composing `session_ended_early` onto the
    #: end moved the closing bracket off it and the harness reported "this
    #: mutation tested NOTHING". An anchor that includes a line's TERMINATOR
    #: breaks whenever a term is appended, so it now pins the term alone.
    ("runner: ignore the child's EXIT CODE again", RUNNER,
     '                    or chunk_outcome_is_unknown(res["rc"], _red_here)\n',
     "",
     "the exit-code half -- rc 5 with no tests collected reads as known"),

    ("runner: the exit-code seam always says KNOWN", RUNNER,
     "    if rc == 0:\n        return red != 0",
     "    if rc == 0:\n        return False",
     "the green-exit contradiction case"),

    ("runner: rc 1 with no visible reds reads KNOWN", RUNNER,
     "        return red == 0          # failed, but the summary shows nothing",
     "        return False",
     "the failed-but-invisible case"),

    ("runner: adopt the seat's INCOMPLETE predicate", RUNNER,
     "    return True                  # 2, 3, 4, 5: the session did not complete",
     "    return red == 0",
     "the interrupted-after-a-failure case the seat's own form missed"),

    ("runner: lose the red count before the abort test", RUNNER,
     "            _red_here = sum(",
     "            _red_here = 0 and sum(",
     "the red derivation -- every ordinary red chunk becomes UNKNOWN"),

    ("runner: drop the strict network guard from the child", RUNNER,
     '    env["CDSFL_NETGUARD_STRICT"] = "1"',
     "    pass",
     "the strict guard -- a chunk runs weaker than the recorded command"),

    ("runner: hand the child a BARE environment", RUNNER,
     "    env = dict(os.environ)",
     "    env = {}",
     "the inherited environment -- PATH and the offline caches vanish"),

    ("runner: stop passing the env to the child", RUNNER,
     "                             env={**child_env(), CHUNK_TOKEN_VAR: chained},\n",
     "                             env={**os.environ, CHUNK_TOKEN_VAR: chained},\n",
     "the wiring -- child_env is computed and never reaches Popen"),

    ("recorder: exclude bench/logs from the suite digest again", RECORDER,
     'SOURCE_EXCLUDE = (".cdsfl_tmp/", "bench/tickets/",',
     'SOURCE_EXCLUDE = ("bench/logs/", ".cdsfl_tmp/", "bench/tickets/",',
     "cc2's finding -- the digest goes blind to guard-walked log reports"),
    #: ──── THE JOINT ROUND REFUTED MY OWN FIX, 2026-12-06 ────
    ("runner: drop the stop-notice half of the composed check", RUNNER,
     '                    or session_ended_early(res["out"])):',
     "                    ):",
     "the notice -- pytest.exit(returncode=0) records a green early exit"),

    ("runner: the stop-notice seam always says FINISHED", RUNNER,
     "    return bool(_STOP_NOTICE.search(out or \"\"))",
     "    return False",
     "the notice's body, leaving the call site intact but inert"),

    ("runner: match ANY banner, not pytest's stop words", RUNNER,
     '    r"^!{3,}.*(?:Exit|Interrupted|stopping after|KeyboardInterrupt"\n'
     '    r"|NO TESTS RAN).*!{3,}\\s*$", re.M | re.IGNORECASE)',
     '    r"^!{3,}.*!{3,}\\s*$", re.M | re.IGNORECASE)',
     "the stop-word requirement -- a test printing !!! is marked unknown"),

    #: ★ 1 MUTATION RETIRED HERE, 2026-12-06, AND NOT SILENTLY. It was seat
    #: `fable`'s cannot-fail mutant -- keep the call to
    #: `chunk_outcome_is_unknown` and discard its answer with `and False` -- and
    #: it was reported as a GREEN HOLE. 2 attempts to close it with a
    #: behavioural test FAILED, and measuring instead of guessing a 3rd time
    #: explained why: over 10 constructed pytest sessions the exit-code term is
    #: the UNIQUE catcher in **0 of 10**. The `"(no summary"` term catches the
    #: no-tests and raising-hook cases; the stop notice catches every early
    #: exit. So no input can distinguish the term, and a test for it cannot
    #: fail. Producer:
    #: `scripts/neither_the_exit_code_nor_the_notice_alone_2026-12-06.py`.
    #:
    #: ★ THE TERM NEVERTHELESS STAYS, AND THE DIFFERENCE FROM THE LENGTH PREFIX
    #: IS THE POINT. The prefix was REMOVED because NUL-joining is PROVABLY
    #: injective, so no future input could ever distinguish it. This redundancy
    #: is EMPIRICAL, over 10 cases in 1 pytest version, and the term it is
    #: redundant against -- the stop notice -- matches pytest's terminal TEXT,
    #: which is already ticketed as format-dependent. If that format changes the
    #: notice goes inert and the exit code becomes the only catcher for
    #: `returncode=0`, `returncode=1` after a failure, and `-x` stopping early.
    #: A measured redundancy in one version is not a proof, so the defence stays
    #: and the unreachable mutation goes.

    ("recorder: exclude seat_evidence from the suite digest again", RECORDER,
     'SOURCE_EXCLUDE = (".cdsfl_tmp/", "bench/tickets/", ".pytest_cache/")',
     'SOURCE_EXCLUDE = (".cdsfl_tmp/", "bench/tickets/",\n'
     '                  "experimental_notes/seat_evidence/", ".pytest_cache/")',
     "cc2's 2nd finding -- a panel harvest between legs becomes invisible"),
    ("runner: restore the blocking Timeout substring", RUNNER,
     '            if ("(no summary" in summary\n',
     '            if ("(no summary" in summary or "Timeout" in res["out"]\n',
     "the removal -- a known-red chunk goes permanently unknown again"),

    #: ADDED 2026-12-07 FOR pf:19c0fc94e3db, the chunked board exiting 0
    #: on a partial run. The exit code named only `red`, `aborted`,
    #: `membound` and `hung`; the coverage verdict `_partial` was computed,
    #: printed, and then discarded. These 5 revert each half of the repair.
    ('runner: the exit code ignores the coverage verdict', RUNNER,
     '    if partial:\n        #: NOT `and red == 0`: a partial run is unrecordable whatever its\n        #: counts say, because the counts describe only the chunks that ran.\n        return 1',
     '    if False and partial:\n        return 1',
     'the whole repair -- a partial run exits 0 again'),

    ('runner: the coverage verdict is INVERTED', RUNNER,
     '    if partial:\n        #: NOT `and red == 0`: a partial run is unrecordable whatever its\n        #: counts say, because the counts describe only the chunks that ran.\n        return 1',
     '    if not partial:\n        return 1',
     'the sense of the test, so a COMPLETE green run refuses'),

    ('runner: main passes a literal instead of the verdict', RUNNER,
     '                         hung=hung, partial=_partial)',
     '                         hung=hung, partial=False)',
     'the wiring -- the function is called and told nothing'),

    ('runner: an ABORTED chunk stops refusing', RUNNER,
     '    return 0 if (red == 0 and not aborted and not membound\n                 and not hung) else 1',
     '    return 0 if (red == 0 and not membound\n                 and not hung) else 1',
     'the pre-existing unknown-outcome check, which the repair must not have weakened'),


    #: ADDED 2026-12-07 after BOTH free panel seats independently found
    #: that `red` had the same disease as `partial`. Reproduced in this
    #: tree against the real coverage_gap, stitched_counts and
    #: run_exit_code before either seat's proposal was adopted.

    ('runner: the stitched red never reaches the exit code', RUNNER,
     '                red = red_for_exit(red, _st)',
     '                red = red',
     'the 2026-12-07 panel repair -- a COMPLETE run printing `1 failed` exits 0 again'),

    ('runner: red_for_exit REPLACES instead of taking the max', RUNNER,
     '    return max(leg, red_of(stitched))',
     '    return red_of(stitched)',
     "the max, so a poorer stitch talks this leg's verdict down"),

    ('runner: red_of forgets the `errors` spelling', RUNNER,
     '            + int(totals.get("errors", 0) or 0))',
     '            + 0)',
     'one of the 3 key spellings pytest has used'),

    ('runner: red_for_exit ignores the stitch entirely', RUNNER,
     '    leg = int(leg_red or 0)\n    if not stitched:\n        return leg',
     '    leg = int(leg_red or 0)\n    if True:\n        return leg',
     'the whole fold, while keeping the call site intact'),


    #: ADDED 2026-12-08, REPOINTED 2026-12-23, when an automatic resume stopped
    #: going back to chunk 1 and began to carry on, then go round.

    ('runner: auto sweeps from chunk 1 again', RUNNER,
     '        _order = chunks_to_run(start=_from, n_chunks=len(chunks),\n'
     '                               chunk_size=CHUNK, population=_POP,\n'
     '                               digest=current_digest())',
     '        _order = list(range(1, len(chunks) + 1))',
     'the carrying on, which is his ruling of 2026-12-06'),

    ('runner: the automatic order seizes the named-chunk path', RUNNER,
     '    if _ONLY:\n        _order = [',
     '    if _ONLY and not _START_WAS_AUTO:\n        _order = [',
     'the CDSFL_CHUNK_ONLY exemption'),

    ('runner: an explicit start is treated as automatic', RUNNER,
     '    elif _START_WAS_AUTO:',
     '    elif True:',
     "the operator's own position"),

    ('recorder: the earlier chunks are never gone round to', RECORDER,
     '    return [i for i in (*range(start, n_chunks + 1), *range(1, start))\n',
     '    return [i for i in (*range(start, n_chunks + 1),)\n',
     'the going round, so chunks that passed before the fix are never re-run'),

    ('recorder: a red chunk is stepped over', RECORDER,
     '                and not any(c.get(k) for k in ("failed", "error", "errors")))',
     '                )',
     'the difference between a KNOWN outcome and a PASS'),

    ('recorder: an aborted chunk counts as passed', RECORDER,
     '        return (bool(c) and not r.get("unknown")\n',
     '        return (bool(c)\n',
     'the aborted-chunk half, so a resume steps over a chunk with no verdict'),

    ('recorder: a pass on older files counts as current', RECORDER,
     '            if digest is not None and r.get("digest") == digest}\n'
     '    return [i for i in',
     '            }\n    return [i for i in',
     'the match to the files as they are now, the 2026-12-08 unrecordable sweep'),

    ('recorder: a re-checked chunk is run a second time', RECORDER,
     '        start = last["index"] % n_chunks + 1 if passed(last) else last["index"]',
     '        start = 1',
     'the position, so the run goes back to the start'),

    ('recorder: coverage_gap re-derives its own set', RECORDER,
     '    missing, unknown, elsewhere = coverage_missing(\n'
     '        n_chunks=n_chunks, chunk_size=chunk_size, population=population,\n'
     '        digest=digest, path=path)',
     '    _mine = [r for r in read_coverage(path)\n'
     '             if r.get("population") == population\n'
     '             and r.get("chunk_size") == chunk_size\n'
     '             and r.get("n_chunks") == n_chunks]\n'
     '    _here = {r["index"]: r for r in _mine if r.get("digest") == digest}\n'
     '    unknown = sorted(i for i, r in _here.items() if r.get("unknown"))\n'
     '    missing = sorted(set(range(1, n_chunks + 1)) - set(_here))\n'
     '    elsewhere = sorted({i for i in missing\n'
     '                        for r in _mine if r["index"] == i})',
     'the single reader, so the resume and the record can drift apart'),

    ('recorder: the set function is inert', RECORDER,
     '    if n_chunks <= 0:\n        return [], [], []',
     '    if True:\n        return [], [], []',
     'coverage_missing itself, which both callers now depend on'),

    ('recorder: the refusal quotes a frozen runtime-subject rate again', RECORDER,
     '{_runtime_subject_rate()}")',
     '149 of 170 suite chunks = 0.876471 hold a guard")',
     'the figure re-derived from its producer on every refusal'),

]


def run_guard() -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", str(GUARD), "-q", "-p", "no:cacheprovider"],
        cwd=str(REPO), capture_output=True, text=True, timeout=600)
    return r.returncode == 0, (r.stdout + r.stderr)[-400:]


def main() -> int:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return 0

    baseline_ok, baseline_tail = run_guard()
    print("MUTATING THE PARTIAL-SUITE FIX")
    print(f"  baseline (unmutated) guard: {'GREEN' if baseline_ok else 'RED'}")
    if not baseline_ok:
        print("  REFUSING: the guard is red before any mutation, so nothing "
              "below would be attributable.", file=sys.stderr)
        print(baseline_tail, file=sys.stderr)
        return 2
    print()

    originals = {p: p.read_bytes() for p in (RECORDER, RUNNER)}
    red = unresolved = green = 0
    try:
        for name, path, anchor, repl, reverts in MUTATIONS:
            src = path.read_text(encoding="utf-8")
            n = src.count(anchor)
            if n != 1:
                print(f"  [UNRESOLVED] {name}")
                print(f"      anchor resolved {n} times, expected exactly 1 "
                      f"-- this mutation tested NOTHING")
                unresolved += 1
                continue
            path.write_text(src.replace(anchor, repl, 1), encoding="utf-8")
            ok, tail = run_guard()
            path.write_bytes(originals[path])
            if ok:
                print(f"  [GREEN -- HOLE] {name}")
                print(f"      reverts {reverts}, and the guard did not notice")
                green += 1
            else:
                print(f"  [RED -- caught] {name}")
                print(f"      reverts {reverts}")
                red += 1
    finally:
        for p, b in originals.items():
            p.write_bytes(b)
            assert len(p.read_bytes()) == len(b), f"restoration of {p} failed"
        print("\n  tree restored; both files byte-identical to before")

    total = len(MUTATIONS)
    print()
    print(f"★ {red} of {total} mutations caught, {green} hole(s), "
          f"{unresolved} unresolved")
    after_ok, _ = run_guard()
    print(f"  guard after restoration: {'GREEN' if after_ok else 'RED'}")
    return 0 if (green == 0 and unresolved == 0 and after_ok) else 1


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, added 2026-11-30 evening. The hand-rolled
    # `if "--help" in sys.argv` inside `main()` answers the flag CORRECTLY and
    # is not RECOGNISED: `answers_help` in
    # `bench/tests/test_help_never_acts_2026-09-11.py` is a static proxy that
    # accepts only an `ArgumentParser` construction or a call to `answer_help`
    # bound from `_cli_help`. This file became TRACKED when the commit board
    # auto-staged it, which put it into that guard's population for the first
    # time -- so the board caught a defect that had been latent all day.
    # The hand-rolled branch is KEPT as the fallback for a copy outside
    # `scripts/`, where `_cli_help` is not importable and the `except` arm
    # swallows the import.
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    raise SystemExit(main())
