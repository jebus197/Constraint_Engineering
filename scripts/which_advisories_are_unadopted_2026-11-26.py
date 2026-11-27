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
from _cli_help import answer_help  # noqa: E402

answer_help(__doc__, __file__, takes_no_arguments=False)

RESPONSES = pathlib.Path.home() / "Developer_Projects" / "Responses"
#: Advisory file names. `~$` excludes Microsoft Word lock files, which are not
#: advisories and which this project has already mistaken for content once.
_ADVISORY = re.compile(r"advisor", re.I)
#: A numbered section heading inside an advisory, so the instruction COUNT is
#: derived from the file rather than guessed at.
_SECTION = re.compile(r"^\s*(\d+)\.\s+[A-Z][A-Z —,'\-]{6,}", re.M)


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
            n_sections = len(_SECTION.findall(p.read_text(errors="replace")))
        except OSError:
            n_sections = 0
        rows.append((p.name, stem, n_sections, where))

    unadopted = [r for r in rows if not r[3]]

    if a.brief:
        print(f"[advisories] {len(rows) - len(unadopted)} of {len(rows)} adopted; "
              f"unadopted: {', '.join(r[1][:46] for r in unadopted) or 'none'}")
        return 0

    print("GEORGE'S ADVISORIES, AND WHETHER THE REPOSITORY ANSWERS THEM")
    print(f"  advisory files found : {len(rows)}  (under {RESPONSES})")
    print(f"  cited somewhere      : {len(rows) - len(unadopted)}")
    print(f"  NOT cited anywhere   : {len(unadopted)}")
    print()
    for name, stem, n, where in rows:
        mark = "ADOPTED  " if where else "UNADOPTED"
        print(f"  [{mark}] {name}")
        print(f"              {n} numbered section(s)")
        for w in where[:4]:
            print(f"              cited by {w}")
        if len(where) > 4:
            print(f"              ... and {len(where) - 4} more")
    if unadopted:
        print()
        print("★ AN UNADOPTED ADVISORY IS NOT EVIDENCE THAT THE ADVICE IS WRONG.")
        print("  It is evidence that nothing in the repository answers it, so no")
        print("  reader can tell whether it was weighed or missed. Answer it in")
        print("  writing -- adopting, refining or refuting it -- and name it.")
    return 1 if (a.check and unadopted) else 0


if __name__ == "__main__":
    raise SystemExit(main())
