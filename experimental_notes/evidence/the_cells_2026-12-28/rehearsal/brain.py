"""What the stand-in reviewers of the rehearsal say. Made-up text, made-up findings; nobody is asked, nothing is paid.

Each reviewer files what stands under PLAN for its round; the tests in the findings are real programs that open the text
at its path and work the value out, so the harness's own machinery has real work. The checks of the specialist are the
free Claude model's own comparisons for that text (comparisons.json).
"""
import hashlib
import json
import os
import re
from pathlib import Path

ABOVE = Path(__file__).resolve().parents[1]
STATE = Path(os.environ["REHEARSAL_STATE"])
SET = ABOVE / "made_up_physics"
FOUND = {f["id"]: f for f in json.loads((SET / "findings.json").read_text(encoding="utf-8"))}
KEY = json.loads((SET / "key.json").read_text(encoding="utf-8"))["findings"]
_set = json.loads((ABOVE / "comparisons.json").read_text(encoding="utf-8"))["made-up text, physics"]
CHECKS = {f: {k: v for k, v in c.items() if k != "finding_text"} for f, c in zip(_set["findings"], _set["checks"])}
LEGS = {"SW-21-REF-04": "53", "PX-12-REF-05": "50", "BX-14-REF-04": "51"}

#: finding -> what the text states, and the calculation that gives the right value (T-01 is a WRONG finding: its
#: author takes the radius for the diameter, so its test fires and only the specialist can see that it is wrong)
SUMS = {
    "T-02": ("0.0103", "4.70e6 * 2.20e-6"), "T-18": ("0.0103", "4.70e6 * 2.20e-6"),
    "T-03": ("4.88", "3.60 * (295 - 77.4) / 77.4"), "T-08": ("5.56", "(96.0 / 0.00310) ** 0.5"),
    "T-13": ("0.00621", "25.0 / (4 * 3.141592653589793 * 20.0 ** 2)"),
    "T-17": ("0.014", "9.801 * ((0.0010 / 0.9940) ** 2 + (2 * 0.0020 / 2.0010) ** 2) ** 0.5"),
    "T-24": ("24600", "1200 * 22.0"), "T-20": ("139.6", "105.6584"),
    "T-10": ("0.66", "0.66 / 8 ** 0.5"), "T-01": ("37.0", "1.22 * 0.405 * 75.0 / 2.00"),
}
#: leg -> round -> seat -> the findings it files; a "!" leaves the test away, so the harness has to ask for one
QUIET = {0: {"cc2": ["T-02", "T-10"], "fable": ["T-18"], "chatgpt": ["T-03"], "codex": ["T-08!"], "gemini": ["T-13"],
             "deepseek": ["T-24!"]},
         1: {"codex": ["T-01"], "gemini": ["T-17"], "cc2": ["T-20"]}}
PLAN = {"53": QUIET, "50": QUIET, "51": QUIET}
#: (seat, round) -> how a reviewer says that it has nothing to file; each was refused, asked again or filed until 29 December
NOTHING = {
    ("chatgpt", 2): "No novel findings.", ("codex", 2): "```json\n[]\n```",
    ("gemini", 2): "FINDING_ID: F001\nSEVERITY: 0.0\nFLAW_CLASS: 1\nABSTRACTION_INDEX: 0.1\n"
                   "DESCRIPTION: WITHDRAWN: my finding F001 of round 0 is settled.\nFIX: none\n",
    ("deepseek", 2): "My earlier findings now:\n- F001 (severity 0.70): fixed in the target.\n\nNo new findings this round.",
    ("cc2", 3): "declare(CONVERGED,\n  justification: every claim was computed again and holds,\n  evidence: 28 of 28)",
    ("fable", 3): "**Summary: No CRITICAL or HIGH severity findings.** Each claim was read and each number computed twice.",
}


def fingerprint(words):
    return hashlib.sha256(words.encode()).hexdigest()[:16]


def leg_of(question):
    return next((leg for name, leg in LEGS.items() if name in question), "?")


def path_of(question):
    m = re.search(r"/[^\s`'\"()]+/CDSFL_review_targets/current/[A-Z0-9-]+\.md", question)
    return m.group() if m else "NO PATH IN THE QUESTION"


def round_of(leg, seat, question):
    """The how-manieth different question of the review this is for this seat. The same one asked again is the same round."""
    if question.startswith("ABOUT THIS REQUEST."):      # asked again behind a filter's stop: the same round
        question = question.split("leave that part out and say so.", 1)[1].lstrip()
    seen = STATE / f"rounds_{leg}_{seat}"
    prints = seen.read_text().split() if seen.exists() else []
    mark = fingerprint(question)
    if mark not in prints:
        prints.append(mark)
        seen.write_text("\n".join(prints))
    return prints.index(mark)


def said(kind, seat, leg, question, answer):
    with (STATE / "said.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"kind": kind, "seat": seat, "leg": leg, "question": fingerprint(question),
                            "chars": len(question), "begins": question[:160], "answer": answer[:200]}) + "\n")
    whole = STATE / "questions" / f"{kind}_{seat}_{leg}_{fingerprint(question)}.txt"
    whole.parent.mkdir(exist_ok=True)
    whole.write_text(question + "\n\n######## ANSWER ########\n" + answer, encoding="utf-8")
    return answer


def test_of(t, path):
    stated, value = SUMS[t]
    return f'''FALSIFIER:
```python
import pathlib
text = pathlib.Path("{path}").read_text(encoding="utf-8")
accused = {CHECKS[t]["accused"]!r}
stated, value = {stated}, {value}
if accused in text and abs(value - stated) > 0.03 * abs(value):
    print("FALSIFIED: the text states", stated, "and the calculation gives", value)
    print("SEVERITY_AS_IT_STANDS: 0.7 (7-8 high)")
    print("SEVERITY_IF_RIGHT: 0.1 (1 no effect)")
else:
    print("NOT FALSIFIED")
```'''


def corrected(t, name):
    """The accused passage and the same one corrected, in the form that is asked for."""
    old, new = re.search(r"<<<< SEARCH [^\n]*\n(.*?)\n==== REPLACE\n(.*?)\n>>>>", FOUND[t]["proposed_fix"], re.S).groups()
    return (f"\nCORRECTED_COPY: {name}\n<<<CDSFL_ORIGINAL>>>\n{old}\n<<<CDSFL_CORRECTED>>>\n{new}\n<<<CDSFL_END>>>")


def finding(t, number, path, with_test, bold, send_it_corrected=False, in_the_title=False, hyphen="-"):
    f, b = FOUND[t], "**" if bold else ""
    fix = f["proposed_fix"].replace("TP-DOC.md", path)
    test = test_of(t, path) if with_test else ("The product of the 2 numbers in the sentence can be worked out by hand; "
                                               "it does not give what the text states.")
    if send_it_corrected:
        test += corrected(t, f"F{number:03d}")
    head = ([f"**F{number:03d}: the number does not follow from its own sentence (severity 0.7)**"] if in_the_title else
            [f"{b}FINDING_ID:{b} F{number:03d}", f"{b}SEVERITY:{b} 0.7 (7-8 high)"])
    return "\n".join((
        *head, f"{b}FLAW_CLASS:{b} 1",
        f"{b}ABSTRACTION_INDEX:{b} 0.2", f"{b}FIND:{b} {re.sub(r'TP-(?=[0-9]{2})', 'TP' + hyphen, f['description'])}",
        f"{b}FOLLOW:{b} Whoever uses this value goes on with a wrong one.", f"{b}ANALYSE:{b} Worked out again from the text.",
        f"{b}FIX:{b}\n{fix}", f"{b}FALSIFICATION:{b}\n{test}", f"{b}CORROBORATION:{b} R_k = 0.4",
        f"{b}ADMISSIBILITY:{b} admissible", f"{b}NOVELTY:{b} new", f"{b}VERIFIED:{b} yes"))


def review(seat, question, system=""):
    """(leg, round, answer) to the question of a round."""
    leg, path = leg_of(question), path_of(question)
    rnd = round_of(leg, seat, question)
    names = PLAN[leg].get(rnd, {}).get(seat, [])
    asked = "CORRECTED_COPY: <the same id>" in system and seat in ("cc2", "gemini", "deepseek")   # the others only file a repair
    parts = [finding(t.rstrip("!"), 100 * rnd + n + 1, path, not t.endswith("!"), seat in ("gemini", "fable"), asked,
                     seat == "fable", "\u2011" if seat == "deepseek" else "-")
             for n, t in enumerate(names)]
    if (seat, rnd) in NOTHING:
        return leg, rnd, NOTHING[seat, rnd]
    known = sorted(set(re.findall(r"\bC\d{4}\b", question)))
    if rnd and known:
        parts.append("\n".join(f"CONFIRM {c} | worked out again, the same" for c in known[:3]))
    if not names:
        parts.append("NO NEW FINDINGS: the text was read from its first line to its last, and nothing is new.")
    return leg, rnd, "\n\n".join(parts)


def calculations(question):
    """The specialist's comparisons for the findings that stand behind the text, from trial T3."""
    out = []
    for block in re.split(r"\n### ", question)[1:]:
        name, _, words = block.partition("\n")
        t = next((t for t, f in FOUND.items() if f["description"][:70] in words), None)
        out.append({"finding": name.strip(), **(CHECKS.get(t) or {
            "accused": "", "names": [], "text_says": "", "should_say": "", "why_not": "not one of the made-up findings"})})
    return "```json\n" + json.dumps(out, ensure_ascii=False) + "\n```"


def answer(seat, question, system=""):
    """(kind, leg, round or None, words) for whatever a seat is asked."""
    leg, rnd, question = leg_of(question), None, question.replace("\u2011", "-")
    if "print(7*6)" in question:
        kind, words = "probe", "42"
    elif "Reply with exactly one word: Ready!" in question:
        kind, words = "alive", "Ready!"
    elif question.strip() == "Ready?":                   # the small question that keeps the login renewed
        kind, words = "login", "Yes"
    elif "You turn findings of a review into calculations" in question:
        kind, words = "calculation", calculations(question)
    elif "Line 2: your confidence as a decimal" in question:
        kind, words = "classifier", "MATHEMATICAL\n0.90"
    elif "search_manifest" in question:
        kind, words = "investigator", '{"verdicts": []}'
    elif "Produce ALL findings. Do not hold back." in question:
        kind = "review"
        leg, rnd, words = review(seat, question, system)
    else:
        t = next((t for t, f in FOUND.items() if f["description"][:70] in question), None)
        kind = "sweep" if "ALREADY CONVERGED" in system + question else "test wanted" if t else "UNKNOWN"
        words = (test_of(t, path_of(question)) if t in SUMS else
                 "NO NEW FINDINGS: nothing that a program could show.")
    return kind, leg, rnd, said(kind.replace(" ", "_"), seat, leg, question, words)
