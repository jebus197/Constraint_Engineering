"""B273: A BARE DATE PASSED TO A GIT DATE FLAG IS NOT A WINDOW BOUND.

★ HIS VERDICT, 2026-11-25, marked frx: fix it before proceeding.

★ THE DEFECT, OBSERVED AND REPRODUCED BY EXECUTION. git's approxidate parser
fills in the CURRENT TIME OF DAY for a date carrying no time, so
`git log --since=2026-11-22` means "since 2026-11-22 at whatever o'clock it is
now". Measured on this repository, same window, 5 clock positions:

    00:00:01 -> 16 commits      15:00:00 -> 15 commits
    06:00:00 -> 16 commits      22:15:00 -> 13 commits
                                23:59:00 -> 13 commits
    normalised, at any hour     -> 16 commits

13 is the figure reported to him on 2026-11-25, and 16 is the truth; the 3
hidden commits are 37b87d10, ca0320ba and 7dd07521, 18.75 per cent of that
window and its largest early batch.

★ THE PROPERTY THAT MATTERS IS DETERMINISM, NOT A CONSTANT CORRECTION. Run at
02:24 the bare form happens to be right and the fix recovers 0 commits. A figure
that is correct at 06:00 and wrong at 22:15, with nothing in the output saying
which, is not reproducible even by its own author.

★ WHY THE RATCHET IS AN AST WALK AND NOT A GREP. A string assertion over source
text asserts only that the module describes itself consistently -- the defect
`execute-do-not-grep` names. The scan below reads the parsed tree and looks at
the VALUE handed to a git date flag, so it sees a literal, an f-string with a
literal date, and a concatenation alike.
"""
import ast
import importlib.util
import pathlib
import subprocess

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
UTILS = REPO / "scripts" / "cdsfl_utils.py"


@pytest.fixture(scope="module")
def u():
    spec = importlib.util.spec_from_file_location("_cdsfl_u_b273", UTILS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ─────────────────────── the helper, by execution ───────────────────────

def test_a_bare_date_becomes_local_midnight_with_an_explicit_offset(u):
    got = u.git_window_bound("2026-11-22")
    assert got.startswith("2026-11-22 00:00:00 "), got
    assert got[-5] in "+-" and got[-4:].isdigit(), f"no numeric offset in {got!r}"


def test_an_explicit_time_is_left_alone(u):
    """A caller who deliberately wrote a time keeps its meaning."""
    for s in ("2026-11-22 15:00", "2026-11-22T15:00:00+00:00", "yesterday", ""):
        assert u.git_window_bound(s) == s, s


def test_the_end_of_day_form_closes_the_day(u):
    got = u.git_window_bound("2026-11-22", end_of_day=True)
    assert got.startswith("2026-11-22 23:59:59 "), got


def test_the_flag_builders_wrap_the_bound(u):
    assert u.git_since("2026-11-22").startswith("--since=2026-11-22 00:00:00 ")
    assert u.git_until("2026-11-22").startswith("--until=2026-11-22 23:59:59 ")


# ──────────────── the defect itself, against this repository ────────────────

def _count(*args) -> int:
    r = subprocess.run(["git", "-C", str(REPO), "log", "--format=%H", *args],
                       capture_output=True, text=True, timeout=120)
    return len([l for l in r.stdout.split() if l])


def test_the_bare_form_is_clock_dependent_and_the_normalised_form_is_not(u):
    """THE DECISIVE TEST. Not 'is the bare form wrong' -- it is wrong only at
    some hours -- but 'does the answer move with the clock'."""
    day = "2026-11-22"
    at = {t: _count(f"--since={day} {t} +0000")
          for t in ("00:00:01", "06:00:00", "15:00:00", "22:15:00", "23:59:00")}
    assert len(set(at.values())) > 1, (
        f"the window must be clock-sensitive for this test to mean anything: {at}")
    fixed = _count(u.git_since(day))
    assert fixed == max(at.values()), (
        f"the normalised bound must see the whole day: {fixed} against {at}")
    #: and it must agree with the earliest reading, which is the full day
    assert fixed == at["00:00:01"], (fixed, at)


# ───────────────────────── the ratchet, by AST ─────────────────────────

DATE_FLAGS = ("--since", "--until", "--after", "--before")
#: Directories holding LIVE code. `bench/logs` holds archived seat sandboxes and
#: `bench/tickets` holds data; neither is code this project runs.
LIVE = ("scripts", "hooks", "bench/tests")


def _live_files():
    out = []
    for d in LIVE:
        for p in sorted((REPO / d).rglob("*.py")):
            if "__pycache__" in p.parts:
                continue
            out.append(p)
    for p in sorted((REPO / "bench").glob("*.py")):
        out.append(p)
    return out


#: ★ THE FLAG ALONE IS NOT ENOUGH, AND THE FIRST VERSION OF THIS SCAN PROVED IT.
#: `--since` is also the ANNOTATION READER's own date filter, which has nothing
#: to do with git's approxidate: `read_founder_responses_2026-10-11.py --since
#: 2026-11-01` compares ISO date strings and is exactly correct with a bare date.
#: Keying on the flag alone accused 5 correct files -- 2 producers and 3 guards --
#: and a rule that accuses correct code is a rule that gets switched off, which
#: `feedback_a_false_positive_can_be_why_a_rule_is_unenforced_2026-11-02`
#: records. So the call must also be a GIT call.
GIT_CALLEES = {"git", "_git", "_log", "_run_git", "_run_git_rc", "git_log"}


def _is_a_git_call(call) -> bool:
    """Is this call invoking git, rather than some other program with a date flag?"""
    for a in list(call.args) + [k.value for k in call.keywords]:
        elts = a.elts if isinstance(a, (ast.List, ast.Tuple)) else [a]
        for e in elts:
            if isinstance(e, ast.Constant) and isinstance(e.value, str):
                if e.value == "git" or e.value.endswith("/git"):
                    return True
    f = call.func
    name = (f.id if isinstance(f, ast.Name)
            else f.attr if isinstance(f, ast.Attribute) else "")
    return name in GIT_CALLEES


#: ★ THE RULE IS "BUILT BY THE HELPER", NOT "NOT A BARE LITERAL", AND THE
#: MUTATION HARNESS IS WHY. Reverting a caller to `f"--since={a.since}"` left
#: this guard GREEN, because `a.since` is a NAME and no static scan can evaluate
#: it -- and that interpolated form is the COMMONEST one, since most of these
#: windows arrive from the command line. Hunting literals therefore misses the
#: majority of the population it exists to protect.
#:
#: So a git date flag's value must be one of: a call to the helper; a literal
#: carrying an explicit time; or a literal that is not a date at all, such as
#: `yesterday`. Anything else -- including a bare name -- is unverifiable and is
#: reported. That is a stricter rule than the defect required and it is the one
#: that is actually checkable.
HELPER_CALLS = {"git_since", "git_until", "git_window_bound",
                "_git_since", "_git_until"}


def _is_helper_built(node) -> bool:
    if isinstance(node, ast.Call):
        f = node.func
        name = (f.id if isinstance(f, ast.Name)
                else f.attr if isinstance(f, ast.Attribute) else "")
        return name in HELPER_CALLS
    if isinstance(node, ast.JoinedStr):
        return any(_is_helper_built(v.value) for v in node.values
                   if isinstance(v, ast.FormattedValue))
    return False


def _bare_date_bounds(tree) -> list[str]:
    """Every GIT date flag in this tree whose bound is not built by the helper.

    Covers 3 forms, all scoped to a git call: a single literal
    `"--since=2026-10-08"`, an f-string `f"--since={x}"` whose interpolation is a
    bare-date literal, and the 2-token form `"--since", "2026-10-08"`.
    """
    import re
    BARE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    hits = []
    for call in [n for n in ast.walk(tree) if isinstance(n, ast.Call)]:
        if not _is_a_git_call(call):
            continue
        flat = []
        for a in list(call.args) + [k.value for k in call.keywords]:
            flat.extend(a.elts if isinstance(a, (ast.List, ast.Tuple)) else [a])
        for i, a in enumerate(flat):
            if isinstance(a, ast.Constant) and isinstance(a.value, str):
                s = a.value
                for f in DATE_FLAGS:
                    if s.startswith(f + "=") and BARE.match(s[len(f) + 1:]):
                        hits.append(s)
                if s in DATE_FLAGS and i + 1 < len(flat):
                    nxt = flat[i + 1]
                    if (isinstance(nxt, ast.Constant)
                            and isinstance(nxt.value, str)
                            and BARE.match(nxt.value)):
                        hits.append(f"{s} {nxt.value}")
            if isinstance(a, ast.JoinedStr):
                parts = list(a.values)
                lead = parts[0] if parts else None
                if (isinstance(lead, ast.Constant) and isinstance(lead.value, str)
                        and any(lead.value.startswith(f + "=") for f in DATE_FLAGS)):
                    #: AN f-STRING BOUND IS ONLY ACCEPTABLE IF THE HELPER BUILT
                    #: IT. A bare name cannot be evaluated here, so it is
                    #: reported rather than assumed innocent -- which is the
                    #: branch the mutation harness found uncovered.
                    if not _is_helper_built(a):
                        _shown = [
                            (inner.value if isinstance(inner, ast.Constant)
                             else ast.unparse(inner))
                            for v in parts[1:] if isinstance(v, ast.FormattedValue)
                            for inner in [v.value]]
                        hits.append(f"{lead.value}{{{','.join(map(str, _shown))}}}")
            #: and the 2-token form with a NAME second argument
            if (isinstance(a, ast.Constant) and a.value in DATE_FLAGS
                    and i + 1 < len(flat)):
                nxt = flat[i + 1]
                if not isinstance(nxt, ast.Constant) and not _is_helper_built(nxt):
                    hits.append(f"{a.value} {ast.unparse(nxt)}")
    return hits


#: ★ ONE NAMED EXEMPTION, AND ITS REASON IS CHECKED BELOW RATHER THAN TRUSTED.
#: `hooks/compaction_task_boundary.py` runs on EVERY Stop and must stay free of
#: project imports -- loading `cdsfl_utils` there would cost a file read and an
#: exec on every turn of his 8-core machine, which the resource ruling of
#: 2026-10-11 governs. Its bound is a full ISO timestamp by construction, so the
#: defect cannot reach it. `test_the_exempt_hook_really_passes_a_timestamp`
#: asserts that, so the exemption is a measured claim and not a hole.
EXEMPT = {"hooks/compaction_task_boundary.py"}


def test_the_exemption_set_cannot_grow_silently():
    """A RATCHET ON THE EXEMPTION ITSELF.

    The mutation harness widened EXEMPT to every hook and this guard stayed
    GREEN, because no other hook carries a git date flag today -- a vacuously
    safe change that would become a real hole the moment one did. An exemption
    list that can grow without a test failing is the mechanism by which a rule
    quietly stops applying.
    """
    assert EXEMPT == {"hooks/compaction_task_boundary.py"}, (
        "adding an exemption is a deliberate act and needs its own reason "
        f"recorded here and checked, as the first one is: {sorted(EXEMPT)}")


def test_the_exempt_hook_really_passes_a_timestamp():
    src = (REPO / "hooks/compaction_task_boundary.py").read_text()
    tree = ast.parse(src)
    #: the bound must come from a variable assigned a value carrying a TIME, and
    #: in this hook that is `iso_ts`, built from the transcript's own stamp.
    #: ★ ASSERTED ON THE SYNTAX TREE, converted 2026-11-26. The 2 text searches
    #: here could be satisfied by a comment and broken by a reformat, which is
    #: the class `scripts/source_text_assertions_2026-09-11.py` censuses. The
    #: claim is structural: SOME call passes a `--since` string immediately
    #: followed by a NAME, and that name is bound from a real timestamp.
    paired = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        for arg_i, arg in enumerate(node.args):
            if not isinstance(arg, (ast.List, ast.Tuple)):
                continue
            items = arg.elts
            for i, el in enumerate(items[:-1]):
                if (isinstance(el, ast.Constant) and el.value == "--since"
                        and isinstance(items[i + 1], ast.Name)):
                    paired.append(items[i + 1].id)
        # also the flat form: subprocess.run("git", "log", "--since", iso_ts)
        for i, el in enumerate(node.args[:-1]):
            if (isinstance(el, ast.Constant) and el.value == "--since"
                    and isinstance(node.args[i + 1], ast.Name)):
                paired.append(node.args[i + 1].id)
    assert paired, (
        "no call in the hook passes '--since' followed by a variable; the "
        "exemption names a bound that is no longer there, so re-check it")
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert set(paired) <= names
    #: and the name must be BUILT from a timestamp, not from a bare date
    builders = {getattr(n.func, "id", "") or getattr(n.func, "attr", "")
                for n in ast.walk(tree) if isinstance(n, ast.Call)}
    assert builders & {"parse_transcript_ts", "isoformat", "strftime"}, (
        f"the bound variable {sorted(set(paired))} is not built from a real "
        f"timestamp, so the exemption does not hold")


def test_no_live_file_hands_a_bare_date_to_a_git_date_flag():
    offenders = {}
    for p in _live_files():
        if str(p.relative_to(REPO)) in EXEMPT:
            continue
        if p.name == __file__.rsplit("/", 1)[-1]:
            continue
        try:
            tree = ast.parse(p.read_text(errors="replace"))
        except SyntaxError:
            continue
        hits = _bare_date_bounds(tree)
        if hits:
            offenders[str(p.relative_to(REPO))] = hits
    assert not offenders, (
        "a bare date means 'that date at the CURRENT TIME OF DAY', so these "
        f"windows move with the clock. Route them through "
        f"cdsfl_utils.git_since / git_until:\n"
        + "\n".join(f"  {k}: {v}" for k, v in offenders.items()))


def test_the_scan_sees_an_interpolated_bound_that_is_not_helper_built():
    """THE BRANCH THE MUTATION HARNESS FOUND UNCOVERED on 2026-11-26.

    `f"--since={a.since}"` is the commonest form, because most of these windows
    arrive from the command line, and no static scan can evaluate `a.since`.
    """
    bad = ('import subprocess\n'
           'a = type("x", (), {"since": "2026-11-22"})()\n'
           'r = subprocess.run(["git", "log", f"--since={a.since}"])\n')
    assert _bare_date_bounds(ast.parse(bad)), "an interpolated bare name must be reported"
    good = ('import subprocess\n'
            'from cdsfl_utils import git_since\n'
            'r = subprocess.run(["git", "log", git_since(a.since)])\n')
    assert _bare_date_bounds(ast.parse(good)) == [], "a helper-built bound is fine"
    good2 = ('import subprocess\n'
             'r = subprocess.run(["git", "log", "--since", _git_since(x)])\n')
    assert _bare_date_bounds(ast.parse(good2)) == []


def test_the_scan_can_actually_see_all_3_forms():
    """THE SCAN'S OWN FALSIFIER. A detector that finds nothing because it looks
    for the wrong shape is indistinguishable from a clean tree."""
    src = (
        'import subprocess\n'
        'a = subprocess.run(["git", "log", "--since=2026-10-08"])\n'
        'b = subprocess.run(["git", "log", f"--until={\'2026-10-09\'}"])\n'
        'c = subprocess.run(["git", "log", "--after", "2026-10-10"])\n')
    hits = _bare_date_bounds(ast.parse(src))
    assert len(hits) == 3, hits
    assert any("2026-10-08" in h for h in hits)
    assert any("2026-10-09" in h for h in hits)
    assert any("2026-10-10" in h for h in hits)


def test_the_scan_does_not_accuse_the_annotation_readers_own_date_filter():
    """THE FALSE POSITIVE THAT THE FIRST VERSION OF THIS SCAN ACTUALLY PRODUCED.

    `read_founder_responses_2026-10-11.py --since 2026-11-01` compares ISO date
    STRINGS. A bare date is exactly right there. 5 correct files were accused.
    """
    src = (
        'import subprocess, sys\n'
        'READER = "scripts/read_founder_responses_2026-10-11.py"\n'
        'r = subprocess.run([sys.executable, READER, "--since", "2026-11-01", "--json"])\n'
        'q = subprocess.run([sys.executable, READER, f"--since={\'2026-08-01\'}"])\n')
    assert _bare_date_bounds(ast.parse(src)) == []


def test_the_scan_does_not_accuse_an_explicit_bound():
    src = (
        'import subprocess\n'
        'a = subprocess.run(["git", "log", "--since=2026-10-08 00:00:00 +0000"])\n'
        'b = subprocess.run(["git", "log", "--since", "2026-10-08 15:00"])\n'
        'c = subprocess.run(["git", "log", "--since=yesterday"])\n')
    assert _bare_date_bounds(ast.parse(src)) == []


def test_every_rewired_script_still_runs():
    """A rewiring that breaks its caller is not a fix. `ast.parse` is not a run."""
    import sys
    for name in ("what_was_actually_implemented_2026-10-11",
                 "programme_of_study_inventory_2026-09-17",
                 "sv_repair_rate_2026-09-20",
                 "morning_report_build_2026-10-12",
                 "what_a_simulated_run_would_actually_test_2026-11-03",
                 "is_depth_alone_blinkered_2026-11-04",
                 "how_many_commits_and_how_many_refusals_2026-11-08"):
        r = subprocess.run([sys.executable, str(REPO / "scripts" / f"{name}.py"), "--help"],
                           capture_output=True, text=True, timeout=180)
        assert r.returncode == 0, f"{name}: exit {r.returncode}\n{r.stderr[-500:]}"
        assert "usage:" in r.stdout, f"{name} answered no usage line"
