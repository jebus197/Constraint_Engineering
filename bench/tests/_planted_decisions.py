"""3 made-up decisions and a made-up task list, so that no test has to hope for work.

WHY, 2026-12-23. The queue of decisions he owes falls each time he answers, and on this
day it reached 0, which is what everyone wants. More than 20 tests on the commit board
went red for it. Each looked in the live queue for an example to work on, and they had
been repaired for that before, on 9, 10 and 22 November and on 11 and 12 December, by
finding another live example or by lowering a floor.

So the example is planted. A test gets these AS WELL AS the live rows: what it shows
about the instrument it shows on these, every time, and each live decision is still
checked, however many there are. The rows are made by the builder's own `rows_from`, so
their shape cannot drift from a real one.

THE LIST, 2026-12-24. The task list is meant to be finished 1 day, and then nothing in it
is open, ruled on, put off or waiting. In a copy of the project where that day had come, 25
tests on the commit board went red, each for want of 1 such entry to show that it can see.
They now run on both lists (`either_list`). On the real one they check every entry there is,
as before, and on the made-up one there is always something to see.
"""
from __future__ import annotations

import pathlib
import shutil
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]

_ARGUMENT = ("This sentence stands in for the argument of a real decision, which runs "
             "to several thousand characters. ") * 30

#: 1 ruled on another question, 1 where 2 options claim to be the recommendation, and
#: 1 whose recommendation is longer than the 150 characters the index cuts at.
DETAIL = {
    "B9001": {"spoken_heading": "WHETHER THE PLANTED DOOR STAYS SHUT",
              "ruled": "2026-11-08", "still_owed": "the second half of the question",
              "options": ["**Keep it shut.** This is the recommendation.",
                          "**Open it.** It adds a path that nobody asked for."],
              "recommendation_standards": "Simplest sufficient: nothing is built."},
    "B9002": {"spoken_heading": "HOW BOTH HALVES OF THE PLANTED DOOR ARE PAINTED",
              "still_owed": "the colour of each half",
              "options": ["**Paint the left half now.** This is the recommendation "
                          "for that half.",
                          "**Paint the right half later.** This is the recommendation "
                          "for the other half."],
              "recommendation_standards": "Additive: neither half is taken away."},
    "B9003": {"spoken_heading": "WHO HOLDS THE KEY TO THE PLANTED DOOR",
              "responded": "2026-11-08", "still_owed": "the name of the holder",
              "options": ["**Give the key to whoever opens the building in the morning, "
                          "because that person is there before anybody else can need it "
                          "and is the last to leave on every day but the first of the "
                          "month.** This is the recommendation.",
                          "**Keep 2 keys.** It costs a second key."],
              "recommendation_standards": "Composability, measured: 1 key did as well."},
}
for _i, _d in DETAIL.items():
    _d.update(ident=_i, title=f"{_i}. A planted decision", what=_ARGUMENT,
              why=_ARGUMENT, evidence_line="Planted, so it has no producer.")


def planted_rows(gen, mrb) -> list[dict]:
    """The 3 as rows of the decisions file, each with a ticket hash of its own."""
    rows = gen.rows_from(mrb, [(i, d["spoken_heading"]) for i, d in DETAIL.items()],
                         DETAIL, {})
    for n, r in enumerate(rows, 1):
        r.update(tid=f"{n:012x}", tid_ref=f"pf:{n:012x}")
    return rows


def with_planted(gen):
    """`gen.collect()`, and the 3 planted rows after whatever he owes today."""
    mrb, rows = gen.collect()
    return mrb, rows + planted_rows(gen, mrb)


def in_the_report() -> list[dict]:
    """The same 3 as the morning report's own renderers take them."""
    return [{"key": f"task:{i}", "state": "OPEN", "status": "PROPOSED",
             "where": "planted", **d} for i, d in DETAIL.items()]


#: code, state, status, what else its marker says, title, text. The first 3 are the made-up
#: decisions above.
ENTRIES = (
    ("B9001", "OPEN", "PROPOSED", " | ruled: 2026-11-08", DETAIL["B9001"]["spoken_heading"],
     "HE RULED on 2026-11-08 that it does. Asked on 2026-11-20, the second half NEEDS "
     "YOUR RULING."),
    ("B9002", "OPEN", "PROPOSED", "", DETAIL["B9002"]["spoken_heading"],
     "The colour NEEDS YOUR RULING."),
    ("B9003", "OPEN", "PROPOSED", " | responded: 2026-11-08", DETAIL["B9003"]["spoken_heading"],
     "The name of the holder NEEDS YOUR RULING."),
    ("B9004", "OPEN", "BUILT", "", "THE SHED BEHIND THE PLANTED DOOR",
     "It stands, and nobody has to be asked."),
    ("B9005", "OPEN", "PROPOSED", " | ruled: 2026-11-08", "THE PATH TO THE PLANTED DOOR",
     "HE RULED that it is to be laid."),
    ("B9006", "DEFERRED", "PROPOSED", " | ruled: 2026-11-08", "THE GARDEN BEHIND THE SHED",
     "He put it off. Added 2026-11-20, what grows there NEEDS YOUR RULING."),
    ("B9007", "DONE", "COMMITTED", " | evidence: bench/tests/_planted_decisions.py",
     "THE STONES UNDER THE SHED", "They lie."),
)

#: What a finished list holds as well: the entry all the others lead to, by the real one's
#: code, since programs look it up. Its text names nothing, so nothing is on the way to it.
GOAL = ("B20", "THE JOURNEY THROUGH THE PLANTED DOOR", "It was made.")


def task_list(folder: pathlib.Path, finished: bool = False) -> pathlib.Path:
    """The made-up list as a file, where a project in `folder` would keep its own."""
    path = folder / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [(c, "DONE", "COMMITTED", ENTRIES[-1][3], title, text) for c, title, text in
            [(e[0], *e[4:]) for e in ENTRIES] + [GOAL]] if finished else ENTRIES
    path.write_text("# A made-up task list\n\n" + "\n".join(
        f"**{c}. {title}.** Added 2026-11-08. {text}\n"
        f"<!-- task: {c} | state: {state} | status: {status}{more} -->\n"
        for c, state, status, more, title, text in rows), encoding="utf-8")
    return path


class TheList:
    """The task list a test reads: the real one, or the made-up one."""

    def __init__(self, path: pathlib.Path, made_up: bool, monkeypatch):
        self.path, self.made_up, self._mp = path, made_up, monkeypatch

    def read_by(self, *programs) -> "TheList":
        """These programs were loaded before, and read this list from now on."""
        for p in programs:
            self._mp.setattr(p, "TASKLIST", self.path)
        return self

    def finish(self) -> None:
        """Every entry of the made-up list is closed, and nothing is left to do."""
        assert self.made_up
        task_list(self.path.parents[1], finished=True)

    def must_show(self, found, what: str) -> None:
        """The real list may hold no such entry, which is what finishing it means."""
        if not found:
            assert not self.made_up, f"the made-up list holds {what}, and none was seen"
            pytest.skip(f"the real list holds no {what} now; the made-up one does")

    def project(self, folder: pathlib.Path) -> pathlib.Path:
        """A project with this list, for a hook, which looks for its list where it stands."""
        if not self.made_up:
            return REPO
        (folder / "scripts").mkdir(exist_ok=True)
        shutil.copy2(REPO / "scripts" / "task_list_markers.py", folder / "scripts")
        task_list(folder)
        return folder


def _the_list(made_up: bool, folder: pathlib.Path, monkeypatch) -> TheList:
    sys.path.insert(0, str(REPO / "scripts"))
    import task_list_markers as tlm                           # noqa: PLC0415
    if not made_up:
        return TheList(tlm.LIST, False, monkeypatch)
    path, parse = task_list(folder), tlm.parse_entries
    monkeypatch.setenv("CDSFL_TASK_LIST", str(path))
    #: put back afterwards: a program that loads its own copy leaves it under this name, and
    #: every later test would go on reading the made-up list.
    monkeypatch.setitem(sys.modules, "task_list_markers", tlm)
    monkeypatch.setattr(tlm, "LIST", path)
    monkeypatch.setattr(tlm, "parse_entries", lambda where=path: parse(where))
    return TheList(path, True, monkeypatch)


@pytest.fixture(params=["the real list", "a made-up list"])
def either_list(request, tmp_path, monkeypatch) -> TheList:
    """The test runs twice. A program it starts or loads from here on reads the same list."""
    return _the_list(request.param == "a made-up list", tmp_path, monkeypatch)


@pytest.fixture
def made_up_list(tmp_path, monkeypatch) -> TheList:
    """The made-up list alone, for what the real one would only repeat."""
    return _the_list(True, tmp_path, monkeypatch)
