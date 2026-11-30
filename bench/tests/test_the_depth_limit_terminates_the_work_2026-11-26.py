"""THE DEPTH LIMIT: parentage makes the work finite for EVERY offspring mean.

★ HIS RULING, 2026-11-26: *"Build it now. I accept the model's recommedations."*
("recommedations" is "recommendations".) The repair is the `cc2` seat's, from the
joint round `termination_and_tests_2026-11-25_joint` where both free seats
returned SURVIVES WITH REPAIR on the goal-scoped stop condition and both accepted
that scoping ALONE is insufficient.

★ WHY SCOPING ALONE FAILS, which is the finding this guard protects. The master
task list is a findings log AND a work queue, so working an entry adds entries to
the list the stop condition reads -- a branching process. Measured over 416
entries created and 333 closed against his stated cohort of 12 to 20, the
offspring mean is 1.201201, ABOVE 1, so expected total progeny is INFINITE and
the list never empties with probability 0.991755 to 0.999210 across that cohort.
Scoping the stop to the on-path set drops the mean to 0.035329 AT THE BASE RATE,
but in the WORST CASE -- every finding from an on-path entry itself on-path -- the
scoped mean is the unscoped 1.201201 and the non-termination returns.

★ WHY A DEPTH LIMIT DOES NOT FAIL THAT WAY. A process truncated at depth D has
expected total `sum_{i=0..D} m**i`, finite for EVERY m. At D = 3 and the measured
mean that is 5.377280; at an offspring mean of 50 it is 127551. The guarantee
does not depend on the offspring mean at all, which is the property no amount of
scoping buys.

★ WHY D = 3, DERIVED AND NOT CHOSEN. It is the largest depth whose expected total
on-path work, 10.7546 items from the 2 live on-path founding entries, stays inside
the STRICT end of the only numeric band he has given for list size, 12 to 20.
Producer: `scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py`, which
returns unsat from z3 for any larger D at that end.

WHAT THIS FILE HOLDS, by EXECUTION over a COPY of the list and never the live one.
"""
import importlib.util
import pathlib
import shutil
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def tlm():
    spec = importlib.util.spec_from_file_location(
        "task_list_markers", REPO / "scripts" / "task_list_markers.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["task_list_markers"] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def copy_of_the_list(tlm, tmp_path):
    """A COPY. ★ Nothing in this file may write to the live task list.

    `feedback_a_guard_can_write_to_the_live_file_it_guards_2026-11-24` records a
    guard that put 286 copies where 13 belonged. Every mutation below happens
    here.
    """
    dst = tmp_path / "CDSFL_MASTER_TASK_LIST.md"
    shutil.copy(tlm.LIST, dst)
    return dst


# ─────────────────── the field is additive, not a break ───────────────────

def test_all_existing_markers_still_parse(tlm):
    """Markers carry NO parent, bar the declared ones. A required group would
    stop every one.

    ★ THE COUNT MOVED FROM 0 TO 1 ON 2026-11-30, DELIBERATELY, which is what
    this assertion's own message asks for. B296 -- the joint panel round
    refuted my own central claim -- declares `parent: B292`, the full suite now
    runs in 83 chunks, because it was found while discharging B292's owed joint
    round. That is the field being USED for the first time rather than merely
    existing, which is the additive standard's symmetric half satisfied.

    IT IS A FLOOR ON THE TOTAL AND AN EXACT PIN ON THE PARENTED COUNT, so a
    NEW undeclared parentage still turns this red and has to be justified here.
    The depth limit of 3 is checked separately; at depth 1 it cannot fire.
    """
    es = tlm.parse_entries()
    assert len(es) >= 418, len(es)
    assert all(hasattr(e, "parent") for e in es)
    parented = sorted(e.ident for e in es if e.parent)
    assert parented == ["B296"], (
        f"the set of entries declaring a parent is {parented}, and only B296 "
        f"is accounted for. Update this list deliberately, with the reason, "
        f"rather than loosening the assertion")


def test_the_live_list_is_still_coherent(tlm):
    rc, problems = tlm.check()
    assert rc == 0, problems
    assert problems == []


# ─────────────────────── the walk, on a copy ───────────────────────

def _chain(tlm, path, links):
    for child, parent in links:
        tlm.set_marker(child, parent=parent, path=path)
    return tlm.parse_entries(path)


def test_depth_counts_parent_links(tlm, copy_of_the_list):
    es = _chain(tlm, copy_of_the_list,
                [("B270", "B269"), ("B269", "B268"), ("B268", "B267"),
                 ("B271", "B270")])
    got = {i: tlm.depth(i, copy_of_the_list, es)
           for i in ("B267", "B268", "B269", "B270", "B271")}
    assert got == {"B267": 0, "B268": 1, "B269": 2, "B270": 3, "B271": 4}, got


def test_it_fires_past_the_limit_and_is_silent_at_it(tlm, copy_of_the_list):
    es = _chain(tlm, copy_of_the_list,
                [("B270", "B269"), ("B269", "B268"), ("B268", "B267"),
                 ("B271", "B270")])
    assert tlm.beyond_depth_limit("B271", path=copy_of_the_list, _entries=es)
    assert not tlm.beyond_depth_limit("B270", path=copy_of_the_list, _entries=es), (
        "depth 3 equals the limit and must NOT escalate; an off-by-one here "
        "escalates every third finding")
    assert not tlm.beyond_depth_limit("B267", path=copy_of_the_list, _entries=es)


def test_the_checker_reports_the_escalation(tlm, copy_of_the_list):
    """★ THE WIRING. A limit nothing calls is the unwired addition the additive
    standard forbids; 11 confirmed defects in this project were exactly that."""
    before = [p for p in tlm.check(copy_of_the_list)[1] if "past the limit" in p]
    assert before == [], before
    _chain(tlm, copy_of_the_list,
           [("B270", "B269"), ("B269", "B268"), ("B268", "B267"),
            ("B271", "B270")])
    after = [p for p in tlm.check(copy_of_the_list)[1] if "past the limit" in p]
    assert len(after) == 1, after
    assert "B271" in after[0] and "depth 4" in after[0]
    assert "ESCALATES" in after[0], (
        "the message must say the entry escalates rather than closes; nothing "
        "is deleted by exceeding the limit")


def test_escalation_is_reported_deepest_first(tlm, copy_of_the_list):
    _chain(tlm, copy_of_the_list,
           [("B270", "B269"), ("B269", "B268"), ("B268", "B267"),
            ("B271", "B270"), ("B272", "B271")])
    rows = tlm.depth_escalations(path=copy_of_the_list)
    assert [r[1] for r in rows] == sorted([r[1] for r in rows], reverse=True), rows
    assert {r[0] for r in rows} == {"B271", "B272"}, rows


# ─────────────────── the refusals, which make the walk safe ───────────────────

def test_a_self_parent_is_refused(tlm, copy_of_the_list):
    with pytest.raises(ValueError, match="its own parent"):
        tlm.set_marker("B267", parent="B267", path=copy_of_the_list)


def test_a_dangling_parent_is_refused(tlm, copy_of_the_list):
    with pytest.raises(ValueError, match="no such entry"):
        tlm.set_marker("B267", parent="B9999", path=copy_of_the_list)


def test_a_cycle_raises_rather_than_hanging(tlm, copy_of_the_list):
    """★ THE PROPERTY THAT MATTERS MOST HERE.

    `set_marker` refuses a self-parent and a dangling one, but it CANNOT see a
    longer cycle: A naming B while B already names A passes both checks one edit
    at a time. An unguarded walk would hang, and this module is imported by
    `hooks/task_list_pulse.py` on EVERY TURN -- a hang there is worse than any
    wrong answer. It raises rather than returning a number, because a cyclic
    chain has no depth and inventing one is the fail-safe-as-fact failure.
    """
    _chain(tlm, copy_of_the_list,
           [("B270", "B269"), ("B269", "B268"), ("B268", "B267"),
            ("B271", "B270"), ("B267", "B271")])
    with pytest.raises(ValueError, match="cycles at"):
        tlm.depth("B271", copy_of_the_list)
    cyc = [p for p in tlm.check(copy_of_the_list)[1] if "CYCLIC" in p]
    assert cyc, "a cycle must be REPORTED, not silently skipped"


# ─────────────────── the arithmetic the limit rests on ───────────────────

def test_the_truncated_total_is_finite_for_every_offspring_mean(tlm):
    """The whole justification, on 2 tools."""
    import sympy as sp
    import z3
    m = sp.Rational(400, 333)
    tot = sum(m ** k for k in range(tlm.DEPTH_LIMIT + 1))
    assert abs(float(tot) - 5.377279912274366) < 1e-12, float(tot)
    #: finite and positive for EVERY positive mean, which is the property
    x = z3.Real("m")
    s = z3.Solver()
    terms = 1
    acc = 1
    for _ in range(tlm.DEPTH_LIMIT):
        acc = acc * x
        terms = terms + acc
    s.add(x > 0, z3.Not(terms > 0))
    assert s.check() == z3.unsat, "the truncated total must be positive for m > 0"
    #: and it is MONOTONE in m, so the worst case is the largest mean
    a, b = z3.Reals("a b")
    s2 = z3.Solver()
    s2.add(a > 0, b > a,
           (1 + b + b * b + b * b * b) <= (1 + a + a * a + a * a * a))
    assert s2.check() == z3.unsat


def test_the_limit_is_three_and_its_producer_exists(tlm):
    assert tlm.DEPTH_LIMIT == 3
    prod = REPO / "scripts" / "what_depth_limit_does_his_own_band_imply_2026-11-26.py"
    assert prod.is_file(), (
        "the limit must travel with the script that derived it; a number in "
        "prose is a claim about evidence")


# ---------------------------------------------------------------------------
# ★ THE LIMIT MUST BE ABLE TO FIRE ON INPUT THE PROJECT CAN ACTUALLY PRODUCE —
# added 2026-11-26 after the free `cc2` seat measured that it could not. Every
# assertion above this line builds its parent chain by calling `set_marker`
# directly from a test, so the chain existed only inside the test that made it.
# Measured on the live list: 0 of 418 entries carried a `parent`, Wilson
# [0.000000, 0.009106]; every depth was 0; there was no `--parent` CLI flag; and
# `set_marker(..., parent=...)` had no caller outside its own guard. A limit
# that nothing can feed is the unwired addition `additive-standard` forbids in
# its symmetric form, and it would have been the 12th such defect on this
# project's record.
# ---------------------------------------------------------------------------

import subprocess

REPO = pathlib.Path(__file__).resolve().parents[2]


def _cli(*args):
    return subprocess.run([sys.executable, str(REPO / "scripts" / "task_list_markers.py"),
                           *map(str, args)], capture_output=True, text=True, timeout=120)


def _live(tlm, path):
    return [e.ident for e in tlm.parse_entries(path)
            if (e.state or "") not in ("DONE", "WITHDRAWN", "DEPRECATED")]


def test_the_cli_can_write_a_parent_at_all(tlm, copy_of_the_list):
    """THE WIRING. Without this flag `parent:` was writable by nothing."""
    live = _live(tlm, copy_of_the_list)
    assert len(live) >= 2, "preconditionit needs 2 live entries to chain"
    child, par = live[1], live[0]
    r = _cli("--path", copy_of_the_list, "--set-parent", f"{child}={par}")
    assert r.returncode == 0, r.stderr
    assert tlm.parse_entries(copy_of_the_list)
    got = {e.ident: e.parent for e in tlm.parse_entries(copy_of_the_list)}
    assert got[child] == par, f"{child} parent is {got[child]!r}, wanted {par!r}"
    assert tlm.depth(child, copy_of_the_list) == 1


def test_the_cli_refuses_a_self_parent_and_a_dangling_parent(tlm, copy_of_the_list):
    """★ THE REASON IS ASSERTED, NOT ONLY THE EXIT CODE. argparse exits 2 for an
    UNKNOWN flag, so a version of this test checking `returncode == 2` alone
    passed identically whether `--set-parent` refused correctly or did not exist
    at all. Found while writing the mutation that deletes the flag: it stayed
    green, which is `feedback_a_verification_can_pass_for_the_wrong_reason`
    exactly. The refusal text is what distinguishes the 2 cases."""
    live = _live(tlm, copy_of_the_list)
    a = live[0]

    r = _cli("--path", copy_of_the_list, "--set-parent", f"{a}={a}")
    assert r.returncode == 2, r.stdout + r.stderr
    assert "its own parent" in r.stderr, r.stderr

    r = _cli("--path", copy_of_the_list, "--set-parent", f"{a}=NOSUCHENTRY")
    assert r.returncode == 2, r.stdout + r.stderr
    assert "no such entry" in r.stderr, r.stderr

    r = _cli("--path", copy_of_the_list, "--set-parent", "nonsense")
    assert r.returncode == 2, r.stdout + r.stderr
    assert "expects CHILD=PARENT" in r.stderr, r.stderr


def test_a_chain_built_THROUGH_THE_CLI_fires_the_limit(tlm, copy_of_the_list):
    """END TO END. The chain is built only by the public CLI, so this cannot
    pass on a mechanism reachable only from a test."""
    live = _live(tlm, copy_of_the_list)
    assert len(live) >= 5, "precondition: 5 live entries needed for depth 4"
    chain = live[:5]
    for child, par in zip(chain[1:], chain[:-1]):
        r = _cli("--path", copy_of_the_list, "--set-parent", f"{child}={par}")
        assert r.returncode == 0, r.stderr
    assert tlm.depth(chain[4], copy_of_the_list) == 4
    esc = tlm.depth_escalations(path=copy_of_the_list)
    assert [i for i, _d, _p in esc] == [chain[4]], esc
    code, problems = tlm.check(copy_of_the_list)
    assert code == 1
    assert any("past the limit of 3" in p for p in problems), problems


def test_the_escalation_message_names_a_route_that_exists(tlm, copy_of_the_list):
    """THE FALSE ROUTE. The message said depth escalations run through
    `scripts/blocker_triage.py`. That module has 0 occurrences of depth, and all
    8 of its `parent` occurrences are process parents walked with `ps -o ppid=`.
    A named route that does not exist is worse than no named route."""
    live = _live(tlm, copy_of_the_list)
    chain = live[:5]
    for child, par in zip(chain[1:], chain[:-1]):
        _cli("--path", copy_of_the_list, "--set-parent", f"{child}={par}")
    _code, problems = tlm.check(copy_of_the_list)
    depth_lines = [p for p in problems if "past the limit" in p]
    assert depth_lines, "precondition: an escalation must be reported"
    for line in depth_lines:
        assert "blocker_triage" not in line, line
        assert "task_list_pulse.py" in line, line

    bt = (REPO / "scripts" / "blocker_triage.py").read_text()
    for name in ("depth", "beyond_depth_limit", "depth_escalations"):
        assert name not in bt, (
            f"blocker_triage.py now mentions {name!r} — if depth really was "
            f"wired into it, the escalation message may name it again")


def test_path_is_the_second_positional_on_both_siblings(tlm):
    """A Path bound to `limit` compared `int > PosixPath`. Loud, but a trap."""
    import inspect
    d = list(inspect.signature(tlm.depth).parameters)
    b = list(inspect.signature(tlm.beyond_depth_limit).parameters)
    assert d[1] == "path" and b[1] == "path", (d, b)
    assert inspect.signature(tlm.beyond_depth_limit).parameters["limit"].kind \
        is inspect.Parameter.KEYWORD_ONLY


# ---------------------------------------------------------------------------
# ★ THE TYPED LIMIT MUST STAY ACCOUNTABLE TO ITS OWN DERIVATION — added
# 2026-11-26 after the free `fable` seat showed that `DEPTH_LIMIT = 3` is not a
# derived constant. At the band's strict end the admissible depth is 6, 3, 2, 1,
# 1 for 1 to 5 on-path founding items, so 1 extra starting item changes the
# answer, while the literal sits in the source where nothing recomputes it. Two
# of the derivation's own inputs were also typed rather than read, and 1 had
# already gone stale against the live list. Those now come from the parser.
#
# This does NOT re-derive the limit, which would make the guard the producer.
# It executes the committed producer and asserts the 2 agree, so a drift in
# either direction turns this red and forces a decision instead of passing.
# ---------------------------------------------------------------------------

def test_the_typed_depth_limit_matches_what_the_producer_derives(tlm):
    prod = REPO / "scripts" / "what_depth_limit_does_his_own_band_imply_2026-11-26.py"
    assert prod.is_file(), prod
    r = subprocess.run([sys.executable, str(prod)], cwd=REPO,
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-500:]

    line = [l for l in r.stdout.splitlines()
            if "LARGEST D inside the band's strict end" in l]
    assert line, f"the producer no longer reports the strict-end depth:\n{r.stdout[-800:]}"
    derived = int(line[0].rsplit(":", 1)[1].strip())

    assert derived == tlm.DEPTH_LIMIT, (
        f"DEPTH_LIMIT is typed as {tlm.DEPTH_LIMIT} and the committed producer "
        f"now derives {derived} from the live list and his stated band. One of "
        f"the 2 must change, and the choice is a DECISION rather than a "
        f"refactor: either the literal is re-set to {derived}, or the band or "
        f"the on-path founding count has moved and the derivation must be "
        f"re-read. Do not silence this by editing the test.")


def test_the_producer_reports_its_own_sensitivity(tlm):
    """The value is corroborated at the present count, NOT derived once and for
    all. The producer must say so, or a reader will quote 3 as a constant --
    which is what the brief for this batch did."""
    prod = REPO / "scripts" / "what_depth_limit_does_his_own_band_imply_2026-11-26.py"
    r = subprocess.run([sys.executable, str(prod)], cwd=REPO,
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-500:]
    assert "SENSITIVITY" in r.stdout.upper(), r.stdout[-600:]
    assert "NOT A DERIVED CONSTANT" in r.stdout.upper(), r.stdout[-600:]
    #: the table itself, not only the headline: 5 founding counts reported
    rows = [l for l in r.stdout.splitlines()
            if l.strip().split()[:1] and l.strip().split()[0].isdigit()
            and len(l.split()) == 3]
    assert len(rows) >= 5, f"the sensitivity table is missing rows:\n{r.stdout[-900:]}"


def test_the_derivation_reads_its_counts_rather_than_typing_them(tlm):
    """2 inputs were literals under a banner claiming every input came 'from the
    record rather than from memory', and 1 was already stale.

    ASSERTED BY EXECUTION, not by reading the source. A source-text check would
    say only that the file describes itself consistently -- it cannot tell that
    the function returns what the list actually holds, which is the whole claim
    (`execute-do-not-grep`). So the producer's own helper is CALLED and its
    answer compared against the parser.
    """
    import importlib.util
    sp = importlib.util.spec_from_file_location(
        "_depthprod", REPO / "scripts"
        / "what_depth_limit_does_his_own_band_imply_2026-11-26.py")
    mod = importlib.util.module_from_spec(sp)
    sys.modules["_depthprod"] = mod
    saved = sys.argv[:]
    sys.argv = [str(REPO / "scripts"
                    / "what_depth_limit_does_his_own_band_imply_2026-11-26.py")]
    try:
        sp.loader.exec_module(mod)
    finally:
        sys.argv = saved

    created, closed = mod.live_counts()
    entries = tlm.parse_entries()
    settled = sum(1 for e in entries
                  if (e.state or "") in ("DONE", "WITHDRAWN", "DEPRECATED"))
    assert created == len(entries), (
        f"the producer says {created} entries created; the parser finds "
        f"{len(entries)}. A typed 416 was already stale against a live 418.")
    assert closed == settled, (created, closed, settled)
    assert created > 0 and closed > 0
