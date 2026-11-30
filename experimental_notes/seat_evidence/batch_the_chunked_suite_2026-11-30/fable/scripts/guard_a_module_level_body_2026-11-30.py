# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_chunked_suite_2026-11-30', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0eff40d1a60cb96a5fef5b8b156d3b2d928c65b95957dc06ec97ea6f052ee42a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Put a script's module-level body under `if __name__ == "__main__":` WITHOUT
changing what it computes, and PROVE that by comparing syntax trees.

WHY THIS EXISTS. 9 scripts write at module level, so
`bench/tests/test_operational_scripts.py` mutates the working tree by importing
them. 2 textual repairs failed on 2026-11-30:
  1. wrapping in `def main()` turned module names into locals: `UnboundLocalError`;
  2. indenting everything below the imports ALSO indented the continuation lines
     of every multi-line string literal. In a mutation harness those literals
     are the ANCHORS, so each anchor's count in the subject went from 1 to 0,
     every mutation was SKIPPED, and the harness printed 0 of 3 and exited 0.

THE MECHANISM HERE. `if __name__ == "__main__":` opens no new scope, so failure 1
cannot occur. Lines that begin INSIDE a string token are left unindented, so
failure 2 cannot occur. And neither is trusted: the result is accepted only if
`ast.dump` of the guarded statements EQUALS `ast.dump` of the originals, which
compares every string constant by value. Any difference refuses the rewrite.

USAGE
  python3 scripts/guard_a_module_level_body_2026-11-30.py <script.py>           # dry run
  python3 scripts/guard_a_module_level_body_2026-11-30.py <script.py> --write
"""
from __future__ import annotations
import ast
import io
import pathlib
import sys
import tokenize


def _split_at(tree: ast.Module) -> int:
    """Index of the first statement that is not docstring, import or `__future__`."""
    for i, node in enumerate(tree.body):
        is_doc = (i == 0 and isinstance(node, ast.Expr)
                  and isinstance(node.value, ast.Constant)
                  and isinstance(node.value.value, str))
        if not (is_doc or isinstance(node, (ast.Import, ast.ImportFrom))):
            return i
    return len(tree.body)


def _lines_inside_strings(src: str) -> set:
    """1-based numbers of lines that START inside a string token."""
    inside, open_f = set(), []
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        name = tokenize.tok_name[tok.type]
        if name == "STRING":
            inside.update(range(tok.start[0] + 1, tok.end[0] + 1))
        elif name == "FSTRING_START":
            open_f.append(tok.start[0])
        elif name == "FSTRING_MIDDLE":
            inside.update(range(tok.start[0] + 1, tok.end[0] + 1))
        elif name == "FSTRING_END" and open_f:
            open_f.pop()
    return inside


def guard(src: str) -> str:
    """The guarded source. Raises ValueError when equivalence cannot be shown."""
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if (isinstance(node, ast.Compare) and isinstance(node.left, ast.Name)
                and node.left.id == "__name__"):
            raise ValueError("already tests __name__; guard it by hand")
    k = _split_at(tree)
    if k == len(tree.body):
        raise ValueError("nothing below the imports to guard")
    first = tree.body[k]
    start = min([first.lineno] + [d.lineno for d in getattr(first, "decorator_list", [])])
    lines = src.splitlines(keepends=True)
    # comments directly above the first statement travel with it
    while start > 1 and lines[start - 2].lstrip().startswith("#"):
        start -= 1
    keep = _lines_inside_strings(src)
    out = lines[:start - 1] + ['if __name__ == "__main__":\n']
    for no, line in enumerate(lines[start - 1:], start):
        out.append(line if (no in keep or not line.strip()) else "    " + line)
    new = "".join(out)
    new_tree = ast.parse(new)
    wrapper = new_tree.body[k]
    same_head = ([ast.dump(n) for n in new_tree.body[:k]]
                 == [ast.dump(n) for n in tree.body[:k]])
    same_body = (isinstance(wrapper, ast.If) and len(new_tree.body) == k + 1
                 and [ast.dump(n) for n in wrapper.body]
                 == [ast.dump(n) for n in tree.body[k:]])
    if not (same_head and same_body):
        raise ValueError("guarded body is NOT syntax-tree-identical to the "
                         "original; refusing to write")
    return new


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    path = pathlib.Path(argv[0])
    try:
        new = guard(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"REFUSED {path}: {exc}")
        return 1
    if "--write" in argv:
        path.write_text(new, encoding="utf-8")
        print(f"GUARDED {path}: body is syntax-tree-identical")
    else:
        print(f"WOULD GUARD {path}: body is syntax-tree-identical (dry run)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
