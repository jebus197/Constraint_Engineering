# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 32f34258c2e7be6509807c7fce0ae0fb2497d245fa7e54808aa58e2306081cf1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: a withdrawal headed with the seat's own name is read as a new finding.
# usage: python3 -B <this file> [path of the runner_core.py to test]   (default: the real one)
import contextlib, importlib.machinery, importlib.util, io, json, pathlib, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/runner_core.py"
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
loader.exec_module(R)                      # the REAL reader, nothing retyped
# An archived stand-in answer: it withdraws F201 and F202 under `### Codex-SIM_F201 (C0022) -- **WITHDRAWN**`.
answer = json.loads(sorted((REPO / "bench/logs").glob(
    "commissioning_arm3_contrast_20260922T025824Z*/r5_codex-sim*.json"))[0].read_text(encoding="utf-8"))
assert "WITHDRAWN" in answer["response"], "the archived answer is not the one this was written for"
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    read = [f.finding_id for f in R.parse_findings(answer["model_label"], 5, answer["response"])]
withdrawn = [i for i in read if i.endswith(("_F201", "_F202"))]
assert not withdrawn, f"FALSIFIED: a withdrawal is read as a finding: {withdrawn}"
print(f"clean: {len(read)} finding(s) read, none of them a withdrawal")
