# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 95fe55cc30f87e96b4a13a2fab143adae9330f74c16c1c956d4936e4ef6b5b7a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Puts the designed relation into bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py as a rule (once; a 2nd call changes nothing).
usage: apply_the_rule_to_the_mode_test.py TREE"""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py"; t = p.read_text()
OLD = '''def test_no_archived_report_yields_a_disagreement():
    """Every comparison that CAN be made agrees, except those recorded above
    with their reason. A failure here is either a real defect in a run or a
    detector of mine that is wrong; both need looking at."""
    found = []
    for p in sorted((REPO / "bench" / "logs").rglob("*_report.json")):
        if "sandbox_harvest" in str(p):
            continue
        try:
            d = json.loads(p.read_text(errors="ignore"))
        except Exception:                                          # noqa: BLE001
            continue
        if isinstance(d, dict):
            for f in disagreements(reconcile(d)):
                found.append(f"{p.parent.name}: {f.mode} {f.verdict}")
    unexplained = [x for x in found
                   if KNOWN_ARCHIVE_DISAGREEMENTS.get(x.split(":")[0].strip())
                   != x.split(":", 1)[1].strip()]
    assert unexplained == [], (
        f"unexplained mode disagreements in the archive: {unexplained}")
'''
NEW = '''#: THE DESIGNED RELATION AS A RULE, 2026-12-26 (the fable seat, round
#: `blind_the_gate_on_repairs_2026-12-26`). The register above was given the same
#: row 3 times, and 3 of the 3 runs since 2026-11-02 that carry `mode_effects`
#: produce it, Wilson [0.438503, 1], so a row per run turns this test red at every
#: run with both rules declared. The rule below reads, FROM EACH REPORT'S OWN
#: FIGURES and never from its name, exactly what the 3 rows were written from, and
#: adds the 1 condition under which no row can be owed: the 2 series are EQUAL, so
#: the end of the run cannot hang on which rule fed the gate. A run whose series
#: DIFFER is evidence on entry B76 and still fails until somebody has read it;
#: that is why the 2 rows of 2026-11-02 stay rows.
_STOOD_BY = "location_keyed_convergence DECLARED_NOT_OPERATING"


def _the_finer_rule_fed_every_round(report: dict) -> bool:
    """True when the hierarchical rule fed the count side in EVERY round, the
    location-keyed rule it refines never fed it and never failed, and both
    series read the same."""
    eff = report.get("mode_effects")
    eff = eff if isinstance(eff, dict) else {}
    fine = eff.get("hierarchical_novelty_convergence")
    coarse = eff.get("location_keyed_convergence")
    a = report.get("hierarchical_crit_series")
    b = report.get("location_crit_series")
    if not (isinstance(fine, dict) and isinstance(coarse, dict)
            and isinstance(a, list) and a and a == b):
        return False
    return (fine.get("substituted") == list(range(len(a)))
            and fine.get("fell_back") == []
            and coarse.get("substituted") == []
            and coarse.get("fell_back") == [])


def _archive_disagreements(logs: Path) -> tuple[list[str], list[str]]:
    """(every disagreement under `logs`, those neither registered nor designed)."""
    found, designed = [], set()
    for p in sorted(logs.rglob("*_report.json")):
        if "sandbox_harvest" in str(p):
            continue
        try:
            d = json.loads(p.read_text(errors="ignore"))
        except Exception:                                          # noqa: BLE001
            continue
        if isinstance(d, dict):
            for f in disagreements(reconcile(d)):
                line = f"{p.parent.name}: {f.mode} {f.verdict}"
                found.append(line)
                if (f"{f.mode} {f.verdict}" == _STOOD_BY
                        and _the_finer_rule_fed_every_round(d)):
                    designed.add(line)
    unexplained = [x for x in found
                   if KNOWN_ARCHIVE_DISAGREEMENTS.get(x.split(":")[0].strip())
                   != x.split(":", 1)[1].strip() and x not in designed]
    return found, unexplained


def _made_up_report(**changed) -> dict:
    """The smallest report that shows the designed relation; `changed` breaks it."""
    d = {"_declared_config": {"location_keyed_convergence": True,
                              "hierarchical_novelty_convergence": True},
         "mode_effects": {
             "hierarchical_novelty_convergence":
                 {"substituted": [0, 1, 2, 3], "fell_back": []},
             "location_keyed_convergence": {"substituted": [], "fell_back": []}},
         "hierarchical_crit_series": [2, 0, 0, 0],
         "location_crit_series": [2, 0, 0, 0]}
    for key, value in changed.items():
        if key in d["mode_effects"]:
            d["mode_effects"][key] = value
        else:
            d[key] = value
    return d


def test_the_designed_relation_is_read_from_each_report_not_from_its_name(tmp_path):
    """A next run with the designed relation owes no row, and every way of NOT
    being that relation still fails under a name the register has never seen."""
    def unexplained(name, report):
        folder = tmp_path / name / "bench" / "logs" / "a_run_nobody_registered"
        folder.mkdir(parents=True)
        (folder / "x_report.json").write_text(json.dumps(report))
        return _archive_disagreements(tmp_path / name / "bench" / "logs")

    found, left = unexplained("designed", _made_up_report())
    assert found == [f"a_run_nobody_registered: {_STOOD_BY}"], (
        "the made-up report no longer shows the relation at all, so nothing "
        f"below tests the rule: {found}")
    assert left == [], left
    broken = {
        "the series differ, which is evidence on B76":
            _made_up_report(location_crit_series=[2, 1, 0, 0]),
        "the location-keyed rule was asked for and failed in round 2":
            _made_up_report(location_keyed_convergence={
                "substituted": [], "fell_back": [2]}),
        "the finer rule fed 3 of the 4 rounds":
            _made_up_report(hierarchical_novelty_convergence={
                "substituted": [0, 1, 2], "fell_back": []}),
        "the finer rule fell back once":
            _made_up_report(hierarchical_novelty_convergence={
                "substituted": [0, 1, 2, 3], "fell_back": [3]}),
        "neither rule fed the gate":
            _made_up_report(hierarchical_novelty_convergence={
                "substituted": [], "fell_back": []}),
    }
    for n, (why, report) in enumerate(broken.items()):
        _found, left = unexplained(f"broken{n}", report)
        assert f"a_run_nobody_registered: {_STOOD_BY}" in left, (
            f"{why}, and the rule let it through: {left}")


def test_no_archived_report_yields_a_disagreement():
    """Every comparison that CAN be made agrees, except those recorded above
    with their reason and those that show the designed relation in their own
    figures. A failure here is either a real defect in a run or a detector of
    mine that is wrong; both need looking at."""
    found, unexplained = _archive_disagreements(REPO / "bench" / "logs")
    assert unexplained == [], (
        f"unexplained mode disagreements in the archive: {unexplained}")
'''
if NEW in t:
    print("already applied")
else:
    assert t.count(OLD) == 1, t.count(OLD)
    p.write_text(t.replace(OLD, NEW)); print("applied to", p)
