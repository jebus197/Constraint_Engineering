"""The orchestrator run of 25 December 2026 played again on its own stored answers, by the program as it is now. No model is asked.

Every seat gives in rounds 0 to 5 the answer it gave then, and after that "nothing new". A finding that is sent to another writer gets the test that writer
wrote then; a test that is sent back now because it could only say yes had no 2nd writer then, so it comes back as its author meant it (able_to_say_no).
The immune stage has no model either, so the claim types are those of its own rules. The program works in a copy of the code in the FOLDER that
is given, outside the project, and writes only there: what each seat was sent under questions/, the record under run/.
Some minutes, because every repair is tried in a copy.   Use: python3 the_run_again.py FOLDER"""
import collections
import dataclasses
import inspect
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

ROOT, NAME = pathlib.Path(__file__).resolve().parents[3], "orchestrator_sim_20261225T234012Z"
THEN = ROOT / "bench/logs" / NAME
FOLDER = pathlib.Path(sys.argv[1]).resolve()
# Not "home": the check that keeps a test from reading elsewhere takes /home/… for a person's folder.
CODE, HOME, RUN = FOLDER / "code", FOLDER / "own", FOLDER / "run" / NAME
SEATS = ["CC2-SIM", "ChatGPT-SIM", "Codex-SIM", "DeepSeek-SIM", "Fable-SIM", "Gemini-SIM"]


def prepare():
    assert ROOT not in FOLDER.parents and not CODE.exists(), "a new folder outside the project, please"
    out = shutil.ignore_patterns("logs", "results", "tests", "tickets", "logs_quarantine", "__pycache__", "*.orig")
    for part in ("bench", "scripts"):
        shutil.copytree(ROOT / part, CODE / part, ignore=out)
    for d in (HOME, FOLDER / "bin", FOLDER / "questions", RUN.parent):
        d.mkdir(parents=True)
    silent = FOLDER / "bin/claude"                          # the immune stage asks a model through this name
    silent.write_text(f"#!/bin/sh\necho called >> '{FOLDER}/asked_a_model.txt'\nexit 1\n")
    silent.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY")}
    env.update(HOME=str(HOME), PATH=f"{FOLDER / 'bin'}:{env['PATH']}", CDSFL_SHADOW_LOG_DIR=str(FOLDER), PLAY="1", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "-B", __file__, str(FOLDER)], env=env, cwd=CODE).returncode


def here(text):
    """The paths of that run, as they are in this one."""
    return re.sub(rf"(/private)?/var/folders/\S*?/cdsfl_sim\.{NAME}/run", str(CODE), text.replace("/Users/georgejackson/CDSFL_review_targets", f"{HOME}/CDSFL_review_targets"))


def able_to_say_no(finding, test):
    """A test that asserts something and then prints FALSIFIED under no condition, as the writer it is sent to would return it."""
    lines = test.rstrip().split("\n")
    last = max(i for i, ln in enumerate(lines) if ln.startswith("print(") and "FALSIFIED" in ln)
    if finding == "C0007":                          # its assertion fails where the fault is, so that is what shows it
        return "\n".join(lines[:last])
    # C0008 and C0011: their assertion holds where the fault is, so FALSIFIED is printed only then.
    return "\n".join(["try:", *("    " + ln for ln in lines[:last]), "except AssertionError:", "    print('the fault is not there')", "else:", "    " + lines[last]])


def play():
    sys.path[:0] = [str(CODE), str(CODE / "bench")]
    import reference_runner_v3 as R
    from live_dispatch_policy import install_paid_tripwire
    install_paid_tripwire()
    then = json.loads((THEN / "b20_memory_report.json").read_text())
    old, now, calls = then["registry"]["entries"], {}, collections.Counter()

    def answer(mc, prompt, system, *a, **k):
        what = ("sweep" if system is R._SWEEP_SYSTEM else "another writer" if prompt.startswith("A code-review finding against") else
                "second look" if prompt.startswith("You are a verification agent") else "round")
        n = calls[what] = calls[what] + 1
        seat, rnd = mc.label, now["round_idx"]
        again = calls[what, rnd, seat] = calls[what, rnd, seat] + 1
        (FOLDER / "questions" / f"{rnd}_{seat}_{what.replace(' ', '_')}_{n:03d}.txt").write_text(prompt)
        if what == "round":
            # In the order in which the answers came then, since the findings get their numbers in that order and the later answers name them by number.
            came = sorted(THEN.glob(f"r{rnd}_*.json"), key=lambda f: f.stem.split("_")[2])
            if came and again == 1:
                [mine] = [n for n, f in enumerate(came) if f.stem.split("_")[1] == seat.lower()]
                while len(list(RUN.glob(f"r{rnd}_*.json"))) < mine:
                    time.sleep(0.05)
                time.sleep(0.3)
                return here(json.loads(came[mine].read_text())["response"]), 1.0
            return "NO FINDINGS: the target was read from its first line to its last, and nothing is new.\n" * 12, 1.0
        if what == "another writer":
            for c, e in old.items():
                if e["description"][:300] in prompt:
                    test = e["routing_history"][-1]["last_falsifier_code_full"] if e.get("routing_history") else able_to_say_no(c, e["falsifier_code"])
                    return f"```python\n{here(test)}\n```", 1.0
        return "I can show none of them, and I can refute none of them.", 1.0

    real = R._dispatch_round_star

    def dispatch(*a, **k):
        now.update(inspect.signature(real).bind(*a, **k).arguments)
        return real(*a, **k)

    R._dispatch_round_star, R.dispatch_to_model = dispatch, answer
    R._multiturn_fallback = lambda mc, prompt, *a, **k: answer(mc, prompt, "")
    core = CODE / "bench/directives/universal/cdsfl_core_formal.md"
    fields = {f.name for f in dataclasses.fields(R.RunnerConfig)}
    settings = {k: v for k, v in then["_declared_config"].items() if k in fields and v != "<dict>"}
    settings.update(panel_cwd=None, test_cmd=None, hil_interaction=json.loads(then["_declared_argv"][1])["hil_interaction"], immune_memory_path=str(FOLDER / "memory.json"))
    models = [R.ModelConfig(label=s, model_id=s, api="sim", role="participant" if i else "player_manager", timeout=60, max_retries=1, system_prompt_path=str(core))
              for i, s in enumerate(SEATS)]
    R.run_experiment(R.ExperimentConfig(models=models, logs_dir=str(RUN), budget_limit=0.0, cdsfl_system_prompt=""), core.read_text(), R.RunnerConfig(**settings))
    print("CALLS", {k: v for k, v in calls.items() if isinstance(k, str)})


if __name__ == "__main__":
    sys.exit(play() if os.environ.get("PLAY") else prepare())
