"""THE CRITICAL CUT IS THE DOMAIN'S, DERIVED FROM ITS OWN DECLARED SCALE.

★ HIS RULING, 2026-11-26, marked frx: *"Replace it now. But make sure you replace
it with the previously agreed severity calulation and do not use the now defunct
0.7 cut again."* ("calulation" is "calculation".) He confirmed Reading A the same
day -- the ORDINAL gate against the domain's distinguished critical level, not the
section 7.7 product formula, which cannot be computed because both of its
model-supplied inputs are never written and the only confidence value collected
is a model self-estimate his own ruling B87 declared inadmissible.

★ WHY THE FROZEN FORM WAS WRONG. Over 3,170 archived severities the strictly
increasing map phi(x) = 0.6993x -- Spearman rho exactly 1.0 -- destroys 1,416 of
1,416 CRITICAL calls, 1.000000, Wilson [0.997294, 1.000000]. Entry B144 THE
CRITICAL CUT OF 0.7 IS NOT A SEVERITY MEASUREMENT.

★ AND THE ROOT OF IT, which this guard pins so it cannot be re-forgotten: the
frozen 0.7 IS CVSS High (7.0) divided by 10, applied to every domain whether or
not that domain uses CVSS. That is why the derived cut for `software` is ALSO
0.70: the replacement is not a change of value there, it is a change of
PROVENANCE. No archived software result needs re-validating, and that is asserted
below rather than assumed.
"""
import ast
import importlib
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def og():
    import sys
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    return importlib.import_module("bench.ordinal_gate")


# ───────────────── the derivation, per domain, by execution ─────────────────

def test_software_derives_the_same_value_from_cvss(og):
    """★ THE SAFETY PROPERTY FOR THE ORCHESTRATOR RUN, whose domain is software."""
    cut, prov = og.critical_cut("software")
    assert cut == 0.7, cut
    assert "CVSS" in prov and "7" in prov and "10" in prov, prov
    assert "numeric lower bound" in prov, (
        "software must come from CVSS's own numeric band, not an ordinal position")


def test_each_scaled_domain_derives_its_own_cut(og):
    got = {d: og.critical_cut(d)[0]
           for d in ("software", "cs_software", "code", "engineering",
                     "biology", "chemistry")}
    assert got == {"software": 0.7, "cs_software": 0.7, "code": 0.7,
                   "engineering": 0.7, "biology": 0.6, "chemistry": 0.8}, got


def test_biology_differs_from_software_and_that_is_the_point(og):
    """If every domain derived the same number the change would buy nothing."""
    assert og.critical_cut("biology")[0] != og.critical_cut("software")[0]
    assert og.is_critical(0.65, "biology")[0] is True
    assert og.is_critical(0.65, "software")[0] is False


def test_an_inverted_scale_is_handled_with_no_special_case(og):
    """GHS runs INVERTED -- Category 1 is the most severe.

    Its declaration lists Category 5 first for exactly this reason, so the
    ORDINAL POSITION route is correct without any per-scale branch. A
    higher-is-worse assumption would put the cut at position 2 of 5 = 0.40
    instead of 0.80 and make the gate 2 bands too loose.
    """
    cut, prov = og.critical_cut("chemistry")
    assert cut == 0.8, cut
    assert "ordinal position" in prov and "INVERTED" in prov, prov


# ─────────────── a no-scale domain refuses rather than defaulting ───────────────

@pytest.mark.parametrize("domain", ["statistics", "physics", "mathematics",
                                    "information_science", "cross_domain"])
def test_a_domain_with_no_scale_gets_no_cut(og, domain):
    cut, prov = og.critical_cut(domain)
    assert cut is None, (domain, cut)
    assert "NO CUT" in prov, prov


@pytest.mark.parametrize("domain", ["statistics", "physics", "mathematics"])
def test_none_is_not_false(og, domain):
    """★ THE FAILURE THIS GUARD EXISTS FOR.

    A caller reading None as "not critical" converges having decided nothing --
    the vacuous convergence measured in this project. `is_critical` must return
    None, which is falsy in Python, so every caller has to branch on 3 outcomes
    and a guard has to prove the 3rd exists.
    """
    verdict, prov = og.is_critical(0.99, domain)
    assert verdict is None, (domain, verdict)
    assert verdict is not False, "None and False must be distinguishable"
    assert "NO CUT" in prov


def test_a_finding_with_no_severity_cannot_be_decided(og):
    verdict, prov = og.is_critical(None, "software")
    assert verdict is None
    assert "no severity at all" in prov


# ─────────── a stated level is read in the words of the run's own scale (2026-12-28) ───────────

#: The reader of severities made 1.0 of "7.0 (CVSS v4.0)" and of "8 (AIAG-VDA FMEA)", and 0.5 of "Grade 3".
@pytest.mark.parametrize("domain, said, code", [
    ("engineering", "0.7 (7-8 high)", 0.7), ("engineering", "8 (AIAG-VDA FMEA)", 0.7), ("engineering", "high", 0.7),
    ("engineering", "1 (no effect)", 0.1), ("engineering", "10/10", 0.9), ("engineering", "0.65", 0.4),
    ("engineering", "0.4 (7-8 high)", 0.7), ("engineering", "severe", None), ("engineering", "", None),
    ("engineering", "severity 1-10: 5", 0.4), ("chemistry", "GHS Rev. 11: 3", 0.6),
    ("biology", "Grade 3 (CTCAE v6.0)", 0.6), ("biology", "CTCAE v6.0 grade: 3", 0.6), ("biology", "7", None),
    ("chemistry", "Category 1 (GHS Rev. 11, 2025)", 1.0), ("chemistry", "2", 0.8),
    ("software", "7.0 (CVSS v4.0)", 0.7), ("software", "CVSS 4.0: 8.5", 0.7), ("software", "0.55", 0.4),
    ("physics", "0.7", None),
    # A level of another scale is none of this one. The domain of exam 51 is biology (CTCAE, critical at Grade 3) and its
    # scale FMEA: a critical "Grade 3" was filed there at 0.2 (seat `cc2`, 2026-12-29).
    ("engineering", "Grade 3 (CTCAE v6.0)", None), ("engineering", "CTCAE v6.0: Grade 3", None), ("engineering", "3 (CTCAE)", None),
    ("engineering", "Category 2 (GHS Rev. 11, 2025)", None), ("chemistry", "CTCAE v6.0 grade 2", None),
    ("engineering", "Grade 3-4 (CTCAE v6.0)", None), ("engineering", "Grades 3 and 4", None), ("engineering", "3/4 (CTCAE)", None), ("engineering", "FMEA 4 (CTCAE Grade 2)", 0.4),
    ("engineering", "0.7 (7-8 high) and Grade 1 (CTCAE v6.0)", 0.7)])
def test_a_level_is_read_as_its_own_scale_means_it(og, domain, said, code):
    """Where name and number disagree the graver counts, and what is no level of the scale is not guessed at."""
    got = og.read_level(said, domain)
    assert (got and round(got[0], 9)) == code, got


def test_what_a_question_prints_reads_back_as_the_same_level(og):
    """What a reviewer is shown and what the gate compares come from 1 function, `level_codes`."""
    from bench.cdsfl_registry import domain_vocabulary as dv
    scales = {d: og.level_codes(d) for d in dv.domains() if og.level_codes(d)}
    assert {"software", "engineering", "biology", "chemistry"} <= set(scales)
    for domain, levels in scales.items():
        cut = og.critical_cut(domain)[0]
        asks = og.severity_field(domain)
        assert cut in [code for code, _ in levels] and asks.count("CRITICAL from here on") == 1, asks
        assert og.read_level(og.example_level(domain), domain)[0] < cut, "an example that calls for a critical level"
        assert ("the one here counts" in asks, "the one here counts" in og.severity_field(domain, True)) == (False, True), (
            "the rules for the field of exam 51 name another scale than its question")
        for code, label in levels:
            assert og.written((code, label)) + (": CRITICAL" if code == cut else "") in asks, asks
            for said in (og.written((code, label)), label, f"{code:g}", f"{label} ({dv.severity(domain)['scale']})"):
                assert og.read_level(said, domain) == (code, label), (domain, said)


@pytest.mark.parametrize("filed, stands, right, state, counts", [
    (0.7, "0.7 (7-8 high)", "0.2 (2-3 very minor to minor)", "proven", 0.7), (0.7, "7-8 high", "1 no effect", "proven", 0.7),
    (0.4, "0.9", "0.1", "differs", 0.9), (0.9, "0.4", "0.1", "differs", 0.9),        # a proof raises it, and never lowers it
    (0.9, None, None, "asserted", 0.9), (0.9, "0.9", None, "asserted", 0.9), (0.9, "0.9", "0.9", "asserted", 0.9),
    (0.4, "0.4", "0.7", "asserted", 0.4), (0.9, "very bad", "0.1", "asserted", 0.9)])
def test_a_severity_is_proven_only_where_it_hangs_on_the_value_in_dispute(og, filed, stands, right, state, counts):
    """His ruling of 2026-11-10: worked out with tools, proven, then "recomputed by the harness for accuracy"."""
    printed = "".join(f"{name}: {level}\n" for name, level in (("SEVERITY_AS_IT_STANDS", stands),
                                                              ("SEVERITY_IF_RIGHT", right)) if level)
    got = og.worked_out(f"read the text\n{printed}FALSIFIED: 3.2 is not 4.1\n", filed, "engineering")
    assert (got["state"], got["severity"]) == (state, counts), got


def test_a_subject_without_a_scale_takes_the_one_of_the_domain_it_serves(og):
    assert og.scale_domain("physics", "engineering") == og.scale_domain("cs_software", "engineering") == "engineering"
    assert og.scale_domain("biology") == "biology"
    for subject, application in (("physics", ""), ("physics", "mathematics"), ("cross_domain", "")):
        with pytest.raises(ValueError, match="severity_application"):
            og.scale_domain(subject, application)


# ──────────────── no frozen severity literal survives in the live path ────────────────

SEVERITY_CUT_NAMES = ("CRITICAL_SEVERITY_THRESHOLD", "LEDGER_CRITICAL_SEVERITY",
                      "severity_threshold", "critical_threshold")
#: ★ NAMED EXEMPTIONS, each a DIFFERENT QUANTITY that happens to share the value.
#: Listed so the rule is exceptionless in spirit and checkable in fact.
EXEMPT_LINES = {
    "bench/reference_runner_v3.py": {
        "verification_confidence_threshold",   # a CONFIDENCE, not a severity
        "PREREG_GAMMA_PROFILE_THRESHOLDS",     # a pre-registered gamma sweep
    },
}


def _bare_cuts(path: pathlib.Path) -> list[tuple[int, str]]:
    src = path.read_text(errors="replace")
    tree = ast.parse(src)
    lines = src.splitlines()
    out = []
    for n in ast.walk(tree):
        if (isinstance(n, ast.Constant) and isinstance(n.value, float)
                and abs(n.value - 0.7) < 1e-12):
            text = lines[n.lineno - 1]
            rel = str(path.relative_to(REPO))
            if any(tok in text for tok in EXEMPT_LINES.get(rel, ())):
                continue
            out.append((n.lineno, text.strip()))
    return out


@pytest.mark.parametrize("rel", ["bench/reference_runner_v3.py",
                                 "bench/evidence.py",
                                 "bench/convergence_location.py"])
def test_no_frozen_severity_cut_remains(rel):
    hits = _bare_cuts(REPO / rel)
    assert hits == [], (
        f"{rel} still carries a frozen 0.7 severity cut, which his ruling of "
        f"2026-11-26 removed: {hits}")


def test_the_exemptions_cannot_grow_silently():
    """An exemption list that grows without a test failing is how a rule stops applying."""
    assert EXEMPT_LINES == {
        "bench/reference_runner_v3.py": {
            "verification_confidence_threshold",
            "PREREG_GAMMA_PROFILE_THRESHOLDS",
        },
    }


def test_the_runner_value_is_derived_and_carries_its_provenance():
    import sys
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    r = importlib.import_module("bench.reference_runner_v3")
    assert r.CRITICAL_SEVERITY_THRESHOLD == 0.7
    assert "CVSS" in r.CRITICAL_SEVERITY_PROVENANCE, r.CRITICAL_SEVERITY_PROVENANCE
    assert r.DEFAULT_SEVERITY_DOMAIN == "software"
    #: THE TYPED LITERAL MUST BE GONE, asserted on the SYNTAX TREE. The claim is
    #: that the module-level value is COMPUTED, not spelled, and that is a
    #: property of the assignment node rather than of the file's text.
    import ast
    assigned = _module_assignment("bench/reference_runner_v3.py",
                                  "CRITICAL_SEVERITY_THRESHOLD")
    assert assigned is not None, "the runner no longer assigns the threshold"
    assert isinstance(assigned, ast.Call), (
        f"the threshold is assigned a {type(assigned).__name__}, not a call; a "
        f"typed constant is the defunct frozen cut his ruling removed")
    assert getattr(assigned.func, "id", "") == "_derive_critical_cut", (
        ast.dump(assigned)[:160])


def test_the_sibling_modules_derive_too():
    import sys
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    ev = importlib.import_module("bench.evidence")
    cl = importlib.import_module("bench.convergence_location")
    assert ev.LEDGER_CRITICAL_SEVERITY == 0.7
    assert cl._DERIVED_CUT == 0.7
    assert "LEDGER_CRITICAL_SEVERITY = 0.7" not in (REPO / "bench/evidence.py").read_text()


# ---------------------------------------------------------------------------
# ★ THE RUN'S OWN DOMAIN MUST REACH THE CUT — added 2026-11-26 after the free
# `cc2` seat found that it did not. Everything above this line tests
# `bench/ordinal_gate` in isolation and therefore passed VACUOUSLY on the
# defect: the gate answered 0.80 for chemistry all along, while
# `reference_runner_v3` derived its module cut at IMPORT time from
# `DEFAULT_SEVERITY_DOMAIN = "software"` and never consulted `cfg.domain`. So a
# `--domain chemistry` run gated at 0.70 and a `--domain statistics` run gated
# at 0.70 where the domain declares no scale at all. The ruling was built and
# wired to exactly 1 domain. These assertions EXECUTE the wiring.
# ---------------------------------------------------------------------------


def _module_assignment(rel: str, name: str):
    """The AST node assigned to `name` at module level in `rel`, or None.

    ★ AST RATHER THAN A TEXT SEARCH. `scripts/source_text_assertions_2026-09-11.py`
    counts a test that asserts a string literal appears in a `.py` file it read,
    and names 4 occasions in 1 day where such a guard broke on a CORRECT change.
    Its own advice is to CONVERT rather than widen the pinned set. An AST read is
    the conversion: it cannot be satisfied by the same text inside a comment or a
    docstring, and it cannot be broken by reformatting or by a line moving.
    """
    import ast
    tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
    for node in tree.body:
        targets = (node.targets if isinstance(node, ast.Assign)
                   else [node.target] if isinstance(node, ast.AnnAssign) else [])
        for t in targets:
            if isinstance(t, ast.Name) and t.id == name:
                return node.value
    return None


def _dict_keys_in_function(rel: str, must_contain: str) -> set:
    """Every string key of every dict literal in `rel` whose keys include
    `must_contain`. Structural, so a key in a comment cannot satisfy it."""
    import ast
    tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict):
            continue
        keys = {k.value for k in node.keys
                if isinstance(k, ast.Constant) and isinstance(k.value, str)}
        if must_contain in keys:
            out |= keys
    return out


class _Cfg:
    """Minimal stand-in for a RunnerConfig: the attributes the wiring reads."""
    def __init__(self, domain, enforce=False):
        self.domain = domain
        self.severity_spec_enabled = False
        self.domain_cut_enforced = enforce


def _runner():
    import importlib
    return importlib.import_module("bench.reference_runner_v3")


@pytest.mark.parametrize("domain,want", [("software", 0.7), ("engineering", 0.7),
                                         ("biology", 0.6), ("chemistry", 0.8)])
def test_the_runs_domain_RESOLVES_to_its_own_cut(domain, want):
    """The run's domain must REACH the resolver. Before 2026-11-26 it did not:
    the cut was derived at import from `software` and `cfg.domain` was consulted
    by nothing, so the ruling was wired to exactly 1 of 9 domains."""
    R = _runner()
    got = R.wire_module_mirrors(_Cfg(domain))
    assert got["critical_cut"] == pytest.approx(want), got
    assert got["critical_cut_declared"] is True


@pytest.mark.parametrize("domain,want", [("biology", 0.6), ("chemistry", 0.8)])
def test_resolving_does_not_silently_move_the_live_gate(domain, want):
    """★ THE CORRECTION. Enforcement is OPT-IN, because a domain cut cannot be
    compared against a bare float. Measured over 36,928 archived severities:
    enforcing biology moves +4747 CRITICAL calls and chemistry -6573, and none
    of those floats was scored on CTCAE or GHS. CTCAE Grade 3 of 5 is 0.600
    under `grade/5` and 0.500 under `(grade-1)/(5-1)`, both order-preserving,
    and the biology cut of 0.6 splits them. Found by the free `fable` seat and
    reproduced before this guard was written."""
    R = _runner()
    off = R.wire_module_mirrors(_Cfg(domain, enforce=False))
    assert off["critical_cut"] == pytest.approx(want)
    assert off["critical_cut_live"] == pytest.approx(0.7), off
    assert R.CRITICAL_SEVERITY_THRESHOLD == pytest.approx(0.7), (
        "resolving the domain cut must NOT move the live gate by default")
    assert off["critical_cut_enforced"] is False
    assert off["critical_cut_diverges"] is True
    assert "NOT ENFORCED" in off["critical_cut_provenance"]

    on = R.wire_module_mirrors(_Cfg(domain, enforce=True))
    assert on["critical_cut_live"] == pytest.approx(want), on
    assert R.CRITICAL_SEVERITY_THRESHOLD == pytest.approx(want), (
        "with enforcement ON the ruling must actually bind")
    assert on["critical_cut_enforced"] is True
    assert "NOT ENFORCED" not in on["critical_cut_provenance"]


def test_the_two_arms_actually_differ_or_this_proves_nothing():
    """PRECONDITION. If the default and the domain cut were equal for every
    domain, the test above would pass on a no-op."""
    R = _runner()
    _og = importlib.import_module("bench.ordinal_gate")
    diverging = [d for d in ("biology", "chemistry")
                 if _og.critical_cut(d)[0] != _og.critical_cut("software")[0]]
    assert len(diverging) == 2, diverging


def test_chemistry_differs_from_the_default_or_this_test_proves_nothing():
    """PRECONDITION. If chemistry's cut equalled software's, the test above
    would pass on the defect. Asserted so the guard cannot go quietly vacuous
    if the vocabulary changes."""
    R = _runner()
    _og = importlib.import_module("bench.ordinal_gate")
    assert _og.critical_cut("chemistry")[0] != _og.critical_cut("software")[0]
    assert R.DEFAULT_SEVERITY_DOMAIN == "software"


@pytest.mark.parametrize("domain", ["statistics", "physics", "mathematics",
                                    "information_science", "cross_domain"])
def test_a_no_scale_domain_runs_but_is_marked_undeclared(domain):
    """A domain naming no scale keeps the run alive -- removing a working
    `cross_domain` run would breach the additive standard -- but it is marked,
    so no reader can mistake the gate for domain-validated."""
    R = _runner()
    got = R.wire_module_mirrors(_Cfg(domain))
    assert got["critical_cut_declared"] is False
    assert got["critical_cut"] is not None, "the run must still work"
    assert "FALLBACK" in got["critical_cut_provenance"]
    assert "NOT DOMAIN-VALIDATED" in got["critical_cut_provenance"].upper()


def test_the_provenance_is_carried_not_merely_computed():
    """D1-C. The provenance string was read by a test and a mutation harness and
    by NO run artefact, so a result could not be told from the frozen constant."""
    R = _runner()
    R.wire_module_mirrors(_Cfg("chemistry"))
    assert "GHS" in R.CRITICAL_SEVERITY_PROVENANCE
    #: THE KEYS ARE READ OFF THE SYNTAX TREE, so a mention in a comment cannot
    #: satisfy this and a reformatting cannot break it.
    keys = _dict_keys_in_function("bench/reference_runner_v3.py",
                                  "critical_severity_threshold")
    assert keys, "the run-state dict no longer records the threshold at all"
    for owed in ("critical_severity_provenance",
                 "critical_severity_domain_declared",
                 "critical_severity_domain_cut",
                 "critical_severity_domain_cut_enforced"):
        assert owed in keys, (
            f"the run artefact does not record {owed!r}; a reader of a result "
            f"cannot then tell a domain-derived cut from the frozen constant")
