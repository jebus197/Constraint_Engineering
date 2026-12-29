#!/usr/bin/env python3
"""Answers with nothing to file, and entries that name no fault: what the reader made of them before 29 December 2026.

usage: python3 quiet_answers.py [ROOT OF THE PROJECT, with its archive]

The rules tell a reviewer: "If you have no novel findings, say so." An answer that did so in prose was filed whole, as 1
finding at severity 0.3. An entry that said it at severity 0 stood among the findings, and so did an entry that took an older
finding back. The state of a run counts every new entry, whatever its severity, and with more than 2 of them a round is not
quiet. Printed are:
  1. every stored answer read twice, without the rule and with it (`found_nothing` in bench/experiment_11_orchestrator.py;
     `_as_filed` and `_STANDS_NOW` in bench/runner_core.py): each entry that is no longer filed, with its first words;
  2. the lists of findings of the archived runs: the entries of that kind, and the rounds that had more than 2 new entries
     only because of them.
4 processes, about 1 minute. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]).resolve()
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
import registers  # noqa: E402
import runner_core as rc  # noqa: E402

RULE = rc._as_filed, rc.found_nothing, rc._STANDS_NOW
NEVER = re.compile(r"(?!)")


def kind(name, severity, words):
    """What an entry is that `_as_filed` leaves out, or "" for a finding."""
    f = rc.Finding(finding_id=name, model_id="", round_idx=0, flaw_class=0, severity=severity, abstraction_index=0.0,
                   description=words, proposed_fix="")
    if RULE[0]("", [f]):
        return ""
    return "takes a finding back" if re.search(r"(?i)withdr[ae]w|retract", words[:300]) else "says that there is none"


def read(path):
    """The entries of 1 answer that the rule leaves out, and the number of those it adds."""
    row = json.loads(Path(path).read_text(encoding="utf-8", errors="replace"))
    reply, seat = row.get("response") or "", row.get("model_label") or "S"
    said = []
    for rule in (False, True):
        rc._as_filed, rc.found_nothing, rc._STANDS_NOW = RULE if rule else (lambda m, found: found, lambda t, whole=False: False, NEVER)
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            said.append([(f.finding_id, f.severity, " ".join((f.description or "").split())) for f in rc.parse_findings(seat, 0, reply)])
    rc._as_filed, rc.found_nothing, rc._STANDS_NOW = RULE
    plain = [[(n, s, rc._CLAIM_WITH_ANOTHER_HYPHEN.sub(r"\1-", d)) for n, s, d in found] for found in said]
    gone = [f for f in plain[0] if f not in plain[1]]
    of = lambda n, s, d: kind(n, s, d) or ("the whole answer as 1 block" if n.endswith("_UNSTRUCTURED") else "a line on an older finding")
    with contextlib.redirect_stderr(io.StringIO()):
        return path, [(of(*f), *f) for f in gone], len([f for f in plain[1] if f not in plain[0]])


def main():
    print("1. EVERY STORED ANSWER, WITHOUT THE RULE AND WITH IT")
    paths = registers.answers()
    with multiprocessing.Pool(4) as pool:
        rows = pool.map(read, paths, chunksize=40)
    kinds, months, most, added = collections.Counter(), collections.defaultdict(collections.Counter), {}, 0
    for path, gone, new in rows:
        run, answer = Path(path).parent.name, re.sub(r"_\d{8}T.*", "", Path(path).stem)
        added += new
        for what, name, severity, words in gone:
            kinds[what] += 1
            day = re.search(r"20\d{6}(?=T)", run + Path(path).name)
            months[what][day[0][:6] if day else "no date"] += 1
            print(f"   {run}/{answer}: {what}: {name} {severity} {words[:110]!r}")
        if gone:
            most[f"{run}/{answer}"] = collections.Counter(g[0] for g in gone)
    print(f"{len(paths)} stored answers; {len(most)} of them hold {sum(kinds.values())} entries that are no longer filed; entries added or changed: {added}")
    for what, n in kinds.most_common():
        name, held = max(most.items(), key=lambda m: m[1][what])
        print(f"   {what}: {n} ({', '.join(f'{m} {c}' for m, c in sorted(months[what].items()))}); at most {held[what]} in 1 answer ({name})")

    print("\n2. THE LISTS OF FINDINGS OF THE ARCHIVED RUNS")
    listed, loud = collections.Counter(), []
    for path, _report, entries in registers.registers():
        new, empty = collections.Counter(), collections.Counter()
        for c, e in entries.items():
            words, at = " ".join((e.get("description") or "").split()), e.get("open_since_round") or 0
            new[at] += 1
            with contextlib.redirect_stderr(io.StringIO()):
                what = kind(c, float(e.get("severity") or 0.0), words)
            if what:
                empty[at] += 1
                listed[what] += 1
                print(f"   {Path(path).parent.name} {c}, round {at}, {e.get('severity')}, {e.get('status')}: {what}: {words[:90]!r}")
        loud += [f"{Path(path).parent.name} round {r}: {new[r]} new entries, {new[r] - n} without them" for r, n in sorted(empty.items()) if new[r] > 2 >= new[r] - n]
    print(f"{sum(listed.values())} entries that name no fault: " + ", ".join(f"{what} {n}" for what, n in listed.most_common()))
    print(f"{len(loud)} rounds had more than 2 new entries only because of them" + "".join("\n   " + r for r in loud))


if __name__ == "__main__":
    main()
