# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 89b484bd5cd40ffc9bf4ec8f548e98e9a88a76c6cf0ccf86a516cc8bbec890a9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(c): answers which the reader of findings that stands in the project reads WORSE than
the one before the repair of 2026-12-24 did.

usage: qa_c_answers_the_new_reader_reads_worse.py [<path of the runner_core.py to judge>]

Imports the REAL bench/runner_core.py (or the copy named) and, for comparison only, the pre-repair
copy at old_reader/bench/runner_core.py. Each case prints what both readers return. FALSIFIED is
printed, and the exit code is 1, iff a case of the kind the archived stand-in seats really wrote
(cases 1 and 2) is read worse; the made-up cases 3 to 5 are reported and do not decide.
"""
import contextlib, importlib.util, io, pathlib, sys
E = pathlib.Path(__file__).resolve().parent
ROOT = E.parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

judged = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "bench" / "runner_core.py"
new = load("runner_core", judged)
old = load("runner_core_before_the_repair", E / "old_reader" / "bench" / "runner_core.py")

def read(mod, seat, reply):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return [(f.finding_id, f.severity, " ".join((f.description or "").split())[:70])
                for f in mod.parse_findings(seat, 1, reply)]

WITHDRAWN = """## §17 RESPONSE — both flagged findings resolved

### Codex-SIM_F201 (C0022) — **WITHDRAWN**

The schema flagged all five admissibility gates. I cannot supply them, so I withdraw it.

### Codex-SIM_F202 (C0023) — **WITHDRAWN**

Flagged NEAR-DUPLICATE (cosine 0.71 to CC2-SIM_F001). I agree and withdraw it.

## VERDICTS

### **CONFIRM C0009** — with an exact-frame receipt

FIND: `engine.py:493` `config = _load_toml(path)` is unguarded, as C0009 says.

## NEW DISCOVERY FINDINGS — none, with scoped justification
"""
CONVERGED = """CONFIRM C0006 | reproduced by executing the listing

## Convergence declaration (§10)

<<<CDSFL_FIELD field=DESCRIPTION id=CC2-SIM-CONVERGE>>>
CONVERGED. Justification: both HARD defects are confirmed by tool and nothing new was found.
<<<CDSFL_FIELD_END>>>
"""
OWN_JSON = """My finding this round:

[{"FINDING_ID": "F007", "SEVERITY": 0.8, "DESCRIPTION": "save() writes the file in 2 moves"}]

For comparison, the 2 registry entries it is NOT a duplicate of, quoted as they were filed:

FINDING_ID: F001
SEVERITY: 0.9
FIND: (Codex-SIM, C0001) pi_mem leaves BETA_0 out of the denominator

FINDING_ID: F002
SEVERITY: 0.6
FIND: (Gemini-SIM, C0002) load() does not check the counts it reads
"""
ANOTHERS = """## DISCOVERY F008 — Fable-SIM's finding, which I reproduce and do not claim

SEVERITY: 0.7
FIND: quoted from Fable-SIM: pi_mem's placeholder is counted as evidence
"""
TWICE = """FINDING_ID: CC2-SIM_F009
SEVERITY: 0.7
FIND: blended_prior takes rho outside 0 to 1

Recap for the registry:

FINDING_ID: F009
SEVERITY: 0.7
FIND: blended_prior takes rho outside 0 to 1
"""
CASES = [
    (1, True, "Codex-SIM", "a WITHDRAWAL headed with the seat's own full name (2 archived answers, 3 names)", WITHDRAWN),
    (2, True, "CC2-SIM", "a CONVERGENCE DECLARATION in a DESCRIPTION envelope (1 archived answer)", CONVERGED),
    (3, False, "CC2-SIM", "its own finding as JSON with words, beside 2 labelled quotes (0 archived answers)", OWN_JSON),
    (4, False, "Gemini-SIM", "another seat's finding quoted under `## DISCOVERY F008` (0 of the 145 new names)", ANOTHERS),
    (5, False, "CC2-SIM", "1 finding under its full name and again under the short one (0 new archived answers)", TWICE),
]
bad = 0
for n, decides, seat, what, reply in CASES:
    was, now = read(old, seat, reply), read(new, seat, reply)
    worse = {1: len(now) > len(was), 2: len(now) > len(was),
             3: not any(i.endswith("_F007") for i, _s, _d in now) and any(i.endswith("_F007") for i, _s, _d in was),
             4: any(i.endswith("_F008") for i, _s, _d in now) and not any(i.endswith("_F008") for i, _s, _d in was), 5: len(now) != len({i for i, _s, _d in now})}[n]
    print(f"case {n}: {what}\n   before the repair: {was}\n   the reader judged:  {now}\n   "
          f"{'READ WORSE' if worse else 'not worse'}{'' if decides else '   (made up; does not decide)'}")
    bad += worse and decides
print(f"\nFALSIFIED: {bad} form(s) the archived stand-in seats really wrote are read worse than before the repair"
      if bad else "\nNOT FALSIFIED: no form the archived stand-in seats really wrote is read worse than before")
raise SystemExit(1 if bad else 0)
