"""An archived run's config is never edited. Its confound is recorded instead.

HIS RULING, 2026-10-11: *"No one ever said we should go back and 'fake the record'. Like every
confound, or deficit we find, when we find them, we mark them explicitly in our docs and correct
them going forward. Verdict fix it. Do exactly that."*

WHAT THIS GUARDS. `burst_mode` was pinned "off" in 43 of 47 configs against his ruling of
2026-10-05. 31 of those describe runs that have already completed. Editing them would falsify
the experimental record; leaving them unmarked would let a future reader quote those results
without knowing the runner was missing a facility. So: the 31 keep their value AND are named in
`bench/directives/universal/archived_run_confounds.json`, and the 12 that had not yet run were
corrected, 2 of them, the physics exam, only on 2026-12-27.
"""
from __future__ import annotations

import glob
import json
import os
import runpy
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
REGISTER = REPO / "bench" / "directives" / "universal" / "archived_run_confounds.json"


def _flat(o, out=None, top=True):
    out = {} if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(k, str) and k.startswith("_"):
                continue
            if isinstance(v, (dict, list)):
                _flat(v, out, False)
            elif top or k not in out:
                out[k] = v
    elif isinstance(o, list):
        for v in o:
            _flat(v, out, False)
    return out


def _configs():
    return sorted(glob.glob(str(REPO / "bench/exp*_configs/*.json")))


def _has_archived_run(name: str) -> bool:
    # At the start of the folder's name: `exp50` also stands in `confer_exp50_draft_review_...`, a
    # review of its draft, so the 2 files of the physics exam counted as run and stayed "off".
    logs = {os.path.basename(p) for p in glob.glob(str(REPO / "bench/logs/*"))}
    return any(L.startswith(name.split("_")[0] + "_") for L in logs)


class TestTheConfoundIsRecorded:
    def test_the_register_exists_and_names_the_ruling(self):
        assert REGISTER.is_file(), "the archived-run confound register is missing"
        d = json.loads(REGISTER.read_text(encoding="utf-8"))
        blurb = " ".join(d.get("_what_this_is", []))
        assert "fake the record" in blurb, "the register must carry his words, not a paraphrase"
        assert d.get("confounds"), "a register with no entries records nothing"

    def test_every_archived_run_still_pinned_off_is_named_in_the_register(self):
        """The condition that makes this guard able to fail: an archived run carrying the
        confound but absent from the register is an unmarked confound."""
        d = json.loads(REGISTER.read_text(encoding="utf-8"))
        entry = next(c for c in d["confounds"] if c["id"] == "burst-mode-off-in-archived-runs")
        named = {x["config"] for x in entry["archived_configs_NOT_edited"]}
        unmarked = []
        for f in _configs():
            fl = _flat(json.loads(Path(f).read_text(encoding="utf-8")))
            if fl.get("burst_mode") != "off":
                continue
            name = fl.get("experiment_name") or os.path.basename(f).replace(".json", "")
            if _has_archived_run(name) and os.path.basename(f) not in named:
                unmarked.append(os.path.basename(f))
        assert not unmarked, f"archived runs carry the confound but are not marked: {unmarked}"

    def test_no_config_without_an_archived_run_still_carries_the_confound(self):
        """The correction half: anything that has NOT run must be fixed, not recorded."""
        stragglers = []
        for f in _configs():
            fl = _flat(json.loads(Path(f).read_text(encoding="utf-8")))
            if fl.get("burst_mode") != "off":
                continue
            name = fl.get("experiment_name") or os.path.basename(f).replace(".json", "")
            if not _has_archived_run(name):
                stragglers.append(os.path.basename(f))
        assert not stragglers, (
            f"these have not run and should have been corrected going forward: {stragglers}")

    def test_the_factorial_cells_were_corrected_and_burst_is_not_one_of_its_factors(self):
        """An earlier claim that these 5 were a design decision was WITHDRAWN on measurement.
        The factors are the 2 channels; burst was held constant at "off" across all 4 cells."""
        cells = sorted(glob.glob(str(REPO / "bench/exp52_configs/52_factorial_cell_*.json")))
        if not cells:
            pytest.skip("the exp52 factorial cells are not in this checkout")
        rows = [_flat(json.loads(Path(f).read_text(encoding="utf-8"))) for f in cells]
        varying = {k for k in set().union(*[set(r) for r in rows])
                   if len({str(r.get(k)) for r in rows}) > 1}
        assert "burst_mode" not in varying, (
            "burst_mode now VARIES across the factorial cells, so it has become a factor and "
            "correcting it would change the design -- this needs his ruling, not a patch")
        for r in rows:
            assert r.get("burst_mode") != "off", "a factorial cell is still pinned off"

    def test_every_run_whose_reviewers_folder_was_not_in_force_is_named(self):
        """The settings file names a folder for the reviewers, and until 2026-12-27 it did not reach the
        fresh process in which a paid run asks one. Each such run of the time before is named."""
        d = json.loads(REGISTER.read_text(encoding="utf-8"))
        entry = next(c for c in d["confounds"] if c["id"] == "the-reviewers-folder-was-not-in-force")
        own = {_flat(json.loads(Path(f).read_text(encoding="utf-8"))).get("experiment_name")
               for f in _configs() if '"panel_cwd": "/' in Path(f).read_text(encoding="utf-8")}
        ran = {p.name for p in (REPO / "bench/logs").glob("exp*_2026*")
               if p.name[:-17] in own and p.name[-16:] < "20261227"}
        assert ran <= set(entry["archived_runs"]) and len(entry["archived_runs"]) == 4


def _confirmed_without_a_test(entries: dict) -> list:
    return sorted(cid for cid, e in entries.items()
                  if e.get("status") == "CONFIRMED" and e.get("status_adjudicator") == "tool"
                  and e.get("falsifier_verdict") != "CONFIRMED")


class TestAFindingProvenOnlyByAVoteIsMarked:
    """`pf:271d3c78b6c2`: until 2026-12-26 the vote of 1 model was written down as a tool's
    proof. The 12 findings that stand so are named in the register and stay in their runs."""

    def test_the_archive_holds_none_that_is_not_named(self):
        d = json.loads(REGISTER.read_text(encoding="utf-8"))
        entry = next(c for c in d["confounds"] if c["id"] == "proven-by-one-vote")
        named = {run: sorted(x["finding"] for x in v)
                 for run, v in entry["findings_NOT_proven"].items()}
        assert sum(map(len, named.values())) == 12
        found = {}
        for state in sorted({p.resolve() for p in (REPO / "bench/logs").glob("*/runner_state.json")}):
            entries = json.loads(state.read_text(encoding="utf-8")).get("registry", {}).get("entries", {})
            if _confirmed_without_a_test(entries) and any("status_log" in e for e in entries.values()):
                found[state.parent.name] = _confirmed_without_a_test(entries)
        assert found == {run: v for run, v in named.items()
                         if (REPO / "bench/logs" / run / "runner_state.json").is_file()}

    def test_the_search_sees_such_a_finding(self):
        proven = {"status": "CONFIRMED", "status_adjudicator": "tool"}
        assert _confirmed_without_a_test({
            "C0001": {**proven, "falsifier_verdict": "CONFIRMED"},
            "C0002": {**proven, "falsifier_verdict": ""},
            "C0003": {"status": "CORROBORATED", "status_adjudicator": "runner"}}) == ["C0002"]


class TestAFindingProvenOnlyByAnEmptyTestIsMarked:
    """`pf:97547ecf3edd`: until 2026-12-26 a test that says yes whatever the file does was taken
    for proof. The 121 findings that stand on one are named, and stay in their runs."""

    def test_the_archive_holds_none_that_is_not_named(self):
        d = json.loads(REGISTER.read_text(encoding="utf-8"))
        named = next(c for c in d["confounds"]
                     if c["id"] == "proven-by-a-test-that-could-only-say-yes")["findings_NOT_proven"]
        assert (len(named), sum(map(len, named.values()))) == (14, 121)
        # The program that printed the list, asked again. It looks at each archived run once.
        g = runpy.run_path(str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"
                                      "/only_yes.py"))
        here = {f.parent.name for f, _, _ in g["registers"]()}
        found = {run: sorted(ids) for run, ids in g["standing"]()[1].items()}
        assert found == {run: ids for run, ids in named.items() if run in here}, (
            "a finding of the archive stands on a test that can only say yes and is not named "
            "in the register; only_yes.py --entry prints the list as it should be")


class TestWhatTheReaderLostIsMarked:
    """Until 2026-12-27 the reader of the reviewers' answers lost or changed part of them. Each
    run stands in the register with its counts. Seat `fable`, 2026-12-27: with 1 run taken out
    no test failed, and a run whose answers cannot be read again was not named at all."""

    ENTRY = "changed-or-lost-by-the-reader-of-the-answers"

    def _entry(self) -> dict:
        d = json.loads(REGISTER.read_text(encoding="utf-8"))
        return next(c for c in d["confounds"] if c["id"] == self.ENTRY)

    def test_the_counts_of_the_runs_add_up_to_those_it_states(self):
        entry = self._entry()
        total = dict.fromkeys(entry["kinds"], 0)
        for counts in entry["runs"].values():
            for kind, n in counts.items():
                total[kind] += n
        assert total == entry["in_all"]
        assert f"in {len(entry['runs'])} of the" in " ".join(entry["what"])

    def test_every_archived_run_with_findings_was_read_or_is_named(self):
        """The program that printed the entry, asked again for the folders it leaves out."""
        entry = self._entry()
        g = runpy.run_path(str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"
                                      "/registers.py"))
        read = {Path(p).parent.name for p in g["answers"]()}
        unread = {f.parent.name for f, _, _ in g["registers"]()} - read
        assert unread == {run for run in entry["runs_that_could_not_be_read_again"]
                          if (REPO / "bench/logs" / run).is_dir()}
        twins = {name: twin for name, twin in g["other_names"]().items() if twin in entry["runs"]}
        assert twins == {name: twin for name, twin in entry["the_same_run_under_another_name"].items()
                         if (REPO / "bench/logs" / name).is_dir()}
