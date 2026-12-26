# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 45b1433c1e4153a6b0693a1864c71f964d604772f9d02d7f6d0d26d7752ce2b5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qg22: the smallest repair of the comment form, TRIED ON THE LOADED MODULE ONLY.

`hooks/chunk_the_board.py` is NOT edited (this seat may not). The real module is loaded
and its `_would_start` is replaced IN MEMORY by a copy that differs in 1 line: the
question "is this a part of the run" is asked of the segment with its comment taken off,
which is what `_whole_suite` in the same file already does before it looks for file
names. Every command of `qg22_feed_the_hook_the_forms.py` (read from its source, not
retyped) and the 16 comment commands are then judged by the hook as it stands and by the
hook with that 1 line, and the verdicts are compared.

THE REPAIR HOLDS when the only verdicts that change are the comment commands, each from
allowed to refused. It prints FALSIFIED otherwise.

usage: python3 -B qg22_the_1_line_repair_tried_in_memory.py <repository root>
"""
import ast, importlib.util, json, os, pathlib, re, shutil, sys, tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path(tempfile.mkdtemp(prefix="qg22_home_")).resolve()
os.environ["HOME"] = str(HOME)
TINY = HOME / "Developer_Projects" / "Constraint_Engineering"
(TINY / "bench" / "tests").mkdir(parents=True)
for name in ("test_alpha.py", "test_the_one.py", "test_zeta.py"):
    (TINY / "bench" / "tests" / name).write_text("", encoding="utf-8")
os.chdir(TINY)
spec = importlib.util.spec_from_file_location("hook", ROOT / "hooks" / "chunk_the_board.py")
hook = importlib.util.module_from_spec(spec); spec.loader.exec_module(hook)

tree = ast.parse((HERE / "qg22_feed_the_hook_the_forms.py").read_text(encoding="utf-8"))
forms = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
             and getattr(n.targets[0], "id", "") == "FORMS")
plain = [e.elts[1].value for e in forms.elts]
BARE = ["python3 scripts/chunked_suite_2026-11-30.py", "python3 scripts/chunked_board_2026-11-30.py",
        "python3 scripts/chunked_board_2026-11-30.py --resume-from auto",
        "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q"]
COMMENTS = ["# after the repair to bench/tests/test_alpha.py", "# the whole of it, not --only",
            "# see --help for the flags", "# as --list showed"]
commented = [f"{b}  {c}" for b in BARE for c in COMMENTS]
WORDS = "yes please run the full suite today, all of it"
T = HOME / "session.jsonl"
T.write_text(json.dumps({"type": "user", "origin": {"kind": "human"}, "message": {"content": WORDS},
                         "timestamp": "2026-12-24T09:00:00.000Z"}) + "\n", encoding="utf-8")
agreed = [f'# SUITE-AGREED: "{WORDS}"\npython3 scripts/chunked_suite_2026-11-30.py',
          f'# SUITE-AGREED: "{WORDS}"\npython3 scripts/chunked_suite_2026-11-30.py  # after bench/tests/test_alpha.py',
          f'# SUITE-AGREED: "{WORDS}"\npython3 scripts/chunked_board_2026-11-30.py  # not --only']
every = [(c, None) for c in plain + commented] + [(c, T) for c in agreed]


def verdicts():
    return [hook.verdict(c, t)[0] for c, t in every]


def with_1_line(segments, whole):
    kinds = set()
    for seg in segments:
        if hook._WHOLE_BOARD_COMMIT.search(seg):
            kinds.add("BOARD")
        elif hook._PART_OF_IT.search(re.sub(r"\s#.*", "", seg)):     # <- THE 1 LINE: not in a comment
            continue
        elif (seg in whole or hook._DIR_SUITE.search(seg) or "--with-suite" in seg
              or hook._is_a_launch(seg, hook._SUITE_BY_NAME)):
            kinds.add("SUITE")
        elif hook._is_a_launch(seg):
            listed = "chunked_board" in seg or "CDSFL_CHUNK_FILES=" in seg
            kinds.add("BOARD" if listed else "SUITE")
    return kinds


before = verdicts()
hook._would_start = with_1_line
after = verdicts()
changed = [(c, b, a) for (c, _t), b, a in zip(every, before, after) if a != b]
print(f"{len(every)} commands judged twice: {len(plain)} of the table, {len(commented)} with a comment, "
      f"{len(agreed)} that quote his words")
print(f"verdicts that change with the 1 line: {len(changed)}")
for c, b, a in changed:
    print(f"    {'allowed' if b == 0 else 'REFUSED'} -> {'allowed' if a == 0 else 'REFUSED'}  "
          + c.replace("\n", " // ")[:150])
#: WHICH COMMANDS CARRY A COMMENT AFTER THE COMMAND ITSELF. My first version of this line
#: counted only the 16 built here and so printed FALSIFIED on a run in which every change
#: was a comment command going from allowed to refused: 3 commands of the table carry such
#: a comment too, and so does the last of the 3 that quote his words (words for a suite,
#: the board runner). The set is now taken from the commands themselves.
carries = [c for c, _t in every if re.search(r"\S\s+#", c.split("\n")[-1])]
still = [c for (c, _t), a in zip(every, after) if c in carries and a == 0]
print(f"commands that carry a comment after the command: {len(carries)}; still allowed with the "
      f"1 line: {len(still)}")
for c in still:
    print("    still allowed: " + c.replace("\n", " // ")[:150])
only_comments = all(c in carries and b == 0 and a == 2 for c, b, a in changed)
print(f"his words still start the run they are about, comment or not: "
      f"{[('allowed' if v == 0 else 'REFUSED') for v in after[-3:]]}")
#: allowed and rightly so: a comment on a command that names 1 file, and his own words
rightly = {"pytest bench/tests/test_alpha.py  # not bench/tests/", agreed[1]}
ok = only_comments and set(still) == rightly and after[-3:] == [0, 0, 2]
print(f"THE REPAIR HOLDS: {len(changed)} comment commands go from allowed to refused and no other verdict moves" if ok else
      "FALSIFIED: the 1 line changes something else, or leaves a comment command allowed")
shutil.rmtree(HOME, ignore_errors=True)
