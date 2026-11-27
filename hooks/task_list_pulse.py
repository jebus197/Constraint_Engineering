#!/usr/bin/env python3
"""UserPromptSubmit hook: put the master task list's state in context, every turn.

Written 2026-09-09 for the CDSFL founder, who asked for the referring-back to be
mechanical: "I will keep referring back to it, as you should do (preferably
mechanically), until you can confirm all outstanding tasks are complete."

THE FAILURE THIS PREVENTS. The task list is 59 entries built from 121 recorded
items, and the assistant's record on remembering things unprompted is the reason
the file exists at all. A compaction discards the conversation; it does not
discard this line, because the line is injected fresh on every prompt.

WHY IT REPORTS TWO VOCABULARIES AND THEIR DISAGREEMENT. The founder asked, of two
proposed designs, "Can you not use them both to cross check the list?" -- and he
was right that they compose. `state` is the state of the TASK; `status` is note
standard Rule 20, the maturity of the WORK PRODUCT. Neither determines the other,
so a disagreement between them is a detectable fault rather than redundancy: an
entry marked DONE whose work is still PROPOSED is a task closed before it was
built. On its first run the cross-check found exactly that, and it was right.

MUST ALWAYS EXIT 0. A hook that blocks a prompt is far worse than a missing line.
Every failure path here is swallowed DELIBERATELY and for that reason alone; the
cost of silence is one absent context line, and the cost of noise is a session
that cannot accept input.
"""
import json
import subprocess
import sys
import pathlib
import importlib.util

CANDIDATES = [
    pathlib.Path.home() / "Developer_Projects" / "Constraint_Engineering",
]


def find_repo(payload):
    """Prefer the session's own cwd, fall back to the known checkout."""
    cwd = payload.get("cwd") or ""
    if cwd:
        p = pathlib.Path(cwd)
        for cand in [p, *p.parents]:
            if (cand / "scripts" / "task_list_markers.py").is_file():
                return cand
    for c in CANDIDATES:
        if (c / "scripts" / "task_list_markers.py").is_file():
            return c
    return None


def standing_goal(repo):
    """His autonomy handover of 2026-11-21, read from the versioned file.

    WHY A FILE AND NOT A STRING HERE. He asked for the instruction to survive
    every compaction, and a hook already does that -- but a hardcoded string is
    not a document he can read or amend, and this project's own record is that
    a rule nobody can see is a rule nobody applies. The text lives in
    experimental_notes/THE_STANDING_GOAL.md between explicit markers, so the
    delivery mechanism and the instruction can be changed independently.

    THE MARKERS ARE LITERAL, NOT A SHAPE. An earlier defect in this project came
    from a detector inferring structure from formatting; a fixed delimiter
    cannot drift. If either marker is absent the function returns "" and the
    turn simply carries no goal line, which is the fail-safe this hook requires.
    """
    f = repo / "experimental_notes" / "THE_STANDING_GOAL.md"
    try:
        text = f.read_text()
    except Exception:                      # noqa: BLE001 -- see MUST ALWAYS EXIT 0
        return ""
    begin = text.find("<!-- INJECT-BEGIN -->")
    end = text.find("<!-- INJECT-END -->")
    if begin < 0 or end < 0 or end <= begin:
        return ""
    return text[begin + len("<!-- INJECT-BEGIN -->"):end].strip()


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}

    repo = find_repo(payload)
    if repo is None:
        return

    spec = importlib.util.spec_from_file_location(
        "tlm_pulse", repo / "scripts" / "task_list_markers.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tlm_pulse"] = mod          # the dataclass needs this registered
    spec.loader.exec_module(mod)

    lst = repo / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    # ★ GUARDED 2026-11-24, AND THE DOCSTRING'S COST MODEL IS WHY. This call was
    # the ONLY unguarded one in main(), while `open_roster` below has had its own
    # guard all along. So a task-list parse error did not cost "one absent
    # context line" as MUST ALWAYS EXIT 0 promises -- it fell through to the outer
    # swallow and cost the WHOLE context: [tasks], [entries] and every [goal]
    # line, 3812 characters, silently. Measured: appending an amendment on its
    # OWN line between an entry's body and its marker severs the two, so
    # `summarise`'s state counts stop summing to the entry count and it asserts.
    # 396 entries against 395 counted states, for about 40 minutes, invisibly.
    try:
        line = mod.summarise(lst)
    except Exception:                      # noqa: BLE001 -- see MUST ALWAYS EXIT 0
        line = "(task list unreadable; the roster and goal below are unaffected)"
    ctx = f"[tasks] {line}"

    # ★ EVERY OPEN ENTRY WITH A SHORT DESCRIPTOR, 2026-11-10, HIS INSTRUCTION
    # TWICE OVER: "I already asked you when you print these labels, to include
    # a short descriptor, so I can know what you are talking about."
    #
    # WHY IT IS INJECTED RATHER THAN LOOKED UP. Note standard Rule 32 already
    # states the rule and `scripts/note_vagueness_lint.py` already implements
    # the predicate -- but Rule 32 is scoped to delivered DOCUMENTS, so it has
    # never been applied to chat, which is the surface he reads. Measured over
    # every assistant text block in the session transcripts: 8288 of 10496
    # entry codes printed with NO descriptor, 0.789634, Wilson
    # [0.781732, 0.797325]. The descriptor was missing because fetching it
    # cost a tool call; putting it in the turn's context makes printing one
    # free. Producer: scripts/a_bare_entry_code_in_chat_2026-11-10.py
    #
    # THE PREFIX `[tasks] ` IS PRESERVED EXACTLY, because
    # bench/tests/test_task_list_markers_2026-09-09.py asserts
    # `ctx.startswith("[tasks] ")`. The roster is a SECOND line, so that
    # assertion is untouched -- checked before editing, not after.
    try:
        roster = mod.open_roster(lst)
    except Exception:                      # noqa: BLE001 -- see MUST ALWAYS EXIT 0
        roster = ""
    if roster:
        ctx += ("\n[entries] print a code only WITH its descriptor — "
                + roster)

    # ★ HIS AUTONOMY HANDOVER, 2026-11-21 -- THE MOST IMPORTANT INSTRUCTION IN
    # THE PROJECT BY HIS OWN ASSESSMENT, AND IT WAS GIVEN IN CHAT, WHICH DOES
    # NOT SURVIVE A COMPACTION. His words: "implement it in a way that will
    # survive every compaction event from now on." The same reasoning that put
    # the task list in this hook applies with more force to the instruction
    # that says what the task list is FOR.
    try:
        goal = standing_goal(repo)
    except Exception:                      # noqa: BLE001 -- see MUST ALWAYS EXIT 0
        goal = ""
    if goal:
        # EVERY line carries the label, not just the first. The other 2 blocks
        # this hook injects are single lines that identify themselves; a goal
        # whose 2nd line onward arrives unmarked is indistinguishable from
        # unrelated context, which is precisely the failure the labels prevent.
        ctx += "".join("\n[goal] " + ln for ln in goal.splitlines() if ln.strip())

    # ★ AN UNANSWERED ADVISORY IS INJECTED, AND ONLY WHEN THERE IS ONE.
    # George asked twice on 2026-11-26 whether the industry-best-practice
    # advisories were being used and whether the resource should be MECHANISED.
    # Measured that day: 0 of 4 were cited anywhere in the repository, across 26
    # numbered sections. His own ruling on `no-word-numbers` says why a written
    # rule was never going to be enough -- "it was never running the checker".
    #
    # IT IS SILENT WHEN CLEAN, deliberately. This hook already injects about
    # 2,809 characters plus a roster that GROWS WITH THE BACKLOG, so a line that
    # costs nothing while every advisory is answered is the only version worth
    # adding. When something is unanswered the line names it, because a bare
    # count would be an identifier travelling alone.
    try:
        adv = subprocess.run(
            [sys.executable,
             str(repo / "scripts" / "which_advisories_are_unadopted_2026-11-26.py"),
             "--brief"],
            cwd=repo, capture_output=True, text=True, timeout=45)
        line = (adv.stdout or "").strip()
        if adv.returncode == 0 and line and "unadopted: none" not in line:
            ctx += "\n" + line
    except Exception:                      # noqa: BLE001 -- see MUST ALWAYS EXIT 0
        pass

    print(json.dumps({
        "suppressOutput": True,
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": ctx,
        },
    }))


try:
    main()
except Exception:
    # ★ THE SWALLOW STAYS AND THE SILENCE DOES NOT. MUST ALWAYS EXIT 0 is right:
    # a hook that blocks a prompt is worse than a missing line. But on 2026-11-24
    # a total failure here cost the whole injected context for about 40 minutes
    # and NOTHING recorded it, which is this project's own rule that a swallowed
    # exception is not a record. The write is itself wrapped, so a failure to
    # record still cannot break a turn.
    try:
        import datetime                                   # noqa: PLC0415
        import traceback                                  # noqa: PLC0415
        _log = pathlib.Path.home() / ".claude" / "task_list_pulse_errors.log"
        with _log.open("a", encoding="utf-8") as _fh:
            _fh.write(f"\n=== {datetime.datetime.now().astimezone().isoformat()} ===\n")
            _fh.write(traceback.format_exc())
    except Exception:                      # noqa: BLE001 -- see MUST ALWAYS EXIT 0
        pass
sys.exit(0)
