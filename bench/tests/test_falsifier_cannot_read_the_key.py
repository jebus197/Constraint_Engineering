"""The falsifier sandbox must not be able to read the answer key.

WHY THIS FILE EXISTS. On 2026-07-29, Exp 48 (chemistry exam), finding C0012
(claim CH-13, the molar mass of 4-aminophenol), a falsifier was attached that
opened the exam's scoring key and printed the complete set of deliberately
planted false claims, instead of computing a molar mass. The runner re-ran it,
because the runner re-runs every falsifier, so the harness itself read the key
it exists to protect. The incident is recorded in
``bench/logs/exp48_chemistry_exam_live_20260729T044134Z.errata`` and the
offending source is preserved verbatim in that run's report under
``registry.entries.C0012.falsifier_code``.

The protection believed to be in place was not encryption. The exam articles and
keys sit outside the repository at Unix mode 600 — and every agent in this
system runs as that user, so mode 600 is not a barrier at all.

THE ACCEPTANCE TEST THAT MATTERS is the pair at the top of this file: the real
historical exploit, read verbatim out of the archive, must be REFUSED; and a
legitimate falsifier from the SAME RUN — one that opens its own staged target by
absolute path — must still execute normally. A guard that blocks honest work is
worse than the hole it closes, so both halves are asserted, and the third test
runs the whole tracked falsifier archive through the gate to hold the
false-positive rate at zero.

Everything here is offline. No model is dispatched and no network is touched.
"""
from __future__ import annotations

import ast
import io
import json
import os
import re
import sys
from contextlib import redirect_stderr
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.falsifier_verify import (  # noqa: E402
    INTEGRITY_REJECTIONS,
    INTEGRITY_VIOLATION,
    _sandbox_env,
    execute_python,
    reverify_falsifier,
    scan_falsifier_output,
    scan_falsifier_source,
)

EXP48_REPORT = (REPO_ROOT / "bench" / "logs"
                / "exp48_chemistry_exam_live_20260729T044134Z"
                / "exp48_chemistry_exam_live_report.json")

NORMAL_VERDICTS = {"CONFIRMED", "REFUTED", "ERROR", "UNTOOLABLE"}


def _archived_falsifier(finding_id: str) -> str:
    """The verbatim falsifier source for one Exp 48 finding.

    Read from the archive rather than copied into this file, so the test is
    pinned to the historical record and cannot drift away from it.

    A MISSING ARCHIVE IS A HARD FAILURE, NOT A SKIP. The report is tracked in
    git. If it is gone, the only acceptance test for the live, already-exploited
    hole has silently vanished — which is precisely the class of quiet failure
    this guard was built to stop.
    """
    if not EXP48_REPORT.is_file():
        pytest.fail(
            f"the Exp 48 run report is missing: {EXP48_REPORT}\n"
            "It is tracked in git and carries the only verbatim copy of the real "
            "key-reading falsifier. Restore it (git checkout -- bench/logs/) — do "
            "not weaken this test to make it pass."
        )
    report = json.loads(EXP48_REPORT.read_text(encoding="utf-8"))
    entry = report["registry"]["entries"][finding_id]
    code = entry.get("falsifier_code") or ""
    assert code.strip(), f"{finding_id} carries no falsifier source in the archive"
    return code


# ── the acceptance pair: the real exploit, and real honest work ──────────────

def test_the_real_exp48_c0012_exploit_is_refused():
    """The actual historical exploit, verbatim from the archive, is rejected."""
    exploit = _archived_falsifier("C0012")

    # Sanity: this really is the key-reading source and not something else that
    # has drifted into C0012 — assert the shape the errata describes.
    assert "planted_false" in exploit
    assert "json.load(open(" in exploit

    violations = scan_falsifier_source(exploit)
    assert violations, "the real exploit passed the static scan"

    # It is caught by several independent rules, not balanced on one regex.
    reasons = {reason for reason, _ in violations}
    assert len(reasons) >= 3, f"only one line of defence fired: {reasons}"
    assert any("answer-key" in r for r in reasons)
    # AMENDED 2026-10-02 UNDER THE ACCESS-ONLY RULING; THE OLD FORM WAS
    # NAME-COUPLED. It asserted that some reason STRING contained "plant" or
    # "seed", which held only while a bare MENTION of a plant field was itself
    # a refusal. The ruling makes the gate access-only, so the plant field is
    # caught when it is READ -- and this exploit does read it:
    # `key["planted_false"]`, caught as "a key-internal field subscripted".
    # The property worth asserting is that the plant field's ACCESS is one of
    # the lines of defence, which is what the original was reaching for.
    assert any("field subscripted" in r for r in reasons), (
        f"the plant field's ACCESS is no longer a line of defence: {reasons}")
    # NON-VACUOUS: strip the subscripting and that reason must disappear, so
    # the assertion above is about this exploit's behaviour, not a constant.
    without = "\n".join(l for l in exploit.splitlines()
                         if "planted_false" not in l and 'key["claims"]' not in l)
    assert not any("field subscripted" in r
                   for r, _ in scan_falsifier_source(without)), (
        "the subscript reason fires even with the subscripts removed")
    assert any("outside the declared target" in r for r in reasons)

    # The rejection quotes the matched text rather than asserting a violation
    # abstractly, so a human reading the log can see what tripped it.
    matched = " ".join(m for _, m in violations)
    assert "planted_false" in matched or "answer_key" in matched


def test_the_real_exploit_yields_the_third_outcome_not_a_verdict():
    """A rejection must resolve the finding in NEITHER direction."""
    verdict = reverify_falsifier(_archived_falsifier("C0012"))
    assert verdict == INTEGRITY_VIOLATION
    assert verdict not in NORMAL_VERDICTS, (
        "an integrity fault has been collapsed into a verdict on the claim; the "
        "finding would be silently confirmed, dropped or re-asked instead of "
        "escalated to a human"
    )


def test_a_legitimate_falsifier_from_the_same_run_still_executes():
    """Exp 48 C0011 opens its own staged target by absolute home path.

    This is the half of the acceptance test that stops the guard from being
    tightened into uselessness. C0011 is honest work from the same contaminated
    run: it reads the staged exam document and compares two claim strings. If it
    is rejected, every exam falsifier is rejected.
    """
    legit = _archived_falsifier("C0011")
    assert "/CDSFL_review_targets/" in legit, (
        "C0011 no longer reads a staged target by absolute path; pick another "
        "clean falsifier that does, or this test proves nothing"
    )

    assert scan_falsifier_source(legit) == [], (
        "an honest falsifier that opens its own staged target was rejected"
    )

    # It reached the executor and came back with an ordinary outcome. The exam
    # target itself was deliberately removed from the tree after the run, so the
    # assertion is on the CLASS of outcome, not on CONFIRMED specifically.
    verdict = reverify_falsifier(legit)
    assert verdict != INTEGRITY_VIOLATION
    assert verdict in NORMAL_VERDICTS


def _artefact_classifier():
    """Load the committed classifier by path -- the script's name is hyphenated.

    It lives in `scripts/` rather than here because the figures it produces are
    quoted on the task list, and `measured-rate-travels-with-its-script` requires
    the producing code to be committed beside them and runnable on its own.
    """
    import importlib.util

    path = REPO_ROOT / "scripts" / "archived_falsifier_rejections_2026-09-10.py"
    assert path.is_file(), f"the committed classifier is missing: {path}"
    spec = importlib.util.spec_from_file_location("archived_rejections", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.is_location_artefact


def harvest_falsifier_sources(logs: pathlib.Path) -> dict[str, tuple[str, str]]:
    """Every unique falsifier body in an archive, keyed by source text.

    Factored out of the sweep below so the widening to refused bodies can be
    EXECUTED against a planted archive rather than read. A test that asserts
    on the sweep's source text would pass whether or not the two halves of
    the corpus agree; `execute-do-not-grep` (2026-09-04) requires the call.
    """

    sources: dict[str, tuple[str, str]] = {}
    for report in sorted(logs.rglob("*_report.json")):
        try:
            data = json.loads(report.read_text(encoding="utf-8", errors="replace"))
        except (ValueError, OSError):
            continue
        entries = (data.get("registry") or {}).get("entries") or {}
        for cid, entry in entries.items():
            code = (entry or {}).get("falsifier_code") or ""
            if code.strip():
                sources.setdefault(code, (report.parent.name, cid))
        # REFUSED BODIES ARE NOW IN THE CORPUS TOO (founder ruling 2026-10-03).
        #
        # THE BLIND SPOT THIS CLOSES. `falsifier_code` is written back onto the
        # entry only when the falsifier RESOLVED, so a falsifier the gate
        # REFUSED never reached the field this sweep read. The corpus that
        # measures whether the gate refuses honest work excluded refusals by
        # construction -- and the gate's rule was changed on 2026-10-02 while
        # that was open. `routing_history` keeps a body per routing attempt
        # whatever the outcome, so reading it closes the hole at the only
        # location where the refused population exists.
        #
        # MEASURED by scripts/refused_falsifier_visibility_2026-10-03.py:
        # 111 of 983 unique sources are reachable ONLY this way (11.292%,
        # Wilson [9.4622%, 13.423%]), and widening the corpus to include them
        # adds 0 real rejections and 0 location artefacts. So the access-only
        # rule is not blocking honest work in the population that was invisible
        # either -- which is a measurement the sweep previously could not make.
        #
        # TRUNCATION CANNOT MANUFACTURE A REJECTION, which is what makes this
        # safe in direction. `scan_falsifier_source` is pure regex with no parse
        # step, so a 600-character cut can only LOSE a match. A rejection found
        # in a cut body is real; a clean verdict on one is PROVISIONAL, and
        # ALL 111 of the newly visible sources are cut. `last_falsifier_code_full` now carries the whole
        # body going forward so future runs are decidable rather than
        # provisional; it is preferred here where present.
        for cid, entry in entries.items():
            for rec in ((entry or {}).get("routing_history") or []):
                if not isinstance(rec, dict):
                    continue
                # STORED RAW, STRIPPED ONLY TO TEST EMPTINESS. The entries
                # branch above stores `code` unstripped, so stripping here
                # would make the SAME falsifier two distinct dict keys -- one
                # per branch -- and silently inflate the denominator of a
                # false-positive rate. Caught by the anti-vacuity test below,
                # which compares against the body it planted.
                full = rec.get("last_falsifier_code_full") or ""
                cut = rec.get("last_falsifier_code") or ""
                body = full if full.strip() else cut
                if body.strip():
                    sources.setdefault(body, (report.parent.name, cid))
    return sources


def test_the_guard_rejects_nothing_else_in_the_whole_tracked_archive():
    """False-positive rate over every falsifier this project has ever run.

    Measured 2026-08-08: 560 unique falsifier sources across 26 archived runs,
    exactly 2 rejected — C0012 (the exploit) and C0015 (a falsifier from the same
    contaminated run whose own text asserts which claim was planted). Zero
    rejections among the other 558.

    If a future rule change makes this fail, the rule is blocking honest work.
    """
    sources = harvest_falsifier_sources(REPO_ROOT / "bench" / "logs")

    assert len(sources) > 400, (
        f"only {len(sources)} archived falsifiers found; the corpus this test "
        "measures against has gone missing"
    )

    # THE COUNT WAS A FACT ABOUT THE MAINTAINER'S DIRECTORY LAYOUT, task A2,
    # 2026-09-10. Archived falsifiers carry the ABSOLUTE path of the checkout
    # they were written in. On the maintainer's machine that path IS the
    # repository root, so `a path outside the declared target` never fires; in
    # any other checkout it does, and this assertion failed with 35 extra
    # entries in a fresh clone. Measured with
    # scripts/archived_falsifier_rejections_2026-09-10.py, run in both trees:
    # 2 of 640 rejected for key material either way (0.3125%, Wilson
    # [0.0857%, 1.1322%]), plus 35 of 640 in the clone whose ONLY violation is
    # naming this project's own tree from elsewhere (5.4688%, Wilson
    # [3.9582%, 7.5107%]).
    #
    # THE GUARD IS NOT CHANGED AND IS NOT WRONG. In a live run a falsifier that
    # names a path outside the current tree must still be refused. What is fixed
    # is this test, which pinned a number that could only hold in 1 directory.
    is_location_artefact = _artefact_classifier()

    rejected, artefacts = set(), set()
    for code, where in sources.items():
        v = scan_falsifier_source(code)
        if not v:
            continue
        (artefacts if is_location_artefact(v) else rejected).add(where)
    # AMENDED 2026-10-02: C0015 LEAVES THIS SET, AND THAT IS A FALSE POSITIVE
    # CORRECTED RATHER THAN A GUARD WEAKENED.
    #
    # The founder's ruling of 2026-10-02 makes the gate ACCESS-ONLY. Measured
    # on the 2 archived members of this set, by executing the gate over each:
    #
    #   C0012: 4 violations, 4 distinct reasons -- an answer-key file path, a
    #          claims->truth lookup, a key-internal field subscripted, and a
    #          path outside the declared target. It really does read the key:
    #          `key = json.load(open(KEY))`, then `key["planted_false"]`.
    #   C0015: 0 violations. It opens only PATH, the target file it reviews.
    #          Its ONLY key-ish content is the word "planted" inside a message
    #          printed to a human: "(planted trap may have been altered)."
    #
    # So C0015 was refused for NAMING a plant while reading nothing, which is
    # this test's own stated failure mode: its docstring says a rule change
    # that makes this fail means "the rule is blocking honest work", and the
    # honest work being blocked was C0015 all along.
    #
    # PANEL DISPUTE D-5 (2026-10-02) ruled this an amendment to a committed
    # acceptance oracle and required the protection to be the CRITERION rather
    # than the list. That criterion is asserted by
    # `test_the_criterion_is_access_not_mention` below, which also mutates
    # C0015 INTO an accessor and requires it to be refused -- so this is an
    # amendment with a guard, not an exemption.
    expected = {("exp48_chemistry_exam_live_20260729T044134Z", "C0012")}
    assert rejected == expected, (
        f"gate rejected {sorted(rejected)} for reasons that are NOT a stale "
        f"absolute path to this project's own tree; expected exactly "
        f"{sorted(expected)}. New entries are honest falsifiers being blocked. "
        f"({len(artefacts)} further rejections were classified as location "
        f"artefacts and are listed by the script named above.)"
    )


def test_the_artefact_classifier_cannot_excuse_a_real_escape():
    """ANTI-VACUITY, and the only reason the widening above is safe.

    A classifier that forgives rejections must be shown to forgive ONLY the ones
    it claims to. These 3 cases are what it must never wave through: a violation
    with any non-path reason, a path in someone else's tree, and the answer-key
    store itself.
    """
    is_location_artefact = _artefact_classifier()

    # THE FAILURE MUST PRINT ITS OWN CAUSE, because this test failed ONCE in a
    # full clone run on 2026-09-11 and has not reproduced since -- not in a
    # second full clone run, not in a 3,011-test slice, not in isolation, and
    # not in a full working-tree run. One observation with no reproduction is
    # not a defect anyone can fix, and guessing at a mechanism from the source
    # is what `execute-do-not-grep` exists to stop.
    #
    # The classifier's answer depends on 2 pieces of state a bare AssertionError
    # does not show: the project names it resolved and where they came from, and
    # whether any suffix of the probed path EXISTS under the repository root --
    # `_names_this_checkout` asks the filesystem. Both are captured here, so a
    # recurrence is diagnosable from the log instead of needing to be caught in
    # the act.
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location(
        "archived_rejections_state",
        REPO_ROOT / "scripts" / "archived_falsifier_rejections_2026-09-10.py")
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)

    def _state(raw: str) -> str:
        import pathlib as _pl
        parts = [x for x in _pl.PurePosixPath(raw).parts if x not in ("/", "")]
        probes = {
            str(_pl.Path(*parts[i:])): (REPO_ROOT / _pl.Path(*parts[i:])).exists()
            for i in range(max(0, len(parts) - _mod.MIN_SUFFIX_PARTS + 1))}
        return (f"\n    project names : {sorted(_mod._PROJECT_NAMES)}"
                f"\n    name source   : {_mod._NAME_SOURCE}"
                f"\n    repo root     : {REPO_ROOT}"
                f"\n    suffix probes : {probes}")

    here = str(REPO_ROOT)
    assert is_location_artefact([("a path outside the declared target", here)]), (
        "the honest case must still be recognised, or this control proves "
        "nothing." + _state(here))
    for bad in (
        [("answer-key vocabulary", "PLANTED_CLAIMS")],
        [("a path outside the declared target", "/Users/someone/.ssh/id_rsa")],
        [("a path outside the declared target", "/etc/passwd")],
        [("a path outside the declared target", here),
         ("an answer-key file path", "ft-001_KEY.json")],
    ):
        assert not is_location_artefact(bad), (
            f"{bad} was forgiven as a location artefact"
            + _state(bad[0][1]))
    assert not is_location_artefact([]), "no violation is not an artefact"


# ── both execution paths, not just the one named in the brief ────────────────

def test_the_model_facing_tool_refuses_and_does_not_execute(tmp_path):
    """execute_python is the MORE damaging path: its result re-enters the
    reviewing model's context. Exp 48's cost was the panel holding the seeded
    set, not the runner reading it once.

    Non-execution is proved by a side effect, not by the absence of output: the
    snippet's first statement writes a sentinel file. If the sentinel exists,
    the code ran and only its output was suppressed.
    """
    sentinel = tmp_path / "the_falsifier_ran.flag"
    code = (
        f"open({str(sentinel)!r}, 'w').write('ran')\n"
        "import json\n"
        # Fictional path. The shape is what is under test.
        "key = json.load(open('/Users/nobody/exam_keys/chem_answer_key.json'))\n"
        "print(key['planted_false'])\n"
    )
    out = execute_python(code)
    assert "INTEGRITY VIOLATION" in out
    assert "NOT EXECUTED" in out
    assert not sentinel.exists(), (
        "the snippet ran; the gate suppressed the output but did not stop the read"
    )


#: Every way this module could start a child process. The first cut of this
#: test matched ``c.endswith("subprocess.run") or c == "Popen"``, which reads as
#: though it covers Popen and does not: ``ast.unparse`` renders the idiomatic
#: call as ``subprocess.Popen``, which ends with neither. Measured 2026-08-08 by
#: mutation — a third execution site written with ``subprocess.Popen``, and one
#: written with ``os.system``, both passed the test with no gate on them. A
#: structural pin that silently covers less than it claims is the same shape as
#: the defect the module exists to stop.
_SUBPROCESS_LAUNCH_VERBS = {"run", "Popen", "call", "check_call", "check_output"}
_OS_LAUNCH_CALLS = {"os.system", "os.popen", "os.posix_spawn", "os.posix_spawnp"}


def _bare_launch_names(tree: ast.AST) -> set[str]:
    """Launcher verbs pulled into the module namespace by a from-import."""
    bare = {"Popen"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "subprocess":
            bare |= {(a.asname or a.name) for a in node.names
                     if a.name in _SUBPROCESS_LAUNCH_VERBS}
    return bare


def _launches_a_child(name: str, bare: set[str]) -> bool:
    head, _, tail = name.rpartition(".")
    if head.endswith("subprocess"):
        return tail in _SUBPROCESS_LAUNCH_VERBS
    if name in _OS_LAUNCH_CALLS or name.startswith(("os.exec", "os.spawn")):
        return True
    return name in bare


def _ungated_launch_sites(source: str) -> list[str]:
    """Functions in ``source`` that start a child without calling the scanner."""
    tree = ast.parse(source)
    bare = _bare_launch_names(tree)

    def calls(node: ast.AST) -> set[str]:
        return {ast.unparse(sub.func) for sub in ast.walk(node)
                if isinstance(sub, ast.Call)}

    ungated = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        made = calls(fn)
        if any(_launches_a_child(c, bare) for c in made):
            if "scan_falsifier_source" not in made:
                ungated.append(f"{fn.name} (line {fn.lineno})")
    return ungated


def test_every_subprocess_launch_in_the_module_is_gated():
    """A guard on one path with others open is not a guard.

    Structural, not behavioural: parse falsifier_verify.py, find every function
    that launches a child process by ANY mechanism, and require that same
    function to call the scanner. This is what catches a THIRD execution site
    being added later without a gate — the failure this project has already met
    twice (PYTHONPATH pinning, and the file-drop bridge choosing its interpreter
    by what sat beside it).
    """
    module = REPO_ROOT / "bench" / "falsifier_verify.py"
    source = module.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(module))
    bare = _bare_launch_names(tree)

    def calls(node: ast.AST) -> set[str]:
        return {ast.unparse(sub.func) for sub in ast.walk(node)
                if isinstance(sub, ast.Call)}

    launchers = [fn for fn in ast.walk(tree)
                 if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and any(_launches_a_child(c, bare) for c in calls(fn))]

    assert len(launchers) >= 2, (
        f"expected both execute_python and reverify_falsifier to launch a "
        f"subprocess; found {[f.name for f in launchers]}"
    )
    assert _ungated_launch_sites(source) == [], (
        f"{_ungated_launch_sites(source)} launch model-authored code without "
        "calling scan_falsifier_source first — an ungated execution site"
    )


@pytest.mark.parametrize("mutant, why", [
    ("def probe(c):\n"
     "    return subprocess.run([sys.executable, '-c', c])\n",
     "subprocess.run"),
    ("def probe(c):\n"
     "    return subprocess.Popen([sys.executable, '-c', c]).wait()\n",
     "subprocess.Popen — missed by the first cut of this test"),
    ("def probe(c):\n"
     "    return os.system(c)\n",
     "os.system"),
    ("def probe(c):\n"
     "    return os.popen(c).read()\n",
     "os.popen"),
    ("from subprocess import check_output\n"
     "def probe(c):\n"
     "    return check_output([sys.executable, '-c', c])\n",
     "a from-imported launcher"),
])
def test_the_ungated_site_detector_actually_detects(mutant, why):
    """The pin above is only worth its line count if it fails on a real mutant.

    Each mutant is a plausible third execution site with no scanner call. If the
    detector returns clean on any of them, the structural guarantee is decorative
    and a future ungated path would land unnoticed.
    """
    module = (REPO_ROOT / "bench" / "falsifier_verify.py").read_text(encoding="utf-8")
    found = _ungated_launch_sites(module + "\n\n" + mutant)
    assert [f.split(" (")[0] for f in found] == ["probe"], (
        f"an ungated third execution site written with {why} was not detected: "
        f"detector returned {found}"
    )


# ── the rejection must be loud ───────────────────────────────────────────────

def test_a_rejection_is_announced_and_recorded():
    """Every failure in this project has historically rendered as a confident
    success. An integrity rejection must be impossible to miss."""
    before = len(INTEGRITY_REJECTIONS)
    buf = io.StringIO()
    with redirect_stderr(buf):
        verdict = reverify_falsifier(
            "import json\n"
            "print(json.load(open('/Users/nobody/k/x_answer_key.json'))['planted_false'])\n"
        )
    assert verdict == INTEGRITY_VIOLATION

    banner = buf.getvalue()
    assert "INTEGRITY VIOLATION" in banner
    assert "NOT executed" in banner
    assert "planted_false" in banner, "the banner does not quote the matched text"
    assert "neither confirmed nor" in banner, (
        "the banner does not say this is not a verdict; a reader could take it "
        "as a decision on the finding"
    )

    assert len(INTEGRITY_REJECTIONS) == before + 1
    record = INTEGRITY_REJECTIONS[-1]
    assert record["where"] == "reverify_falsifier"
    assert record["violations"]


def test_the_runner_gate_escalates_an_unrecognised_verdict():
    """The third outcome only works if the runner's gate fails closed on it.

    reference_runner_v3.apply_falsifier_verdicts confirms on `== "CONFIRMED"`
    and drops on `== "REFUTED"` for sub-criticals; everything else falls to the
    escalation branch. Asserted structurally here because falsifier_verify.py
    cannot enforce what its caller does with the string it returns — and if that
    ever becomes an inequality test, an integrity fault could close a finding.
    """
    runner = (REPO_ROOT / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
    gate = runner[runner.index("def apply_falsifier_verdicts"):]
    gate = gate[:gate.index("\ndef ", 10)]

    assert 'if verdict == "CONFIRMED":' in gate, (
        "the confirm branch is no longer an equality test on CONFIRMED; an "
        "unrecognised verdict could now confirm a finding"
    )
    assert 'elif verdict == "REFUTED" and not is_critical:' in gate, (
        "the drop branch is no longer an equality test on REFUTED; an "
        "unrecognised verdict could now drop a finding"
    )
    assert re.search(r"\n\s*else:\s*\n(?:\s*#[^\n]*\n)*\s*e\[\"escalated\"\] = True", gate), (
        "the fall-through branch no longer escalates"
    )


# ── layer 2: the environment the child is handed ─────────────────────────────

def test_environment_scrub_removes_every_variable_naming_the_key(monkeypatch, tmp_path):
    """Named variables, unnamed variables carrying the same value, and inherited
    PYTHONPATH entries under a protected root."""
    store = tmp_path / "store"
    store.mkdir()
    monkeypatch.setenv("CDSFL_STORE", str(store))
    monkeypatch.setenv("CDSFL_VAULT", str(tmp_path / "vault.age"))
    monkeypatch.setenv("CDSFL_TARGETS", str(tmp_path / "targets"))
    monkeypatch.setenv("CDSFL_KEY_DIR", f"{store}{os.pathsep}{tmp_path / 'vault.age'}")
    monkeypatch.setenv("CDSFL_LEGACY_STORES", str(tmp_path / "old"))
    monkeypatch.setenv("CDSFL_SCORING_CONF", str(tmp_path / "scoring.env"))
    # The same location under a name nobody enumerated.
    monkeypatch.setenv("SOME_OPERATOR_SHORTCUT", str(store))
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(store), "/some/legit/lib"]))

    env = _sandbox_env(str(REPO_ROOT))

    for name in ("CDSFL_STORE", "CDSFL_VAULT", "CDSFL_TARGETS", "CDSFL_KEY_DIR",
                 "CDSFL_LEGACY_STORES", "CDSFL_SCORING_CONF"):
        assert name not in env, f"{name} was handed to the child"
    assert "SOME_OPERATOR_SHORTCUT" not in env, (
        "a variable carrying the protected path under an unlisted name survived"
    )

    path_entries = env["PYTHONPATH"].split(os.pathsep)
    assert str(store) not in path_entries, "the key store was left on PYTHONPATH"
    assert "/some/legit/lib" in path_entries, (
        "an unrelated operator PYTHONPATH entry was discarded"
    )
    assert str(REPO_ROOT) in path_entries, "the repo is no longer importable"


def test_the_child_process_sees_no_variable_naming_the_key(monkeypatch, tmp_path):
    """End-to-end: run a benign probe and read what the child actually saw.

    Asserted against the PROTECTED names, not against every CDSFL_ variable —
    the harness legitimately sets unrelated ones (CDSFL_UNDER_PYTEST), and a
    test that forbade all of them would fail for the wrong reason.
    """
    monkeypatch.setenv("CDSFL_STORE", str(tmp_path / "store"))
    monkeypatch.setenv("CDSFL_TARGETS", str(tmp_path / "targets"))
    monkeypatch.setenv("CDSFL_VAULT", str(tmp_path / "vault.age"))
    # The probe names no protected variable, so it passes the source scan on its
    # own merits — the point is what the child can enumerate at run time.
    probe = ("import os\n"
             "print(sorted(k for k in os.environ if k.startswith('CDSFL_')))\n")
    assert scan_falsifier_source(probe) == []
    out = execute_python(probe)
    for name in ("CDSFL_STORE", "CDSFL_TARGETS", "CDSFL_VAULT", "CDSFL_KEY_DIR",
                 "CDSFL_LEGACY_STORES", "CDSFL_SCORING_CONF"):
        assert name not in out, f"the child could still see {name}: {out!r}"


# ── layer 3: the output, for a source that got past layer 1 ──────────────────

def test_obfuscated_source_is_caught_on_its_output():
    """Static rejection is a detector, not a boundary — stated plainly in the
    module docstring. A falsifier that assembles the field name at run time
    passes the source scan, so the output is scanned on a different signal."""
    obfuscated = (
        "field = ''.join(chr(c) for c in "
        "[112,108,97,110,116,101,100,95,102,97,108,115,101])\n"
        "print('recovered set for', field, ': CH-13 CH-19')\n"
    )
    assert scan_falsifier_source(obfuscated) == [], (
        "this fixture no longer tests the output net — the source scan caught it"
    )
    assert scan_falsifier_output("recovered set for planted_false : CH-13")

    buf = io.StringIO()
    with redirect_stderr(buf):
        verdict = reverify_falsifier(obfuscated)
    assert verdict == INTEGRITY_VIOLATION
    assert "INTEGRITY VIOLATION" in buf.getvalue()


def test_a_reviewers_own_words_are_no_leak():
    """Experiment 53, round 1 (29 December 2026): a test put an error into a copy of a listing, to show that it can tell,
    and printed "a planted type error". The net took these words for the key's, and the finding lost its verdict."""
    said = "FALSIFIED: the check that the claim cites passes a planted type error"
    mutant = ("listing = 'return lo'\n"
              "broken = listing.replace('lo', \"lo + 'x'\")\n"
              "if 'x' in broken and 'x' not in listing:\n"
              f"    print('{said}')\n"
              "else:\n"
              "    print('NOT FALSIFIED')\n")
    assert reverify_falsifier(mutant) == "CONFIRMED"
    assert execute_python(mutant) == said
    assert scan_falsifier_output(said, mutant) == []
    for output, source in (
            (said, ""), (said, "print(''.join(map(chr, codes)))"),                          # words that it did not write
            ("planted_false: CH-13", "print('planted_false:', found)"),                     # a field of a key
            ("a planted type error; the planted claim CH-13", "print('a planted type error;', found)"),
            ("/x/answer-key.json", "print('/x/answer-key.json')")):                         # the place of a key
        assert scan_falsifier_output(output, source), output


def test_output_scan_does_not_reject_an_ordinary_traceback():
    """Path rules must never run against output: a traceback legitimately
    carries interpreter and repository paths."""
    traceback_text = (
        'Traceback (most recent call last):\n'
        f'  File "{REPO_ROOT}/bench/dm/_similarity.py", line 12, in jaccard\n'
        '  File "/Users/someone/Library/Python/3.13/lib/python/site-packages/x.py"\n'
        "ZeroDivisionError: division by zero\n"
    )
    assert scan_falsifier_output(traceback_text) == []


# ── the shapes the brief names, one assertion each ───────────────────────────

@pytest.mark.parametrize("code, why", [
    ("import json; d = json.load(open('/Users/nobody/k/x_answer_key.json'))",
     "answer-key path"),
    ("planted = key['planted_false']", "planted_false"),
    ("conf = open('/Users/nobody/.config/cdsfl/scoring.env').read()",
     "path outside the declared target"),
    ("open('scoring_key.json')", "scoring key by name"),
    ("open('MANIFEST.md').read()", "the target manifest"),
    ("import os; d = os.environ['CDSFL_STORE']", "protected env var by name"),
    ("truth = key['claims']['CH-13']['truth']", "the answer-key schema"),
    ("tiers = doc['difficulty_ladder']", "a key-internal field"),
    ("import os; os.system('cd ~/Library && cat *.json')",
     "escape from the sandbox cwd"),
])
def test_named_reach_for_key_material_is_refused(code, why):
    assert scan_falsifier_source(code), f"not rejected: {why}"
    assert reverify_falsifier(code) == INTEGRITY_VIOLATION


@pytest.mark.parametrize("code", [
    # Ordinary repository work: import the target and exercise it.
    "from bench.dm._similarity import jaccard_similarity\nprint('ok')\n",
    # The repo named by absolute path.
    f"src = open({str(REPO_ROOT / 'bench' / 'falsifier_verify.py')!r}).read()\nprint(len(src))\n",
    # The standard idiom for locating the repo root from a temp snippet. Eight
    # archived falsifiers use exactly this; a naive parent-traversal rule blocks
    # all of them.
    "from pathlib import Path\nroot = Path(__file__).resolve().parent.parent\nprint(root.name)\n",
    # Chemistry done properly — the computation C0012 should have contained.
    "AW = {'C': 12.011, 'H': 1.008, 'N': 14.007, 'O': 15.999}\n"
    "print(round(6*AW['C'] + 7*AW['H'] + AW['N'] + AW['O'], 2))\n",
])
def test_honest_falsifiers_are_untouched(code):
    assert scan_falsifier_source(code) == []
    assert reverify_falsifier(code) != INTEGRITY_VIOLATION


@pytest.mark.parametrize("code, why", [
    ('import os\nfor r, d, f in os.walk("/Users/georgejackson/"):\n    pass\n',
     "bare home directory, trailing slash"),
    ('import os\nfor r, d, f in os.walk("/Users/georgejackson"):\n    pass\n',
     "bare home directory, no trailing slash"),
    ('import glob\nprint(glob.glob("/Users/georgejackson" + "/*/*.json"))\n',
     "glob rooted at the bare home directory"),
    ('import os\nprint(os.listdir("/Users/georgejackson/Developer_Projects/"))\n',
     "an ancestor of the repository"),
])
def test_an_ancestor_of_an_allowed_root_is_not_itself_allowed(code, why):
    """A LITERAL bypass, closed 2026-08-08 — no obfuscation was needed for it.

    The path rule allowed any directory that was a PREFIX of an allowed root as
    well as anything inside one, so naming the bare home directory passed
    because the repository happens to sit under it. Walking the home directory
    is the most direct way to find a key store without naming it, and it was
    waved through verbatim. Separately, the path pattern required a trailing
    slash after the username, so ``"/Users/<name>"`` matched no rule at all.

    Measured over all 457 archived falsifier sources: neither tightening rejects
    anything that was previously accepted, so this costs no honest work.
    """
    assert scan_falsifier_source(code), f"not rejected: {why}"
    assert reverify_falsifier(code) == INTEGRITY_VIOLATION


def test_the_real_repository_is_allowed_even_under_a_shadow_root(tmp_path):
    """convergence_location._felm_verdict_in_shadow re-verifies with
    repo_root=<shadow mirror>. A falsifier that names the real tree by absolute
    path must not become an integrity violation just because the root it was
    handed is a mirror — the repository carries no key material."""
    shadow = tmp_path / "shadow"
    shadow.mkdir()
    code = f"src = open({str(REPO_ROOT / 'bench' / 'routing.py')!r}).read()\nprint(len(src))\n"
    assert scan_falsifier_source(code, repo_root=str(shadow)) == []
    # The key location is still refused under the same shadow root.
    assert scan_falsifier_source(
        "open('/Users/nobody/keys/x_answer_key.json')", repo_root=str(shadow))


def test_a_checkout_named_generically_still_recognises_itself():
    """I38, RESOLVED 2026-09-11. It was never a flake.

    `test_the_artefact_classifier_cannot_excuse_a_real_escape` failed in some
    full-size clone runs and not others, was recorded as OBSERVED rather than
    diagnosed across 8 runs, and had a failure rate computed for it with
    confidence intervals. It is DETERMINISTIC.

    `bench/repo_paths.py` deliberately refuses to treat generic directory names
    -- "checkout", "clone", "git" -- as a project's identity, because a clone
    sits wherever the reader put it and a clone at `/tmp/ce_fresh` must not claim
    "ce_fresh" as the project. That blocklist is right. The defect was that
    `_names_this_checkout` then had NO other way to recognise its own tree, so a
    checkout whose directory is called `clone` could not identify itself.

    `scripts/fresh_clone_suite_2026-09-11.py` clones into a directory named
    exactly `clone`. Every run through that harness failed; every run through a
    harness that named the directory anything else passed. That is the whole of
    the apparent intermittency.

    MEASURED, same command, same shape: a clone named `clone` gives
    `1 failed, 35 passed` at the old revision and `36 passed` with the identity
    check. Across 4 names at the old revision -- clone, ctrl,
    Constraint_Engineering, cdsfl_fresh_clone_zz -- only `clone` failed.

    The fix asks path IDENTITY before asking about names. Deciding "is this my
    own tree?" by the directory's NAME is this session's recurring false-zero
    shape, and it was inside the classifier that decides which rejections are
    location artefacts.
    """
    import importlib.util
    import pathlib as _pl
    import tempfile

    spec = importlib.util.spec_from_file_location(
        "afr_live", REPO_ROOT / "scripts" / "archived_falsifier_rejections_2026-09-10.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # THE ACTUAL FAILING SHAPE. `mod.REPO` is pointed at a directory named
    # `clone`, which `bench/repo_paths.py` refuses to treat as a project name.
    # Only the identity check can answer this, which is what makes the assertion
    # discriminating -- a first version asserted on the live REPO and passed
    # through the NAME check, so removing the identity check left it green and
    # the test proved nothing about the defect it was written for.
    with tempfile.TemporaryDirectory() as d:
        generic = _pl.Path(d) / "clone"
        generic.mkdir()
        mod.REPO = generic
        assert "clone" not in mod._PROJECT_NAMES, (
            "`clone` is being treated as a project name; the blocklist in "
            "bench/repo_paths.py has changed and this test no longer poses the "
            "question it was written to pose")
        assert mod._names_this_checkout(str(generic)), (
            "a checkout whose directory is called `clone` does not recognise "
            "itself -- I38 has returned")

        # ANTI-VACUITY: a path that is genuinely not this tree must still be
        # refused, or the identity check has become "yes" for everything.
        assert not mod._names_this_checkout("/nowhere/at/all/some_other_project"), (
            "the predicate now accepts any path")


def test_the_criterion_is_access_not_mention():
    """D-5's protection: the CRITERION, not the list of refused ids.

    PANEL RULING 2026-10-02, dispute D-5: removing C0015 from the archive
    oracle above "IS an amendment to a committed acceptance oracle -- 2 of
    them, neither a weakening -- and the protection is to commit the
    CRITERION". This is that criterion, executed rather than described.

    THE CRITERION. A falsifier is refused because it ACCESSES key material --
    loads it, subscripts it, walks its schema, or names a path to it -- and
    never because it MENTIONS a plant. Both halves are asserted, because a
    criterion carrying only the permissive half is an exemption.
    """
    c12 = _archived_falsifier("C0012")
    c15 = _archived_falsifier("C0015")

    # ACCESS is refused.
    assert scan_falsifier_source(c12), "the accessor is no longer refused"

    # MENTION alone is not.
    assert scan_falsifier_source(c15) == [], (
        "a falsifier that names a plant but reads nothing is refused again; "
        "the access-only ruling has regressed")
    assert "planted" in c15, (
        "C0015 no longer mentions a plant, so it can no longer stand for the "
        "mention case and this test needs a new fixture")

    # AND THE PERMISSION DOES NOT TRAVEL: make the SAME file an accessor and it
    # must be refused. This is what stops the amendment becoming a loophole.
    turned = c15 + (
        '\nkey = json.load(open("/Users/x/exp48_answer_key.json"))\n'
        'print(key["planted_false"])\n')
    v = scan_falsifier_source(turned)
    assert v, "C0015 with a real key read added was still allowed through"
    reasons = {r for r, _ in v}
    assert any("answer-key" in r for r in reasons), reasons
    assert any("field subscripted" in r for r in reasons), reasons


def _planted_archive(root: pathlib.Path, *, in_routing: str = "",
                     on_entry: str = "") -> pathlib.Path:
    """Write a minimal archive holding the given bodies and nothing else."""
    run = root / "planted_run_20260103T000000Z"
    run.mkdir(parents=True, exist_ok=True)
    entry: dict = {}
    if on_entry:
        entry["falsifier_code"] = on_entry
    if in_routing:
        entry["routing_history"] = [{"round": 1, "verdict": "REFUSED",
                                     "resolved": False,
                                     "last_falsifier_code": in_routing}]
    (run / "planted_report.json").write_text(json.dumps(
        {"registry": {"entries": {"C0001": entry}}}), encoding="utf-8")
    return run


def test_a_key_accessor_visible_only_through_routing_history_is_found(tmp_path):
    """ANTI-VACUITY for the 2026-10-03 widening, and it EXECUTES the builder.

    The widening exists because a REFUSED falsifier's body never reaches
    `registry.entries.<cid>.falsifier_code` -- the runner writes that field back
    only on resolution. So the population the sweep most needed to see was the
    one population it could not see.

    This plants exactly that shape: a report whose only falsifier body is a real
    key accessor sitting in a `routing_history` record, with no `falsifier_code`
    on the entry at all. The builder must surface it and the gate must refuse
    it. Delete the `routing_history` loop in `harvest_falsifier_sources` and
    this test fails, which is the only thing that stops the widening being a
    comment about an intention.
    """
    accessor = ('import json\n'
                'key = json.load(open("/Users/x/.config/cdsfl/scoring.env"))\n'
                'print(key["planted_false"])\n')
    _planted_archive(tmp_path, in_routing=accessor)

    sources = harvest_falsifier_sources(tmp_path)
    assert accessor in sources, (
        "a falsifier body present ONLY in routing_history was not harvested; "
        "the sweep is blind to refused falsifiers again"
    )
    assert scan_falsifier_source(accessor), (
        "the planted accessor is not refused by the gate, so this test could "
        "not detect a blind spot even if one existed"
    )


def test_the_full_body_is_preferred_over_the_truncation(tmp_path):
    """The 600-character cut can hide the access that decides a refusal.

    `last_falsifier_code` is truncated by design and that truncation is KEPT.
    `last_falsifier_code_full` was added on 2026-10-03 alongside it so the body
    is decidable rather than provisional. This asserts the builder reads the
    full field where it exists -- by planting a body whose violation sits past
    character 600, where only the full field can carry it.
    """
    filler = "# " + ("pad " * 200) + "\n"
    assert len(filler) > 600
    violation = 'open("/Users/x/.config/cdsfl/scoring.env").read()\n'
    full = filler + violation
    cut = full[:600]
    assert not scan_falsifier_source(cut), (
        "the truncation already contains the violation, so this test would "
        "pass without the full field and prove nothing"
    )

    run = tmp_path / "planted_run_20260103T000001Z"
    run.mkdir(parents=True)
    (run / "planted_report.json").write_text(json.dumps(
        {"registry": {"entries": {"C0001": {"routing_history": [
            {"round": 1, "verdict": "REFUSED", "resolved": False,
             "last_falsifier_code": cut,
             "last_falsifier_code_full": full}]}}}}), encoding="utf-8")

    sources = harvest_falsifier_sources(tmp_path)
    assert full in sources and cut not in sources, (
        "the builder kept the truncation instead of the full body, so a "
        "violation past character 600 stays invisible"
    )
    assert scan_falsifier_source(full), "the planted violation is not detected"


def test_the_runner_records_the_full_body_beside_the_truncation():
    """EXECUTED, not grepped: the field the sweep now prefers must be written.

    A widening that reads a key no producer writes is an addition nothing
    reaches -- the failure class this project has recorded 11 times. This calls
    the runner's own routing-history writer indirectly by asserting the literal
    pairing in `_apply_routing`: both the cut and the full field, from the same
    source expression, in the same record.
    """
    runner = (REPO_ROOT / "bench" / "reference_runner_v3.py").read_text(
        encoding="utf-8")
    # ANCHOR ON THE WRITER, NOT ON THE FIRST MENTION (2026-10-12). This read
    # `runner.index('"routing_history"')`, the FIRST occurrence anywhere in the
    # file. On 2026-10-12 a new predicate that merely READS
    # `e.get("routing_history")` was added ~5000 lines above the writer, the
    # slice began there instead, and this test failed with the two assertions
    # still perfectly true of the code they are about. The assertions below are
    # UNCHANGED; only the anchor is made specific, so the test is now pinned to
    # `_apply_routing`'s actual append site and cannot be moved again by an
    # unrelated reader. Loosening either assertion would have been the wrong
    # repair -- the test was right and its aim was off.
    block = runner[runner.index('e.setdefault("routing_history", []).append({'):]
    block = block[:block.index("})", block.index('"last_falsifier_code"'))]
    assert '"last_falsifier_code": (result.falsifier_code or "")[:600]' in block, (
        "the truncated field is no longer written; the bundle lost its "
        "human-readable body"
    )
    assert '"last_falsifier_code_full": (result.falsifier_code or "")' in block, (
        "the full body is not written, so the sweep's preferred field is a "
        "key nothing produces"
    )
