# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f17cd31b614f87297eec852a16455b12d20ff3a21f3424e2fd26002038c2a6d1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question C(a): the 2nd reviewer with a shell. `Codex` falls back to `codex exec`
(ModelConfig.secondary_api == "codex_exec") when its API route answers nothing. A stand-in program
named `codex` says where it was started, with which switches, and whether it stands in a git repository.
The REAL `call_codex` is called through the REAL `dispatch_to_model`, as a paid run does. No model is asked."""
import os, pathlib, stat, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
def main():
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="fable_codex_")).resolve()
    prog = scratch / "bin" / "codex"; prog.parent.mkdir()
    prog.write_text('#!/bin/sh\ncat > /dev/null\n'
                    'printf "STOOD IN %s | git repository: %s | switches:" "$(pwd)" '
                    '"$(git rev-parse --is-inside-work-tree 2>/dev/null || echo no)"\n'
                    'for a in "$@"; do printf " <%s>" "$a"; done; echo\n'
                    'printf "started by: %s\\n" "$(ps -o comm= -p $PPID)"\n')
    prog.chmod(0o755)
    os.environ["PATH"] = f"{prog.parent}{os.pathsep}{os.environ['PATH']}"
    import experiment_11_orchestrator as own
    import runner_core as core
    from bench import paid_start

    folder = scratch / "reviewers"; folder.mkdir()
    os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(str(paid_start.REPO / p) for p in paid_start.CLOSED)   # as `prepared` sets it
    own.set_panel_cwd(str(folder))
    codex = core.ModelConfig(label="Codex", model_id="codex", api="codex_exec", role="participant",
                             system_prompt_path="", timeout=60, max_retries=1)
    said, took = core.dispatch_to_model(codex, "q", "SYS", wall_clock_limit=60)
    print(said)
    claude_line, fence = own._confine_seat_command(["claude", "-p"], str(folder))
    print("for comparison, the Claude seat's command begins with:", claude_line[0], "|", fence)
    in_folder = f"STOOD IN {folder}" in said
    fenced = "sandbox-exec" in said.split("started by:")[-1]
    skips = "--skip-git-repo-check" in said
    print(f"works in the reviewers' folder: {in_folder} | that folder is a git repository: {'git repository: true' in said} | "
          f"is told to skip the git check: {skips} | started behind the kernel's fence: {fenced}")
    assert not (in_folder and not fenced), "FALSIFIED: the Codex fallback is started in the reviewers' folder with no fence around it"


if __name__ == "__main__":      # the process of 1 call imports this file again
    main()
