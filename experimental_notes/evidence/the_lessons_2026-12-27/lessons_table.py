"""Write resources/WORKING_LESSONS.md from lessons.json beside this file, after checking that every file named exists.

python3 lessons_table.py            prints what it would write and the counts
python3 lessons_table.py --write    writes it
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = json.loads((HERE / "lessons.json").read_text(encoding="utf-8"))
PATH = re.compile(r"(?:bench|scripts|hooks|docs|resources|experimental_notes)/[\w./\-]+\w|README\.md|\.claude/CLAUDE\.md")
KINDS = (
    ("BUILT", "Built into code or a test",
     "The file named does it or refuses the opposite. '1 instance' means: built for the case that taught it, not for every case; 'in part' names what is still missing."),
    ("WAITS", "Built, and waiting for the runner's next change",
     "Tested and reviewed; applied before the first paid run."),
    ("WRITTEN", "Written into an instruction or a document",
     "Nothing refuses the opposite; whoever works here has to follow it."),
    ("NOTE ONLY", "So far only a line in this list",
     "Habits of work that no file of the project carries."),
)


def tidy(where: str) -> str:
    return PATH.sub(lambda m: f"`{m.group(0)}`", where)


missing = sorted({p for x in DATA["lessons"] for p in PATH.findall(x["where"]) if not (ROOT / p).exists()})
assert not missing, f"named and not there: {missing}"
count = {k: sum(x["kind"] == k for x in DATA["lessons"]) for k, _, _ in KINDS}
assert sum(count.values()) == len(DATA["lessons"])
out = [
    "# The working lessons, and where each one lives",
    "",
    f"Date: {DATA['read_on']}, GMT. Written for outside readers.",
    "",
    f"This is the public copy of the working lessons that the project's assistant keeps as private notes: {len(DATA['lessons'])} "
    "lessons, 1 line each, with the file that carries it where a file does. On 27 December 2026 3 readers shared the notes, so that each "
    "note was read by 1 of them, who looked its carrier up in the code; a 4th reader checked a sample of 51 lines against the code. **R** marks a lesson about running an experiment.",
    "",
    f"{count['BUILT']} are built into code or a test, {count['WAITS']} are built and wait for the runner's next change, "
    f"{count['WRITTEN']} are written into an instruction or a document, and {count['NOTE ONLY']} stand only here. Left out: "
    f"{DATA['left_out']['private']} private notes, {DATA['left_out']['outdated']} that are out of date or belong elsewhere, and "
    f"{DATA['left_out']['a habit of typing']} about a habit of typing.",
    "",
    "A lesson built into the start of the simulated runs did not reach the start of a paid run until 27 December 2026. "
    "`bench/paid_start.py` carries the steps of the start now. What a paid run still lacks stands in the ticket store, and in "
    "`experimental_notes/evidence/the_lessons_2026-12-27/paid_against_simulated.md`.",
]
for kind, title, words in KINDS:
    out += ["", f"## {title} ({count[kind]})", "", words, ""]
    out += [f"- {'**R** ' if x['for_the_runners'] else ''}{x['lesson']}{' (' + tidy(x['where']) + ')' if x['where'] else ''}"
            for x in DATA["lessons"] if x["kind"] == kind]
out += ["", "Made from `experimental_notes/evidence/the_lessons_2026-12-27/lessons.json` by `lessons_table.py` in the same folder.", "",
        "Written under CDSFL note standard v2.0 (26 November 2026).", ""]
text = "\n".join(out)
target = ROOT / "resources" / "WORKING_LESSONS.md"
if "--write" in sys.argv:
    target.write_text(text, encoding="utf-8")
print(count, len(text), "characters", "written" if "--write" in sys.argv else "not written")
