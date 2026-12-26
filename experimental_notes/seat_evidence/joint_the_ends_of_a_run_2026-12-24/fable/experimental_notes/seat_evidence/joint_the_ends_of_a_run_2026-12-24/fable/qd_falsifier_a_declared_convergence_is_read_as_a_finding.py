# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 100edb17d1ad7d75c149ba11d0dc4db970a78220324f7e00472a6a525200998a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: a seat's declaration that the review has CONVERGED, written into a DESCRIPTION
# envelope under a name of its own, is read as a new finding at severity 0.5.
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
# The 4 archived stand-in answers that declare CONVERGED in an envelope of their own naming.
ARCHIVED = {
    "free_run1_directive_whole_20261015T061123Z_20261015T061124Z/r1_chatgpt-sim_*.json": "R1_CONVERGED",
    "free_run3_no_spec_20261028T235529Z_20261028T235530Z/r1_codex-sim_*.json": "CODEXSIM_CONVERGENCE",
    "free_run3_no_spec_20261028T235529Z_20261028T235530Z/r3_cc2-sim_*.json": "CC_CONVERGED",
    "study_run1b_rerun_20261102T033919Z_20261102T033920Z/r4_codex-sim_*.json": "C_round4_convergence",
}
minted, read_in_all = [], 0
for pattern, owner in ARCHIVED.items():
    file = sorted((REPO / "bench/logs").glob(pattern))[0]
    answer = json.loads(file.read_text(encoding="utf-8"))
    assert f"id={owner}>>>" in answer["response"], f"{file.name} is not the answer this was written for"
    said = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(said):
        read = R.parse_findings(answer["model_label"], int(file.name[1]), answer["response"])
    read_in_all += len(read)
    minted += [(f.finding_id, f.severity, f.description[:40]) for f in read
               if f.description.lstrip().startswith("CONVERGED") or f.finding_id.endswith("_UNSTRUCTURED")]
    print(f"{file.parent.name[:36]:36s} {file.name[:16]:16s} read: {[f.finding_id for f in read]}")
assert not minted, f"FALSIFIED: a declared convergence is read as a finding: {minted}"
print(f"clean: {read_in_all} finding(s) read in the 4 answers, none of them a declaration of convergence")
