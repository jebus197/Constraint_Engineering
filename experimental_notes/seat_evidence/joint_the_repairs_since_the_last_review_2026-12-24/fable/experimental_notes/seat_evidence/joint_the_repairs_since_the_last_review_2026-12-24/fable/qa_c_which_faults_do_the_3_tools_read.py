# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7d5fcc2d6ed3266e940c03f9a50b074e394ee48f69e3d1211570d2651ec9e5c8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(c), step 1: which faults that stop a file being imported at all are read
by none of ruff's CODED diagnostics, mypy, or bandit?  Each candidate is appended to a
copy of bench/dm/_memory.py in a scratch folder; nothing in the project is written."""
import pathlib, py_compile, re, shutil, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "bench"))
import bugzilla_loop as B
CANDIDATES = {
    "global declared after use": "\n\ndef _qa_added():\n    print(_qa_name)\n    global _qa_name\n",
    "assignment to __debug__": "\n\n__debug__ = False\n",
    "nonlocal at module level": "\n\nnonlocal _qa_name\n",
    "walrus rebinding a comprehension variable": "\n\n_qa = [(i := 0) for i in range(3)]\n",
    "annotated name made global": "\n\ndef _qa_added():\n    _qa_name: int = 1\n    global _qa_name\n",
    "await outside async": "\n\ndef _qa_added():\n    await _qa_name\n",
}
target = REPO / "bench/dm/_memory.py"
for label, tail in CANDIDATES.items():
    work = pathlib.Path(tempfile.mkdtemp(prefix="qa_c_"))
    try:
        fixed = work / target.name
        fixed.write_text(target.read_text() + tail)
        try:
            py_compile.compile(str(fixed), doraise=True, cfile=str(work / "x.pyc"))
            compiles = "COMPILES"
        except py_compile.PyCompileError as e:
            compiles = "DOES NOT COMPILE: " + str(e).strip().splitlines()[-1][:70]
        row = []
        for tool in ("ruff", "mypy", "bandit"):
            r = subprocess.run(B._STATIC_CMDS[tool](fixed), capture_output=True, text=True)
            out = r.stdout + r.stderr
            parsed = B._DIAGNOSTIC[tool].findall(out)
            uncoded = re.findall(r"^(invalid-syntax[^\n]*|SyntaxError[^\n]*)", out, re.M)
            row.append(f"{tool} exit {r.returncode} parsed {len(parsed)} uncoded {uncoded[:1]}")
        print(f"{label}\n   {compiles}\n   " + "\n   ".join(row))
    finally:
        shutil.rmtree(work, ignore_errors=True)
