# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5092aa88710f508516cc2ae265adaa666a7b256ddf58ddaa6e49ed1e014287de
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(d): lines of the archive that the present reader takes for a verdict, sorted by what stands
right behind the verdict on the same line. Counts each archived run once (registers.py).

What it counts: (1) verdicts read from the NUMBER-FIRST form (`C0012: CHALLENGE`), which is new;
(2) of all verdict lines, those whose own next words take the verdict back or deny it
(`withdrawn`, `not`, `no longer`, `resolved`, `was`, `would`, `if`), so the line is a statement
ABOUT a verdict and none itself. Prints samples. Nothing is written.
"""
import collections
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
from registers import answers  # noqa: E402
import field_envelope as fe  # noqa: E402

DENIES = re.compile(r"\s*[*_`]*\s*(?:is\s+|was\s+|are\s+)?(withdrawn|not\b|no longer|resolved|"
                    r"answered|rejected|declined|unwarranted|unnecessary|would\b|if\b|only\b|"
                    r"cannot|n't|settled|dropped|retracted|refused|was\b|is\b)", re.I)
n_answers, kinds, denied, samples = 0, collections.Counter(), collections.Counter(), []
for path in answers():
    try:
        reply = json.loads(pathlib.Path(path).read_text(errors="replace")).get("response")
    except (OSError, ValueError):
        continue
    if not isinstance(reply, str):
        continue
    n_answers += 1
    since = (re.search(r"20\d{6}", pathlib.Path(path).name) or ["0"])[0] >= "20260901"
    for form, pattern, kw in (("keyword first", fe.VERDICT_LINE_RE, 1),
                              ("number first", fe._NUMBER_FIRST_RE, 2)):
        for m in pattern.finditer(reply):
            word = m[kw]
            kinds[form, since] += 1
            line_end = reply.find("\n", m.start())
            line = reply[m.start():line_end if line_end >= 0 else len(reply)]
            rest = reply[(m.end(kw) if form == "number first" else m.end(2)):
                         line_end if line_end >= 0 else len(reply)]
            if m[3] is None and DENIES.match(rest):
                denied[form, word, since] += 1
                if len(samples) < 400:
                    samples.append((form, word, since, pathlib.Path(path).parent.name,
                                    line.strip()[:150]))
print(f"{n_answers} stored answers")
for (form, since), n in sorted(kinds.items()):
    print(f"  verdict lines, {form}, {'since' if since else 'before'} September: {n}")
print("lines whose own next words deny or take back the verdict they are read as:")
for (form, word, since), n in sorted(denied.items()):
    print(f"  {form:14} {word:9} {'since' if since else 'before'} September: {n}")
shown = collections.Counter()
for form, word, since, run, line in samples:
    if word in ("CHALLENGE", "REOPEN") or form == "number first":
        if shown[form, word] < 6:
            shown[form, word] += 1
            print(f"    [{form} | {word} | {run}] {line}")
