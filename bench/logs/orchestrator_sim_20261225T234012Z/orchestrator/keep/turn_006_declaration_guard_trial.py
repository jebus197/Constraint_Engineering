"""Turn 6 trial (Orchestrator-SIM). Read-only on the run.
Q: which DESCRIPTION envelopes of this run does the declared-convergence guard at bench/runner_core.py:2045 stand down,
   today (A) and under 2 candidates (B, C)? A guard must catch every declaration and no finding.
   A = r"\\W{0,4}CONVERGED\\b"                       (as written)
   B = r"\\W{0,4}CONVERG(?:ED\\b|ENCE\\s+DECLAR)"      (first words CONVERGED, or CONVERGENCE DECLARED / DECLARATION)
   C = first line holds "converg", any case            (the wide one, to show what it costs)
   "declaration" (my label, by reading) = the text says the seat declares convergence and names no defect.
usage: python3 -I -B keep/turn_006_declaration_guard_trial.py <logs_dir>
"""
import glob, json, os, re, sys
LOGS = sys.argv[1]
A = lambda t: bool(re.match(r"\W{0,4}CONVERGED\b", t))
B = lambda t: bool(re.match(r"\W{0,4}CONVERG(?:ED\b|ENCE\s+DECLAR)", t))
C = lambda t: "converg" in (t.strip().splitlines() or [""])[0].lower()
env = re.compile(r"<<<CDSFL_FIELD field=(\w+) id=([^>\s]+)>>>(.*?)<<<CDSFL_FIELD_END>>>", re.S)
rows = []
for f in sorted(glob.glob(LOGS + "/r[0-9]*_*-sim_*.json")):
    name = os.path.basename(f).split("_2026")[0]
    by = {}
    for field, owner, payload in env.findall(json.load(open(f))["response"]):
        by.setdefault(owner, {})[field.upper()] = payload.strip()
    for owner, fields in by.items():
        if "DESCRIPTION" in fields:
            d = fields["DESCRIPTION"]
            decl = bool(re.search(r"(?i)\bconverg\w*\s+declar|\bdeclar\w*\s+converg|^\W*converged\b", d[:200]))
            rows.append((name, owner, sorted(fields), decl, A(d), B(d), C(d), d[:70].replace("\n", " ")))
print(f"{len(rows)} DESCRIPTION envelopes in {len(glob.glob(LOGS + '/r[0-9]*_*-sim_*.json'))} replies")
for r in rows:
    if r[3] or r[4] or r[5] or r[6]:
        print(f"  {r[0]:16s} id={r[1]:22s} declaration={r[3]!s:5s} A={r[4]!s:5s} B={r[5]!s:5s} C={r[6]!s:5s} fields={r[2]} | {r[7]}")
decl = [r for r in rows if r[3]]; find = [r for r in rows if not r[3]]
for lab, i in (("A", 4), ("B", 5), ("C", 6)):
    print(f"{lab}: declarations stood down {sum(r[i] for r in decl)} of {len(decl)}; findings wrongly stood down {sum(r[i] for r in find)} of {len(find)}")
only = [r for r in find if set(r[2]) <= {"DESCRIPTION"}]
print(f"findings whose envelope set is DESCRIPTION alone: {len(only)} of {len(find)} (what a 'description-only' structural rule would also drop)")
# the fixtures pinned by bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py:413-432
pinned_decl = ["CONVERGED.\n\nJustification — what was assessed and why no material defect remains under the five categories:",
               "CONVERGED. Justification: each claim carries 1 defect.", "CONVERGED for this seat. Scoped null-finding justification:"]
pinned_find = ["The gate reports CONVERGED while a critical finding is open.", "a planted defect"]
breakers = ["CONVERGENCE DECLARATION is accepted by `declare()` with an empty evidence list, so a seat can close a review unevidenced.",
            "Convergence declared too early: check_convergence passes at round 3 with novel=5.",
            "I declare convergence for my seat. No new material defect.",
            "No new DISCOVERY findings. Convergence declared, with evidence."]
for lab, fn in (("A", A), ("B", B), ("C", C)):
    print(f"{lab}: pinned declarations stood down {sum(map(fn, pinned_decl))} of 3; pinned findings stood down {sum(map(fn, pinned_find))} of 2; "
          f"break cases [real finding in capitals, real finding, declaration, declaration] -> {[fn(x) for x in breakers]}")
