"""A test whose message holds the word guard, setup or precondition is read as an error, even if it says FALSIFIED.

    python3 -B guard_words.py            from any folder; it finds the project above itself

bench/falsifier_verify.py (_read_verdict) returns ERROR when the line of an AssertionError holds 1 of the 3 words, because
a test that cannot set itself up has shown nothing. In the orchestrator run that also met a test whose message said
FALSIFIED and named the duplicate guard, a part of the reviewed file (C0017). The repair leaves the rule out when the
same line says FALSIFIED. This program reads the messages of every assertion in every stored test, says how many hold
1 of the words, with and without FALSIFIED, and prints those that the repair lets through, so that they can be read.
It runs no test and changes nothing.
"""
import ast
import collections
import json
import pathlib
import re
import sys
import warnings

HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "bench/logs").is_dir())
WORD = re.compile(r"(?<![A-Z_])FALSIFIED\b")
SURROUNDINGS = re.compile(r"\b(setup|precondition|guard)\b", re.I)


def codes(o):
    """Every test text below `o`, wherever the report keeps it."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("falsifier", "falsifier_code") and isinstance(v, str) and v.strip():
                yield v
            else:
                yield from codes(v)
    elif isinstance(o, list):
        for v in o:
            yield from codes(v)


def messages(code):
    """The text of every message of an assertion, as far as it is written out."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return
    for n in ast.walk(tree):
        said = n.msg if isinstance(n, ast.Assert) else None
        if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and getattr(n.exc.func, "id", "") == "AssertionError":
            said = n.exc.args[0] if n.exc.args else None
        if said is not None:
            yield "".join(c.value for c in ast.walk(said) if isinstance(c, ast.Constant) and isinstance(c.value, str))


def main():
    warnings.simplefilter("ignore")
    seen, runs = {}, collections.defaultdict(set)
    reports = sorted({p.resolve() for p in (ROOT / "bench/logs").glob("*/*_report.json")})
    for p in reports:
        try:
            report = json.loads(p.read_text(errors="replace"))
        except ValueError:
            continue
        for code in codes(report):
            seen[code] = seen.get(code) or list(messages(code))
            runs[code].add(p.parent.name)
    count = collections.Counter()
    let_through = []
    for code, said in seen.items():
        hold = [m for m in said if SURROUNDINGS.search(m.split("\n")[0])]
        count["tests"] += 1
        count["with 1 of the 3 words in a message"] += bool(hold)
        both = [m for m in hold if WORD.search(m.split("\n")[0])]
        count["of these with FALSIFIED in the same line"] += bool(both)
        let_through += [(sorted(runs[code])[0], m) for m in both]
    print(f"{len(reports)} reports: {dict(count)}")
    for run, m in let_through:
        print(f"  {run[:44]}: {' '.join(m.split())[:230]}")


if __name__ == "__main__":
    sys.exit(main())
