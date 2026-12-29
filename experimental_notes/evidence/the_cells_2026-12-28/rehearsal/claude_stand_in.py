"""Stands in for the `claude` program in the rehearsal: the 2 free reviewers and the questions beside the review."""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
argv = sys.argv[1:]
if "--version" in argv:
    print("2.1.0 (stand-in of the rehearsal)")
    raise SystemExit
if argv[:2] == ["auth", "status"]:
    print(json.dumps({"loggedIn": True, "authMethod": "stand-in"}))
    raise SystemExit

import brain  # noqa: E402


def value(flag):
    return argv[argv.index(flag) + 1] if flag in argv else ""


question = sys.stdin.read()
seat = {"opus": "cc2", "fable": "fable"}.get(value("--model"), value("--model") or "?")
kind, leg, rnd, words = brain.answer(seat, question, value("--system-prompt"))
with (brain.STATE / "claude_calls.jsonl").open("a", encoding="utf-8") as f:
    f.write(json.dumps({"seat": seat, "kind": kind, "leg": leg, "round": rnd, "effort": value("--effort"),
                        "format": value("--output-format"), "cwd": os.getcwd(), "beside": sorted(os.listdir("."))[:4],
                        "system_chars": len(value("--system-prompt")), "keys": [k for k in os.environ if "API_KEY" in k],
                        "cdsfl": [k for k in os.environ if k.startswith("CDSFL_CALL")]}) + "\n")
if (leg, seat, rnd) == ("53", "fable", 2):               # its share of the subscription is used up in this round
    print("You've hit your session limit · resets 3am (Europe/London)")
    raise SystemExit(1)
if kind == "review":
    time.sleep(1)
if value("--output-format") == "stream-json":
    told = brain.STATE / "tool_said"
    print(json.dumps({"type": "system", "subtype": "init"}), flush=True)
    model = {"opus": os.environ.get("ANTHROPIC_DEFAULT_OPUS_MODEL", "claude-opus-5-5")}.get(value("--model"), "claude-fable-5-2")
    print(json.dumps({"type": "assistant", "message": {"model": model, "content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": "python3 -c 'print(4.70e6 * 2.20e-6)'"}}]}}), flush=True)
    print(json.dumps({"type": "assistant", "message": {"model": model, "content": [{"type": "text", "text": words}]}}), flush=True)
    print(json.dumps({"type": "result", "subtype": "success", "result": words}), flush=True)
    if kind == "review" and seat == "cc2":               # a command it left running ends, and it closes a 2nd time
        later = "The check in the background has ended too; the review above stands."
        print(json.dumps({"type": "system", "subtype": "task_notification"}), flush=True)
        print(json.dumps({"type": "system", "subtype": "init"}), flush=True)
        print(json.dumps({"type": "assistant", "message": {"model": model, "content": [{"type": "text", "text": later}]}}), flush=True)
        print(json.dumps({"type": "result", "subtype": "success", "result": later}), flush=True)
else:
    print(words)
