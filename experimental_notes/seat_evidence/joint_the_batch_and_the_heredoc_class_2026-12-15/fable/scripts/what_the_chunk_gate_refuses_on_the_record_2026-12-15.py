# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_batch_and_the_heredoc_class_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1632a6e55815b6170f249d651d0df40fb2a533bc12d32920925f50ebd158a837
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""What do the 2 Bash gates do on the commands that were REALLY run?

WHY THIS EXISTS, 2026-12-15, panel round
`joint_the_batch_and_the_heredoc_class_2026-12-15`, seat `fable`. The brief
reported that `hooks/chunk_the_board.py` refused 2 commands in 1 day for text
inside heredoc bodies. 2 is an anecdote; this reads the record. It answers,
for every Bash call in the session transcripts of a stated window:

  1. which calls a chunk gate REFUSES, and where the text it matched sits --
     in a heredoc body, behind a reader such as `pgrep`, or in command position;
  2. given an older hook with `--old`, the cross-tabulation old against new, so
     a repair is shown to remove refusals WITHOUT adding a silent allow;
  3. how many calls write a file from a heredoc and run it in the SAME call,
     and in how many of those `hooks/bash_heavy_budget.py` sees a heavy run only
     because of `_written_then_run` (measured by switching that 1 function off
     on the loaded module object, not by editing the file).

THE FRAME, STATED. A census of the `*.jsonl` transcripts under `--projects-dir`
whose modification date is on or after `--since`; NOT a sample of all history.
A call is counted once per distinct (timestamp, command), because a resumed
session copies earlier rows into its own file. The transcripts grow with every
turn, so every figure here moves: re-run it, never copy it.

IT RUNS NOTHING. Each command is a string handed to a gate. It reads files
OUTSIDE the repository (the transcripts) and prints counts, timestamps and the
kind of each refusal -- no command text.

    python3 scripts/what_the_chunk_gate_refuses_on_the_record_2026-12-15.py \\
        [--old PATH/TO/OLDER/chunk_the_board.py] [--since 2026-12-07]
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import math
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bash_calls(paths):
    """(timestamp, command) for every Bash tool call, 1 transcript line at a time."""
    for path in paths:
        with pathlib.Path(path).open(errors="replace") as fh:
            for line in fh:
                if '"tool_use"' not in line or '"Bash"' not in line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if row.get("type") != "assistant":
                    continue
                for block in (row.get("message") or {}).get("content") or []:
                    if (isinstance(block, dict) and block.get("type") == "tool_use"
                            and block.get("name") == "Bash"):
                        cmd = (block.get("input") or {}).get("command") or ""
                        if cmd:
                            yield row.get("timestamp") or "", cmd


def gate_says(hook, cmd):
    """`monolith`, `cy` or `` -- the hook's own `main()`, driven as the harness drives it."""
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
    real, err = sys.stdin, io.StringIO()
    sys.stdin = io.StringIO(payload)
    try:
        with contextlib.redirect_stderr(err):
            code = hook.main()
    finally:
        sys.stdin = real
    if code != 2:
        return ""
    return "cy" if "cy pause rule" in err.getvalue() else "monolith"


def where_the_match_sits(hook, new, bhb, cmd):
    """Where the RAW `_DIR_SUITE` match lies in `cmd`. Derived from the subjects:
    the sibling's heredoc pattern and consumer rule, and the tree hook's `_READER`."""
    m = hook._DIR_SUITE.search(cmd)
    if m is None:
        return "no raw directory match (cy rule, or spelled in single quotes)"
    stripped = bhb._split_heredocs(cmd)[0]
    for h in bhb._HEREDOC.finditer(cmd):
        if h.start(4) <= m.start() < h.end(4):
            left = bhb._FD_DUPLICATION.sub(" ", cmd[:h.start()]).replace("&>", ">")
            consumer = bhb._segments(bhb._split_heredocs(left)[0])[-1]
            on_stdin = bhb._executor(consumer, h.group(3))
            if on_stdin:
                return f"heredoc body, handed to {on_stdin} on standard input"
            later = (bhb._written_then_run(consumer, h.group(3), stripped)
                     if hasattr(bhb, "_written_then_run") else "")
            if later:
                return f"heredoc body, written to a file and run as {later} by the same call"
            return "heredoc body, DATA (written or read, never run)"
    reader = getattr(new, "_READER", None)
    for seg in bhb._segments(stripped):
        if hook._DIR_SUITE.search(seg):
            if reader is not None and reader.match(seg):
                return "argument of a reader (the tree hook's `_READER`)"
            return "command position"
    return "spans 2 or more commands (matched across a separator inside quotes)"


def wilson(x, n):
    """(lo, hi) at 95 per cent on 2 routes, and how far apart they land."""
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    z = 1.959963984540054
    p = x / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    lo, hi = max(0.0, mid - half), min(1.0, mid + half)
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo2, hi2 = proportion_confint(x, n, 0.05, "wilson")
        return lo, hi, max(abs(lo - lo2), abs(hi - hi2))
    except ImportError:
        return lo, hi, float("nan")


def rate(label, x, n):
    lo, hi, gap = wilson(x, n)
    agree = ("statsmodels absent, 1 route only" if gap != gap
             else f"closed form and statsmodels agree to {gap:.1e}")
    p = f"{x / n:.6f}" if n else "undefined"
    print(f"  {label}: {x} of {n} = {p}, Wilson [{lo:.6f}, {hi:.6f}] ({agree})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--old", help="an older chunk_the_board.py to cross-tabulate against")
    ap.add_argument("--since", default="2026-12-07",
                    help="read transcripts modified on or after this date")
    ap.add_argument("--projects-dir", default=str(
        pathlib.Path.home() / ".claude" / "projects" / "-Users-georgejackson-Developer-Projects"))
    a = ap.parse_args()

    since = datetime.date.fromisoformat(a.since)
    paths = sorted(p for p in pathlib.Path(a.projects_dir).glob("*.jsonl")
                   if datetime.date.fromtimestamp(p.stat().st_mtime) >= since)
    if not paths:
        print(f"REFUSING: no transcript under {a.projects_dir} is dated >= {a.since}; "
              f"an empty population would print 0 refusals and read as a clean gate",
              file=sys.stderr)
        return 2
    new = load(REPO / "hooks" / "chunk_the_board.py", "_ctb_new")
    old = load(a.old, "_ctb_old") if a.old else None
    bhb = load(REPO / "hooks" / "bash_heavy_budget.py", "_bhb_record")
    has_wtr = hasattr(bhb, "_written_then_run")

    seen, rows = set(), 0
    n = heredoc = wtr = 0
    wtr_needed = []
    tab = {}
    for ts, cmd in bash_calls(paths):
        rows += 1
        if (ts, cmd) in seen:
            continue
        seen.add((ts, cmd))
        n += 1
        v_new = gate_says(new, cmd)
        v_old = gate_says(old, cmd) if old else ""
        if v_new or v_old:
            tab.setdefault((bool(v_old), bool(v_new)), []).append(
                (ts[:19], v_old or v_new, where_the_match_sits(old or new, new, bhb, cmd)))
        if "<<" not in cmd:
            continue
        stripped, payloads = bhb._split_heredocs(cmd)
        if not payloads:
            continue
        heredoc += 1
        if not has_wtr:
            continue
        if any(not bhb._executor(c, r) and bhb._written_then_run(c, r, stripped)
               for c, r, _ in payloads):
            wtr += 1
            with_it = bhb._is_heavy_command(cmd)
            real = bhb._written_then_run
            bhb._written_then_run = lambda *_a: ""
            try:
                without_it = bhb._is_heavy_command(cmd)
            finally:
                bhb._written_then_run = real
            if with_it and not without_it:
                wtr_needed.append(ts[:19])

    size = sum(p.stat().st_size for p in paths) / 1048576.0
    print(f"FRAME: {len(paths)} transcript(s) dated >= {a.since}, {size:.1f} MiB; "
          f"{rows} Bash rows, {n} distinct; {heredoc} carry a recognised heredoc")
    print()
    print("THE CHUNK GATE")
    for key, label in (((True, False), "refused by --old, ALLOWED by the tree's hook"),
                       ((True, True), "refused by both"),
                       ((False, True), "refused by the tree's hook" +
                        (" ONLY" if old else ""))):
        hits = tab.get(key, [])
        if key[0] and not old:
            continue
        print(f"  {label}: {len(hits)}")
        for ts, kind, where in sorted(hits):
            print(f"      {ts}  {kind:<8}  {where}")
    if old:
        was = tab.get((True, False), []) + tab.get((True, True), [])
        in_command = sum(1 for _, _, w in was if w == "command position")
        rate("--old refusals whose matched text was in command position", in_command, len(was))
        rate("distinct calls --old refused", len(was), n)
    print()
    print("A FILE WRITTEN FROM A HEREDOC AND RUN IN THE SAME CALL")
    if not has_wtr:
        print("  the tree's bash_heavy_budget.py has no `_written_then_run`; not measured")
    else:
        rate("calls with a heredoc that write a file and run it", wtr, heredoc)
        rate("of those, heavy ONLY because the written body is read", len(wtr_needed), wtr)
        for ts in sorted(wtr_needed):
            print(f"      {ts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
