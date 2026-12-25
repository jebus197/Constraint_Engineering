# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2fd93ba1cb828e1ed29ff85b2d6ec62e48aae7325c736b4453d8bc204a7f1711
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D(a), seat `fable` fork C, 2026-12-24.

In which copy, clone or commit does the replay now fail or skip where it should not?

Every case is played in a tiny made-up project under a temporary folder. It holds the REAL
scripts/replay_accounting.py and the REAL bench/convergence_location.py of the project given as
argv[1] (copied, not retyped), 1 made-up target called bench/evidence.py and 1 made-up archived
run of experiment 44 whose archived series was counted on the target's FIRST version.

usage: python3 -B qd_a_the_replay_in_made_up_repositories.py <project folder> [replay_accounting.py to test]
Prints 1 line per case. Exits 1 and prints FALSIFIED if any case gives an answer a reader
would be misled by; exits 0 with NOT FALSIFIED otherwise.
"""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

PROJECT = pathlib.Path(sys.argv[1]).resolve()
REPLAY = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else PROJECT / "scripts/replay_accounting.py"
STEM = "exp44_evidence_locationkey_live"
RUN_FOLDER = f"{STEM}_20260727T002705Z"

V1 = "def alpha_check(x):\n    return x\n"
V2 = V1 + "\n\ndef state():\n    return 1\n\n\ndef restore():\n    return 2\n"
ENTRIES = {
    "C0001": dict(canonical_id="C0001", open_since_round=0, severity=0.9,
                  description="`alpha_check` returns the wrong value"),
    "C0002": dict(canonical_id="C0002", open_since_round=1, severity=0.9,
                  description="the state is not kept between two calls"),
    "C0003": dict(canonical_id="C0003", open_since_round=2, severity=0.9,
                  description="a second fault: nothing can restore the record"),
}


def git(root, *words, when=None, author=None, env=None):
    e = {**os.environ, **(env or {})}
    if when:
        e["GIT_COMMITTER_DATE"] = when
        e["GIT_AUTHOR_DATE"] = author or when
    return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@localhost", *words],
                          cwd=root, env=e, capture_output=True, text=True, check=True).stdout


def tiny(tmp, name, sub=""):
    """A made-up project; `sub` puts it below the root of its repository."""
    root = pathlib.Path(tmp) / name / sub
    (root / "scripts").mkdir(parents=True)
    (root / "bench" / "logs" / RUN_FOLDER).mkdir(parents=True)
    shutil.copy(REPLAY, root / "scripts" / "replay_accounting.py")
    shutil.copy(PROJECT / "bench/convergence_location.py", root / "bench" / "convergence_location.py")
    (root / "bench" / "evidence.py").write_text(V1)
    # what convergence_location.py itself imports, by link: the severity vocabulary
    for needed in ("ordinal_gate.py", "cdsfl_registry"):
        os.symlink(PROJECT / "bench" / needed, root / "bench" / needed)
    (root / ".gitignore").write_text("bench/logs/\n__pycache__/\nbench/ordinal_gate.py\nbench/cdsfl_registry\n")
    return root


def load(root):
    for name in [m for m in sys.modules if m == "bench" or m.startswith("bench.")]:
        del sys.modules[name]
    sys.path[:] = [p for p in sys.path if "qd_tiny_" not in p]
    spec = importlib.util.spec_from_file_location("replay_accounting_tiny", root / "scripts/replay_accounting.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert pathlib.Path(mod.CL.__file__).resolve().is_relative_to(pathlib.Path(root).resolve()), mod.CL.__file__
    return mod


def archive(root, mod):
    """The series as the run counted it: on the names of the FIRST version."""
    series = mod.CL.location_only_series(ENTRIES, 2, mod.CL.target_symbols(V1))
    other = mod.CL.location_only_series(ENTRIES, 2, mod.CL.target_symbols(V2))
    assert series != other, (series, other)      # or the made-up case tests nothing
    (root / "bench/logs" / RUN_FOLDER / f"{STEM}_report.json").write_text(json.dumps(
        {"location_crit_shadow_history": series, "registry": {"entries": ENTRIES}}))
    return series, other


def verify(mod):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            rc = mod.verify()
        except Exception as exc:  # noqa: BLE001 -- the kind of failure is what is asked
            return f"RAISES {type(exc).__name__}: {exc}", out.getvalue()
    return rc, out.getvalue()


def line_for(said, run="exp44"):
    return next((" ".join(l.split()) for l in said.splitlines() if l.strip().startswith(run)), "(no line)")


def last(said):
    rows = [" ".join(l.split()) for l in said.splitlines() if l.strip()]
    return rows[-1] if rows else "(nothing printed)"


def names(mod):
    got = mod.reviewed_symbols(STEM, "bench/evidence.py")
    return None if got is None else sorted(got)


def main():
    misleading = []
    with tempfile.TemporaryDirectory(prefix="qd_tiny_") as tmp:
        # 0. the text or the path: target_symbols must take both
        mod = load(tiny(tmp, "zero"))
        by_text = mod.CL.target_symbols(V2)
        by_path = mod.CL.target_symbols(str(pathlib.Path(tmp) / "zero" / "bench" / "evidence.py"))
        print(f"0  target_symbols(text of v2) = {sorted(by_text)} | target_symbols(path of v1) = {sorted(by_path)}")
        assert by_text == {"alpha_check", "state", "restore"} and by_path == {"alpha_check"}

        # A. no .git at all (a panel copy, a zip from GitHub with the archive copied in)
        root = tiny(tmp, "a_no_git")
        mod = load(root)
        series, other = archive(root, mod)
        print(f"   the made-up run: archived series {series} on the first version's names; "
              f"on the second version's names it would be {other}")
        rc, said = verify(mod)
        print(f"A  no .git:            names={names(mod)} | {line_for(said)} | rc={rc} | last line: {last(said)}")
        if rc == 0 and "All archived series reproduce exactly" in last(said) and "MATCH" not in line_for(said):
            misleading.append("A: with no history the exit test checks nothing for this run and says "
                              "'All archived series reproduce exactly', exit 0")

        # B. the history as it should be: v1 before the run, v2 long after
        root = tiny(tmp, "b_history")
        git(root, "init", "-q")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v1", when="2026-07-20T12:00:00+00:00")
        (root / "bench/evidence.py").write_text(V2)
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v2", when="2026-12-01T12:00:00+00:00")
        mod = load(root); archive(root, mod)
        rc, said = verify(mod)
        print(f"B  full history:       names={names(mod)} | {line_for(said)} | rc={rc}")
        assert rc == 0 and "MATCH" in line_for(said), said
        full = root

        # C. the same history rewritten today (rebase, filter-repo, squash): committer dates are now
        root = tiny(tmp, "c_rewritten")
        git(root, "init", "-q")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v1", when="2026-12-24T20:00:00+00:00",
                                    author="2026-07-20T12:00:00+00:00")
        (root / "bench/evidence.py").write_text(V2)
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v2", when="2026-12-24T20:00:01+00:00",
                                    author="2026-12-01T12:00:00+00:00")
        mod = load(root); archive(root, mod)
        rc, said = verify(mod)
        print(f"C  history rewritten:  names={names(mod)} | {line_for(said)} | rc={rc} | last line: {last(said)}")
        if rc == 0 and "MATCH" not in line_for(said) and "All archived series reproduce exactly" in last(said):
            misleading.append("C: after a rewrite of the history (author dates kept, committer dates new) "
                              "the exit test checks nothing and exits 0 in his OWN checkout")

        # D. a shallow clone of B
        shallow = pathlib.Path(tmp) / "d_shallow"
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{full}", str(shallow)], check=True,
                       capture_output=True)
        shutil.copytree(full / "bench/logs", shallow / "bench/logs", dirs_exist_ok=True)
        for needed in ("ordinal_gate.py", "cdsfl_registry"):
            os.symlink(PROJECT / "bench" / needed, shallow / "bench" / needed)
        mod = load(shallow)
        rc, said = verify(mod)
        print(f"D  shallow clone:      names={names(mod)} | {line_for(said)} | rc={rc}")

        # E. git is not installed (or not on PATH)
        mod = load(full)
        keep = os.environ["PATH"]
        os.environ["PATH"] = "/nonexistent"
        try:
            rc, said = verify(mod)
        finally:
            os.environ["PATH"] = keep
        print(f"E  no git program:     rc={rc}")
        if isinstance(rc, str) and rc.startswith("RAISES"):
            misleading.append("E: without a git program the exit test ends on a traceback, not on "
                              "'this copy lacks the history'")

        # F. the project lies BELOW the root of its repository
        root = tiny(tmp, "f_nested", sub="cdsfl")
        top = root.parent
        git(top, "init", "-q")
        git(top, "add", "-A"); git(top, "commit", "-q", "-m", "v1", when="2026-07-20T12:00:00+00:00")
        mod = load(root); archive(root, mod)
        rc, said = verify(mod)
        print(f"F  below the git root: names={names(mod)} | {line_for(said)} | rc={rc}")
        if rc == 0 and "MATCH" not in line_for(said) and "All archived series reproduce exactly" in last(said):
            misleading.append("F: in a project that lies below the root of its repository the history "
                              "is there and is not found (`git show <commit>:<path>` reads from the root)")

        # G. the target was renamed after the run; the table still names the old path
        root = tiny(tmp, "g_renamed")
        git(root, "init", "-q")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v1", when="2026-07-20T12:00:00+00:00")
        git(root, "mv", "bench/evidence.py", "bench/evidence_store.py")
        git(root, "commit", "-q", "-m", "moved", when="2026-12-01T12:00:00+00:00")
        mod = load(root); archive(root, mod)
        rc, said = verify(mod)
        print(f"G  renamed afterwards: names={names(mod)} | {line_for(said)} | rc={rc}")

        # H. the run reviewed a file that was committed only AFTER it had started
        root = tiny(tmp, "h_committed_late")
        (root / "bench/evidence.py").write_text("def older_name(x):\n    return x\n\n\ndef state():\n    return 1\n")
        git(root, "init", "-q")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v0", when="2026-07-20T12:00:00+00:00")
        (root / "bench/evidence.py").write_text(V1)       # what the run read, from the work tree
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v1", when="2026-07-27T09:00:00+00:00")
        mod = load(root); archive(root, mod)
        rc, said = verify(mod)
        print(f"H  committed late:     names={names(mod)} | {line_for(said)} | rc={rc}")
        if rc != 0:
            misleading.append("H: a run on a file committed only after it started is replayed with "
                              "the commit BEFORE it, and is called DIFFERS with no fault in the counting")

        # I. the time zone of the moment asked for, read under 4 settings of the machine's clock
        root = tiny(tmp, "i_zones")
        git(root, "init", "-q")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "v1", when="2026-08-16T12:00:00+00:00")
        (root / "bench/evidence.py").write_text(V1 + "\n\ndef before_the_cut():\n    return 1\n")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "23:30Z", when="2026-08-17T01:30:00+02:00")
        (root / "bench/evidence.py").write_text(V1 + "\n\ndef before_the_cut():\n    return 1\n"
                                                "\n\ndef after_the_cut():\n    return 2\n")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "01:30Z next day", when="2026-08-16T20:30:00-05:00")
        answers = {}
        for zone in ("UTC", "Europe/London", "America/Chicago", "Asia/Tokyo"):
            os.environ["TZ"] = zone
            mod = load(root)
            answers[zone] = sorted(mod.symbols_on("bench/evidence.py", "2026-08-16T23:59:59Z") or [])
        os.environ.pop("TZ", None)
        print(f"I  time zones:         {answers}")
        if len({tuple(v) for v in answers.values()}) != 1 or answers["UTC"] != ["alpha_check", "before_the_cut"]:
            misleading.append(f"I: the moment asked for is read by the machine's own clock: {answers}")

    print()
    for m in misleading:
        print("FALSIFIED:", m)
    if not misleading:
        print("NOT FALSIFIED: no case gives an answer a reader would be misled by")
    return 1 if misleading else 0


if __name__ == "__main__":
    raise SystemExit(main())
