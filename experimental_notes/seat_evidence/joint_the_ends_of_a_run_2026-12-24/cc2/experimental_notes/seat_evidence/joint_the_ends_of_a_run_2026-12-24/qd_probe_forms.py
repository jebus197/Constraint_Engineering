# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e4edec694c4c84ec692f9482937d96aab833d1ff586f89884b3d43748d6a8f96
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Question D (cc2 fork): which withdrawal / closing headings the REAL reader still mints.
# usage: python3 -B <this file> [runner_core.py to load]      from the project folder
import contextlib, importlib.machinery, importlib.util, io, pathlib, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/runner_core.py"
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    loader.exec_module(R)
BODY = "\n\nSEVERITY: 0.0 (withdrawn)\nFIND: my own P-pass refuted the claim, so I take it back.\n"
FORMS = [
    "### Codex-SIM_F201 (C0022) — **WITHDRAWN**",
    "### Codex-SIM_F201 — WITHDRAWN",
    "### Codex-SIM_F201 — Withdrawn",
    "### Codex-SIM_F201 — [WITHDRAWN]",
    "### Codex-SIM_F201 — the scan leaks a handle (withdrawn)",
    "### Codex-SIM_F201 — RETRACTED",
    "### Codex-SIM_F201 — WITHDRAW",
    "### Codex-SIM_F201 → WITHDRAWN",
    "### Codex-SIM_F201 WITHDRAWN",
    "## F003 — RETRACTED (was: `PolicyResult.violations` never populated)",           # archived
    "### FINDING_ID: F104 — **WITHDRAWN by P-PASS**",                               # archived
    "## FINDING_ID: F005 (canonical C0047) — WITHDRAWN",                             # archived
    "FINDING_ID: F301 (meta: no new discovery)",                                         # archived
    "## C0014 — CONVERGENCE DECLARATION (re-emitted with recomputable corroboration)",  # archived
]
minted = 0
for h in FORMS:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
        got = [(f.finding_id, f.severity) for f in R.parse_findings("Codex-SIM", 5, h + BODY)
               if not f.finding_id.endswith("_UNSTRUCTURED")]
    minted += bool(got)
    print(("MINTED  " if got else "skipped ") + f"{h!r:90.90} -> {got}")
print(f"{minted} of {len(FORMS)} forms minted")
