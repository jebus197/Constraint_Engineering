"""The archived tests that can only say yes, and the findings that stand on one (repair 7, and the register of confounds).

Reads every test of the archive with `cannot_say_no`, each run once. With --entry it prints the part `findings_NOT_proven` of the confound
`proven-by-a-test-that-could-only-say-yes` in bench/directives/universal/archived_run_confounds.json. Run from the project folder; some seconds."""
import collections
import json
import os
import pathlib
import sys
import tempfile

import mpmath as mp
from scipy.stats import binomtest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
from bench.falsifier_verify import cannot_say_no  # noqa: E402


def share(k, n):
    """k of n with its Wilson interval at 95 per cent; SciPy, and by hand with mpmath."""
    a = binomtest(k, n).proportion_ci(method="wilson")
    z, p = mp.sqrt(2) * mp.erfinv(mp.mpf("0.95")), mp.mpf(k) / n
    m, h = (p + z**2 / (2 * n)) / (1 + z**2 / n), z / (1 + z**2 / n) * mp.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    assert abs(a.low - float(m - h)) < 1e-9 and abs(a.high - float(m + h)) < 1e-9
    return f"{k} of {n} = {k / n:.3f}, Wilson [{a.low:.3f}, {a.high:.3f}]"


def standing():
    """({test: why it can only say yes, or ""}, {run: the findings whose proof is such a test})."""
    tests, runs = {}, collections.defaultdict(dict)
    for path, _, entries in registers():
        for cid, e in entries.items():
            code = e.get("falsifier_code") or ""
            if code and code not in tests:
                tests[code] = cannot_say_no(code)
            if code and tests[code] and e.get("falsifier_verdict") == "CONFIRMED":
                runs[path.parent.name][cid] = e.get("status")
    return tests, runs


if __name__ == "__main__":
    tests, runs = standing()
    if "--entry" in sys.argv:
        print(json.dumps({r: sorted(c) for r, c in sorted(runs.items())}, indent=1))
        sys.exit()
    print("different tests that can only say yes:", share(sum(map(bool, tests.values())), len(tests)))
    print("by their form:", *(f"\n   {n:4d}  {w}" for w, n in collections.Counter(w[:60] for w in tests.values() if w).most_common()))
    print(sum(map(len, runs.values())), "findings in", len(runs), "runs stand on one:", dict(collections.Counter(s for r in runs.values() for s in r.values())))
