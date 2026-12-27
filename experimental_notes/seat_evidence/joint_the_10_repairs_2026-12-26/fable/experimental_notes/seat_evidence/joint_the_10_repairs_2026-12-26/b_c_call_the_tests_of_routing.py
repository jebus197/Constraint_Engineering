# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 72e380a3aa7c0cbe81f0fcd55acbd13fe2d4c182409cdda91b60b27fef4d715f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call the tests of TestDiscriminationFailureIsRouted by hand (no pytest), each with a
miniature repository of its own. With the argument `fault` the control is not asked from
`_apply_routing` (the tree as it stood before the repair), nothing in a file is changed."""
import contextlib
import io
import os
import pathlib
import sys
import tempfile
import traceback
from unittest import mock

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import bench.reference_runner_v3 as R  # noqa: E402
import bench.tests.test_disc_failure_routing as T  # noqa: E402

real = R._apply_discrimination_control


def without(*a, **k):
    if sys._getframe(1).f_code.co_name == "_apply_routing":
        return R.DISC_ABSENT
    return real(*a, **k)


def mini():
    root = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_mini_"))
    (root / "pkg").mkdir()
    (root / "pkg" / "__init__.py").write_text("", encoding="utf-8")
    (root / "pkg" / "spec.py").write_text(T.DEFECTIVE, encoding="utf-8")
    return root


fault = "fault" in sys.argv
ok = bad = 0
inst = T.TestDiscriminationFailureIsRouted()
for name in sorted(n for n in dir(inst) if n.startswith("test_")):
    fn = getattr(inst, name)
    rows = [()]
    for m in getattr(fn, "pytestmark", []):
        if m.name == "parametrize":
            rows = [tuple(r) for r in m.args[1]]
    for row in rows:
        out = io.StringIO()
        try:
            with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out), \
                    mock.patch.object(R, "_apply_discrimination_control",
                                      without if fault else real):
                fn(mini(), *row)
            ok += 1
            print(f"  pass  {name} {[str(x)[-22:] for x in row]}")
        except Exception:  # noqa: BLE001
            bad += 1
            print(f"  FAILS {name} {[str(x)[-22:] for x in row]}: "
                  f"{traceback.format_exc().strip().splitlines()[-1][:150]}")
print(f"{'the control not asked from routing' if fault else 'the tree as it stands'}: "
      f"{ok} pass, {bad} fail")
