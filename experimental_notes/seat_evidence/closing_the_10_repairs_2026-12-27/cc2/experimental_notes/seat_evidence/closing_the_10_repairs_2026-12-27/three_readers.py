# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e34f1694987362687f6daa66b803cc75c74481a0e627008b594e069dcd825d1a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The published reader (commit 13831b8f), the 1 of the joint round and the present 1, side by side.

There is no git in this copy, so the 2 older ones are rebuilt by applying in reverse the reader's
part of experimental_notes/evidence/the_10_repairs_2026-12-26/since_the_joint_round.diff and then
of changed.diff ("every change since commit 13831b8f") to copies in /tmp/opus_pub. Both apply
without a failed hunk. Nothing in the project is written.
"""
import os, pathlib, re, subprocess, sys, types

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
EV = ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"
W = pathlib.Path("/tmp/opus_pub")


def _rebuild():
    if (W / "published/runner_core.py").is_file():
        return
    (W / "bench").mkdir(parents=True, exist_ok=True)
    for f in ("runner_core.py", "field_envelope.py"):
        (W / "bench" / f).write_text((ROOT / "bench" / f).read_text())
    for name, keep in (("since_the_joint_round.diff", "joint"), ("changed.diff", "published")):
        parts = re.split(r"(?m)^(?=--- a/)", (EV / name).read_text())
        core = "".join(p for p in parts if p.startswith(("--- a/bench/runner_core.py",
                                                         "--- a/bench/field_envelope.py")))
        subprocess.run(["patch", "-p1", "-R"], input=core, text=True, cwd=W, check=True,
                       capture_output=True)
        (W / keep).mkdir(exist_ok=True)
        for f in ("runner_core.py", "field_envelope.py"):
            (W / keep / f).write_text((W / "bench" / f).read_text())


def _load(name, folder):
    import field_envelope as present_envelope       # noqa: F401  (kept for the present reader)
    saved = sys.modules.get("field_envelope")
    env = types.ModuleType("field_envelope")
    env.__file__ = str(ROOT / "bench/field_envelope.py")
    exec(compile((folder / "field_envelope.py").read_text(), env.__file__, "exec"), env.__dict__)
    sys.modules["field_envelope"] = env
    try:
        m = types.ModuleType(name)
        m.__file__ = str(ROOT / "bench/runner_core.py")
        sys.modules[name] = m
        exec(compile((folder / "runner_core.py").read_text(), m.__file__, "exec"), m.__dict__)
    finally:
        sys.modules["field_envelope"] = saved
    return m


_rebuild()
import bench.runner_core as NOW  # noqa: E402
PUBLISHED = _load("published_reader", W / "published")
JOINT = _load("joint_reader", W / "joint")
READERS = {"published": PUBLISHED, "joint": JOINT, "now": NOW}
