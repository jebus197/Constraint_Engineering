"""The 3 paid runs played whole with stand-ins: the real chain, staging, start, runner, tests, watch and meter, on a copy.
Nothing is paid and nobody is asked: the 4 paid reviewers are a service on this machine (service.py), the Claude program is
claude_stand_in.py, the text is made up (made_up_physics), every other address is refused, HOME is a folder of its own.

usage: play.py COPY_OF_THE_PROJECT OUT [LEGS...]   (LEGS: 53 50 51 by default)
In leg 53 the share of 1 free reviewer is used up in round 2, so the run pauses; in leg 50 the run is cut off in round 2.
After each the chain is started again, until it is through."""
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
LEGS = sys.argv[3:] or ["53", "50", "51"]
PROJECT, HOME, LOGS = OUT / "project", OUT / "person", OUT / "logs"
#: An exam's reviewer with a shell can read neither the folder round the project nor what lies in the common temporary
#: folder, so its stand-in, with all that it reads and writes, lies where programs lie: these 2 stay open to it.
KIT, STATE, CLAUDE = HOME / ".local" / "kit", HOME / ".local" / "state", HOME / "bin" / "claude"
NAMES = {"53": ("bench/exp53_configs/53_control_zero_restart_2026-12-27.json", "exp53_zone_controller.md", "SW-21-REF-04"),
         "50": ("bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json", "exp50_physics.md", "PX-12-REF-05"),
         "51": ("bench/exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json", "exp51_biology.md", "BX-14-REF-04")}


def build():
    if OUT.exists():
        sys.exit(f"{OUT} is there already")
    for folder in (HOME / ".config" / "cdsfl", HOME / "CDSFL_review_targets", STATE, LOGS, OUT / "store", OUT / "tmp",
                   KIT / "rehearsal", CLAUDE.parent):
        folder.mkdir(parents=True)
    for name in ("brain.py", "claude_stand_in.py"):
        shutil.copy(HERE / name, KIT / "rehearsal" / name)
    shutil.copytree(HERE / "site", KIT / "site", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(HERE.parent / "made_up_physics", KIT / "made_up_physics")
    shutil.copy(HERE.parent / "comparisons.json", KIT)
    CLAUDE.write_text(f'#!/bin/sh\nexec python3 -B "{KIT}/rehearsal/claude_stand_in.py" "$@"\n', encoding="utf-8")
    CLAUDE.chmod(0o755)
    subprocess.run(["cp", "-c", "-R", str(SOURCE), str(PROJECT)], check=True)
    (PROJECT / ".env").write_text("export OPENROUTER_API_KEY=sk-or-REHEARSAL\nexport DEEPSEEK_API_KEY=sk-ds-REHEARSAL\n")
    (OUT / "keys.sealed").write_text("nothing is in it\n")
    (HOME / ".config" / "cdsfl" / "scoring.env").write_text(
        f"CDSFL_STORE={OUT}/keys\nCDSFL_VAULT={OUT}/keys.sealed\nCDSFL_TARGETS={OUT}/store\n")
    text = (HERE.parent / "made_up_physics" / "doc.md.txt").read_text(encoding="utf-8")
    for settings, name, docid in NAMES.values():
        title, _, rest = text.partition("\n")
        (OUT / "store" / name).write_text(f"{title}\n\n**Document ID:** {docid}\n{rest}", encoding="utf-8")
        said = (PROJECT / settings).read_text(encoding="utf-8")
        new = said.replace(f"{Path.home()}/CDSFL_review_targets", str(HOME / "CDSFL_review_targets"))
        assert new != said, settings
        if name.startswith("exp51"):        # its settings fix a list of claims left out of the score: here a made-up one
            (OUT / "left_out.json").write_text(json.dumps({f"{docid}.md": {
                "sha256": hashlib.sha256((OUT / "store" / name).read_bytes()).hexdigest(),
                "claims": ["TP-13"], "why": "made up: the claim that Codex accuses wrongly"}}))
            real = json.loads(said)["_changes_2026_12_28"]["changed"]["1 claim left out of the score"]["now"]
            new = new.replace(real, hashlib.sha256((OUT / "left_out.json").read_bytes()).hexdigest())
        (PROJECT / settings).write_text(new, encoding="utf-8")
    (PROJECT / "scripts/local/open_run_tail.sh").write_text(f'echo "$1" >> "{STATE}/windows"\n')
    chain = PROJECT / "bench" / "arc_sequencer.sh"
    words = chain.read_text(encoding="utf-8")
    for leg in set(NAMES) - set(LEGS):
        words = re.sub(rf"^require_cleared {leg};.*$", f"# {leg} is not played", words, flags=re.M)
    chain.write_text(words, encoding="utf-8")


def surroundings(port):
    keep = {k: os.environ[k] for k in ("LANG", "LC_ALL", "USER", "LOGNAME", "SHELL", "TERM") if k in os.environ}
    base = subprocess.run([sys.executable, "-m", "site", "--user-base"], capture_output=True, text=True).stdout.strip()
    return {**keep, "PATH": f"{CLAUDE.parent}:{os.environ['PATH']}", "HOME": str(HOME), "PYTHONUSERBASE": base,
            "HF_HOME": f"{Path.home()}/.cache/huggingface", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
            "PYTHONPATH": str(KIT / "site"), "TMPDIR": str(OUT / "tmp"), "PYTHONDONTWRITEBYTECODE": "1",
            "REHEARSAL_STATE": str(STATE), "REHEARSAL_PORT": str(port), "CDSFL_ARC_OUT": str(LOGS), "CDSFL_ARC_APART": "1",
            "CDSFL_SHADOW_LOG_DIR": str(OUT / "tmp")}


def released(env):
    """2 green records on exactly these files, written by the project's own writer, so that the start check says yes."""
    say = ("import json, sys; sys.path[:0] = ['.', 'scripts']; from bench import board_budget as b; import suite_record as s\n"
           "b.record_board(b.board_files(), passed=1, failed=0, exit_code=0)\n"
           "b.LANE_RECORD.write_text(json.dumps({'when': 'rehearsal', 'harness': b.harness_digest(), 'exit_code': 0, "
           "'passed': 1, 'failed': 0, 'files': list(b.QUARANTINE), 'tree_clean': True}))\n"
           "s.RECORD.unlink(missing_ok=True)\n"
           "print('THE START CHECK:', s.validity_refusal() or 'released')")
    r = subprocess.run([sys.executable, "-B", "-c", say], cwd=PROJECT, env=env, capture_output=True, text=True)
    print(r.stdout[-900:], r.stderr[-900:], flush=True)


def nobody_real(env):
    """Which Claude program would be started, asked in these very surroundings of every part that starts 1. (A helper of
    mine once replaced it in 1 module only, and the other started the real program.)"""
    say = ("import sys; sys.path[:0] = ['.', 'bench']\n"
           "import experiment_11_orchestrator as a, bench.experiment_11_orchestrator as b, decomposed_dispatch as c\n"
           "import cc2_manager as d, bench.immune_agents as e, claude_cli_resolution as f, shutil\n"
           "found = {n: str(getattr(m, 'CLAUDE_CLI', None) or shutil.which('claude')) for n, m in dict(\n"
           "    a=a, b=b, c=c, d=d, e=e).items()}\n"
           "found.update(cells=str(e._get_claude_cli()), path=shutil.which('claude'), resolved=str([\n"
           "    f.resolve()]))\n"
           "print(found)")
    r = subprocess.run([sys.executable, "-B", "-c", say], cwd=PROJECT, env=env, capture_output=True, text=True)
    print("THE CLAUDE PROGRAM:", r.stdout[-1200:], r.stderr[-900:], flush=True)
    names = re.findall(r"/[^'\"\],]*", r.stdout)
    if r.returncode or not names or any(n != str(CLAUDE) for n in names):
        sys.exit("STOPPED: a real program could be started")


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def launcher():
    r = subprocess.run(["pgrep", "-f", f"launch_exp42.py --config {PROJECT}"], capture_output=True, text=True)
    return [int(p) for p in r.stdout.split()]


def play_chain(env, cut):
    """Whether the chain is through, and what is still to be cut off in a later start."""
    began = time.time()
    chain = subprocess.Popen(["bash", str(PROJECT / "bench" / "arc_sequencer.sh")], env=env, cwd="/",
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    while chain.poll() is None:
        time.sleep(1)
        if cut and any((n["leg"], n["kind"], n["round"]) == (*cut, 2) for n in lines(STATE / "service.jsonl")):
            time.sleep(1)
            for pid in launcher():
                os.kill(pid, signal.SIGKILL)
            print(f"  CUT OFF in round 2 of leg {cut[0]}", flush=True)
            cut = None
    print(f"  the chain ended with {chain.returncode} after {time.time() - began:.0f} s", flush=True)
    print("".join("    " + line for line in chain.stdout.readlines()[-14:]), flush=True)
    return chain.returncode == 0, cut


if __name__ == "__main__":
    build()
    port_file = OUT / "port"
    service = subprocess.Popen([sys.executable, "-B", str(HERE / "service.py"), str(port_file)],
                               env={**os.environ, "REHEARSAL_STATE": str(STATE)}, stderr=(OUT / "service_errors").open("w"))
    try:
        while not port_file.exists():
            time.sleep(0.1)
        env = surroundings(port_file.read_text())
        (OUT / "surroundings.json").write_text(json.dumps(env))      # for score.py
        nobody_real(env)
        released(env)
        through, cut = False, ("50", "review") if "50" in LEGS else None
        for _ in range(5):
            if not through:
                through, cut = play_chain(env, cut)
    finally:
        service.terminate()
    left = subprocess.run(["pgrep", "-fl", str(OUT)], capture_output=True, text=True).stdout
    print("STILL RUNNING:", left[:900] or "nothing", flush=True)
