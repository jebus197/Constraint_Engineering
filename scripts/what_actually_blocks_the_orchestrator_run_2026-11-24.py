"""Which open entries actually BLOCK the orchestrator run, and which merely exist?

DRAFTED 2026-11-24; destination `scripts/`.

★ WHY IT EXISTS, AND IT IS A FOUNDER QUESTION WITH A MEASURED ANSWER HE HAD NOT
BEEN GIVEN. On 2026-11-24 he asked how long until the orchestrator experiment and
why it was taking so long. Measured over the task list's own git history, 2026-11-01
to 2026-11-24: 142 entries CLOSED at 6.17/day against 149 OPENED at 6.48/day, a net
drain of -0.30/day, and the opening rate shows NO significant decline (Spearman rho
-0.172823, p 0.522133; Mann-Kendall Z -0.540270, p 0.589011). So the backlog was not
converging, and working it to exhaustion was never going to reach the goal.

MEANWHILE THE GOAL ITSELF WAS BUILT. `has_the_bound_orchestrator_been_built_or_run_2026-11-02.py`
reports 4 of 4 components built and the experiment NEVER RUN, concluding in its own
words that the deferral "now governs only the ENABLEMENT and the RUN, which are his
to release."

SO THE QUESTION THIS FILE ANSWERS is not "how much work remains" but "how much of
the remaining work is ON THE PATH". It REPORTS; it decides nothing, and the 2
releases it names are the founder's.

★ IT IMPORTS THE COMPONENT VERDICTS RATHER THAN RE-DERIVING THEM. A 2nd
implementation of "is the orchestrator built" is exactly how a producer and a
consumer come to disagree while each is individually correct, which this project has
recorded 4 times.

Run: python3 scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py
     ... --json
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
if not (REPO / "experimental_notes").is_dir():
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
TL = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
STATE = REPO / "scripts" / "has_the_bound_orchestrator_been_built_or_run_2026-11-02.py"
MARKERS = REPO / "scripts" / "task_list_markers.py"
GOAL_ENTRY = "B20"


def _load(path: pathlib.Path, name: str):
    """Load a module, restoring the table on failure. Entry B250: pre-registering
    a name and not undoing it on failure leaves an empty shell under a real name."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    previous = sys.modules.get(name)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        if previous is not None:
            sys.modules[name] = previous
        else:
            sys.modules.pop(name, None)
        raise
    return mod


def component_verdicts() -> dict:
    """The orchestrator's component states, from the committed measurement.

    IMPORTED BY INVOCATION, never re-implemented."""
    if not STATE.is_file():
        raise SystemExit(f"ABORT: the state producer is missing: {STATE}")
    r = subprocess.run([sys.executable, str(STATE)], cwd=str(REPO),
                       capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        raise SystemExit(f"ABORT: the state producer exited {r.returncode}\n"
                         f"{r.stderr[-700:]}")
    out = {}
    for key in ("role_layer", "monitoring_loop", "ux_backend", "fix_comparator",
                "experiment_run"):
        m = re.search(rf"^\s*{key}\s*:\s*(.+)$", r.stdout, re.M)
        if m:
            out[key] = m.group(1).strip()
    if len(out) != 5:
        raise SystemExit(f"ABORT: parsed {len(out)} of 5 component verdicts; the "
                         f"producer's output shape changed and this reader must be "
                         f"re-read rather than guessed at")
    return out


def unbuilt(verdicts: dict) -> list[str]:
    """Components NOT fully built. `NOT ENABLED` is not `NOT BUILT`: the monitoring
    loop is built and tested and gated behind `--act`, which is an ENABLEMENT and
    the founder's to release."""
    bad = []
    for k, v in verdicts.items():
        if k == "experiment_run":
            continue
        if not v.upper().startswith("BUILT"):
            bad.append(k)
    return bad


def blocks_the_run(entry_text: str, goal_text: str, ident: str,
                   unbuilt_components: list[str]) -> tuple[bool, str]:
    """THE PREDICATE, as a callable so it can be tested on known answers.

    An open entry is ON THE PATH only if one of 3 things holds:
      1. the goal entry names it as a dependency in its own text;
      2. it names a component the measurement reports as NOT built;
      3. it names the enablement switch or the run itself.
    Everything else is real work that does not stand between here and the run.
    """
    if ident and re.search(rf"\b{re.escape(ident)}\b", goal_text):
        if re.search(rf"after {re.escape(ident)}|depends on {re.escape(ident)}|"
                     rf"{re.escape(ident)} is precisely the entry", goal_text, re.I):
            return True, f"the goal entry names {ident} as a dependency"
    for c in unbuilt_components:
        if c.replace("_", " ") in entry_text.lower() or c in entry_text:
            return True, f"names the unbuilt component {c}"
    if re.search(r"--act\b|\bENABLEMENT\b|enable the (?:actuator|loop)", entry_text):
        return True, "names the enablement switch"
    return False, ""


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    import argparse                                         # noqa: PLC0415
    ap = argparse.ArgumentParser(
        description=(__doc__ or "").strip().split("\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print the figures as JSON too")
    as_json = ap.parse_args(argv).json

    from statsmodels.stats.proportion import proportion_confint  # noqa: PLC0415
    import sympy as sp                                       # noqa: PLC0415

    verdicts = component_verdicts()
    nb = unbuilt(verdicts)
    m = _load(MARKERS, "tlm_block")
    ents = m.parse_entries(TL)
    open_e = [e for e in ents if str(getattr(e, "state", None)) == "OPEN"]
    goal = next((str(getattr(e, "text", "") or "") for e in ents
                 if str(getattr(e, "ident", "")) == GOAL_ENTRY), "")
    if not goal:
        raise SystemExit(f"ABORT: {GOAL_ENTRY} not found; the goal entry is the "
                         f"reference for every dependency claim here")

    print("== the orchestrator's own components, from the committed measurement ==")
    for k, v in verdicts.items():
        print(f"   {k:18}: {v[:96]}")
    print(f"   NOT BUILT: {nb if nb else 0}")
    print()

    on_path, off_path = [], []
    for e in open_e:
        ident = str(getattr(e, "ident", "") or "")
        txt = str(getattr(e, "text", "") or "")
        hit, why = blocks_the_run(txt, goal, ident, nb)
        (on_path if hit else off_path).append((ident, why, len(txt)))

    k, n = len(on_path), len(open_e)
    print(f"== of {n} OPEN entries, how many stand between here and the run? ==")
    print(f"   ON THE PATH : {k}")
    for ident, why, _ in on_path:
        print(f"      {ident}: {why}")
    print(f"   OFF THE PATH: {len(off_path)}")
    w = proportion_confint(k, n, method="wilson")
    c = proportion_confint(k, n, method="beta")
    print(f"   {k}/{n} = {k/n:.6f}")
    print(f"     Wilson          [{w[0]:.6f}, {w[1]:.6f}]")
    print(f"     Clopper-Pearson [{c[0]:.6f}, {c[1]:.6f}]")
    ex = sp.Rational(k, n)
    print(f"     sympy exact {ex} = {float(ex):.6f} "
          f"(agrees to {abs(float(ex)-k/n):.2e})")
    off_chars = sum(s for _, _, s in off_path)
    print(f"   characters of off-path open work: {off_chars}")
    print()
    print("== WHAT IS ACTUALLY LEFT, AND BOTH ARE HIS ==")
    print("   1. ENABLEMENT: the monitoring actuator acts only under `--act`, which")
    print("      0 production callers pass. Enabling it changes run behaviour.")
    print(f"   2. THE RUN: {verdicts.get('experiment_run','?')}. Running it costs money.")
    print()
    print("== WHAT THIS DOES NOT CLAIM ==")
    print("   It does not say the off-path entries are unimportant, only that they")
    print("   are not between here and the run. It decides nothing: the 2 items above")
    print("   are the founder's to release, and his 2026-11-09 deferral still stands")
    print("   until he lifts it. And the predicate is TEXTUAL -- an entry that blocks")
    print("   the run without naming a component, the switch, or appearing in the")
    print("   goal entry's dependency prose would be missed, so this is a LOWER bound")
    print("   on the on-path set.")

    if as_json:
        print()
        print(json.dumps({
            "components": verdicts, "unbuilt": nb,
            "open": n, "on_path": [i for i, _, _ in on_path],
            "off_path": [i for i, _, _ in off_path],
            "on_path_share": k / n,
            "off_path_chars": off_chars,
        }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
