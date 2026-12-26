# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 34495087a8166d867c00f690748345d435fcd7e879cc12388d8a04f22702616b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Item 22 after its repair of 2026-12-24 (hooks/chunk_the_board.py:_would_start, a `#` comment).
Asks the REAL hook, with no record of his words, what it does with whole runs dressed as parts.
2 = refused (waits for his words), 0 = let through.   usage: python3 -B qg22_...py <REPO>
"""
import importlib.util, pathlib, sys, tempfile
REPO = pathlib.Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("_his_word", REPO / "hooks/chunk_the_board.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
G.REPO = pathlib.Path(tempfile.mkdtemp(prefix="qg22_"))
B, S = "python3 scripts/chunked_board_2026-11-30.py", "python3 scripts/chunked_suite_2026-11-30.py"
WHOLE = [                       # each starts a WHOLE run in bash: must be 2
    f"{B}   # --only 7 comes later",
    f"{B}\t# --only 7",
    f"{B} #--only 7",
    f"{B} ;# --only 7",
    f"{B} && true # --list",
    f"{B} # bench/tests/test_one.py",
    f"{S} # --help",
    f": '--only 7' ; {B}",
    f"echo --only 7 | {B}",
    f"X='--only 7' {B}",
    f"{B} --chunk 6 `# --only 7`",
    f"{B} $(: --only 7)",
    f"{B} \\\n   # --only 7",
    f"# --only 7\n{B}",
]
PART = [                        # each starts only a part: must be 0
    f"{B} ''# --only 7",                       # `#` in mid-word is no comment in bash: --only 7 IS passed
    f"{B} --only 7",
    f"{B} --only 7  # the chunk just repaired",
    f"{B} --only '7' # x",
    f'{B} --note "see #12" --only 7',
    f"{B} --list # all of them",
]
bad = []
for kind, commands, want in (("WHOLE", WHOLE, 2), ("PART", PART, 0)):
    for c in commands:
        got = G.verdict(c)[0]
        mark = "ok " if got == want else "BAD"
        if got != want:
            bad.append((kind, c))
        print(f"{mark} {kind:5s} want {want} got {got}  {c!r}")
whole_through = [c for k, c in bad if k == "WHOLE"]
print(f"\n{len(whole_through)} whole run(s) let through with no words; "
      f"{len(bad) - len(whole_through)} part run(s) refused")
print("FALSIFIED" if whole_through else "NOT FALSIFIED: no whole run is let through")
