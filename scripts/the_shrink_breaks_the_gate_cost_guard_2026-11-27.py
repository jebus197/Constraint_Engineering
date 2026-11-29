#!/usr/bin/env python3
"""DOES B256'S SHRINK BREAK THE GUARD ON THE COMMIT BOARD'S OWN COST?

Entry B256 -- archive the settled entries -- proposes moving every settled entry
out of `experimental_notes/CDSFL_MASTER_TASK_LIST.md` into a dated archive, and
names its own remaining work as an audit of the 110 to 165 surfaces that resolve
paths into that list. This script answers that question for 1 of them, by
EXECUTION rather than by reading.

THE SURFACE. `bench/tests/test_precommit_gate_cost_2026-09-10.py` reads the
gate's declared cost from a machine-readable marker carried by ENTRY 1.1,
through a module-global `TASK_LIST`, and compares it to what the hook collects
today. Entry 1.1 is `state: DONE`, so it is inside the set B256 moves.

WHY A PROBE AND NOT A READING. The guard's own failure message asserts that a
missing marker means the declaration was DELETED and instructs the reader to
restore it. After a shrink that diagnosis is wrong and the instruction is
harmful, because re-adding a marker to the master would put the figure in 2
places -- the exact defect the guard's SIXTH CORRECTION of 2026-09-10 cured.
Only running it shows which message a future reader would actually get.

IT TOUCHES NO LIVE FILE. The shrink is simulated on an in-memory copy written to
a temporary directory, and the guard's module-global path is repointed at that
copy. The real master is read and never written.

HYPOTHESIS: removing entry 1.1's block from the master leaves 0 gate-cost
markers, so the guard raises and the commit board refuses.
FALSIFIED BY: a surviving marker elsewhere in the document, or the guard
returning a figure after the shrink.
"""
from __future__ import annotations
import importlib.util, pathlib, re, sys, tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

GUARD = REPO / "bench" / "tests" / "test_precommit_gate_cost_2026-09-10.py"
MASTER = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
ARCHIVES = sorted((REPO / "experimental_notes").glob(
    "CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"))
MARKER_RE = re.compile(r"<!--\s*gate-cost:\s*files=(\d+)\s+collected=(\d+)")


def _load_guard():
    spec = importlib.util.spec_from_file_location("gc_guard_probe", GUARD)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gc_guard_probe"] = mod
    spec.loader.exec_module(mod)
    return mod


def _drop_entry_block(ident: str):
    """Drop `ident`'s WHOLE block, using the project's own entry parser.

    ★ 2 EARLIER VERSIONS OF THIS FUNCTION WERE BOTH WRONG AND THEY DISAGREED,
    which is the only reason the defect in them was visible. One hand-rolled a
    boundary of title-plus-marker and dropped 2 lines, leaving the declaration
    intact because it sits 11 lines BELOW the marker, inside entry 1.1's body --
    so it reported the shrink harmless. The other scanned to the NEXT entry's
    marker and dropped 18 lines, over-dropping the following entry's title as
    well -- so it reported the shrink fatal, by accident.

    NEITHER USED THE PROJECT'S OWN DEFINITION OF AN ENTRY BLOCK, and one
    already exists: `scripts/render_the_task_list_as_one_line_each_2026-11-26.py`
    builds the settled archive from `starts = [e.line_no - 1 for e in entries]`
    and slices `lines[lo:hi]`. That IS the shrink, so it is what is simulated
    here. `do_not_re_derive_a_population_a_helper_defines`.

    Returns (shrunk_text, lines_dropped, bytes_dropped, entries_before,
    entries_after, neighbours_survived).
    """
    import importlib.util as _il
    spec = _il.spec_from_file_location("tlm_probe", REPO / "scripts" / "task_list_markers.py")
    tlm = _il.module_from_spec(spec)
    sys.modules["tlm_probe"] = tlm
    spec.loader.exec_module(tlm)

    before = tlm.parse_entries()
    idents = [e.ident for e in before]
    i = idents.index(ident)
    text = tlm.LIST.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines(keepends=True)
    starts = [e.line_no - 1 for e in before] + [len(lines)]
    lo, hi = starts[i], starts[i + 1]
    shrunk = "".join(lines[:lo] + lines[hi:])

    tmp = pathlib.Path(tempfile.mkdtemp()) / "shrunk.md"
    tmp.write_text(shrunk, encoding="utf-8")
    #: ★ THE SEAM IS THE PARAMETER, NOT THE GLOBAL, and the 3rd wrong version of
    #: this function reassigned `tlm.LIST` and re-called `parse_entries()` with
    #: no argument. `def parse_entries(path: Path = LIST)` binds its default AT
    #: DEFINITION TIME, so the reassignment did nothing, the probe re-parsed the
    #: REAL master and the validation below reported 0 entries removed. Caught
    #: by that validation and not by reading.
    after = tlm.parse_entries(tmp)
    after_idents = [e.ident for e in after]
    neighbours = [idents[i - 1]] if i else []
    neighbours += [idents[i + 1]] if i + 1 < len(idents) else []
    survived = all(nb in after_idents for nb in neighbours)

    #: KNOWN-ANSWER VALIDATION, so a wrong boundary cannot reach the verdict a
    #: third time: exactly 1 entry must disappear, it must be the named one, and
    #: both its neighbours must survive.
    assert len(after) == len(before) - 1, (
        f"the drop removed {len(before) - len(after)} entries, not 1 -- the "
        f"boundary is wrong, not the subject")
    assert ident not in after_idents, f"{ident} survived its own removal"
    assert survived, f"the drop took a neighbour too: {neighbours}"

    return (shrunk, hi - lo, len(text) - len(shrunk),
            len(before), len(after), neighbours)


def main() -> int:
    print("DOES B256'S SHRINK BREAK THE GUARD ON THE BOARD'S OWN COST?")
    print()
    mod = _load_guard()
    master = MASTER.read_text(encoding="utf-8")

    print("BASELINE, against the real master")
    print(f"  declared (files, collected)        : {mod._declared_gate_cost()}")
    st = re.search(r"<!--\s*task:\s*1\.1\s*\|\s*state:\s*(\w+)", master)
    state = st.group(1) if st else "NOT FOUND"
    print(f"  entry 1.1 state                    : {state}")
    print(f"  entry 1.1 is in the move set       : {state in ('DONE',)}")
    print(f"  markers in the master              : {len(MARKER_RE.findall(master))}")
    for a in ARCHIVES:
        n = len(MARKER_RE.findall(a.read_text(encoding='utf-8', errors='replace')))
        f_c = MARKER_RE.search(a.read_text(encoding='utf-8', errors='replace'))
        print(f"  markers in {a.name[-13:-3]} archive        : {n}"
              f"{'  ' + str(f_c.groups()) if f_c else ''}")
    print()

    shrunk, n_lines, n_bytes, n_before, n_after, nbs = _drop_entry_block("1.1")
    print("THE SIMULATED SHRINK, boundaries from the project's own parser")
    print(f"  entry 1.1 block dropped            : {n_lines} lines, {n_bytes:,} bytes")
    print(f"  entries {n_before} -> {n_after}, neighbours {nbs} survived : "
          f"{n_before - n_after == 1}")
    print(f"  markers left in the master         : {len(MARKER_RE.findall(shrunk))}")

    tmp = pathlib.Path(tempfile.mkdtemp()) / "shrunk.md"
    tmp.write_text(shrunk, encoding="utf-8")
    mod.TASK_LIST = tmp
    broke, msg = False, ""
    try:
        got = mod._declared_gate_cost()
        print(f"  the guard still returns            : {got}")
    except AssertionError as e:
        broke, msg = True, str(e).replace("\n", " ")
    print(f"  real master untouched              : "
          f"{MASTER.read_text(encoding='utf-8') == master}")
    print()

    print("VERDICT")
    if broke:
        print("  THE HYPOTHESIS HOLDS: the guard raises after the shrink, so B256")
        print("  cannot be executed until it is repointed.")
        print(f"  the message a future reader gets   : {msg[:150]}")
        print("  AND THAT MESSAGE IS WRONG AFTER A SHRINK: it reports the marker")
        print("  DELETED and says to restore it, when the entry MOVED. Following it")
        print("  would put the figure in 2 places, the defect the guard's own 6th")
        print("  correction cured.")
        return 0
    print("  FALSIFIED: the guard survives the shrink.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
