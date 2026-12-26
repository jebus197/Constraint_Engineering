#!/usr/bin/env python3
"""WHICH OF GEORGE'S ADVISORIES HAS THE PROJECT ACTUALLY ADOPTED?

★ WHY IT EXISTS, and the measurement is the reason. George asked twice --
2026-11-26 and again the same day -- whether the industry-best-practice
advisories were being used, and whether the resource should be MECHANISED
because instructions in plain sight get overlooked. Measured before this script
was written: **0 of 4 advisories in `Responses/` were cited by name anywhere in
the repository.** 1 of the 4 had been assessed in substance (the board-policy
advisory of 2026-11-23, whose central 3-hour claim was measured and found false
of the commit gate) but it too was never cited, so nothing could tell an
assessed advisory from an ignored one.

★ HIS OWN RULING SETTLES WHY A CLAUDE.md LINE IS NOT ENOUGH, verbatim from the
`no-word-numbers` ruling: *"The failure was never the absence of a rule or a
checker; it was never running the checker."* An advisory that depends on being
remembered is an addition wired to nothing, which `additive-standard` forbids in
its symmetric form.

★ WHAT COUNTS AS ADOPTION, stated so the predicate can be argued with. An
advisory is ADOPTED when its filename stem is cited somewhere in the tracked
repository -- a CLAUDE.md section, a note, a script docstring, a task entry.
That is deliberately a LOW bar: it does not claim the advice was followed, only
that the advisory was READ AND ANSWERED somewhere a reader can find. A high bar
would need a judgement per instruction, and a text classifier over a living
record is a snapshot this project has already measured wrong in both directions.

★ WHAT IT DOES NOT DO. It does not decide whether the advice was GOOD. The
2026-11-23 advisory contained a figure that was false of the instrument it
described, so adoption is not agreement -- `Board_Policy_The_Answer_2026-11-23.md`
records the refutation and that is what adoption looks like.

HYPOTHESIS: citing the stem is a sufficient adoption marker, because answering an
advisory in writing necessarily names it.
FALSIFIED BY: an advisory answered in substance with no mention of its name --
which is exactly the 2026-11-23 case, so the bar is reported as a LOWER BOUND on
adoption rather than as a verdict.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break


RESPONSES = pathlib.Path.home() / "Developer_Projects" / "Responses"
#: Advisory file names. `~$` excludes Microsoft Word lock files, which are not
#: advisories and which this project has already mistaken for content once.
_ADVISORY = re.compile(r"advisor", re.I)
#: A numbered section heading inside an advisory, so the instruction COUNT is
#: derived from the file rather than guessed at.
#:
#: ★ 2 FORMS, NOT 1 -- FOUND 2026-12-09 WHEN HE ASKED WHETHER THIS MECHANISM
#: STILL WORKS. `_SECTION_TEXT` matches the PLAIN-TEXT advisories, whose
#: headings read `2. COMPULSORY PROCESS RULES` in capitals. It cannot match a
#: MARKDOWN heading: `## 2. Compulsory Process Rules` begins with `#`, which
#: `^\s*` does not admit, and its title is mixed case. Measured over the 7
#: live advisories: the text form alone saw 26 of 36 numbered sections, and all
#: 10 it missed were in ONE file --
#: `Orchestrator_Advisory_Standing_Rules_and_B20_2026-12-01.md`, the advisory
#: that carries the COMPULSORY PROCESS RULES. It reported 0 sections there, so
#: `assessed`'s `max(1, n_sections)` floor reduced the requirement from a
#: verdict per section to a SINGLE verdict. The assessment happens to record
#: 11, so nothing was lost -- but the check was vacuous, and this file's own
#: banner says "ADOPTION NOW REQUIRES A VERDICT PER SECTION, not a mention".
#: A predicate weaker than the sentence printed beside it is the exact defect
#: this file was built to catch, committed by its own author.
_SECTION_TEXT = re.compile(r"^\s*(\d+)\.\s+[A-Z][A-Z —,'\-]{6,}", re.M)
#: An ATX heading whose title STARTS with a dotted number: `## 4. Mechanical`,
#: `### 2.1 Material-Impact Rule`. The number is captured so containers can be
#: removed below; the title is not inspected for case, because markdown
#: headings are written in sentence case by convention.
_SECTION_MD = re.compile(r"^#{1,6}\s+(\d+(?:\.\d+)*)\.?\s+\S", re.M)


def section_numbers(text: str) -> set[str]:
    """The advisory's numbered sections, as a SET of their numbers.

    ★ A CONTAINER IS NOT AN INSTRUCTION, and excluding it is a correction
    rather than a weakening. `## 2. Compulsory Process Rules` exists only to
    introduce 2.1 to 2.5; it states no rule of its own, so demanding a verdict
    for it would demand a verdict on a heading. A number is a container when
    another number in the same file extends it by a DOT -- `2` against `2.1`.
    The dot matters: `1` is not a container of `11`.

    A SET and not a count, so a heading that appears twice is 1 section.
    """
    got = set(_SECTION_TEXT.findall(text)) | set(_SECTION_MD.findall(text))
    return {n for n in got
            if not any(o != n and o.startswith(n + ".") for o in got)}


def advisories() -> list[pathlib.Path]:
    if not RESPONSES.is_dir():
        return []
    return sorted(p for p in RESPONSES.iterdir()
                  if p.is_file() and _ADVISORY.search(p.name)
                  and not p.name.startswith("~$"))


def cited(stem: str) -> list[str]:
    """Tracked files citing this advisory's stem. Executed, not assumed."""
    r = subprocess.run(["git", "grep", "-l", "-F", stem], cwd=REPO,
                       capture_output=True, text=True, timeout=120)
    #: git grep exits 1 when it finds nothing, which is NOT an error. Any other
    #: non-zero code IS, and must not be reported as "nothing found" --
    #: `a fail-safe must not be recorded as a fact`.
    if r.returncode not in (0, 1):
        raise SystemExit(
            f"REFUSING TO REPORT: `git grep` exited {r.returncode}, so adoption "
            f"is UNKNOWN rather than absent. stderr: {r.stderr.strip()[:200]!r}")
    return [l for l in r.stdout.split("\n") if l.strip()
            and not l.startswith("bench/logs/")]


#: An assessment records a VERDICT per numbered section. The vocabulary is
#: closed on purpose: a free-text note would let any prose count.
_VERDICT = re.compile(
    r"^##\s+Section\s+[\w.]+\b[^\n]*\b(ADOPTED|REFINED|REFUTED|DEFERRED)\b",
    re.M)
ASSESSMENTS = REPO / "experimental_notes" / "advisories"


def assessed(stem: str, n_sections: int) -> tuple[bool, str]:
    """Is there a RECORDED VERDICT for each of the advisory's numbered sections?

    ★ CITATION WAS NEVER ADOPTION, AND THIS FILE SAID OTHERWISE FOR 5 DAYS.
    Its own definition read: "an advisory is ADOPTED when its filename stem is
    cited somewhere in the tracked repository". So all 4 earlier advisories
    reported ADOPTED purely because `.claude/CLAUDE.md` mentions them by name,
    and 1 of those 4 was recorded IN THAT SAME FILE as "NOT YET ANSWERED ...
    read but not yet assessed section by section".

    THE WORD IN THE OUTPUT ASSERTED FAR MORE THAN THE PREDICATE TESTED. The
    founder found it before this checker did, on 2026-12-01: he said he was not
    convinced the advisory work "ever got further than that sessions scratch
    pad". He was right, and the instrument built to catch unadopted advice was
    itself reporting mentions as adoption -- the same shape as a guard whose
    message recites a measurement it never consulted.

    SO ADOPTION NOW REQUIRES BOTH: the stem is cited, AND a committed
    assessment records a verdict for every numbered section the advisory
    carries. `max(1, n_sections)` because an advisory whose section markers this
    file cannot parse still owes at least 1 verdict; 0 of 0 must not pass.
    """
    f = ASSESSMENTS / f"ASSESSMENT_{stem}.md"
    if not f.is_file():
        return False, f"no assessment at {f.relative_to(REPO)}"
    try:
        verdicts = len(_VERDICT.findall(f.read_text(errors="replace")))
    except OSError as exc:
        return False, f"assessment unreadable: {exc}"
    need = max(1, n_sections)
    if verdicts < need:
        return False, f"{verdicts} verdict(s) recorded for {need} section(s)"
    return True, f"{verdicts} verdict(s) recorded"


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any advisory is unadopted, for a gate")
    ap.add_argument("--brief", action="store_true",
                    help="one line, for injection into a turn")
    a = ap.parse_args()

    adv = advisories()
    if not adv:
        print(f"no advisory files under {RESPONSES}", file=sys.stderr)
        return 0 if not a.check else 1

    rows = []
    for p in adv:
        stem = p.stem
        where = cited(stem)
        try:
            n_sections = len(section_numbers(p.read_text(errors="replace")))
        except OSError:
            n_sections = 0
        ok_assessed, why_assessed = assessed(stem, n_sections)
        rows.append((p.name, stem, n_sections, where, ok_assessed, why_assessed))

    #: ADOPTED = cited AND assessed. Citation alone is a mention.
    unadopted = [r for r in rows if not (r[3] and r[4])]

    if a.brief:
        print(f"[advisories] {len(rows) - len(unadopted)} of {len(rows)} adopted; "
              f"unadopted: {', '.join(r[1][:46] for r in unadopted) or 'none'}")
        return 0

    print("GEORGE'S ADVISORIES, AND WHETHER THE REPOSITORY ANSWERS THEM")
    print(f"  advisory files found     : {len(rows)}  (under {RESPONSES})")
    print(f"  CITED and ASSESSED       : {len(rows) - len(unadopted)}")
    print(f"  not fully answered       : {len(unadopted)}")
    #: ★ THE LABELS USED TO SAY "cited somewhere" / "NOT cited anywhere" while
    #: the counts had become cited-AND-assessed. A summary line that names a
    #: different quantity from the one it prints is the defect this whole file
    #: exists to catch, committed inside the fix for it.
    print()
    for name, stem, n, where, ok_assessed, why_assessed in rows:
        mark = "ADOPTED  " if (where and ok_assessed) else "UNADOPTED"
        print(f"  [{mark}] {name}")
        print(f"              {n} numbered section(s)")
        print(f"              assessment: {why_assessed}")
        for w in where[:4]:
            print(f"              cited by {w}")
        if len(where) > 4:
            print(f"              ... and {len(where) - 4} more")
        if not where:
            print("              NOT CITED by any tracked file")
    if unadopted:
        print()
        print("★ AN UNADOPTED ADVISORY IS NOT EVIDENCE THAT THE ADVICE IS WRONG.")
        print("  It is evidence that nothing in the repository answers it, so no")
        print("  reader can tell whether it was weighed or missed. Answer it in")
        print("  writing -- adopting, refining or refuting it -- and name it.")
        print()
        print("  ADOPTION NOW REQUIRES A VERDICT PER SECTION, not a mention.")
        print("  Write experimental_notes/advisories/ASSESSMENT_<stem>.md with a")
        print("  `## Section <id> ... ADOPTED|REFINED|REFUTED|DEFERRED` heading")
        print("  for each numbered section the advisory carries.")
    return 1 if (a.check and unadopted) else 0


if __name__ == "__main__":
    raise SystemExit(main())
