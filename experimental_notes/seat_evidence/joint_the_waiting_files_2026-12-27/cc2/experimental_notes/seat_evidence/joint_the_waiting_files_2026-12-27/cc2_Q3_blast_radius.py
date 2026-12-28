# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 91694f90efad41a12f80137bb04aa315338114e0195b28101c44936235e30b29
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q3, seat cc2: how many archived falsifier sources would `_reads_closed_history` refuse during a paid
run, and how many of those start the git program at all? Corpus: the enumerator of the project's own
producer `scripts/does_any_falsifier_read_the_evidence_2026-10-12.py` (as the other seat used).
A source counts as WOULD-BE-REFUSED when it starts a child AND one of its string literals matches the
check's own regex (an over-approximation: a literal may not reach the child). It counts as STARTS-GIT
when a literal list/tuple begins with "git" or a literal shell string has git at a command position.
Wilson 95% by statsmodels."""
import ast, importlib.util, pathlib, re
from statsmodels.stats.proportion import proportion_confint
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("producer", REPO / "scripts/does_any_falsifier_read_the_evidence_2026-10-12.py")
producer = importlib.util.module_from_spec(spec); spec.loader.exec_module(producer)
CHECK = re.compile(r"(?:^|[\s;|&(/])git(?:\s|$)")                    # bench/falsifier_verify.py:642
SPAWN = re.compile(r"subprocess|os\.system|os\.popen|Popen|os\.exec|posix_spawn|pty\.spawn|check_output")
COMMAND_POS = re.compile(r"(?:^|[;|&(]|&&|\|\||\$\()\s*(?:(?:/usr/bin/)?env\s+|exec\s+|command\s+)?(?:\S*/)?git(?:\s|$)")
texts = [s if isinstance(s, str) else (s[-1] if isinstance(s, (tuple, list)) else str(s))
         for s in producer.falsifier_sources()]

def literals(t):
    try:
        tree = ast.parse(t)
    except SyntaxError:
        return re.findall(r"'([^'\n]*)'|\"([^\"\n]*)\"", t) and [a or b for a, b in re.findall(r"'([^'\n]*)'|\"([^\"\n]*)\"", t)], False
    strs, starts = [], False
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            strs.append(n.value)
            if COMMAND_POS.search(n.value):
                starts = True
        if isinstance(n, (ast.List, ast.Tuple)) and n.elts and isinstance(n.elts[0], ast.Constant) \
                and isinstance(n.elts[0].value, str) and re.fullmatch(r"(?:\S*/)?git", n.elts[0].value):
            starts = True
        if isinstance(n, (ast.List, ast.Tuple)) and len(n.elts) > 1 and isinstance(n.elts[0], ast.Constant) \
                and n.elts[0].value in ("env", "/usr/bin/env") and isinstance(n.elts[1], ast.Constant) and n.elts[1].value == "git":
            starts = True
    return strs, starts

n = len(texts); refused = []; start_git = []
for t in texts:
    if not SPAWN.search(t):
        continue
    strs, starts = literals(t)
    if any(CHECK.search(s) for s in strs):
        refused.append(t)
        if starts:
            start_git.append(t)
def w(k):
    lo, hi = proportion_confint(k, n, method="wilson"); return f"{k} of {n}, Wilson [{lo:.4%}, {hi:.4%}]"
print(f"archived falsifier sources: {n}")
print(f"would be refused by the word check during a paid run: {w(len(refused))}")
print(f"  of which start the git program: {len(start_git)}; refused while not starting git: {w(len(refused) - len(start_git))}")
for t in [x for x in refused if x not in start_git][:4]:
    m = next(CHECK.search(s) for s in literals(t)[0] if CHECK.search(s))
    s = next(s for s in literals(t)[0] if CHECK.search(s))
    print("   e.g. literal:", repr(s[max(0, m.start() - 60): m.end() + 40])[:160])
