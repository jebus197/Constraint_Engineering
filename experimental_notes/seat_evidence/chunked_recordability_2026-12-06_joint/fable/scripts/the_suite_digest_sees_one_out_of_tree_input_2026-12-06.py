# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'chunked_recordability_2026-12-06_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 16a4894cbad44f8bca24277308c7d64f3ff79d8e2d7a4d0ba2e110e8977a39d4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does the suite's source digest move when a guard's OTHER out-of-tree input
changes?

`suite_record.OUT_OF_TREE_INPUTS` names the persistent-memory folder. Guards
also read `~/.claude/hooks/*.py` (e.g.
`bench/tests/test_ffafp_audit_hook_2026-09-05.py:39`). This builds a scratch
git repository and a scratch home holding both directories, points the REAL
`source_digest()` at them, and edits 1 file in each.

Prints `FALSIFIED` and exits 1 when editing the hook leaves the digest
unchanged while editing the memory file moves it. Writes only to its own
temporary directory. Takes no arguments.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    spec = importlib.util.spec_from_file_location(
        "sr_probe", HERE / "suite_record.py")
    sr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sr)
    with tempfile.TemporaryDirectory(prefix="cdsfl_oot_") as tmp:
        t = pathlib.Path(tmp)
        repo, home = t / "repo", t / "home"
        mem = home / ".claude" / "projects" / "p" / "memory"
        hooks = home / ".claude" / "hooks"
        for d in (repo, mem, hooks):
            d.mkdir(parents=True)
        (repo / "a.txt").write_text("a\n")
        (mem / "m.md").write_text("m\n")
        (hooks / "ffafp_audit.py").write_text("x = 1\n")
        for a in (["init", "-q"], ["add", "."],
                  ["-c", "user.name=p", "-c", "user.email=p@p", "commit",
                   "-q", "-m", "c"]):
            subprocess.run(["git", *a], cwd=repo, check=True,
                           capture_output=True)
        sr.REPO = repo
        sr.OUT_OF_TREE_INPUTS = (mem,)
        d0 = sr.source_digest()
        (hooks / "ffafp_audit.py").write_text("x = 2\n")
        d1 = sr.source_digest()
        (mem / "m.md").write_text("m2\n")
        d2 = sr.source_digest()
    print(f"baseline {d0} | hook edited {d1} | memory edited {d2}")
    if d0 == d1 and d1 != d2:
        print("FALSIFIED: the digest follows the memory folder and is blind "
              "to a hook file a guard reads")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
