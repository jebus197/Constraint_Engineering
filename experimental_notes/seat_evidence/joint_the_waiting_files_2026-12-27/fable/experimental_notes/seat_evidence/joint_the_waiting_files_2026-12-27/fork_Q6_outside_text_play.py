# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5df7833d449b48129ba9dbf19051f149b5f0808d170e3e89ac1af6ed75df3f5b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(a): an OUTSIDE target played through the runner's real functions with a stand-in text.

    CDSFL_SHADOW_LOG_DIR=$(mktemp -d) python3 fork_Q6_outside_text_play.py

The stand-in is a harmless 5-line file in a temp folder that stands for ~/CDSFL_review_targets (the
module attribute STAGED_TARGET_ROOT is pointed at it; nothing in his home is touched or read). The
"project" handed to the overlay is a 3-file throwaway folder, so no clone of the real tree is made.
No exam text is opened and `run_experiment` is never called.
"""
import hashlib
import os
import pathlib
import shutil
import sys
import tempfile

assert os.environ.get("CDSFL_SHADOW_LOG_DIR"), "set CDSFL_SHADOW_LOG_DIR to a scratch folder first"
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]

import reference_runner_v3 as rr                     # noqa: E402
import bench.falsifier_verify as fv_pkg              # noqa: E402
import falsifier_verify as fv_top                    # noqa: E402
import fix_efficacy                                  # noqa: E402

stage = pathlib.Path(tempfile.mkdtemp(prefix="q6_stage_"))       # /var/folders/... (a symlinked spelling)
(stage / "current").mkdir()
(stage / "run_A").mkdir()
NAME = "QX-00-STANDIN.md"
TEXT = "# stand-in\nline 2 is true\nline 3 holds the FAULT\nline 4 is true\nline 5\n"
real = stage / "current" / NAME
other = stage / "run_A" / NAME
real.write_text(TEXT)
other.write_text(TEXT)
for m in (fv_pkg, fv_top):
    m.STAGED_TARGET_ROOT = str(stage)
project = pathlib.Path(tempfile.mkdtemp(prefix="q6_project_"))
(project / "bench").mkdir()
(project / "bench" / "x.py").write_text("X = 1\n")
(project / "README.md").write_text("throwaway\n")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:12]


before = {str(p): sha(p) for p in (real, other)}
faults = []


def row(ok, what, got=""):
    print(f"   {'ok    ' if ok else 'BROKEN'} | {what}" + (f" | {got}" if got else ""))
    if not ok:
        faults.append(what)


print("== 1. repo_relative_target: which spellings of an outside target are taken")
def take(t):
    try:
        return rr.repo_relative_target(t)
    except ValueError as e:
        return f"ValueError: {str(e)[:70]}"
spell = {
    "as typed, below the staged folder": str(real),
    "with ../ that stays below": str(stage / "current" / ".." / "current" / NAME),
    "with ../ that leaves it": str(stage / "current" / ".." / ".." / "elsewhere" / NAME),
    "a folder that only BEGINS like the staged one": str(stage) + "_other/" + NAME,
    "the same file through the other spelling of the temp folder (/private/var vs /var)":
        str(real.resolve()) if str(real.resolve()) != str(real) else "",
    "an outside text that is not staged": "/etc/hosts",
}
got = {k: take(v) for k, v in spell.items() if v}
for k, v in got.items():
    print(f"      {k}: {v[:110]}")
row(got["as typed, below the staged folder"] == str(real), "a staged outside target stays absolute, unchanged")
row(got["with ../ that leaves it"].startswith("ValueError"), "a path that leaves the staged folder through ../ is refused")
row(got["a folder that only BEGINS like the staged one"].startswith("ValueError"), "a folder that only begins alike is refused")
row(got["an outside text that is not staged"].startswith("ValueError"), "an outside text that is not staged is refused")

print("== 2. the 4 read sites: Path(project) / <absolute> is the absolute path, so the REAL text is read")
row((pathlib.Path(rr.REPO_ROOT) / str(real)) == real and (project / str(real)).read_text() == TEXT,
    "Path(root) / absolute target reads the staged text itself")
try:
    pathlib.Path(str(real)).relative_to(rr.REPO_ROOT)
    row(False, "relative_to(REPO_ROOT) raises for the outside target")
except ValueError:
    row(True, "relative_to(REPO_ROOT) raises ValueError for the outside target (each such site catches it: read)")
row(rr._rel_to_repo(real) == str(real), "_rel_to_repo gives the absolute path back, no traceback")

print("== 3. _build_discrimination_overlay: where the changed text is written")
overlay = rr._build_discrimination_overlay(project, str(real), "CORRECTED COPY\n")
try:
    leaf = overlay / "CDSFL_review_targets" / "current" / NAME
    twin = overlay / "CDSFL_review_targets" / "run_A" / NAME
    row(leaf.is_file() and leaf.read_text() == "CORRECTED COPY\n", "the stand-in is laid out at CDSFL_review_targets/<rest> in the overlay",
        str(leaf.relative_to(overlay)))
    row(twin.is_file() and twin.read_text() == "CORRECTED COPY\n", "its twin in the other run's folder holds the same text",
        str(twin.relative_to(overlay)))
    row((overlay / "bench" / "x.py").is_file(), "the project's own files are in the overlay")
    row({str(p): sha(p) for p in (real, other)} == before, "the REAL text and the real twin are unchanged")
    code_1 = f"text = open({str(real)!r}).read()\nassert 'FAULT' not in text, 'the fault is in the text'\n"
    code_2 = (f"import os\ntext = open(os.path.join({str(stage)!r}, 'current', {NAME!r})).read()\n"
              "assert 'FAULT' not in text, 'the fault is in the text'\n")
    for label, code in (("path in 1 piece", code_1), ("path in 2 pieces", code_2)):
        new, n = rr._retarget_falsifier(code, project, overlay)
        row(n >= 1 and str(stage) not in new and str(overlay) in new, f"_retarget_falsifier points the test at the overlay ({label})",
            f"{n} swap(s)")
finally:
    shutil.rmtree(overlay, ignore_errors=True)
for bad in ("/etc/hosts", str(stage) + "_other/" + NAME):
    try:
        o = rr._build_discrimination_overlay(project, bad, "X\n")
        shutil.rmtree(o, ignore_errors=True)
        row(False, f"an absolute target outside the staged folder is refused by the overlay ({bad[-22:]})")
    except (ValueError, FileNotFoundError) as e:
        row(True, f"an absolute target outside the staged folder is refused by the overlay ({bad[-22:]})", type(e).__name__)

print("== 4. fix_efficacy._overlay_verdict: the test of a finding, run against the text as it is and as corrected")
verdict_as_is, n1 = fix_efficacy._overlay_verdict(str(real), TEXT, code_1, project, 30)
verdict_fixed, n2 = fix_efficacy._overlay_verdict(str(real), TEXT.replace("holds the FAULT", "is true"), code_1, project, 30)
print(f"      text as it is: {verdict_as_is} ({n1} swap) | corrected text: {verdict_fixed} ({n2} swap)")
row(verdict_as_is == "CONFIRMED" and verdict_fixed != "CONFIRMED",
    "the test reads the overlay's text and not the real one (it goes quiet on the corrected copy)")

print("== 5. the falsifier re-run's own folder: _materialize_target_into with (absolute, absolute)")
for m in (fv_pkg,):
    m.set_falsifier_target(str(real), str(real))
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="q6_cwd_"))
    m._materialize_target_into(str(tmp))
    laid = sorted(str(p.relative_to(tmp)) for p in tmp.rglob("*") if p.is_file())
    row(laid == [NAME], "the text is laid out by its bare name only, inside the scratch folder", str(laid))
    m.set_falsifier_target(None)

print("== 6. after everything")
row({str(p): sha(p) for p in (real, other)} == before, "the REAL text and the real twin are byte-identical to the start")
row(sorted(p.name for p in stage.rglob("*") if p.is_file()) == [NAME, NAME], "nothing was added beside them")
shutil.rmtree(stage, ignore_errors=True)
shutil.rmtree(project, ignore_errors=True)
print(f"{'NOT FALSIFIED' if not faults else 'FALSIFIED'}: {len(faults)} broken clause(s) {faults}")
assert not faults
