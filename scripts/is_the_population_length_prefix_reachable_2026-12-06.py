#!/usr/bin/env python3
"""Can any LEGAL input distinguish a length prefix in `population_digest`?

★ WHY IT WAS ASKED. `scripts/suite_record.py:population_digest` joins a run's
file list with NUL to form the population identity. A first version also mixed
`len(paths)` in "so a prefix can never alias a whole". The mutation harness
`scripts/the_partial_suite_mutations_2026-11-30.py` then reported reverting that
prefix as a permanent GREEN HOLE -- no test noticed. Before adding a test, the
right question is whether a test is POSSIBLE: an addition nothing can reach is
refused by `additive-standard` in its symmetric form.

A POSIX path may contain any byte except NUL and '/', so NUL-joining should
already be a prefix-free, injective encoding of a LIST of paths. If it is, the
prefix is unreachable and must go rather than acquire a test that cannot fail.

★ THE FIRST RUN OF THIS CHECK PRINTED A CONCLUSION ITS OWN NUMBERS CONTRADICTED,
and that is recorded here rather than quietly corrected. Its alphabet contained
`a\\0b` -- a path holding a NUL, which no filesystem permits -- and under that
ILLEGAL input NUL-joining showed 9 collisions without the prefix and 1 with it,
while the script's closing prose asserted injectivity. The figures were sound
about the inputs given and could not answer the question asked. `a derived
sentence can invert its source`.

2 ROUTES, as this project requires of any computational claim: exhaustive
enumeration, and a SymPy count of the domain so the enumeration is shown to have
covered ALL of it rather than merely a lot of it. A CENSUS, so no confidence
interval is quoted: there is no sampling frame.
"""
import hashlib
import itertools
import sys

import sympy

#: Every entry is a LEGAL path: newlines and slashes are permitted, NUL is not.
ALPHA = ["a", "b", "a\nb", "b\na", "a/b"]
MAXLEN = 3
DECISIVE = (["a\nb", "a"], ["a", "b\na"])


def enc(paths, *, delim: bytes, prefix: bool) -> str:
    acc = hashlib.sha256()
    if prefix:
        acc.update(str(len(paths)).encode() + b"\0")
    for p in paths:
        acc.update(p.encode() + delim)
    return acc.hexdigest()


def collisions(lists, *, delim: bytes, prefix: bool) -> int:
    seen, n = {}, 0
    for L in lists:
        h = enc(list(L), delim=delim, prefix=prefix)
        if h in seen and seen[h] != list(L):
            n += 1
        seen.setdefault(h, list(L))
    return n


def main() -> int:
    lists = []
    for k in range(1, MAXLEN + 1):
        lists.extend(itertools.product(ALPHA, repeat=k))
    expected = sum(sympy.Integer(len(ALPHA)) ** i
                   for i in range(1, MAXLEN + 1))
    if len(lists) != int(expected):
        print(f"REFUSING: enumerated {len(lists)} lists, SymPy says {expected}",
              file=sys.stderr)
        return 2
    print("IS THE POPULATION LENGTH PREFIX REACHABLE")
    print(f"domain: {len(lists)} lists of LEGAL paths "
          f"(SymPy confirms sum of {len(ALPHA)}^k for k=1..{MAXLEN})")
    res = {}
    for name, delim in (("NUL", b"\0"), ("newline", b"\n")):
        for prefix in (True, False):
            res[(name, prefix)] = collisions(lists, delim=delim, prefix=prefix)
            print(f"  delim={name:8} prefix={str(prefix):5} "
                  f"collisions={res[(name, prefix)]}")
    a, b = DECISIVE
    print(f"decisive pair, EQUAL lengths: {a!r} vs {b!r}")
    for name, delim in (("NUL", b"\0"), ("newline", b"\n")):
        same = enc(a, delim=delim, prefix=True) == enc(b, delim=delim,
                                                       prefix=True)
        print(f"  delim={name:8} collide={same}")
    ok = (res[("NUL", True)] == 0 and res[("NUL", False)] == 0
          and res[("newline", True)] > 0)
    print()
    print(f"VERDICT: NUL-joining is injective WITH and WITHOUT the prefix "
          f"({res[('NUL', True)]} and {res[('NUL', False)]} collisions), so no "
          f"legal input distinguishes the prefix and it was REMOVED. The "
          f"newline delimiter collides on {res[('newline', True)]} pairs even "
          f"WITH the prefix, so that mutation is genuine and its test is the "
          f"decisive pair.")
    if not ok:
        print("REFUSING: the measured pattern does not support the verdict "
              "above", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(__file__.rsplit("/", 1)[0]))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__, takes_no_arguments=True)
    except ImportError:
        pass
    raise SystemExit(main())
