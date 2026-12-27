"""Verdicts of the reviewers that were never read, and what followed from it (found on 26 December 2026 in the replay of the orchestrator run).

A reviewer judges an earlier finding with CONFIRM, CHALLENGE, EXTEND, MERGE or REOPEN and the registry's number, as a line of its own or between field marks.
4 questions, each over the archive with every run counted once:
  1. Which verdicts did the published reader pass over that the present one reads, and is any lost?
  2. Who refuted the findings that stand as REFUTED: a test, or models' words?
  3. How often did the list for a person call a seat unfit, and how often would it now? The answers of each run since September are played through the watch.
  4. Which findings since September do the newly read objections reach, and could they hold a run open for long?
The published reader is taken from the commit below. Run from the project folder; 4 processes, about 1 minute. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.gettempdir())
PUBLISHED = "13831b8f"
NAMES = ("field_envelope", "runner_core", "reference_runner_v3")


def program(published):
    """The run program with its 2 readers, as published or as it stands."""
    for name in NAMES:
        path = ROOT / f"bench/{name}.py"
        text = subprocess.run(["git", "--no-optional-locks", "show", f"{PUBLISHED}:bench/{name}.py"], cwd=ROOT, check=True, capture_output=True,
                              text=True).stdout if published else path.read_text()
        m = types.ModuleType(name)
        m.__file__ = str(path)
        sys.modules[name] = m
        exec(compile(text, m.__file__, "exec"), m.__dict__)
    return types.SimpleNamespace(**{name: sys.modules[name] for name in NAMES})


def day_of(path):
    found = re.search(r"20\d{6}", path.name) or re.search(r"20\d{6}", path.parent.name)
    return "since September" if found and found[0] >= "20260901" else "before September"


def read_twice(path):
    """1 answer: what each reader takes, and the verdict fields between marks."""
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply = d.get("response")
    if not isinstance(reply, str):
        return None
    b, n = ({(w, c): said for w, c, said in m.reference_runner_v3._parse_verdicts(reply, "X", 0)} for m in (BEFORE, NOW))
    marks = []                              # each verdict field: its word, and whether the reply's verdicts held it before and hold it now
    for owner, f in NOW.field_envelope.fields_by_owner(reply).items():
        word = re.match(r"\W*([A-Z]+)\b(?!-)", f.get("VERDICT", "").upper())
        if word and word[1] in NOW.field_envelope.VERDICT_KEYWORDS:
            held = {(w, c) for w, c, _ in NOW.field_envelope.verdicts_from_fields({owner: f})}
            marks.append((bool(held & b.keys()), bool(held), word[1]))
    text_of_json = re.findall(rf'"\s*(?:{"|".join(NOW.field_envelope.VERDICT_KEYWORDS)})\s+C\d{{4,}}', reply)
    return day_of(pathlib.Path(path)), b, n, marks, (re.search(r"20\d{4}", pathlib.Path(path).name) or [""])[0], len(text_of_json)


def played(job):
    """1 run and 1 program: the rows the watch puts on the list for a person, and the rounds in which each finding is objected to."""
    folder, published = job
    m, texts = (BEFORE if published else NOW), collections.defaultdict(dict)
    r3 = m.reference_runner_v3
    r3._itc_model_state.clear()
    r3._itc_hil_flags.clear()
    for f in sorted(pathlib.Path(folder).glob("r*_*.json")):
        name = re.fullmatch(r"r(\d+)_(.+)_\d{8}T\d{6}Z?\.json", f.name)
        d = json.loads(f.read_text()) if name else {}
        if isinstance(d.get("response"), str):
            texts[int(name[1])][d.get("model_label") or name[2]] = d["response"]
    ids, failed, objected = {}, 0, collections.defaultdict(set)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        for n in sorted(texts):
            for seat, text in texts[n].items():
                found = m.runner_core.parse_findings(seat, n, text)
                ids[seat, n] = {x.finding_id for x in found}
                verdicts = r3._parse_verdicts(text, seat, n)
                for word, number, _ in verdicts:
                    if word == "CHALLENGE":
                        objected[number].add(n)
                what = r3._itc_detect(seat, n, len(found), text, ids.get((seat, n - 1), set()), ids[seat, n],
                                      raw_finding_markers=len(r3._FINDING_DECL_RE.findall(text)), verdict_count=len(verdicts))
                if what in (r3.ITC_TRANSIENT_FAILURE, r3.ITC_CAPABILITY_MISMATCH):
                    failed += 1
                    r3._itc_adapt(seat, what, n)
    return published, failed, len(r3._itc_hil_flags), folder, dict(objected)


if __name__ == "__main__":
    BEFORE, NOW = program(True), program(False)
    runs = [(p, r, e) for p, r, e in registers()]
    recent = [str(p.parent) for p, _, _ in runs if day_of(p).startswith("since")]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        rows = [r for r in pool.imap_unordered(read_twice, answers(), chunksize=32) if r]
        watch = pool.map(played, [(f, w) for f in recent for w in (True, False)], chunksize=1)

    print(f"1. {len(rows)} stored answers")
    for when in ("before September", "since September"):
        mine = [r for r in rows if r[0] == when]
        new = collections.Counter(w for _, b, n, *_ in mine for w, c in n.keys() - b.keys())
        print(f"   {when}: read before {sum(len(r[1]) for r in mine)}, now {sum(len(r[2]) for r in mine)}, lost {sum(len(r[1].keys() - r[2].keys()) for r in mine)};",
              f"new {sum(new.values())}:", dict(new.most_common()))
        marks = collections.Counter(x[:2] for r in mine for x in r[3])
        unread = collections.Counter(w for r in mine for b, n, w in r[3] if not b)
        if marks:
            print(f"      between field marks {sum(marks.values())}: not read before {marks[False, True] + marks[False, False]} {dict(unread.most_common())}, now {marks[True, False] + marks[False, False]}")

    held = collections.Counter()
    for r in rows:
        held[r[4]] += r[5]
    print("   behind a quotation mark, so in an answer written as JSON or in code (July: the reviewed file speaks of such lines), not read:", {k: v for k, v in sorted(held.items()) if v}, "by month")

    refuted = [(p.parent.name, e) for p, _, es in runs for e in (es.values() if isinstance(es, dict) else es) if e.get("status") == "REFUTED"]
    how = collections.Counter("a model's words after the last round" if e.get("withdrawn_by_sweep") else "its own test" if e.get("falsifier_verdict") == "REFUTED"
                              else "models' objections alone" for _, e in refuted)
    print(f"2. {len(refuted)} findings stand as REFUTED in {len(runs)} runs:", dict(how.most_common()))
    words = [(run, e, e["withdrawn_by_sweep"]) for run, e in refuted if e.get("withdrawn_by_sweep")]
    print(f"   the {len(words)} after the last round stand in {len({w[0] for w in words})} runs; withdrawn by", dict(collections.Counter(
        "its author" if by == e.get("source_model") else "a seat that had filed it too" if by in " ".join(e.get("source_aliases") or []) else "another seat" for _, e, by in words)))
    for run, e in refuted:
        if not e.get("withdrawn_by_sweep") and e.get("falsifier_verdict") != "REFUTED":
            last = e["last_status_change_round"]
            print(f"   {run} {e.get('canonical_id')}, round {last}: objections of its last 3 rounds by",
                  [v["model"] for v in e["verdicts"] if v["verdict"] == "CHALLENGE" and last - 2 <= v["round"] <= last])

    flags = [(p.parent.name, day_of(p), [f for f in r.get("hil_flags") or [] if "consecutive_failures" in f]) for p, r, _ in runs]
    for when in ("before September", "since September"):
        held = [f for f in flags if f[1] == when and f[2]]
        print(f"3. {when}: {sum(len(f[2]) for f in held)} rows call a seat unfit, in {len(held)} of {sum(f[1] == when for f in flags)} runs")
    for w, name in ((True, "published"), (False, "present")):
        print(f"   the {len(recent)} runs since September played through the {name} watch: {sum(x[1] for x in watch if x[0] == w)} answers count as failures, {sum(x[2] for x in watch if x[0] == w)} rows")

    was, now = ({x[3]: x[4] for x in watch if x[0] == w} for w in (True, False))
    entry = {(str(p.parent), c): e for p, _, es in runs for c, e in es.items()}
    more = {(f, c): at - was[f].get(c, set()) for f in recent for c, at in now[f].items() if (f, c) in entry and at - was[f].get(c, set())}
    unproven = [k for k in more if entry[k].get("falsifier_verdict") != "CONFIRMED"]
    print(f"4. since September the newly read objections reach {len(more)} findings; {len(more) - len(unproven)} of them have a proven test, which settles an objection;",
          f"the other {len(unproven)} are objected to in {sum(len(more[k]) for k in unproven)} rounds more than was read")
