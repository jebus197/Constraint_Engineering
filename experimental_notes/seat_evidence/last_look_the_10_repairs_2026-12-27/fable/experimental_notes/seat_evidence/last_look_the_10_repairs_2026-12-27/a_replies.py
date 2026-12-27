# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 78558d92a8e0745f04d3e8d3072803182c7b263c50578f8de9cc22bb5540a24b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A, attack 1 and 3: replies as a paid model would send them, and what is STORED of each.

Each reply states what must be stored: (name, severity, class, abstraction, words, repair, test).  A field given as None is
not compared.  Printed is every field that differs, for the reader of this copy (or the one at `--reader PATH`) and, with
--prev, for the reader of the closing round (the diff reversed, /tmp/fable_last_prev).  Nothing is written into the project."""
import json
import sys

import reader

NOW = reader.load("now", sys.argv[sys.argv.index("--reader") + 1] if "--reader" in sys.argv else reader.REPO / "bench/runner_core.py")
PREV = reader.load("prev", "/tmp/fable_last_prev/bench/runner_core.py") if "--prev" in sys.argv else None
B = "<<<< SEARCH m.py\n{}\n==== REPLACE\n{}\n>>>>"
T = "FALSIFIER:\n```python\nfrom m import f\nassert f({0}) != {0}, 'FALSIFIED'\n```\n"
CODE = "from m import f\nassert f({0}) != {0}, 'FALSIFIED'"

REPLIES = {
    # --- section A.1: the class and the fields of 1 line
    "1 fields on 1 line, bold, class with its word": (
        "**FINDING_ID:** F001\n**SEVERITY:** 0.65 **FLAW_CLASS:** 4 (completeness) **ABSTRACTION_INDEX:** 0.55\n"
        "**FIND:** the bound `z**2/(4*n**2)` is dropped.\n**FIX:**\n" + B.format("x = z**2", "x = z**2/(4*n**2)") + "\n" + T.format(1),
        [("S_F001", 0.65, 4, 0.55, "the bound `z**2/(4*n**2)` is dropped.", B.format("x = z**2", "x = z**2/(4*n**2)"), CODE.format(1))]),
    "2 class as a word, then its number in brackets": (
        "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: correctness (5)\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: a is wrong.\n",
        [("S_F001", 0.8, 5, 0.4, "a is wrong.", "", "")]),
    "3 class as `Class 6 - edge-case`": (
        "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: Class 6 – edge-case\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: a is wrong.\n",
        [("S_F001", 0.8, 6, 0.4, "a is wrong.", "", "")]),
    "4 class of 2 digits in a sentence: `1 of 8 (logic)`": (
        "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: 1 of 8 (logic)\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: a is wrong.\n",
        [("S_F001", 0.8, 1, 0.4, "a is wrong.", "", "")]),
    # --- section A.2: powers and bold in the words
    "5 bold and powers in words and in a repair in words": (
        "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\n"
        "DESCRIPTION: **Wrong:** `2**-k` and x**y, n**(k+1), **kw are lost; a**2 + b**2 == c**2 holds.\n"
        "PROPOSED_FIX: use `pow(x, y)` or x**y, never x ^ y; keep **kwargs.\nVERIFIED: TRUE\n",
        [("S_F001", 0.8, 5, 0.4, "Wrong: `2**-k` and x**y, n**(k+1), **kw are lost; a**2 + b**2 == c**2 holds.",
          "use `pow(x, y)` or x**y, never x ^ y; keep **kwargs.", "")]),
    "6 bold right before a bracket or a number": (
        "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\n"
        "DESCRIPTION: **Impact**(high): the **3rd**-party call and **step 2**2 times fail.\n",
        [("S_F001", 0.8, 5, 0.4, "Impact(high): the 3rd-party call and step 22 times fail.", "", "")]),
    # --- section A.3: severities
    "7 severity behind its word, in backticks, bold": (
        "".join(f"FINDING_ID: F00{n}\nSEVERITY: {s}\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: {n} is wrong.\n\n"
                for n, s in ((1, "HIGH (0.75)"), (2, "`0.85`"), (3, "**0.9** (critical)"), (4, "0.6 / 1.0"), (5, "critical – 0.95"), (6, "Medium-High (0.65)"))),
        [("S_F001", 0.75, 5, 0.4, "1 is wrong.", "", ""), ("S_F002", 0.85, 5, 0.4, "2 is wrong.", "", ""), ("S_F003", 0.9, 5, 0.4, "3 is wrong.", "", ""),
         ("S_F004", 0.6, 5, 0.4, "4 is wrong.", "", ""), ("S_F005", 0.95, 5, 0.4, "5 is wrong.", "", ""), ("S_F006", 0.65, 5, 0.4, "6 is wrong.", "", "")]),
    "8 severity as a word with a reason in brackets": (
        "FINDING_ID: F001\nSEVERITY: high (see the trace below)\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\n"
        "DESCRIPTION: 1 is wrong; its severity - 0.2 at most elsewhere - is high here.\n",
        [("S_F001", 0.75, 5, 0.4, None, "", "")]),
    # --- section 1: names behind words
    "9 name and fields on 1 line, then TARGET_FILE": (
        "".join(f"[NEW] FINDING_ID: F00{n} | SEVERITY: 0.7 | FLAW_CLASS: 5 | ABSTRACTION_INDEX: 0.4\nTARGET_FILE: m.py\nDESCRIPTION: {n} is wrong.\n"
                + "PROPOSED_FIX:\n" + B.format(f"a = {n}", f"a = {n}0") + "\n\n" for n in (1, 2)),
        [("S_F001", 0.7, 5, 0.4, "1 is wrong.", B.format("a = 1", "a = 10"), ""), ("S_F002", 0.7, 5, 0.4, "2 is wrong.", B.format("a = 2", "a = 20"), "")]),
    "10 a recalled name on the last line of the words, SEVERITY below": (
        "FINDING_ID: F007\nFLAW_CLASS: 5\nDESCRIPTION: g returns h() + 1.\nThe same off-by-1 as my older finding (FINDING_ID: F003).\n"
        "SEVERITY: 0.8\nABSTRACTION_INDEX: 0.4\nPROPOSED_FIX:\n" + B.format("return h() + 1", "return h()") + "\n",
        [("S_F007", 0.8, 5, 0.4, None, B.format("return h() + 1", "return h()"), "")]),
    "11 a recalled name with its words on a 2nd line of the words": (
        "FINDING_ID: F007\nSEVERITY: 0.8\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: g returns h() + 1.\n"
        "I said so before (FINDING_ID: F003, DESCRIPTION: off by 1 in f), and it is in g as well.\n"
        "PROPOSED_FIX:\n" + B.format("return h() + 1", "return h()") + "\n",
        [("S_F007", 0.8, 5, 0.4, None, B.format("return h() + 1", "return h()"), "")]),
    # --- section 1: headings
    "12 heading, words, name, then the fields; 2 findings": (
        "".join(f"### Finding {n}: title {n}\n\nThis one is grave.\n\n**FINDING_ID:** F10{n}\n**SEVERITY:** 0.9\n**FLAW_CLASS:** 3\n**ABSTRACTION_INDEX:** 0.4\n"
                f"**FIND:** {n} is wrong.\n**FIX:**\n" + B.format(f"a = {n}", f"a = {n}0") + "\n" + T.format(n) + "\n" for n in (1, 2)),
        [("S_F101", 0.9, 3, 0.4, "1 is wrong.", B.format("a = 1", "a = 10"), CODE.format(1)),
         ("S_F102", 0.9, 3, 0.4, "2 is wrong.", B.format("a = 2", "a = 20"), CODE.format(2))]),
    "13 heading alone, its test quotes 1 JSON row": (
        "### Finding 1: quoted rows are filed\n\n**SEVERITY:** 0.8\n**FLAW_CLASS:** 5\n**ABSTRACTION_INDEX:** 0.4\n"
        "**FIND:** the reader takes `" + json.dumps([{"FINDING_ID": "F009", "SEVERITY": 0.2, "FIND": "x is wrong"}]) + "` for a finding.\n",
        [("S_F001", 0.8, 5, 0.4, None, "", "")]),
    # --- section 1: JSON
    "14 JSON, class as `4 - completeness`, powers, a 2nd list, 1 comma too many in neither": (
        "## Critical\n```json\n" + json.dumps([{"finding_id": "F001", "title": "t", "severity": "HIGH (0.75)", "flaw_class": "4 - completeness",
                                               "abstraction_index": "0.5", "find": "**Bound:** z**2/(4*n**2) is dropped", "fix": B.format("x = z**2", "x = z**2/(4*n**2)"),
                                               "falsification": T.format(1)}], indent=2)
        + "\n```\n## Other\n```json\n" + json.dumps([{"finding_id": "F002", "severity": 0.3, "flaw_class": 8, "abstraction_index": 0.2,
                                                    "find": "a word is missing", "fix": "add it"}], indent=2) + "\n```\n",
        [("S_F001", 0.75, 4, 0.5, "Bound: z**2/(4*n**2) is dropped", B.format("x = z**2", "x = z**2/(4*n**2)"), CODE.format(1)),
         ("S_F002", 0.3, 8, 0.2, "a word is missing", "add it", "")]),
    "15 damaged JSON on 1 line, a brace in the title": (
        '[{"finding_id": "F001", "title": "f({}) fails", "severity": 0.8, "flaw_class": 5, "abstraction_index": 0.4, "find": "a is wrong", "verified": TRUE}]',
        [("S_F001", 0.8, 5, 0.4, "a is wrong", "", "")]),
    "16 damaged JSON, a dict inside its repair": (
        '[\n {\n  "finding_id": "F001",\n  "severity": 0.8,\n  "flaw_class": 5,\n  "abstraction_index": 0.4,\n  "find": "a is wrong",\n'
        '  "fix": "' + B.format('d = {"a": 1, "b": 2}', 'd = {"a": 1, "b": 3}').replace("\n", "\\n") + '",\n  "verified": TRUE\n }\n]',
        [("S_F001", 0.8, 5, 0.4, "a is wrong", B.format('d = {"a": 1, "b": 2}', 'd = {"a": 1, "b": 3}'), "")]),
    "17 2 JSON lists without names": (
        "## Critical\n```json\n" + json.dumps([{"severity": 0.9, "flaw_class": 5, "find": "1 is wrong"}]) + "\n```\n## Other\n```json\n"
        + json.dumps([{"severity": 0.3, "flaw_class": 8, "find": "2 is wrong"}]) + "\n```\n",
        [("S_F001", 0.9, 5, 0.5, "1 is wrong", "", ""), ("S_F002", 0.3, 8, 0.5, "2 is wrong", "", "")]),
    "18 a repair that changes the depth of its 1st line, in a finding": (
        "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: a is wrong.\nPROPOSED_FIX:\n"
        + B.format("        a = 1\n        b = 2", "    a = 10\n    b = 2") + "\n",
        [("S_F001", 0.8, 5, 0.4, "a is wrong.", B.format("    a = 1\n        b = 2", "a = 10\n    b = 2"), "")]),
    "19 name F-1 in lines and between field marks": (
        "FINDING_ID: F-1\nSEVERITY: 0.8\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: 1 is wrong.\n\n"
        "FINDING_ID: F-2\nSEVERITY: 0.6\nFLAW_CLASS: 2\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: 2 is wrong.\n",
        [("S_F_1", 0.8, 5, 0.4, "1 is wrong.", "", ""), ("S_F_2", 0.6, 2, 0.4, "2 is wrong.", "", "")]),
}


def stored(module, reply):
    found, log = reader.quiet(module, "S", reply)
    # The words end where FIX begins: FIX is no end of the words to this reader (nor was it to the published one), and the
    # project's own tests cut there too.  That is recorded, and not counted here.
    return [(f.finding_id, f.severity, f.flaw_class, f.abstraction_index, f.description.split("\nFIX:")[0], f.proposed_fix or "",
             (f.falsifier_code or "").strip()) for f in found], log


def differs(got, want):
    if len(got) != len(want):
        return [f"{len(got)} finding(s) stored for {len(want)} written: {[g[0] for g in got]}"]
    names = ("name", "severity", "class", "abstraction", "words", "repair", "test")
    return [f"{w[0]} {names[i]}: stored {g[i]!r}, written {w[i]!r}" for g, w in zip(got, want) for i in range(7) if w[i] is not None and g[i] != w[i]]


if __name__ == "__main__":
    wrong = {"now": 0, "prev": 0}
    for title, (reply, want) in REPLIES.items():
        print(title)
        for label, module in (("now", NOW), ("prev", PREV)):
            if module is None:
                continue
            got, log = stored(module, reply)
            d = differs(got, want)
            wrong[label] += bool(d)
            for line in d:
                print(f"   {label:4s} {line[:330]}")
            if d and "-v" in sys.argv:
                print("        log:", log.strip()[:300])
    print({k: f"{v} of {len(REPLIES)} replies not stored as written" for k, v in wrong.items() if k == "now" or PREV})
