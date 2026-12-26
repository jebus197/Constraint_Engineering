# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 66cf1d582aaaeb71a1b1282a83ca019fc65128d6274326019ebce860790f5283
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): answers that the repaired reader of findings reads WORSE than the reader before it.

Each answer goes through the REAL `bench/runner_core.py:parse_findings` of the project the script
stands in (or of PROJECT, if given) and through the reader before the repair, which is rebuilt by
applying the change diff's runner_core hunk in reverse. Prints FALSIFIED for each case in which
the project's reader is worse, and exits 1 if any is.

    python3 -B <this> [PROJECT]
"""
import importlib.util, pathlib, subprocess, sys, tempfile, io, contextlib
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
PROJECT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO
#: the reader as dispatched, kept before this seat repaired it; the diff is reversed on it
DISPATCHED = HERE / "runner_core.py.orig" if (HERE / "runner_core.py.orig").exists() else REPO / "bench/runner_core.py"
DIFF = REPO / "experimental_notes/evidence/changed_since_your_last_answers_2026-12-24.diff"
SEAT = "CC2-SIM"


def hunk():
    out, on = [], False
    for ln in DIFF.read_text(encoding="utf-8").splitlines(keepends=True):
        if ln.startswith("diff --git "):
            on = ln.split()[2] == "a/bench/runner_core.py"
        if on:
            out.append(ln)
    return "".join(out)


def load(path, name):
    sys.path[:0] = [str(REPO), str(REPO / "bench")]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_qa_c_"))
(tmp / "bench").mkdir()
(tmp / "bench/runner_core.py").write_bytes(DISPATCHED.read_bytes())
r = subprocess.run(["patch", "-R", "-p1", "-d", str(tmp)], input=hunk(), text=True, capture_output=True)
assert r.returncode == 0, r.stdout + r.stderr
OLD = load(tmp / "bench/runner_core.py", "runner_core_before")
NEW = load(PROJECT / "bench/runner_core.py", "runner_core_now")


def read(mod, text):
    with contextlib.redirect_stdout(io.StringIO()):
        return [(f.finding_id, f.severity, f.description[:48]) for f in mod.parse_findings(SEAT, 2, text)]


MINE = ('[{"FINDING_ID": "F001", "SEVERITY": 0.8, "FLAW_CLASS": 2, "DESCRIPTION": "MY OWN: load() '
        'accepts a negative count"}, {"FINDING_ID": "F002", "SEVERITY": 0.75, "DESCRIPTION": '
        '"MY OWN: decay_rate is never range-checked"}]')
QUOTED = "".join(
    f"\nFINDING_ID: F00{i}\nSEVERITY: 0.4\nDESCRIPTION: QUOTED FROM Fable-SIM, which I CHALLENGE: claim {i}\n"
    for i in (1, 3, 4))
CASES = {
    "1. its own JSON findings, and 3 of another seat's quoted on labelled lines to be challenged":
        "My findings this round:\n" + MINE + "\n\n## Responses to other seats\nI quote Fable-SIM's "
        "entries as filed, then CHALLENGE them:\n" + QUOTED,
    "2. 1 finding, then restated under the seat's full name in the round summary":
        "FINDING_ID: F001\nSEVERITY: 0.8\nDESCRIPTION: load() accepts a negative count\n\n"
        "## Summary\nFINDING_ID: CC2-SIM_F001\nSEVERITY: 0.8\nDESCRIPTION: load() accepts a negative "
        "count (restated)\n",
    "3. a convergence declaration written as an envelope under the seat's own name":
        "CONFIRM C0004 -- reproduced.\n<<<CDSFL_FIELD field=DESCRIPTION id=CC2-SIM-CONVERGE>>>\n"
        "CONVERGED. Justification: no material defect remains.\n<<<CDSFL_FIELD_END>>>\n",
    "4. a withdrawal headed with the seat's full name":
        "Round 4.\n\n### CC2-SIM_F301 — WITHDRAWN\n\nFlagged NEAR-DUPLICATE of Fable-SIM_F002. I cannot "
        "show a distinct mechanism, so I withdraw it.\n\n### C0023 -- corroboration re-emission\n\n"
        "<<<CDSFL_FIELD field=CORROBORATION id=C0023>>>\nR_old = 0.50\n<<<CDSFL_FIELD_END>>>\n"
        "FALSIFIER: the one attached to C0023 last round still fires.\n",
}
bad = 0
for name, text in CASES.items():
    o, n = read(OLD, text), read(NEW, text)
    ids = [x[0] for x in n]
    worse = {
        "1": any("QUOTED" in x[2] for x in n) and not any("MY OWN" in x[2] for x in n),
        "2": len(ids) != len(set(ids)) and len(set(x[0] for x in o)) == len(o),
        "3": any("CONVERGE" in i for i in ids) and not any("CONVERGE" in x[0] for x in o),
        "4": any("WITHDRAWN" in x[2] or "F301" in x[0] for x in n) and not o,
    }[name[0]]
    bad += worse
    print(("FALSIFIED: " if worse else "NOT FALSIFIED: ") + name)
    print("   before:", o)
    print("   now:   ", n)
sys.exit(1 if bad else 0)
