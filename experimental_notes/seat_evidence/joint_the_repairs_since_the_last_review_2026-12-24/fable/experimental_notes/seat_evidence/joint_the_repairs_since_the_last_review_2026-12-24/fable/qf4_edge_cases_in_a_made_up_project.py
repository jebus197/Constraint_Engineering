# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b2e588714de4a5c982ea8f1c8c7ddd7dc4099e3ea201c781e1dc4b9edc342d9d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF4. THE CLOSE TOOL ON MADE-UP PROJECTS: WHAT IT LOSES, HALF-APPLIES OR WRITES UNTRUE.

Every case builds a small project of its own in a temporary folder (a task list, an
authored-detail file, a ticket store), lets the tool WRITE, and reads the 3 files back.
Exit 1 and the word FALSIFIED if any case shows a loss, a half-applied close or an untrue
record; exit 0 if none does.

    python3 -B qf4_edge_cases_in_a_made_up_project.py [path of a close tool to try]
"""
import contextlib
import io
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

EV = "bench/tests/test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py"


def _child(tool, tmp, limit, ident):
    """Close `ident` with a ceiling on the size of any file this process writes."""
    import resource
    import bench.ticket_store as store
    tmp = pathlib.Path(tmp)
    C = Q.load_closer(pathlib.Path(tool))
    C.LIST, C.DETAIL = tmp / "CDSFL_MASTER_TASK_LIST.md", tmp / "morning_report_decisions.json"
    store.STORE = tmp / "tickets.jsonl"
    resource.setrlimit(resource.RLIMIT_FSIZE,
                       (int(limit), resource.getrlimit(resource.RLIMIT_FSIZE)[1]))
    rec = C.close_entry(ident, evidence=EV, resolution="r", verification="v", dry_run=False)
    print(json.dumps({"refused": rec["refused"]}))


if len(sys.argv) > 1 and sys.argv[1] == "--child":
    _child(*sys.argv[2:6])
    raise SystemExit(0)

TOOL = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Q.CLOSER
import task_list_markers as tlm


def ent(ident, title="WORK", fields="state: OPEN | status: TESTED", body=""):
    return f"**{ident}. {title}** The text of {ident}. {body}\n<!-- task: {ident} | {fields} -->\n"


def project(list_text=None, detail=None, refs=("B9001",), list_bytes=None):
    if detail is None:
        detail = {"_archived_authored_detail": {"task:B1": {"title": "an earlier one"}}}
        detail.update({f"task:{r}": {"title": f"text of {r}", "why": f"his words on {r}"}
                       for r in refs})
    P = Q.Project(list_text=list_text, detail=detail, copy_tickets=False,
                  closer_script=TOOL, list_bytes=list_bytes)
    st = P.store()
    P.tids = {r: st.propose(kind="pf", title=f"made up {r}", verbatim=f"a made-up fault, {r}",
                            source="test", task_ref=r)[0].tid for r in refs}
    return P


def snap(P):
    st = P.store()
    return {"list": P.list.read_bytes(), "detail": P.detail.read_bytes(),
            "tickets": {tid: st.get(tid).status for tid in P.tids.values()}}


def surfaces(P, ident):
    """(marker DONE, own ticket CLOSED, text in the archive part) -- all 3 or none."""
    e = {x.ident: x for x in tlm.parse_entries(P.list)}[ident]
    try:
        d = json.loads(P.detail.read_text(encoding="utf-8"))
        moved = f"task:{ident}" in d.get("_archived_authored_detail", {}) and f"task:{ident}" not in d
    except Exception:                                          # noqa: BLE001
        moved = None
    return (e.state == "DONE", P.store().get(P.tids[ident]).status == "CLOSED", moved)


def run_cli(P, *args):
    keep, sys.argv = sys.argv, ["close_an_entry", *args]
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            return f"exit {P.C.main()}", out.getvalue()
    except BaseException as exc:                               # noqa: BLE001
        return f"{type(exc).__name__}: {str(exc)[:60]}", out.getvalue()
    finally:
        sys.argv = keep


CASES = []


def case(fn):
    CASES.append(fn)
    return fn


@case
def blank_verification_the_command_lines_own_default():
    P = project(ent("B9001"))
    try:
        how, _ = run_cli(P, "--entry", "B9001", "--evidence", EV, "--resolution", "built", "--apply")
        s = surfaces(P, "B9001")
        again, _ = run_cli(P, "--entry", "B9001", "--evidence", EV, "--resolution", "built",
                           "--verification", "v", "--apply")
        return len(set(s)) != 1, (f"ended `{how}`; marker DONE {s[0]}, ticket CLOSED {s[1]}, text "
                                  f"archived {s[2]}; the same close WITH a verification then: `{again}`")
    finally:
        P.done()


@case
def blank_evidence_the_command_lines_own_default():
    was = "bench/tests/test_ticket_harvest_2026-10-17.py"
    P = project(ent("B9001", fields=f"state: OPEN | status: TESTED | evidence: {was}"))
    try:
        rec = P.close("B9001", evidence="")
        e = tlm.parse_entries(P.list)[0]
        obj = tlm.evidence_objections("B9001", e.evidence) if e.state == "DONE" else []
        return bool(obj), (f"refused: {rec['refused'] and rec['refused'][:60]!r}; state {e.state}, "
                           f"evidence now {list(e.evidence)}; the DONE-evidence rule objects: {obj}")
    finally:
        P.done()


@case
def evidence_that_is_a_program_and_not_a_test():
    P = project(ent("B9001"))
    try:
        rec = P.close("B9001", evidence="scripts/close_an_entry_2026-11-02.py")
        e = tlm.parse_entries(P.list)[0]
        obj = tlm.evidence_objections("B9001", e.evidence) if e.state == "DONE" else []
        return bool(obj), (f"refused: {rec['refused'] and rec['refused'][:60]!r}; state {e.state}; "
                           f"the DONE-evidence rule objects: {[o[:70] for o in obj]}")
    finally:
        P.done()


@case
def a_marker_quoted_at_the_start_of_a_line_above_the_real_one():
    quoting = ("**B9002. ANOTHER ENTRY** It shows the other one's marker in a block:\n"
               "<!-- task: B9002 | state: OPEN | status: PROPOSED -->\n```text\n"
               "<!-- task: B9001 | state: OPEN | status: TESTED -->\n```\n\n")
    P = project(quoting + ent("B9001"), refs=("B9001", "B9002"))
    try:
        rec = P.close("B9001")
        now = P.list.read_text(encoding="utf-8")
        s = surfaces(P, "B9001")
        return (not now.startswith(quoting)) or len(set(s)) != 1, (
            f"refused: {rec['refused'] and rec['refused'][:50]!r}; the quoting entry's text is as it "
            f"was: {now.startswith(quoting)}; B9001 marker DONE {s[0]}, ticket CLOSED {s[1]}, "
            f"text archived {s[2]}")
    finally:
        P.done()


@case
def a_marker_quoted_in_the_middle_of_a_line_above_the_real_one():
    quoting = ("**B9002. ANOTHER ENTRY** It carries `<!-- task: B9001 | state: OPEN | status: "
               "TESTED -->` in its text.\n<!-- task: B9002 | state: OPEN | status: PROPOSED -->\n\n")
    P = project(quoting + ent("B9001"), refs=("B9001", "B9002"))
    try:
        P.close("B9001")
        s = surfaces(P, "B9001")
        ok = P.list.read_text(encoding="utf-8").startswith(quoting) and s == (True, True, True)
        return not ok, f"quoting entry as it was and B9001 closed on all 3: {ok}"
    finally:
        P.done()


@case
def an_earlier_archived_copy_that_says_more_than_the_live_one():
    words = "EARLIER WORDS OF HIS, ARCHIVED WHEN IT FIRST CLOSED"
    P = project(ent("B9001"), detail={
        "_archived_authored_detail": {"task:B9001": {"title": "t", "what_he_said": words}},
        "task:B9001": {"title": "t", "why": "restored to the live set"}})
    try:
        rec = P.close("B9001")
        kept = words in P.detail.read_text(encoding="utf-8")
        s = surfaces(P, "B9001")
        return (not kept) or len(set(x for x in s if x is not None)) != 1 and not rec["refused"], (
            f"refused: {rec['refused'] and rec['refused'][:70]!r}; his earlier words still in the "
            f"file: {kept}; marker DONE {s[0]}")
    finally:
        P.done()


@case
def an_earlier_archived_copy_that_says_less_is_written_over_and_nothing_is_lost():
    P = project(ent("B9001"), detail={
        "_archived_authored_detail": {"task:B9001": {"title": "t"}},
        "task:B9001": {"title": "t", "why": "restored to the live set"}})
    try:
        rec = P.close("B9001")
        d = json.loads(P.detail.read_text(encoding="utf-8"))
        ok = (not rec["refused"]) and d == {"_archived_authored_detail": {
            "task:B9001": {"title": "t", "why": "restored to the live set"}}}
        return not ok, f"closed and the fuller copy is the archived one: {ok}"
    finally:
        P.done()


def _cut_short(which):
    filler = "his text, a sentence that must still be there afterwards. " * 3000
    if which == "list":
        P = project(ent("B9001") + "\n" + ent("B9000", body=filler), refs=("B9001", "B9000"))
    else:
        P = project(ent("B9001"), detail={
            "_archived_authored_detail": {"task:B1": {"title": "an earlier one"}},
            "task:B9000": {"title": "another", "why": filler},
            "task:B9001": {f"field_{i}": f"his words {i}" for i in range(12)}})
    try:
        target = P.list if which == "list" else P.detail
        old = target.read_bytes()
        r = subprocess.run([sys.executable, "-B", __file__, "--child", str(TOOL), str(P.tmp),
                            str(len(old) + 10), "B9001"], capture_output=True, text=True, timeout=120)
        now = target.read_bytes()
        tail = (r.stderr.strip().splitlines() or r.stdout.strip().splitlines() or ["(nothing)"])[-1]
        return _is_cut(which, now), (
            f"the {which} file: {len(old)} bytes before, {len(now)} after a write that could not "
            f"finish (ceiling {len(old) + 10}); whole and readable afterwards: {not _is_cut(which, now)}; "
            f"child exit {r.returncode}: {tail[:90]}")
    finally:
        P.done()


def _is_cut(which, now: bytes) -> bool:
    if which == "list":
        return not now.rstrip().endswith(b"-->")
    try:
        json.loads(now.decode("utf-8"))
        return False
    except Exception:                                          # noqa: BLE001
        return True


@case
def the_list_write_cannot_finish():
    return _cut_short("list")


@case
def the_detail_write_cannot_finish():
    return _cut_short("detail")


@case
def the_detail_file_cannot_be_read():
    P = project(ent("B9001"))
    try:
        P.detail.write_text('{"task:B9001": ', encoding="utf-8")
        rec = P.close("B9001")
        s = surfaces(P, "B9001")
        return s[0] or s[1], (f"refused: {rec['refused'] and rec['refused'][:75]!r}; marker DONE "
                              f"{s[0]}, ticket CLOSED {s[1]}")
    finally:
        P.done()


@case
def identifiers_that_begin_alike():
    refs = ("B190", "B19", "22b", "22")
    P = project("\n".join(ent(r) for r in refs), refs=refs)
    try:
        b = P.list.read_text(encoding="utf-8").split("\n")
        P.close("B19"); P.close("22")
        a = P.list.read_text(encoding="utf-8").split("\n")
        changed = [x for x, y in zip(b, a) if x != y]
        st = {r: surfaces(P, r) for r in refs}
        ok = (len(a) == len(b) and changed == ["<!-- task: B19 | state: OPEN | status: TESTED -->",
                                               "<!-- task: 22 | state: OPEN | status: TESTED -->"]
              and st["B19"] == st["22"] == (True, True, True)
              and st["B190"] == st["22b"] == (False, False, False))
        return not ok, f"only B19 and 22 changed, on all 3; B190 and 22b untouched: {ok}"
    finally:
        P.done()


@case
def the_last_entry_of_a_file_with_no_final_newline():
    raw = (ent("B9002") + "\n" + ent("B9001")).rstrip("\n").encode("utf-8")
    P = project(list_bytes=raw, refs=("B9001", "B9002"))
    try:
        P.close("B9001")
        now = P.list.read_bytes()
        cut = raw.rfind(b"<!-- task: B9001")
        ok = now[:cut] == raw[:cut] and not now.endswith(b"\n") and surfaces(P, "B9001") == (True,) * 3
        return not ok, f"everything above the marker byte-identical, still no final newline, closed on all 3: {ok}"
    finally:
        P.done()


@case
def a_list_with_windows_line_endings():
    raw = (ent("B9002") + "\n" + ent("B9001")).replace("\n", "\r\n").encode("utf-8")
    P = project(list_bytes=raw, refs=("B9001", "B9002"))
    try:
        P.close("B9001")
        now = P.list.read_bytes()
        cut = raw.rfind(b"<!-- task: B9001")
        return now[:cut] != raw[:cut], (f"bytes above the marker as they were: {now[:cut] == raw[:cut]}; "
                                        f"CR bytes {raw.count(bytes([13]))} -> {now.count(bytes([13]))}")
    finally:
        P.done()


@case
def the_same_entry_twice_and_2_adjacent_entries_in_1_go():
    refs = ("B9001", "B9002", "B9003")
    P = project("".join(ent(r) for r in refs), refs=refs)   # no blank line between them
    try:
        r1, r2 = P.close("B9001"), P.close("B9002")
        mid = snap(P)
        r3 = P.close("B9001")
        ok = (not r1["refused"] and not r2["refused"] and "already DONE" in (r3["refused"] or "")
              and snap(P) == mid and surfaces(P, "B9001") == surfaces(P, "B9002") == (True,) * 3
              and surfaces(P, "B9003") == (False,) * 3)
        return not ok, f"both closed on all 3, the 3rd untouched, the repeat refused and wrote nothing: {ok}"
    finally:
        P.done()


@case
def a_question_tied_to_the_entry_and_not_ruled():
    P = project(ent("B9001"))
    try:
        st = P.store()
        q = st.propose(kind="qs", title="is this the right trade?", source="test",
                       verbatim="a made-up question for him: is this the right trade?")[0]
        st._note_alias(q, "B9001", ())
        tied = q.tid in {t.tid for t in P.store().by_task_ref("B9001")}
        rec = P.close("B9001", resolution="built and tested")
        t = P.store().get(q.tid)
        return tied and t.status == "CLOSED", (
            f"tied to the entry: {tied}; after the close the question is {t.status} with resolution "
            f"{t.resolution!r}; named in the record as left open: {rec.get('questions_left_open')}")
    finally:
        P.done()


@case
def an_entry_he_withdrew():
    P = project(ent("B9001", fields="state: WITHDRAWN | status: PROPOSED"))
    try:
        rec = P.close("B9001")
        e = tlm.parse_entries(P.list)[0]
        return False, (f"OBSERVED, not counted: a WITHDRAWN entry named to the tool becomes "
                       f"{e.state}/{e.status}; refused: {rec['refused']!r}")
    finally:
        P.done()


before = Q.real_digests()
print(f"close tool under test: {TOOL.relative_to(Q.REPO) if Q.REPO in TOOL.parents else TOOL}")
shown = 0
for fn in CASES:
    try:
        bad, line = fn()
    except Exception as exc:                                   # noqa: BLE001
        bad, line = True, f"THE CASE ITSELF RAISED {type(exc).__name__}: {exc}"
    shown += bool(bad)
    print(f"  [{'DEFECT ' if bad else 'holds  '}] {fn.__name__}\n             {line}")
Q.guard(before)
print(f"cases that show a loss, a half-applied close or an untrue record: {shown} of {len(CASES)}")
if shown:
    print("FALSIFIED")
    raise SystemExit(1)
print("NOT FALSIFIED")
