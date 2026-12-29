"""Made-up replies whose findings are headed by their name alone, among things that only look like such a head, read by
the reader before 28 December 2026 (commit 0798b448) and by the present one.

57 findings of 16 archived replies were headed so and nobody read them (heads_read_again.txt). A reader that takes them
in can take in too much: the forms under BESIDE and INSIDE were found by an independent reader of the code on 28 December.
Each finding is compared with what was written: its name, severity, the 1st and the last of its words, its repair; and it
is counted how many findings a reader adds that nobody wrote.
  made_up_heads.py [HOW_MANY]     (from the project folder; 1 minute; it writes nothing; SHOW=N prints the N shortest slips)"""
import collections
import contextlib
import io
import multiprocessing
import os
import pathlib
import random
import re
import subprocess
import sys

THERE = pathlib.Path(__file__).resolve().parents[1] / "the_10_repairs_2026-12-26"
sys.path.insert(0, str(THERE))
import what_the_reader_lost as W  # noqa: E402

BEFORE = W.load("before_the_heads", subprocess.run(
    ["git", "-C", str(W.ROOT), "show", "0798b448:bench/runner_core.py"], capture_output=True, text=True, check=True).stdout)
READERS = {"before 28 December": BEFORE, "the present one": W.NOW}
#: The heads that the archive has, with the numbers beside the name or below it.
HEADS = ["### {n} — {t}\n{below}", "**{n}: {t}**\n{below}", "## Finding {n}: {t}\n\n{below}", "DISCOVERY {n}\n{below}",
         "**FINDING {n}**\n{below}", "**{n}** (severity {s})\n", "### {n} (SEVERITY: {s}): {t}\n", "#### {n}\n\n{below}",
         "{n} — SEVERITY: {s}, FLAW_CLASS: 2\n", "**DISCOVERY {n}: {t}**\n{below}", "**{n}: {t} (severity {s})**\n",
         "### {n} — {t} (Severity: {s})\n", "**{n} — {t}** — SEVERITY: {s}\n", "FINDING {n} — {t} [severity: {s}]\n"]
BELOW = ["SEVERITY: {s}\nFLAW_CLASS: 2\nABSTRACTION_INDEX: 0.4\n", "**SEVERITY:** {s}\n**FLAW_CLASS:** 2\n",
         "- **SEVERITY**: {s}\n- **FLAW_CLASS**: 2\n", "Severity: {s}\n", "SEVERITY: {s} | FLAW_CLASS: 2 | ABSTRACTION_INDEX: 0.4\n"]
TITLES = ["the sum is divided by n", "a unit is lost in the 2nd line", "the interval is the wrong one", "the loop ends too early"]
#: Words of a finding that go on in a line which begins like a head or like a field.
INSIDE = ["", "", "This is not the same fault as\n{o} (severity 0.6), which concerned the reader and not the sum.",
          "2 faults of round 1 make it worse:\n- {o} (severity 0.6): the reader drops the last row\n- {p} (severity 0.5): "
          "the mean is rounded\nTogether they hide it.", "It is the same root cause as my round-1\nfinding (FINDING_ID: {o}, "
          "SEVERITY: 0.6), seen from the other side.", "Whoever wants to\nfind the maximum first gets the wrong value.",
          "The value was\nverified by hand against the table on page 2.", "The repair does not touch the lines changed by\n{o}.",
          "To see it,\nfollow the value into the 2nd function, where it is lost.", "The file is not read as\nUTF-8.",
          "The share is\n0.55 and not 0.45, as the table says."]
#: What stands before, between or behind the findings and is none.
BESIDE = ["", "", "", "CONFIRM C0004: I ran it.\n\n", "| FINDING_ID | STATUS |\n|---|---|\n| {n} | new |\n\n",
          "| Finding | Severity |\n|---|---|\n| {o} | 0.6 |\n| {n} | 0.8 |\n\n", "### {o} / C0012 — CONFIRMED\nSEVERITY: 0.7 still holds.\n\n",
          "I looked at `rows.append({{\"finding_id\": \"F050\", \"severity\": 0.9}})`, which is right.\n\n",
          '[{{"VERDICT": "CONFIRM", "CANONICAL_ID": "C0003", "EVIDENCE": "seen"}}]\n\n', "{o} (severity 0.6) still stands.\n\n",
          "<<<CDSFL_FIELD field=FINDING_ID id=C0004>>>\nC0004\n<<<CDSFL_FIELD_END>>>\n<<<CDSFL_FIELD field=VERDICT id=C0004>>>\n"
          "CONFIRM\n<<<CDSFL_FIELD_END>>>\n\n", "CODEX_F003 (severity 0.9) and mine are 2 faults.\n\n",
          "- {o}: withdrawn, severity 0.0\n\n"]
REPAIR = "PROPOSED_FIX:\n<<<< SEARCH m.py\n    return total / {k}\n====\n    return total / ({k} - 1)\n>>>> REPLACE\n"


def reply(chance):
    head, below, made, text = chance.choice(HEADS), chance.choice(BELOW), [], []
    for k in range(chance.choice([1, 2, 2, 3])):
        d = {"n": f"F{chance.choice([1, 10, 30]) + k:03d}", "s": chance.choice(["0.8", "0.75", "0.35", "1.0"]), "k": k + 2,
             "o": f"F{60 + k:03d}", "p": f"F{70 + k:03d}", "t": chance.choice(TITLES)}
        inside = chance.choice(INSIDE).format(**d)
        words = f"the {k + 2}nd value in the list is off by a factor of {k + 3}." + (f" {inside}" if inside else "")
        text += [chance.choice(BESIDE).format(**d), head.format(below=below.format(**d), **d), f"DESCRIPTION: {words}\n",
                 REPAIR.format(**d), chance.choice(["VERIFIED: TRUE\n\n", "\n"])]
        made.append({**d, "words": words})
    return "".join(text) + chance.choice(["", "No further findings.\n"]), made


def right(reader, text, made):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        got = [f for f in reader.parse_findings("S", 0, text) if not f.finding_id.endswith("UNSTRUCTURED")]
    points, plain = set(), lambda s: re.sub(r"\s+", " ", s or "")
    for i, d in enumerate(made):
        f = next((f for f in got if f.finding_id.endswith(d["n"])), None)
        if f:
            got.remove(f)
            points |= {(i, p) for p, good in (
                ("name", True), ("severity", abs(f.severity - float(d["s"])) < 1e-9),
                ("its 1st words", plain(d["words"])[:40] in plain(f.description)),
                ("its last words", plain(d["words"])[-30:] in plain(f.description)),
                ("repair", f"total / ({d['k']} - 1)" in (f.proposed_fix or ""))) if good}
    return points, [f.finding_id for f in got]


def part(job):
    seed, many = job
    chance, counts, slips = random.Random(seed), {who: collections.Counter() for who in READERS}, []
    for _ in range(many):
        text, made = reply(chance)
        for who, reader in READERS.items():
            points, added = right(reader, text, made)
            counts[who].update({"written": len(made), "added, which nobody wrote": len(added)})
            counts[who].update(p for _, p in points)
            missing = sorted({p for i in range(len(made)) for p in ("name", "severity", "its 1st words", "its last words", "repair")
                              if (i, p) not in points})
            if who == "the present one" and (missing or added):
                slips.append((len(text), missing, added, text))
    return counts, slips


if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 12000
    total, slips = {who: collections.Counter() for who in READERS}, []
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for counts, bad in pool.imap_unordered(part, [(f"heads {k}", many // 8) for k in range(8)]):
            slips += bad
            for who in READERS:
                total[who] += counts[who]
    for who, c in total.items():
        print(f"{who}: of {c['written']:,} findings in {many:,} replies " + ", ".join(
            f"{p} right {c[p]:,}" for p in ("name", "severity", "its 1st words", "its last words", "repair"))
            + f"; added, which nobody wrote: {c['added, which nobody wrote']:,}")
    print("what the present one gets wrong:", collections.Counter(
        (", ".join(m), "adds " + ", ".join(sorted({a[-4:-1] + "_" for a in added})) if added else "") for _, m, added, _ in slips).most_common(12))
    for _, missing, added, text in sorted(slips)[:int(os.environ.get("SHOW", "0"))]:
        print("----", missing, added, "\n   | " + text.replace("\n", "\n   | "))
