# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_chunked_suite_2026-11-30', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3001f6fead32dc0d9e35d79123f0de64e1282f3b40b92014e86e4a40258bf8a5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A module-level body moved under `if __name__ == "__main__":` must compute
what it computed before. The 2026-11-30 textual repair did not: it indented the
continuation lines of the harness's multi-line anchors, every anchor's count in
the subject went from 1 to 0, and 3 of 3 red became 0 of 3 with exit code 0."""
import ast
import importlib.util
import pathlib
import textwrap

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "guard_body", REPO / "scripts" / "guard_a_module_level_body_2026-11-30.py")
gb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gb)

HARNESS = '''"""doc"""
import pathlib
SUBJ = pathlib.Path("subject.txt")
FIXED = """    a = 1
    try:
        b = 2"""
red = 0
for old in (FIXED,):
    line = f"""x
    y {old!r}"""
    red += SUBJ.read_text().count(old) == 1
print(f"{red} of 1")
'''
SUBJECT = "def f():\n    a = 1\n    try:\n        b = 2\n    finally:\n        pass\n"


def _multiline_strings(src):
    return [n.value for n in ast.walk(ast.parse(src))
            if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and "\n" in n.value]


def _run(src, tmp_path, monkeypatch, name="__main__"):
    (tmp_path / "subject.txt").write_text(SUBJECT)
    monkeypatch.chdir(tmp_path)
    ns = {"__name__": name}
    exec(compile(src, "harness", "exec"), ns)
    return ns


def test_the_guarded_harness_still_finds_its_anchor(tmp_path, monkeypatch):
    ns = _run(gb.guard(HARNESS), tmp_path, monkeypatch)
    assert ns["red"] == 1


def test_importing_the_guarded_harness_runs_nothing(tmp_path, monkeypatch):
    ns = _run(gb.guard(HARNESS), tmp_path, monkeypatch, name="imported")
    assert "red" not in ns and "SUBJ" not in ns


def test_the_textual_indent_is_the_collapse_and_is_refused(tmp_path, monkeypatch):
    """CONTROL: the repair that was tried. It loses the anchor, and the
    syntax-tree comparison is what tells the 2 apart."""
    head, body = HARNESS.split("SUBJ = ", 1)
    naive = (head + 'if __name__ == "__main__":\n'
             + textwrap.indent("SUBJ = " + body, "    "))
    assert _run(naive, tmp_path, monkeypatch)["red"] == 0
    assert _multiline_strings(naive) != _multiline_strings(HARNESS)
    assert _multiline_strings(gb.guard(HARNESS)) == _multiline_strings(HARNESS)


def test_the_real_failed_load_harness_keeps_every_anchor():
    src = (REPO / "scripts" / "the_failed_load_mutations_2026-11-24.py").read_text()
    subj = (REPO / "scripts" / "build_decisions_file_2026-11-07.py").read_text()
    if "__name__" in src:                       # already guarded in this tree
        guarded = src
    else:
        guarded = gb.guard(src)
    anchors = [s for s in _multiline_strings(guarded)
               if "except BaseException:" in s and "if previous is not None" in s
               and "Mutation" not in s]       # FIXED, the one anchor all 3 share
    assert anchors and all(subj.count(a) == 1 for a in anchors)


def test_an_already_guarded_script_is_refused():
    with pytest.raises(ValueError):
        gb.guard('import sys\nif __name__ == "__main__":\n    print(1)\n')
