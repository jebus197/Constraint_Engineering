# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cebb07031f5d7af79e5a1f073eba1c20ec7d0770b4575cb31fcc75d4d4df5cfa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C, the veto in bench/bugzilla_loop.py:run_verification (compile() of the fixed file).
Calls the real attempt_close on made-up targets. No pytest.
usage: python3 -B qc2_...py <REPO>
"""
import pathlib, sys, tempfile, warnings
REPO = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bugzilla_loop as B

OLD = "import subprocess\n\n\ndef add(a: int, b: int) -> int:\n    return a + b + 1\n"


def close(new, name="target.py", old=OLD, search="    return a + b + 1\n"):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="qc2_"))
    target = tmp / name
    target.write_text(old)
    return B.attempt_close({"finding_id": "F", "proposed_fix":
                            f"<<<< OLD\n{search}==== NEW\n{new}>>>>"}, target)


rows = []
# 1. the control: a fix that compiles closes, and the veto is named
a = close("    total = a + b\n    return total\n")
rows.append(("a fix that compiles", a.closed, a.verification.vetoes_run, ""))
# 2. the author's 3 refusals
for new in ("    match a:\n        case other:\n            return other\n        case 1:\n            return b\n",
            "    return a + b\n\n\ndef _late():\n    print(_seen)\n    global _seen\n"):
    a = close(new)
    rows.append(("cannot be compiled", a.closed, [f[:60] for f in a.verification.failures], ""))
# 3. a fix that compiles and cannot be IMPORTED (seat cc2's own case, finding 3 of its last reply)
a = close("    import a_module_that_is_not_there\n    return a + b\n".replace("    import", "import", 0),
          search="import subprocess\n")
a = close("import a_module_that_is_not_there\n", search="import subprocess\n")
rows.append(("compiles, cannot be imported", a.closed, [f[:60] for f in a.verification.failures], "cc2's case"))
# 4. a SyntaxWarning (an escape that is none) is a warning, not a refusal, by default
with warnings.catch_warnings():
    warnings.simplefilter("default")
    a = close("    pattern = '\\d+'\n    return a + b + len(pattern)\n")
rows.append(("a SyntaxWarning, default filters", a.closed, [f[:60] for f in a.verification.failures], ""))
with warnings.catch_warnings():
    warnings.simplefilter("error")
    try:
        a = close("    pattern = '\\d+'\n    return a + b + len(pattern)\n")
        rows.append(("a SyntaxWarning, warnings as errors", a.closed, [f[:70] for f in a.verification.failures], ""))
    except Exception as exc:
        rows.append(("a SyntaxWarning, warnings as errors", "RAISED", f"{type(exc).__name__}: {exc}"[:90], ""))
# 5. a text target never reaches the veto
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qc2_"))
doc = tmp / "target.md"
doc.write_text("# A text\n\nIt says 1 + 1 = 3.\n")
a = B.attempt_close({"finding_id": "F", "proposed_fix": "<<<< OLD\nIt says 1 + 1 = 3.\n==== NEW\nIt says 1 + 1 = 2.\n>>>>"}, doc)
rows.append(("a text target", a.closed, a.verification.vetoes_run if a.verification else None,
             (a.reason or "")[:70]))
# 6. nesting deeper than the compiler takes
deep = "    return " + "(" * 4000 + "a" + ")" * 4000 + "\n"
try:
    a = close(deep)
    rows.append(("nesting 4000 deep", a.closed, [f[:70] for f in a.verification.failures], ""))
except Exception as exc:
    rows.append(("nesting 4000 deep", "RAISED", f"{type(exc).__name__}: {str(exc)[:60]}", ""))
for r in rows:
    print(f"{r[0]:38s} closed={r[1]!s:7s} {r[2]} {r[3]}")
