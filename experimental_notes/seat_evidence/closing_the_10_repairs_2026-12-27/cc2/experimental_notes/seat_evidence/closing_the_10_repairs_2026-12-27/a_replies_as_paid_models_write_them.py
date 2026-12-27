# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cc9e0e074d94a776ba19b80542cc78f9fc6e21d8ffbb736ee488d4d515307c80
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: replies written as paid models send them, and what the reader STORES of each.

Counts, for each made-up reply, every declared finding whose stored name, severity, class,
words, repair or test differs from what was written, and every finding stored that was not
declared. Prints MISMATCH lines and a total; prints FALSIFIED where a written repair or a
written finding does not survive. Run from the repository root:

    CDSFL_SHADOW_LOG_DIR=/tmp/opus_shadow python3 <this file> [part of a label ...]
"""
import contextlib, io, json, os, pathlib, sys, time

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
from bench.runner_core import parse_findings  # noqa: E402
READER = parse_findings
from bench.endocrine import _apply_fix_to_source  # noqa: E402

SEAT = "S"


def blk(old, new, where="SEARCH m.py"):
    return f"<<<< {where}\n{old}\n====\n{new}\n>>>> REPLACE\n"


def emitted(where, old, new):
    return f"{f'<<<< SEARCH {where}'.rstrip()}\n{old}\n==== REPLACE\n{new}\n>>>>"


TEST = "from m import f\nassert f(**{'x': 1}) == 2, 'FALSIFIED: f is off by 1'"
MD_OLD = "**WARNING:** do not exceed 5 bar.\nThe valve opens at 6 bar."
MD_NEW = "**WARNING:** do not exceed 5 bar.\nThe valve opens at 4 bar."


def want(name, sev, cls, words, repair=None, test=None, file_text=None):
    return dict(name=f"{SEAT}_{name}", sev=sev, cls=cls, words=words, repair=repair,
                test=test, file_text=file_text)


CASES = []

# 1. ChatGPT: a JSON list in a fence, words round it, a repair holding **kw, a test in a string.
rows = [{"FINDING_ID": "F001", "SEVERITY": 0.85, "FLAW_CLASS": 2, "ABSTRACTION_INDEX": 0.4,
         "DESCRIPTION": "f adds 1 twice when called with keywords",
         "PROPOSED_FIX": blk("    return g(**kw) + 1", "    return g(**kw)"),
         "FALSIFIER": f"```python\n{TEST}\n```", "VERIFIED": True},
        {"FINDING_ID": "F002", "SEVERITY": 0.4, "FLAW_CLASS": 5, "ABSTRACTION_INDEX": 0.6,
         "DESCRIPTION": "the docstring claims p in [0, 1)", "PROPOSED_FIX": "", "VERIFIED": False}]
CASES.append(("ChatGPT json list in words", "I checked both.\n```json\n" + json.dumps(rows, indent=2)
              + "\n```\nNothing else.", [
    want("F001", 0.85, 2, "f adds 1 twice", emitted("m.py", "return g(**kw) + 1", "return g(**kw)"), TEST),
    want("F002", 0.4, 5, "the docstring claims")]))

# 2. Codex: the same list, cut off inside the 2nd finding.
whole = json.dumps(rows, indent=2)
CASES.append(("Codex json cut off", whole[:whole.index('"PROPOSED_FIX": ""') + 10], [
    want("F001", 0.85, 2, "f adds 1 twice", emitted("m.py", "return g(**kw) + 1", "return g(**kw)"), TEST),
    want("F002", 0.4, 5, "the docstring claims")]))

# 3. Codex: compact JSON on 1 line, TRUE in capitals (Python cannot read it).
compact = json.dumps(rows).replace("true", "TRUE")
CASES.append(("Codex json on 1 line with TRUE", compact, [
    want("F001", 0.85, 2, "f adds 1 twice", emitted("m.py", "return g(**kw) + 1", "return g(**kw)"), TEST),
    want("F002", 0.4, 5, "the docstring claims")]))

# 4. ChatGPT: a list with a title after the name and a comma too many.
rows4 = [{"finding_id": "F001", "title": "off by 1", "severity": 0.8, "flaw_class": 2,
          "description": "f adds 1 twice", "fix": blk("    return g(**kw) + 1", "    return g(**kw)")},
         {"finding_id": "F002", "title": "doc", "severity": 0.3, "flaw_class": 5,
          "description": "the docstring is wrong", "fix": ""}]
CASES.append(("ChatGPT json, title 2nd, comma too many",
              json.dumps(rows4, indent=2).replace('"fix": ""\n', '"fix": "",\n'), [
    want("F001", 0.8, 2, "f adds 1 twice", emitted("m.py", "return g(**kw) + 1", "return g(**kw)")),
    want("F002", 0.3, 5, "the docstring is wrong")]))

# 5. DeepSeek: numbered headings with its own fields below, a repair of a markdown target.
CASES.append(("DeepSeek headings, markdown repair",
              "### Finding 1: the valve threshold is wrong\n\n**Severity:** 0.85\n**Flaw class:** 3\n"
              "**FIND:** the text says 6 bar where the datasheet says 4\n**FIX:**\n"
              + blk(MD_OLD, MD_NEW, "SEARCH spec.md")
              + "\n### Finding 2: a unit is missing\n\nSEVERITY: 0.3\nFIND: bar or kPa is not said\n", [
    want("F001", 0.85, 3, "the text says 6 bar", emitted("spec.md", MD_OLD, MD_NEW),
         file_text=f"# Spec\n\n{MD_OLD}\n"),
    want("F002", 0.3, 1, "bar or kPa")]))

# 6. Gemini: labelled lines, a repair whose old text holds a bold upper-case label.
CASES.append(("Gemini labelled, bold label in old text",
              "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: 3\nDESCRIPTION: the threshold is 6 bar\n"
              "PROPOSED_FIX:\n" + blk(MD_OLD, MD_NEW, "SEARCH spec.md"), [
    want("F001", 0.8, 3, "the threshold is 6 bar", emitted("spec.md", MD_OLD, MD_NEW),
         file_text=f"# Spec\n\n{MD_OLD}\n")]))

# 7. A later round: a finding whose words recall an older finding of its own, with its severity.
CASES.append(("Codex labelled, a recalled name in the words",
              "FINDING_ID: F007\nSEVERITY: 0.8\nFLAW_CLASS: 2\n"
              "DESCRIPTION: the same off-by-1 as my round-1 finding (FINDING_ID: F003, SEVERITY: 0.6), "
              "now in g as well.\nPROPOSED_FIX:\n" + blk("    return h() + 1", "    return h()")
              + f"FALSIFIER:\n```python\n{TEST}\n```\n", [
    want("F007", 0.8, 2, "the same off-by-1", emitted("m.py", "return h() + 1", "return h()"), TEST)]))

# 8. Findings and verdicts mixed, and a repair sent again for 1 of the register.
CASES.append(("Gemini verdicts then findings",
              "CONFIRM C0012 | reproduced, the test fails on the file\n"
              "CHALLENGE C0013 | its repair edits the wrong line\n\n"
              "PROPOSED_FIX: C0012\n" + blk("x = 1", "x = 2")
              + "\nFINDING_ID: F001\nSEVERITY: 0.7\nFLAW_CLASS: 1\nDESCRIPTION: y is never reset\n"
              "PROPOSED_FIX:\n" + blk("y = 0", "y = None"), [
    want("F001", 0.7, 1, "y is never reset", emitted("m.py", "y = 0", "y = None"))]))

# 9. A seat numbering its findings F-1, F-2.
CASES.append(("ChatGPT labelled, names F-1 and F-2",
              "FINDING_ID: F-1\nSEVERITY: 0.9\nDESCRIPTION: the lock is never released\n\n"
              "FINDING_ID: F-2\nSEVERITY: 0.5\nDESCRIPTION: the log rotates too late\n", [
    want("F_1", 0.9, 1, "the lock is never released"),
    want("F_2", 0.5, 1, "the log rotates")]))

# 10. A parser's own test: labelled finding whose test quotes a JSON row of findings.
quoted = '[{"FINDING_ID": "F009", "SEVERITY": 0.9, "DESCRIPTION": "x"}]'
CASES.append(("Codex labelled, its test quotes JSON findings",
              "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: 2\nDESCRIPTION: a bracket in words loses the list\n"
              "FALSIFIER:\n```python\nfrom runner_core import parse_findings\n"
              f"out = parse_findings('S', 0, '{quoted} and [0, 1)')\n"
              "assert out, 'FALSIFIED: none read'\n```\n", [
    want("F001", 0.8, 2, "a bracket in words")]))

# 11. A heading, a location line, then the seat's own name.
CASES.append(("Gemini heading, a location, its own name",
              "### Finding 1: off by 1 in f\n**Location:** `m.py:12`\n**FINDING_ID:** F001\n"
              "**SEVERITY:** 0.8\n**FIND:** f adds 1 twice\n", [
    want("F001", 0.8, 1, "f adds 1 twice")]))

# 12. 2 JSON lists: findings, and then 1 more under its own heading.
CASES.append(("ChatGPT 2 json lists",
              "```json\n" + json.dumps(rows[:1], indent=2) + "\n```\n\nAnd 1 more:\n```json\n"
              + json.dumps([dict(rows[1], FINDING_ID="F003")], indent=2) + "\n```\n", [
    want("F001", 0.85, 2, "f adds 1 twice", emitted("m.py", "return g(**kw) + 1", "return g(**kw)"), TEST),
    want("F003", 0.4, 5, "the docstring claims")]))

# 13. DeepSeek: a thinking block, then labelled findings with severity in words.
CASES.append(("DeepSeek thinking, word severity",
              "<think>F001 might be a duplicate of C0004. FINDING_ID: F001 is new.</think>\n"
              "FINDING_ID: F001\nSEVERITY: high\nFLAW_CLASS: 4\nDESCRIPTION: the cache key omits the seed\n", [
    want("F001", 0.75, 4, "the cache key omits the seed")]))


def check(label, reply, wanted, verbose=False):
    out = io.StringIO()
    t0 = time.perf_counter()
    with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out):
        found = READER(SEAT, 0, reply)
    took = time.perf_counter() - t0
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
        if not f.description.startswith(w["words"]):
            bad.append(f"{w['name']} words {f.description[:50]!r}")
        if w["repair"] is not None and f.proposed_fix != w["repair"]:
            bad.append(f"{w['name']} repair stored {f.proposed_fix[:90]!r}")
        if w["repair"] is None and f.proposed_fix.strip():
            bad.append(f"{w['name']} has a repair it did not write: {f.proposed_fix[:60]!r}")
        if w["test"] is not None and f.falsifier_code.strip() != w["test"]:
            bad.append(f"{w['name']} test {f.falsifier_code.strip()[:50]!r}")
        if w["file_text"] is not None:
            try:
                applied = _apply_fix_to_source(w["file_text"], f.proposed_fix)
            except Exception as exc:          # noqa: BLE001
                applied = f"raised {exc!r}"
            if applied != w["file_text"].replace(MD_OLD, MD_NEW):
                bad.append(f"{w['name']} repair does not apply to the file: {str(applied)[:60]!r}")
    for extra in got:
        bad.append(f"{extra} STORED BUT NOT DECLARED ({got[extra].description[:40]!r})")
    print(f"{'ok  ' if not bad else 'BAD '} {label}  [{took:.3f} s, {len(found)} stored]")
    for b in bad:
        print(f"       MISMATCH {b}")
    if verbose:
        print("       log:", " | ".join(l.strip() for l in out.getvalue().splitlines() if l.strip())[:600])
    return bad


if __name__ == "__main__":
    if "--published" in sys.argv or "--joint" in sys.argv:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from three_readers import READERS
        READER = READERS["published" if "--published" in sys.argv else "joint"].parse_findings
        print("reader:", "published" if "--published" in sys.argv else "joint")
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
