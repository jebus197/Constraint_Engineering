# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 45dfc1cea94c8aa95dbd03cf26a7e851e8cb96b4f490f217433605204c19f608
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, G for my own repair of the scorer: break it in memory in the way a later change would, and
call the 2 tests I added. The scorer at its real path is never touched: the broken text is loaded as
`score_exam` before the test file imports it.
Run: python3 -B experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/B_breaks_of_my_repair.py
"""
import pathlib, subprocess, sys, tempfile, textwrap
REPO = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
now = (REPO / "bench/score_exam.py").read_text(encoding="utf-8")
breaks = {
    "the scorer as it was dispatched": (HERE / "as_dispatched/score_exam.py").read_text(encoding="utf-8"),
    "the name the runner writes is not read": now.replace('if row.get("specialist") or _SPECIALIST', 'if _SPECIALIST'),
    "a cut row counts as nobody's": now.replace('return None if "specialist" not in row and len(row["evidence"]) >= _KEPT else False', 'return False'),
    "a cut row counts as a specialist's": now.replace('return None if "specialist" not in row and len(row["evidence"]) >= _KEPT else False', 'return "specialist" not in row and len(row["evidence"]) >= _KEPT'),
    "a proven finding that names no claim is let through": now.replace("True if clean and not nameless else None", "True if clean else None"),
    "no break": now,
}
for name, text in breaks.items():
    assert name == "no break" or text != now, name
    d = pathlib.Path(tempfile.mkdtemp(prefix="fable_brk_"))
    (d / "score_exam.py").write_text(text, encoding="utf-8")
    runner = textwrap.dedent(f"""
        import sys, runpy
        sys.path.insert(0, {str(d)!r})
        import score_exam                       # the broken one, before the test file asks for it
        sys.argv = ["call_tests.py", {str(REPO / 'bench/tests/test_score_exam.py')!r}, "test_a_mark_the_record_cut_off", "test_the_runner_names_the_specialist", "test_a_proven_finding_that_names_no_claim"]
        runpy.run_path({str(HERE / 'call_tests.py')!r}, run_name="__main__")
    """)
    r = subprocess.run([sys.executable, "-B", "-c", runner], capture_output=True, text=True, timeout=120)
    last = (r.stdout.strip().splitlines() or ["?"])[-1]
    print(f"{name}: {'CAUGHT' if r.returncode else 'passes'} | {last}")
