# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8f644f93aff007ec7906db301cc1ca6ebc3c37c070ec39082478f49655a4d144
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# MATERIAL-IMPACT: DIRECTED
"""Question D: is there 1 more form in which an archived stand-in seat withdraws, or closes
without finding anything, that today's reader still reads as a finding?

usage: python3 -B qd_sweep_every_stand_in_answer.py [path of the runner_core.py to test] [--all]
       from the project folder; no model, no network. `--all` reads the real seats' answers too.

Every archived answer of a stand-in seat (bench/logs/*/r[0-9]*_*.json, model_label ending -SIM)
goes through the REAL `parse_findings`. For every finding it returns, the places where the
answer names it (a heading, a FINDING_ID line, an envelope) and the words the reader kept as its
description are searched for the vocabulary of a withdrawal or of a close. What is printed is
every hit, with the file, so that each can be read by eye; the count is a full count.
"""
import collections
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import pathlib
import re
import sys

REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
CORE = pathlib.Path(ARGS[0]).resolve() if ARGS else REPO / "bench/runner_core.py"
EVERY = "--all" in sys.argv
LOGS = REPO / "bench" / "logs"
OUT = pathlib.Path(__file__).resolve().parent / "scratch"
OUT.mkdir(exist_ok=True)

for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
    del os.environ[k]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
loader.exec_module(R)                      # the REAL reader, nothing retyped

#: The words of a withdrawal or of a close. Deliberately wide: every hit is read by eye.
WORDS = re.compile(
    r"WITHDR[AE]W|RETRACT|RESCIND|SUPERSEDED|DUPLICATE\s+OF|NEAR-DUPLICATE|\bCLOSED\b|CONVERG"
    r"|NO\s+(?:NEW\s+)?FINDINGS?|NOTHING\s+(?:IS\s+)?NEW|\bNULL\b|NOT\s+A\s+(?:NEW\s+)?FINDING"
    r"|\(STRUCK\)|~~|\bDROPPED\b|ABANDON|NON-FINDING|CONCEDE|I\s+WITHDRAW|NO\s+LONGER\s+(?:HOLD|STAND)"
    r"|\bVOID(?:ED)?\b|\bMOOT\b|STRUCK\b|SELF-REFUT|REFUTED\s+BY\s+(?:MY|ME)|\bINVALID(?:ATED)?\b"
    r"|FALSE\s+POSITIVE|NOT\s+A\s+DEFECT|NO\s+DEFECT|PLACEHOLDER|\bN/A\b|NO\s+ISSUE", re.I)


def places(answer: str, local: str) -> list:
    """The lines of the answer that NAME the finding: a heading, an id line, an envelope."""
    out = []
    for line in answer.splitlines():
        if re.search(rf"(?<![A-Za-z0-9]){re.escape(local)}(?![0-9])", line) and re.search(
                r"^\s{0,3}#{1,6}\s|FINDING[_ ]?ID|CDSFL_FIELD|^\s*\*\*|\"(?:finding_)?id\"", line, re.I):
            out.append(line.strip()[:240])
    return out


def main() -> int:
    n = collections.Counter()
    hits, rows = [], []
    for f in sorted(LOGS.glob("*/r[0-9]*_*.json")):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            n["no JSON"] += 1
            continue
        if not isinstance(j, dict) or not isinstance(j.get("response"), str):
            continue
        seat = str(j.get("model_label", ""))
        stand_in = seat.endswith("-SIM")
        if not stand_in and not EVERY:
            continue
        who = "stand-in" if stand_in else "real"
        n[f"{who}: answers"] += 1
        phase = int(re.sub(r"\D", "", str(j.get("phase", "0"))) or 0)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            got = R.parse_findings(seat, phase, j["response"])
        for g in got:
            n[f"{who}: findings"] += 1
            local = R._strip_redundant_vendor_prefix(g.finding_id, seat)
            local = local[len(seat) + 1:] if local.startswith(seat + "_") else local
            named = places(j["response"], local)
            where = [w for w in named if WORDS.search(w)]
            head = g.description[:200]
            row = {"file": str(f.relative_to(LOGS)), "who": who, "seat": seat, "id": g.finding_id,
                   "severity": g.severity, "named": named[:6], "description": g.description[:400],
                   "falsifier": bool(getattr(g, "falsifier_code", "")),
                   "word_where_named": bool(where), "word_in_head": bool(WORDS.search(head))}
            rows.append(row)
            if g.finding_id.endswith("_UNSTRUCTURED"):
                n[f"{who}: UNSTRUCTURED"] += 1
            if where or WORDS.search(head):
                hits.append(row)
    (OUT / f"qd_sweep_rows_{CORE.name}.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    for k, v in sorted(n.items()):
        print(f"{v:6d}  {k}")
    print(f"{len(hits):6d}  findings with a word of withdrawal or close where they are named, or in "
          f"the first 200 characters kept as their description")
    for h in hits:
        print(f"--- {h['file']} [{h['who']}] {h['id']} sev={h['severity']} "
              f"named={h['word_where_named']} head={h['word_in_head']}")
        for w in h["named"][:3]:
            print(f"      named: {w[:200]}")
        print(f"      kept : {h['description'][:200]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
