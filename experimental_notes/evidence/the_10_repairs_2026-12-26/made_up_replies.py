"""Made-up replies whose content is known, read by the published reader (commit 13831b8f) and by the present one.

The stored answers prove nothing about a form that none of them has: in the night to 27 December 2026 4 slips of a new reader stood behind
"0 of 3,796 stored answers are read differently". So replies are drawn by chance, labelled ones, ones written as JSON (whole, damaged or cut off)
and ones between field marks, and each finding is compared with what was written: its name, severity, class, 1st words and repair.
A reader may be right where the other is not; a point that ONLY THE PUBLISHED ONE has right is a loss. What the reader before 28 December 2026
loses (../the_cells_2026-12-28/made_up_replies_again.txt has all 3) comes from names that are not seen: behind words, as in
`[NEW] FINDING_ID: F002, SEVERITY: 0.6, since it is rare`, with no known field below; or a name that neither reader sees, whose severity then goes to
the finding above it when that one states none. How often names stand so is counted last, on the stored answers.
  made_up_replies.py [HOW_MANY_OF_EACH_KIND] [ANOTHER_READER.py]     (from the project folder; 4 processes, 1 minute; it writes nothing)
With ANOTHER_READER.py in the place of the present one the comparison itself is tried: the reader that the last look of the panel saw shows 3 of its
slips here (a name behind words, a severity out of code, quoted code taken for a finding)."""
import collections
import contextlib
import io
import json
import multiprocessing
import os
import pathlib
import random
import re
import sys

import what_the_reader_lost as W

import field_envelope as FE

NOW = W.load("other", pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else W.NOW
BLOCKS = {"named": "\n<<<< SEARCH m.py\n{}\n====\n{}\n>>>> REPLACE", "fenced": "\n```\n<<<< SEARCH m.py\n{}\n====\n{}\n>>>> REPLACE\n```", "bare": "\n<<<<\n{}\n====\n{}\n>>>>",
          "old": "\n<<<< OLD\n{}\n==== NEW\n{}\n>>>> END"}
WORDS = ["the loop runs once too often", "`load()` returns None when the file is empty", "the 1st of the 2 severity checks is skipped", "see F099, which is another fault", "a**2 is not 2**a here",
         "it repeats FINDING_ID F098 of round 1", "the field SEVERITY is read twice", "severity is set to 0.3 in the default", 'line 42: `x = {"severity": 0.1}` is wrong', "the finding C0012 was refuted, this one stands",
         'it prints "x" and stops', 'the 5" disk fails', "[1, 2] is expected", "PROPOSED_FIX is ignored", "both `a` and `b` go wrong\nand the 2nd line says why", "FIND the maximum fails"]
CODE = [("a = 1", "a = 2"), ("for i in range(n + 1):\n    f(i)", "for i in range(n):\n    f(i)"), ("out = clamp(s)", "out = clamp(severity=max(0.0, s))"), ('row = {"severity": 0.9}', 'row = {"severity": s}'),
        ("x**y", "x**(y + 1)"), ("    return a", "    return b"), ("print('**bold**')", "print('plain')"), ("a = 1\nb = 2", "")]
LABELS = {"name": ["FINDING_ID", "FINDING_ID", "Finding_ID", "FINDING ID", "finding_id"], "sev": ["SEVERITY", "SEVERITY", "Severity"], "cls": ["FLAW_CLASS", "FLAW_CLASS", "Flaw_Class", "FLAW CLASS"],
          "abs": ["ABSTRACTION_INDEX", "Abstraction_Index"], "words": ["DESCRIPTION", "FIND", "Description"], "fix": ["PROPOSED_FIX", "FIX", "Proposed_Fix"], "ver": ["VERIFIED"], "follow": ["FOLLOW"]}
STYLES = ["{}: {}", "{}: {}", "**{}:** {}", "**{}**: {}", "{} = {}", "{} - {}", "- {}: {}", "`{}`: {}", "{}: `{}`", "{}: **{}**", "{} \u2014 {}", "**{}: {}**", "  {}: {}", "### {}: {}", "*{}*: {}", "{} : {}"]
LEADS = ["", "", "", "- ", "* ", "> ", "### ", "1. ", "2) ", "**", "[NEW] ", "NEW: ", "New finding: ", "(a) ", "Finding 1: ", "\u2022 ", "\u2192 ", "#### New ", "`", "| "]
BETWEEN = ["\n", "\n", "\n", "\n", " | ", ", ", "; ", " \u00b7 ", " - ", "  ", "\n\n", " / ", "\t"]
OTHER_LINES = ["TARGET: bench/m.py", "LOCATION: line 40 of m.py", "TITLE: the loop", "CONSTRAINT_CLASS: HARD", "STATUS: new", "CORROBORATION: none", "It is in the 2nd function."]
NAMES = ["F001", "F012", "F-001", "F_001", "F1", "S1_F001", "R2_F007", "F2024", "CC2_F003", "f004", "[F005]", "`F006`", "**F007**", "F008.", "F009:", "F010 (new)"]
SEVERITIES = [("0.8", .8), ("0.75", .75), (".9", .9), ("1.0", 1.0), ("0.85 (high)", .85), ("HIGH (0.8)", .8), ("0.8/1.0", .8), ("0.7 - moderate", .7), ("0.6, since it is rare", .6), ("0.35", .35), (None, None)]
CLASSES = [("2", 2), ("5", 5), ("3 (logic)", 3), ("4 - completeness", 4), ("1", 1), ("6 (edge case)", 6)]
BEFORE_IT = ["", "", "", "Here are my findings.\n\n", "CONFIRM C0004: I ran it.\n\n", "C0003 is right. I found 2 more:\n\n", "## Findings\n\n", '[{"VERDICT": "CONFIRM", "CANONICAL_ID": "C0003", "EVIDENCE": "seen"}]\n',
             'I looked at `rows.append({"finding_id": "F050", "severity": 0.9})`.\n\n', "[1] I looked at it.\n", "It prints `[]` and stops (see (a)).\n"]
AFTER_IT = ["", "", "\n\nNo further findings.\n", "\n\nCONFIRM C0007: seen.\n", "\n\n---\n", "\n\nDEFINITIVE_STANCE: done\n"]
#: Replies that hold no finding at all, but code or words that look like one.
NOTHING = ['I found nothing new. The line `rows.append({"finding_id": f.id, "severity": 0.9})` is right.\n',
           'C0004 is fixed: `rows.append({"finding_id": "F001", "severity": 0.9, "description": d})` runs once.\n', 'No new findings.\n\n```python\nrow = dict(json.loads(line))\nrows.append({"finding_id": "F001", "severity": 0.9})\n```\n',
           "CONFIRM C0004: I ran it.\nNo further findings, F001 to F009 are settled.\n", "I looked for a SEVERITY: 0.9 fault and found none.\n"]


def drawn(chance, n):
    """1 finding as it is meant: (name, severity, class, words, repair or None), the 1st 3 also as they are written."""
    name = re.sub(r"\d(?=\D*$)", str(n), chance.choice(NAMES), count=1)
    (s, severity), (c, kind) = chance.choice(SEVERITIES), chance.choice(CLASSES)
    return dict(name=name, sev=s, cls=c, severity=severity, kind=kind, words=chance.choice(WORDS), fix=chance.choice(CODE) if chance.random() < .7 else None)


def labelled(chance):
    style, lead, between, block = chance.choice(STYLES), chance.choice(LEADS), chance.choice(BETWEEN), BLOCKS[chance.choice(list(BLOCKS))]
    head = ["sev", "cls", "abs"]
    if chance.random() < .2:
        chance.shuffle(head)
    others = chance.sample(OTHER_LINES, chance.choice([1, 2])) if chance.random() < .35 else []
    made = [drawn(chance, i + 1) for i in range(chance.choice([1, 2, 2, 3]))]
    plain = "{}: {}" if style in ("{}: `{}`", "{}: **{}**", "**{}: {}**") else style
    texts = []
    for d in made:
        vals = {"name": d["name"], "sev": d["sev"], "cls": d["cls"], "abs": "0.4"}
        line = between.join(style.format(chance.choice(LABELS[k]), vals[k]) for k in ["name"] + head if vals[k])
        rest = [plain.format(chance.choice(LABELS["words"]), d["words"])] + (["FOLLOW: callers of it"] if chance.random() < .4 else [])
        if d["fix"]:
            rest.append(chance.choice(LABELS["fix"]) + ":" + block.format(*d["fix"]))
        texts.append(lead + "\n".join([line, *others, *rest] + (["VERIFIED: TRUE"] if chance.random() < .7 else [])))
    return chance.choice(BEFORE_IT) + chance.choice(["\n\n", "\n\n---\n\n", "\n\n\n"]).join(texts) + chance.choice(AFTER_IT), made


def row_of(chance, d, keys):
    row = {keys[0]: re.sub(r"[\[\]`*]|[.:]$| \(new\)", "", d["name"])}
    if d["severity"] is not None:
        row[keys[1]] = chance.choice([d["severity"], str(d["severity"])])
    row.update({keys[2]: chance.choice([d["cls"], d["kind"]]), keys[3]: 0.4, keys[4]: d["words"]})
    if d["fix"]:
        row[keys[5]] = BLOCKS["named"].format(*d["fix"]).lstrip("\n") + "\n"
    return {**row, keys[6]: chance.choice([True, "TRUE", False])}


def as_json(chance):
    keys = chance.choice([("FINDING_ID", "SEVERITY", "FLAW_CLASS", "ABSTRACTION_INDEX", "DESCRIPTION", "PROPOSED_FIX", "VERIFIED"), ("FINDING_ID", "SEVERITY", "FLAW_CLASS", "ABSTRACTION_INDEX", "FIND", "FIX", "VERIFIED"),
                          ("finding_id", "severity", "flaw_class", "abstraction_index", "description", "proposed_fix", "verified")])
    made = [drawn(chance, i + 1) for i in range(chance.choice([1, 2, 3]))]
    rows, indent = [row_of(chance, d, keys) for d in made], chance.choice([None, 2, 1])
    shape = chance.choice([rows, rows, {"findings": rows}, {row[keys[0]]: row for row in rows}])
    text = json.dumps(shape, indent=indent, ensure_ascii=False)
    damage = chance.choice(["", "", "", "TRUE", "last comma", "cut", "unescaped", "real line ends"])
    if damage == "TRUE":
        text = re.sub(r': (true|false|"TRUE")(?=[,\n}])', ": TRUE", text)
    elif damage == "last comma":
        text = re.sub(r"\}(\s*\])$", r"},\1", text)
    elif damage == "cut":
        text = text[:-chance.randint(1, 60)]
    elif damage == "unescaped":
        text = text.replace('\\"', '"')
    elif damage == "real line ends":
        text = text.replace("\\n", "\n")
    fence = chance.choice(["", "", "```json\n", "```\n"])
    return chance.choice(BEFORE_IT) + fence + text + ("\n```" if fence else "") + chance.choice(AFTER_IT), made


def between_marks(chance):
    made, texts = [drawn(chance, i + 1) for i in range(chance.choice([1, 2, 3]))], []
    beside, prose = chance.random() < .3, chance.choice(["", "\n", "prose between\n"])
    for d in made:
        name = re.sub(r"[\[\]`*]|[.:]$| \(new\)", "", d["name"])
        vals = [("FINDING_ID", name), ("SEVERITY", d["sev"]), ("FLAW_CLASS", d["cls"]), ("ABSTRACTION_INDEX", "0.4"), ("DESCRIPTION", d["words"]),
                ("PROPOSED_FIX", BLOCKS["named"].format(*d["fix"]).lstrip("\n") if d["fix"] else None), ("VERIFIED", "TRUE")]
        texts.append(prose.join(f"PROPOSED_FIX:\n{v}\n" if k == "PROPOSED_FIX" and beside else f"{FE.FIELD_BEGIN_PREFIX} field={k} id={name}>>>\n{v}\n{FE.FIELD_END_TOKEN}\n" for k, v in vals if v))
    return "\n".join(texts), made


def right(reader, text, made):
    """The points of the reply that this reader reads as they were written, and how many findings it adds."""
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        got = [f for f in reader.parse_findings("S", 0, text) if not f.finding_id.endswith("UNSTRUCTURED")]
    letters, plain = (lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())), (lambda s: re.sub(r"[\s*`]+", " ", s).strip())
    points, taken = set(), set()
    for i, d in enumerate(made):
        name = letters(re.sub(r" \(new\)", "", d["name"]))
        f = next((f for f in got if id(f) not in taken and letters(f.finding_id).endswith(name)), None)
        if not f:
            continue
        taken.add(id(f))
        old, new = d["fix"] or ("", "")
        depth = os.path.commonprefix([re.match(r"[ \t]*", part).group() for part in (old, new or old)])     # taken off by the present reader
        for point, good in (("finding", True), ("severity", abs(f.severity - (d["severity"] or .5)) < 1e-9), ("class", f.flaw_class == d["kind"]), ("words", plain(f.description).startswith(plain(d["words"])[:60])),
                            ("repair", all(part.removeprefix(depth) in (f.proposed_fix or "") for part in (old, new)))):
            if good:
                points.add((i, point))
    return points, len(got) - len(taken)


def compare(job):
    kind, seed, many = job
    chance, c, worst = random.Random(seed), collections.Counter(), []
    for k in range(many):
        if kind == "holding nothing":
            text, made = "\n".join(chance.sample(NOTHING, chance.choice([1, 2, 3]))), []
        else:
            text, made = {"labelled": labelled, "written as JSON": as_json, "between field marks": between_marks}[kind](chance)
        (was, more_was), (now, more_now) = right(W.BEFORE, text, made), right(NOW, text, made)
        c.update({"replies": 1, "points written": 5 * len(made), "right in both": len(was & now), "right only in the present one": len(now - was), "RIGHT ONLY IN THE PUBLISHED ONE": len(was - now),
                  "findings added by the published one": more_was, "findings added by the present one": more_now, "replies with more added now": more_now > more_was})
        if was - now or more_now > more_was:
            handed_up = bool(was - now) and all(p == "severity" and made[i]["sev"] is None and i + 1 < len(made) and (i + 1, "finding") not in was | now for i, p in was - now)
            worst.append((len(text), sorted(p for _, p in was - now), more_now - more_was, text, handed_up))
    return kind, c, worst


def heads():
    """How the names of the stored answers stand: at the head of a line or behind words, and with how many number fields on the same line."""
    field, c = re.compile(r"(?i)(?:SEVERITY|FLAW.?CLASS|ABSTRACTION.?INDEX)\W{0,4}(?:[:=]|\s[-\u2013\u2014]\s)"), collections.Counter()
    for path in W.answers():
        with contextlib.suppress(ValueError):
            stored = json.loads(pathlib.Path(path).read_text(errors="replace"))
            text = stored.get("response")
            for place, _, begins in NOW._names_in(text if isinstance(text, str) else "", stored.get("model_label") or stored.get("model") or pathlib.Path(path).stem):
                line = text[text.rfind("\n", 0, place) + 1:].split("\n", 1)[0]
                label = re.search(r"(?i)finding[\s_-]*id", line)
                c[("behind words" if re.search(r"[A-Za-z0-9]", line[:label.start()] if label else "") else "at the head of its line", "with number fields behind it" if field.search(line[label.end():] if label else "") else "alone",
                   "begins a finding" if begins else "begins none")] += 1
    return c


if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 15000
    kinds = ["labelled", "written as JSON", "between field marks", "holding nothing"]
    jobs = [(kind, f"{kind} {part}", many // 5 if kind != "holding nothing" else many // 50) for part in range(5) for kind in kinds]
    total, worst = {kind: collections.Counter() for kind in kinds}, {kind: [] for kind in kinds}
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for kind, c, bad in pool.imap_unordered(compare, jobs):
            total[kind] += c
            worst[kind] += bad
    for kind in kinds:
        print(f"\n{kind}: " + ", ".join(f"{k} {v:,}" for k, v in total[kind].items()))
        print("   read worse now, by the points lost and the findings added:", collections.Counter((", ".join(b[1]), b[2]) for b in worst[kind]).most_common(8))
        led = [b for b in worst[kind] if re.search(r"(?im)^\W*(?:(?:NEW|New finding|a|Finding 1)\b).*finding[ _]id", b[3])]
        if worst[kind]:
            print(f"   of these {len(worst[kind])} replies {len(led)} write the name behind words; "
                  f"in {sum(b[4] for b in worst[kind] if b not in led)} of the others a finding without a severity stands above 1 whose name neither reader sees")
        for b in sorted(worst[kind])[:int(os.environ.get("SHOW", "0"))]:
            print("   ----", b[1], b[2])
            print("   | " + b[3].replace("\n", "\n   | "))
    print("\nthe names in the stored answers:")
    for how, n in sorted(heads().items()):
        print(f"   {n:>6,} " + ", ".join(how))
