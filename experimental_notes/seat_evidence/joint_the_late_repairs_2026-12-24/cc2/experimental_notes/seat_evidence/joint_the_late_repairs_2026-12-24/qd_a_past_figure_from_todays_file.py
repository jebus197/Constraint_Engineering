# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 72f15b81d3126a5e0c2006b74511674a1a94594640bed12175e605960d9d2f28
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D(b): `test_convergence_location.py` pins exp42's figures (June 2026) computed with the names of
TODAY's bench/cdsfl_registry/composer.py. Adds 1 function, named by a word exp42's findings use,
to the composer (restored after), and calls the 3 tests. FALSIFIED if any goes red.

    python3 -B <this>
"""
import collections, importlib.util, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench.convergence_location import target_symbols
T = REPO / "bench/tests/test_convergence_location.py"
spec = importlib.util.spec_from_file_location("tcl", T); mod = importlib.util.module_from_spec(spec); sys.modules["tcl"] = mod
spec.loader.exec_module(mod)
comp = pathlib.Path(mod.COMPOSER).resolve(); good = comp.read_text(encoding="utf-8")
have = target_symbols(good)
rep = json.load(open(mod.RUN))
text = json.dumps(rep).lower()
words = collections.Counter(w for w in re.findall(r"\b[a-z]{6,14}\b", text) if w not in have)
red = 0
for word, n in words.most_common(3):
    comp.write_text(good + f"\n\ndef {word}():\n    return None\n", encoding="utf-8")
    try:
        for name in ("test_exp42_location_keyed_convergence_round7",):
            try:
                getattr(mod, name)(); print(f"def {word}() added ({n} uses in exp42): {name} PASS")
            except AssertionError as e:
                red += 1; print(f"def {word}() added ({n} uses in exp42): {name} RED  {str(e)[:100]}")
    finally:
        comp.write_text(good, encoding="utf-8")
assert comp.read_text(encoding="utf-8") == good
getattr(mod, "test_exp42_location_keyed_convergence_round7")(); print("composer restored: the test passes again")
print(("FALSIFIED: " if red else "NOT FALSIFIED: ") + f"{red} of 3 single-function edits of today's composer turn a June figure red")
