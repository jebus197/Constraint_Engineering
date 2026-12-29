"""Findings that no reader of the answers had read until 28 December 2026, because they are not declared with the field FINDING_ID on a line of its own.

Asked of every stored answer: does a name with a severity stand in 1 of the forms below, and does the reader give a finding of that name? The published
reader (commit 13831b8f) lost 57, and so did the reader of commit 0798b448. Found on 27 December 2026 (ticket, anchor
`#head-lines-whose-name-is-not-seen`). The present reader reads them (../the_cells_2026-12-28/heads_read_again.py), so a finding that is printed
here now has been lost again.
Then the run's own watch on the reviewers is asked about each of these answers, as a run asks it: does anybody learn that something is missing?
At the end: how many answers give neither a finding nor a verdict and still write FIND, with neither a name nor a severity.
Run from the project folder; 4 processes, a few seconds. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import pathlib
import re

import verdicts_not_read
import what_the_reader_lost as reader

SEVERITY = r"\W*SEVERITY\W*[:=]?\W*(?:[A-Za-z]+\W+)?(?P<severity>\d?\.\d+|[01](?:\.0)?)\b"
BELOW = rf"\n(?:[ \t]*\n){{0,2}}{SEVERITY}"
FORMS = {
    "a heading that names it, as **FINDING DS_F001**": rf"(?im)^[^\w\n]*(?:NEW\s+)?(?:FINDING|DISCOVERY)[^\w\n]+(?P<name>[\w-]*\d)\b[^\n]*{BELOW}",
    "a heading of its name and title, as **F001: Watchdog Resource Leak**": rf"(?im)^[^\w\n]*(?P<name>[\w-]*F-?\d{{2,4}})\b[^\n]*{BELOW}",
    "its name and its severity on 1 line, as **F001 - SEVERITY: 0.95**": rf"(?im)^[^\w\n]*(?P<name>[\w-]*F-?\d{{2,4}})\b[^\w\n]+{SEVERITY}",
    "in brackets with its fields, as (FINDING_ID: R6_FH_001, SEVERITY: 0.88, ...)": rf"(?im)^\(FINDING_ID:\s*(?P<name>\w+),{SEVERITY}",
    "in brackets without them, as (F001, 0.88, 5, 0.60, ...)": r"(?im)^\((?P<name>\w*F\w*\d{3}),\s*(?P<severity>\d?\.\d+),\s*\d,\s*\d?\.\d+,",
    "another word for the field, as FIND_ID: F901": rf"(?im)^\W*FIND_ID\W*[:=]\W*(?P<name>\w+)[^\n]*{BELOW}",
    "a table, of which the name is read and not the severity": r"(?im)^\s*\|\W*FINDING_ID\W*\|\W*(?P<name>\w+)[^\n]*\n(?:[^\n]*\n)??\s*\|\W*SEVERITY\W*\|\W*(?P<severity>\d?\.\d+)",
}
# On the line of its name: a judgement on an older finding, or its withdrawal, and no finding of its own.
OLDER = re.compile(r"\b(?:EXTEND|CONFIRM|CHALLENGE|MERGE|REOPEN|DUPLICATE|C\d{4})\b|(?i:withdraw|near-duplicate)")


def plain(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def still(reply, found):
    """The findings of 1 reply that stand in 1 of the forms and are not among those a reader found: (form, name, severity)."""
    rows, names = {}, {plain(f.finding_id): f.severity for f in found}
    for form, pattern in FORMS.items():
        for m in re.finditer(pattern, reply):
            name, severity = plain(m["name"]), float(m["severity"])
            number = re.search(r"\d+$", name)
            had = [s for n, s in names.items() if n.endswith(name) or number and re.search(rf"F0*{int(number[0])}$", n)]
            line = reply[m.end("name"):reply.find("\n", m.end("name")) % (len(reply) + 1)]
            if not OLDER.search(line) and (not had or "table" in form and severity not in had):
                rows.setdefault(name, (form, m["name"], severity))
    return list(rows.values())


def noticed(run, seat, reply, found):
    """What the watch of a run says about this answer: None when nothing seems wrong to it."""
    with contextlib.redirect_stdout(io.StringIO()):
        verdicts = run._parse_verdicts(reply, seat, 0)
        run._itc_model_state.clear()
        return run._itc_detect(seat, 0, len(found), reply, set(), {f.finding_id for f in found},
                               raw_finding_markers=len(run._FINDING_DECL_RE.findall(reply)), verdict_count=len(verdicts))


def look(path):
    """1 answer: its path, how many the published reader does not read, those of the present one, whether it is 1 without names and severities, whether it
    comes from a stand-in, how many findings of it are read, whether the watch notices anything, and whether the whole reply was filed as 1 entry."""
    stored = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = stored.get("response"), stored.get("model_label") or stored.get("model") or "X"
    if not isinstance(reply, str) or not reply:
        return "", 0, [], False, False, 0, None, False
    bare = not re.search(r"(?i)\bseverity\b", reply) and bool(re.search(r"(?m)^\W*FIND(?:ING)?\b[^\n]{0,30}:", reply))
    if not bare and not still(reply, []):                                            # no form of these at all: no reader is asked
        return path, 0, [], False, False, 0, None, False
    old, new = (reader.quiet(r, seat, reply) for r in (reader.BEFORE, reader.NOW))
    read = sum(not f.finding_id.endswith("UNSTRUCTURED") for f in new)
    return (path, len(still(reply, old)), still(reply, new), bare and not read, seat.upper().endswith("-SIM"), read, noticed(RUN, seat, reply, new),
            read < len(new))


if __name__ == "__main__":
    RUN = verdicts_not_read.program(False).reference_runner_v3
    with multiprocessing.get_context("fork").Pool(4) as pool:
        rows = [r for r in pool.imap(look, [str(a) for a in reader.answers()], chunksize=24) if r[0]]
    lost = [(r[0], *row) for r in rows for row in r[2]]
    print(f"{len(lost)} findings in {len({r[0] for r in lost})} of {len(rows)} answers are read by no reader; by the published one alone {sum(r[1] for r in rows)} are not read")
    print(f"of paid models {sum(len(r[2]) for r in rows if not r[4])}, of their stand-ins {sum(len(r[2]) for r in rows if r[4])}; "
          f"in {sum(bool(r[2] and r[5]) for r in rows)} of these answers, with {sum(len(r[2]) for r in rows if r[5])} of them, other findings are read")
    unseen = [r for r in rows if r[2] and not r[6]]
    print(f"about {len(unseen)} of these answers, with {sum(len(r[2]) for r in unseen)} of the findings, the watch on the reviewers says nothing; "
          f"{sum(bool(r[2] and r[7]) for r in rows)} answers were filed whole as 1 entry at 0.3")
    for form, n in collections.Counter(r[1] for r in lost).most_common():
        print(f"   {n:>3}  {form}")
    for path in sorted({r[0] for r in lost}, key=lambda p: (re.findall(r"20\d{6}", p)[-1], p)):
        print(f"   {re.findall(r'20[0-9]{6}', path)[-1]}  {'/'.join(path.split('/')[-2:])}: {', '.join(f'{name} {severity}' for p, _, name, severity in lost if p == path)}")
    days = sorted(re.findall(r"20[0-9]{6}", r[0])[-1] for r in rows if r[3])
    print(f"answers without a severity that give no finding and write FIND: {len(days)}, {sum(d < '20260501' for d in days)} of them before May, the last of {days[-1]}")
