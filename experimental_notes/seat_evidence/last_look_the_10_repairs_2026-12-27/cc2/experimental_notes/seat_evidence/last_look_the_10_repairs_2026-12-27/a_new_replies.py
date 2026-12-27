# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a48a99fdb7777a570a7ee32121f4f0fd1f1c00921a9906e7d1ed2cee48978b62
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: 16 replies written as paid models send them, on the forms of the brief's question A
and section 1, and what each reader STORES of them: name, severity, class, abstraction, words,
repair to the letter, test, and nothing stored that was not declared.

    python3 <this file> [--had] [-v] [words of a label ...]

--had reads with the reader I had at the closing round (readers.py). Prints 1 line per reply,
MISMATCH lines, the total, and FALSIFIED where something stored differs from what was written.
"""
import contextlib, io, json, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from readers import HAD, NOW  # noqa: E402
READER = HAD if "--had" in sys.argv else NOW
from bench.endocrine import _apply_fix_to_source  # noqa: E402,F401

S = "S"


def blk(old, new, where="SEARCH m.py"):
    return f"<<<< {where}\n{old}\n====\n{new}\n>>>> REPLACE\n"


def emitted(where, old, new):
    return f"{f'<<<< SEARCH {where}'.rstrip()}\n{old}\n==== REPLACE\n{new}\n>>>>"


def want(name, sev, cls, words, repair=None, test=None, ai=None):
    return dict(name=f"{S}_{name}", sev=sev, cls=cls, words=words, repair=repair, test=test, ai=ai)


TEST = "from m import f\nassert f(**{'x': 1}) == 2, 'FALSIFIED: f is off by 1'"
FIX7 = emitted("m.py", "return h() + 1", "return h()")
CASES = []

# 1. CC2: the 3 numbers on 1 bold line, a class with words behind it.
CASES.append(("CC2 3 numbers on 1 bold line",
              "**FINDING_ID:** F001\n**SEVERITY:** 0.65 **FLAW_CLASS:** 4 **ABSTRACTION_INDEX:** 0.55\n"
              "**FIND:** the loop runs once too often\n**FIX:**\n" + blk("    for i in range(n + 1):", "    for i in range(n):"),
              [want("F001", 0.65, 4, "the loop runs once too often",
                    emitted("m.py", "for i in range(n + 1):", "for i in range(n):"), ai=0.55)]))

# 2. DeepSeek: a class with a dash and words, the severity in backticks.
CASES.append(("DeepSeek class with a dash, severity in backticks",
              "FINDING_ID: F002\nSEVERITY: `0.8`\nFLAW_CLASS: 6 – edge-case\nABSTRACTION_INDEX: `0.3`\n"
              "DESCRIPTION: n = 0 divides by zero\n", [want("F002", 0.8, 6, "n = 0 divides by zero", ai=0.3)]))

# 3. ChatGPT: a formula in the words and a repair in words with powers and **kw.
CASES.append(("ChatGPT formula in words, repair in words",
              "FINDING_ID: F003\nSEVERITY: 0.7\nFLAW_CLASS: 2\nDESCRIPTION: the **Wilson** bound uses z**2/(4*n**2) "
              "where it needs z**2/(4*n), and `f(**kw)` drops x ** 2\nPROPOSED_FIX: use z**2/(4*n) and call f(1, **kw)\n",
              [want("F003", 0.7, 2, "the Wilson bound uses z**2/(4*n**2) where it needs z**2/(4*n), and `f(**kw)` drops x ** 2",
                    "use z**2/(4*n) and call f(1, **kw)")]))

# 4. CC2: severity behind its word.
CASES.append(("CC2 severity behind its word",
              "FINDING_ID: F004\nSEVERITY: HIGH (0.75)\nFLAW_CLASS: 3\nFIND: the key is logged\n",
              [want("F004", 0.75, 3, "the key is logged")]))

# 5. Codex: a JSON finding whose words name another finding above its test.
rows = [{"FINDING_ID": "F005", "SEVERITY": 0.8, "FLAW_CLASS": 2, "DESCRIPTION": "unlike FINDING_ID: F009, this one is real",
         "FALSIFIER": f"```python\n{TEST}\n```"},
        {"FINDING_ID": "F006", "SEVERITY": 0.4, "FLAW_CLASS": 5, "DESCRIPTION": "the docstring is wrong"}]
CASES.append(("Codex JSON, words name another finding", "```json\n" + json.dumps(rows, indent=2) + "\n```",
              [want("F005", 0.8, 2, "unlike FINDING_ID: F009", test=TEST), want("F006", 0.4, 5, "the docstring is wrong")]))

# 6. Codex: a recalled name with its severity on the 2nd line of the words, the next field below.
CASES.append(("Codex recalled name on the 2nd line of the words",
              "FINDING_ID: F007\nDESCRIPTION: h adds 1 twice.\nThe same off-by-1 as my round-1 finding (FINDING_ID: F003).\n"
              "SEVERITY: 0.8\nFLAW_CLASS: 2\nPROPOSED_FIX:\n" + blk("    return h() + 1", "    return h()"),
              [want("F007", 0.8, 2, "h adds 1 twice.", FIX7)]))

# 7. ChatGPT: verdicts as the 1st JSON list, findings as the 2nd (13 April form).
CASES.append(("ChatGPT verdicts list then findings list",
              "```json\n" + json.dumps([{"canonical_id": "C0001", "verdict": "CONFIRM", "severity": 0.71}], indent=2)
              + "\n```\n```json\n" + json.dumps([{"finding_id": "F008", "severity": 0.82, "flaw_class": 3,
                                                  "description": "the cache key omits the seed"}], indent=2) + "\n```\n",
              [want("F008", 0.82, 3, "the cache key omits the seed")]))

# 8. Gemini: a heading, a sentence, then its own name.
CASES.append(("Gemini heading, words, own name",
              "### Finding 1: off by 1 in f\nThis is grave.\n\n**FINDING_ID:** F010\n**SEVERITY:** 0.8\n**FIND:** f adds 1 twice\n",
              [want("F010", 0.8, 1, "f adds 1 twice")]))

# 9. ChatGPT: F-1 between field marks.
CASES.append(("ChatGPT F-1 between field marks",
              "**FINDING_ID:** F-1\n**SEVERITY:** 0.9\n**DESCRIPTION:** the lock is never released\n\n"
              "**FINDING_ID:** F-2\n**SEVERITY:** 0.5\n**DESCRIPTION:** the log rotates late\n",
              [want("F_1", 0.9, 1, "the lock is never released"), want("F_2", 0.5, 1, "the log rotates late")]))

# 10. Codex: damaged JSON on 1 line, a title between name and severity, TRUE.
CASES.append(("Codex damaged JSON on 1 line, title 2nd",
              '[{"finding_id": "F011", "title": "seed", "severity": 0.85, "flaw_class": 2, "verified": TRUE, '
              '"description": "the seed is not passed"}, {"finding_id": "F012", "title": "doc", "severity": 0.3, '
              '"flaw_class": 5, "verified": FALSE, "description": "the docstring says [0, 1)"}]',
              [want("F011", 0.85, 2, "the seed is not passed"), want("F012", 0.3, 5, "the docstring says [0, 1)")]))

# 11. Kimi: severity as a word with words in brackets, the repair holds code with `severity =`.
CASES.append(("Kimi severity word with words in brackets, code below",
              "FINDING_ID: F013\nSEVERITY: High (it loses data)\nFLAW_CLASS: 2\nDESCRIPTION: a negative score is kept\n"
              "PROPOSED_FIX:\n" + blk("    severity = s", "    severity = max(0.0, min(1.0, s))"),
              [want("F013", 0.5, 2, "a negative score is kept",
                    emitted("m.py", "severity = s", "severity = max(0.0, min(1.0, s))"))]))

# 12. A finding with no severity field whose repair clamps a severity.
CASES.append(("Gemini no severity field, the repair clamps one",
              "FINDING_ID: F014\nFLAW_CLASS: 2\nDESCRIPTION: a score above 1 is kept\nPROPOSED_FIX:\n"
              + blk("    sev = s", "    severity = min(1.0, s)"),
              [want("F014", 0.5, 2, "a score above 1 is kept", emitted("m.py", "sev = s", "severity = min(1.0, s)"))]))

# 13. ChatGPT: it quotes a JSON row in its words before its real list.
CASES.append(("ChatGPT quotes a JSON row before its list",
              'The reader turns `[{"FINDING_ID": "F001", "SEVERITY": 0.9, "DESCRIPTION": "x"}]` into nothing.\n'
              "```json\n" + json.dumps([{"FINDING_ID": "F001", "SEVERITY": 0.6, "FLAW_CLASS": 2,
                                         "DESCRIPTION": "a 1-row list is dropped"},
                                        {"FINDING_ID": "F002", "SEVERITY": 0.3, "FLAW_CLASS": 5,
                                         "DESCRIPTION": "no log line"}], indent=2) + "\n```\n",
              [want("F001", 0.6, 2, "a 1-row list is dropped"), want("F002", 0.3, 5, "no log line")]))

# 14. Declares no finding, quotes Python that builds a finding row.
CASES.append(("DeepSeek no finding, quotes code with a row",
              "No new findings. C0004 is fixed: `rows.append({\"finding_id\": \"F001\", \"severity\": 0.9, "
              "\"description\": d})` now runs once.\n", []))

# 15. A bold number and a bold word in words.
CASES.append(("CC2 bold number in words",
              "FINDING_ID: F015\nSEVERITY: 0.6\nFLAW_CLASS: 3\nFIND: it costs **2**x the time and **F001**(the 1st) said so\n",
              [want("F015", 0.6, 3, "it costs 2x the time and F001(the 1st) said so")]))

# 16. The form the test file pinned until this batch: fields on the name's line behind words.
CASES.append(("a name behind words with its severity on its line",
              "[NEW] FINDING_ID: F016 | SEVERITY: 0.7\nTARGET: m.py\nDESCRIPTION: F016 is wrong\n\n"
              "[NEW] FINDING_ID: F017 | SEVERITY: 0.7\nTARGET: m.py\nDESCRIPTION: F017 is wrong\n",
              [want("F016", 0.7, 1, "F016 is wrong"), want("F017", 0.7, 1, "F017 is wrong")]))


def check(label, reply, wanted, verbose=False):
    out = io.StringIO()
    with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out):
        found = READER.parse_findings(S, 0, reply)
    got = {}
    for f in found:
        got.setdefault(f.finding_id, []).append(f)
    bad = [f"{k} FILED {len(v)} TIMES" for k, v in got.items() if len(v) > 1]
    got = {k: v[0] for k, v in got.items()}
    for w in wanted:
        f = got.pop(w["name"], None)
        if f is None:
            bad.append(f"{w['name']} LOST")
            continue
        if abs(f.severity - w["sev"]) > 1e-9:
            bad.append(f"{w['name']} severity {f.severity} != {w['sev']}")
        if f.flaw_class != w["cls"]:
            bad.append(f"{w['name']} class {f.flaw_class} != {w['cls']}")
        if w["ai"] is not None and abs(f.abstraction_index - w["ai"]) > 1e-9:
            bad.append(f"{w['name']} abstraction {f.abstraction_index} != {w['ai']}")
        if not f.description.startswith(w["words"]) or len(f.description) > len(w["words"]) + 40:
            bad.append(f"{w['name']} words {f.description[:90]!r}")
        if w["repair"] is not None and f.proposed_fix != w["repair"]:
            bad.append(f"{w['name']} repair stored {f.proposed_fix[:90]!r}")
        if w["repair"] is None and f.proposed_fix.strip():
            bad.append(f"{w['name']} has a repair it did not write: {f.proposed_fix[:60]!r}")
        if w["test"] is not None and f.falsifier_code.strip() != w["test"]:
            bad.append(f"{w['name']} test {f.falsifier_code.strip()[:50]!r}")
        if w["test"] is None and (f.falsifier_code or "").strip():
            bad.append(f"{w['name']} has a test it did not write: {f.falsifier_code.strip()[:50]!r}")
    for extra, f in got.items():
        bad.append(f"{extra} STORED BUT NOT DECLARED (sev {f.severity}, {f.description[:50]!r}, fix {f.proposed_fix[:40]!r})")
    print(f"{'ok  ' if not bad else 'BAD '} {label}  [{len(found)} stored]")
    for b in bad:
        print(f"       MISMATCH {b}")
    if verbose:
        print("       log:", " | ".join(l.strip() for l in out.getvalue().splitlines() if l.strip())[:500])
    return bad


if __name__ == "__main__":
    print("reader:", "had" if READER is HAD else "now")
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    total = n = 0
    for label, reply, wanted in CASES:
        if only and not any(o in label for o in only):
            continue
        n += 1
        total += bool(check(label, reply, wanted, "-v" in sys.argv))
    print(f"replies with a mismatch: {total} of {n}")
    if total:
        print("FALSIFIED: the reader stores something other than what was written")
