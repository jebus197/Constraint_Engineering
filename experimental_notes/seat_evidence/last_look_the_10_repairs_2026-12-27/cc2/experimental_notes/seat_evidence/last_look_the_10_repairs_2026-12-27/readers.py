# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5e3f71dcfacb4bed0993436121afbe4e97ec7c670228114ecf272994e466cfc1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The reader I had at the closing round and the present one, side by side.

There is no git here. The dispatched reader of this round (sha256 c8c36a6d90bcb343) is rebuilt by
applying in reverse the runner_core part of my_changes.diff (beside this file) to a copy, and the 1
I had by applying in reverse, on top, that of experimental_notes/evidence/the_10_repairs_2026-12-26/
since_the_closing_round.diff. Copies in /tmp/opus_last. Nothing in the project is written.
"""
import os, pathlib, re, subprocess, sys, types
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
W = pathlib.Path("/tmp/opus_last/had")


def _part(diff_text):
    return "".join(p for p in re.split(r"(?m)^(?=--- a/)", diff_text) if p.startswith("--- a/bench/runner_core.py"))


def _rebuild():
    """/tmp/opus_last/dispatched/runner_core.py and /tmp/opus_last/had/runner_core.py, if missing."""
    D = W.parent / "dispatched"
    for folder, diffs in ((D, [pathlib.Path(__file__).with_name("my_changes.diff")]),
                          (W, [pathlib.Path(__file__).with_name("my_changes.diff"),
                               ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26/since_the_closing_round.diff"])):
        if (folder / "runner_core.py").is_file():
            continue
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "runner_core.py").write_text((ROOT / "bench/runner_core.py").read_text())
        for diff in diffs:
            subprocess.run(["patch", "-R", "-p2", "runner_core.py"], input=_part(diff.read_text()), text=True,
                           cwd=folder, check=True, capture_output=True)


def load(name, path):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(pathlib.Path(path).read_text(), m.__file__, "exec"), m.__dict__)
    return m


_rebuild()
import bench.runner_core as NOW  # noqa: E402
HAD = load("had_reader", W / "runner_core.py")
