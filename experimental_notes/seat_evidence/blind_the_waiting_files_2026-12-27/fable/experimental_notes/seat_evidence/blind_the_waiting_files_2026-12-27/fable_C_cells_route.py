# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b6f5ac5707699757753542edfc9626aa478c4ae98cd56ac71603bbcc82a8afb5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question C(a): the runner's OWN questions to the Claude program during a paid run
(`immune_agents._ask_claude`, "the immune stages' own questions, in every run"; given Read, Grep and Glob).
A stand-in program says where it was started and how. The REAL `_ask_claude` is called with the list of
closed folders set as `paid_start.prepared` sets it. No model is asked."""
import os, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
scratch = pathlib.Path(tempfile.mkdtemp(prefix="fable_cells_")).resolve()
prog = scratch / "claude"
prog.write_text('#!/bin/sh\ncat > /dev/null\nprintf "STOOD IN %s | first word of its own command: %s | tools:" "$(pwd)" "$0"\n'
                'while [ $# -gt 0 ]; do [ "$1" = "--tools" ] && printf " %s" "$2"; shift; done; echo\n')
prog.chmod(0o755)
from bench import paid_start, immune_agents
import experiment_11_orchestrator as own
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(str(paid_start.REPO / p) for p in paid_start.CLOSED)
folder = scratch / "reviewers"; folder.mkdir()
own.set_panel_cwd(str(folder))                      # the reviewers' folder of the run
immune_agents._get_claude_cli = lambda: str(prog)
r = immune_agents._ask_claude("q", 30, "--tools", "Read,Grep,Glob", "--allowedTools", "Read,Grep,Glob")
print(r.stdout.strip())
line, fence = own._confine_seat_command([str(prog)], str(folder))
print("a reviewer's command in the same run begins with:", line[0], "|", fence)
in_project = f"STOOD IN {REPO}" in r.stdout or f"STOOD IN {os.getcwd()}" in r.stdout
print(f"stands in the folder the run was started from: {in_project} | behind the fence: {'sandbox-exec' in r.stdout}")
assert not in_project, "FALSIFIED: the runner's own question to the Claude program is asked from the project folder, with file tools and no fence"
