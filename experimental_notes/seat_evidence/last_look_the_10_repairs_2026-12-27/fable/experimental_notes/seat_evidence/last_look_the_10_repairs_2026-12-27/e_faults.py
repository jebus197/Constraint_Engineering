# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8c62e10624d1fd6f474cc42365de136e2e3f28061417d950fa673a8696628400
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E(a): puts 1 fault into a copy of a program (never the file itself) and calls the test that must notice it.

`python3 e_faults.py row "GROUP" "TITLE"`      a row of experimental_notes/data/deliberate_breaks_2026-12-23.json
`python3 e_faults.py own FILE TEST_FILE WORDS OLD NEW`   a fault of my own: OLD must stand exactly once in FILE
`python3 e_faults.py rows FILE`                does every row on FILE still find its old text exactly once?
Printed: what tests_by_hand.py says with the fault in (and, with `row`, without it)."""
import json
import pathlib
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
ROWS = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())


def call(test_file, words, source=None):
    cmd = [sys.executable, str(HERE / "tests_by_hand.py"), test_file, "-k", words]
    if source:
        cmd += ["--source", source]
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=str(HERE))
    return (out.stdout.strip().splitlines() or [out.stderr.strip()[-300:]])


def with_fault(file, old, new, test_file, words):
    text = (REPO / file).read_text()
    assert text.count(old) == 1, f"the old text stands {text.count(old)} times in {file}"
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(text.replace(old, new))
    return call(test_file, words, f"{pathlib.Path(file).stem}={f.name}")


if __name__ == "__main__":
    if sys.argv[1] == "rows":
        text, bad, n = (REPO / sys.argv[2]).read_text(), [], 0
        for group, g in ROWS.items():
            for file, title, old, new, test in g["cases"]:
                if file == sys.argv[2]:
                    n += 1
                    if text.count(old) != 1:
                        bad.append((group, title, text.count(old)))
        print(f"{n} rows on {sys.argv[2]}; {len(bad)} do not find their old text exactly once")
        for row in bad:
            print("   ", row)
    elif sys.argv[1] == "row":
        g = ROWS[sys.argv[2]]
        file, title, old, new, test = next(c for c in g["cases"] if c[1] == sys.argv[3])
        print(f"{title!r} -> {test}")
        test_file = next(t.split("::")[0] for t in g["tests"] if t.endswith(".py") or "::" in t)
        test_file = next((t.split("::")[0] for t in g["tests"] if ".py" in t and f"def {test}" in (REPO / t.split("::")[0]).read_text()), test_file)
        print("   without the fault:", call(test_file, test)[-1])
        got = with_fault(file, old, new, test_file, test)
        print("   with the fault:   ", got[-1])
        for line in got[:2]:
            print("      ", line[:230])
    else:
        _, _, file, test_file, words, old, new = sys.argv
        got = with_fault(file, old, new, test_file, words)
        print("   with my fault:", got[-1])
        for line in got[:3]:
            if line != got[-1]:
                print("      ", line[:230])
