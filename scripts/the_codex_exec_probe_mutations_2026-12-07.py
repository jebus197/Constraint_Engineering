#!/usr/bin/env python3
"""Mutation harness for the probed codex_exec coverage. 2026-12-07.

Each mutation reverts one property of the `qs:366f5e4d1804` repair and asserts
`bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py` turns RED.

M1 IS THE ONE THAT MATTERS MOST: it adds `codex_exec` to the frozenset
directly, which is the obvious implementation and the one the repair
deliberately rejected. If the guard stays green under M1 it is pinning a name
in a list rather than a demonstrated refusal, and a copied tripwire marker
would read as protection that is not there.

M3 IS THE SAFETY PROPERTY: with the sentinel removed, a dispatch that does not
refuse reaches the real `call_codex`. The guard must refuse to call that safe.

This harness restores every file in a `finally` and keeps `answer_help`'s
refusal ON -- see `scripts/the_disabled_refusal_mutations_2026-12-07.py` for why
a mutation harness that cannot be run safely with a wrong flag is the defect.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = "bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py"
SR = "scripts/suite_record.py"

MUTATIONS = [
    ("M1 codex_exec added to the frozenset instead of being probed", SR,
     '_TRIPWIRE_COVERED_APIS = frozenset({"openrouter", "deepseek", "google"})',
     '_TRIPWIRE_COVERED_APIS = frozenset({"openrouter", "deepseek", "google", "codex_exec"})'),

    ("M2 the probe answers True unconditionally", SR,
     '    mod = (_sys.modules.get("experiment_11_orchestrator")\n'
     '           or _sys.modules.get("bench.experiment_11_orchestrator"))',
     '    return True, "PROBED (mutated: unconditional)"\n'
     '    mod = (_sys.modules.get("experiment_11_orchestrator")\n'
     '           or _sys.modules.get("bench.experiment_11_orchestrator"))'),

    ("M3 the sentinel is removed, so a fall-through reaches call_codex", SR,
     "        mod.call_codex = _sentinel\n",
     ""),

    ("M4 the finally restore is dropped", SR,
     "    finally:\n        mod.call_codex = original",
     "    finally:\n        pass"),

    ("M5 the no-call_codex guard is dropped, so the probe may reach a vendor", SR,
     '    if not hasattr(mod, "call_codex"):',
     '    if False:'),
]


def main() -> int:
    red = skipped = 0
    for name, rel, live, mutated in MUTATIONS:
        path = REPO / rel
        original = path.read_text(encoding="utf-8")
        if original.count(live) != 1:
            print(f"  {name}: PATTERN NOT UNIQUE ({original.count(live)}) "
                  f"-- STALE")
            skipped += 1
            continue
        try:
            path.write_text(original.replace(live, mutated), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", GUARD, "-q",
                 "-p", "no:cacheprovider"],
                capture_output=True, text=True, timeout=600, cwd=str(REPO))
            tail = [ln for ln in (proc.stdout or "").strip().splitlines() if ln]
            if proc.returncode != 0:
                red += 1
                print(f"  {name}: RED  :: {tail[-1] if tail else ''}")
            else:
                print(f"  {name}: GREEN -- MUTATION SURVIVED :: "
                      f"{tail[-1] if tail else ''}")
        finally:
            path.write_text(original, encoding="utf-8")
            assert path.read_text(encoding="utf-8") == original, (
                f"RESTORE FAILED for {rel} -- fix by hand from git")
    live_count = len(MUTATIONS) - skipped
    print(f"\n{red} of {live_count} live mutations turned the guard red "
          f"({skipped} stale)")
    return 0 if red == live_count and live_count else 1


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help           # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
