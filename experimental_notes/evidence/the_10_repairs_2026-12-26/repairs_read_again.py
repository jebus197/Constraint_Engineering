"""How many archived repairs could not have been put into any file as the published reader (commit 13831b8f) stored them (repair 6).

A block that names no file was stored with the word SEARCH, or with its own 1st line, as its file, or in the form `<<<< OLD`, which the steps that
apply a repair do not read. Of a repair in several pieces only the 1st was stored. Others lost the 2 stars or the fence lines in their code
(`what_the_reader_lost.py`), and some were not stored at all.
Every stored answer is read by the published reader and by the present one, and the findings are matched by their words. A repair WORKS as it is
stored when the runner's own steps, on a text made of all the old lines that its reviewer wrote, put all the new lines in their place; where it
touches 2 files, in each of them.
Run from the project folder; about 2 minutes, 4 processes. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import tempfile

os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
from registers import answers  # noqa: E402
from what_the_reader_lost import BEFORE, NOW, quiet, words  # noqa: E402

BLOCK = re.compile(r"^<{4,}[^\n]*$\n(.*?)\n?^={4,}[^\n]*$\n(.*?)\n?^>{4,}[^\n]*$", re.S | re.M)


def does_it(blocks, stored):
    """Do the runner's steps, given a repair as it is `stored`, do all that its `blocks` ask for?"""
    import reference_runner_v3 as run
    for file in {b.file_path for b in blocks if b.file_path} or {"m.py"}:
        here = [b for b in blocks if b.file_path in ("", file)]
        source, want = ("\n#--\n".join(["top", *(getattr(b, k) for b in here), "end"]) for k in ("search", "replace"))
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                if run.apply_fix_blocks(source, run.parse_search_replace_blocks(stored), file)[0] != want:
                    return False
        except Exception:                                          # noqa: BLE001 - a repair that breaks the steps does not work
            return False
    return True


def compared(path):
    """For each finding of 1 answer whose repair stands in blocks: (month, written as, names a file, the finding was read before, why the repair did not work, works now)."""
    import reference_runner_v3 as run
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = d.get("response") or "", d.get("model_label") or "X"
    if not isinstance(reply, str) or "<<<<" not in reply:
        return []
    month = (re.search(r"20\d{4}", path.split("/logs/")[1]) or ["?"])[0]
    with contextlib.redirect_stderr(io.StringIO()):
        in_lines = {words(f) for f in NOW._parse_findings_core(seat, 0, reply, json_arms=False)}
    known, out = {words(f): f.proposed_fix or "" for f in reversed(quiet(BEFORE, seat, reply))}, []
    in_json = re.search(r'(?i)"(?:finding[_ ]id|severity)"\s*:', reply)
    for f in quiet(NOW, seat, reply):
        stored, was = f.proposed_fix or "", known.get(words(f), "")
        blocks = run.parse_search_replace_blocks(stored)
        if not blocks:
            continue
        pieces = len(BLOCK.findall(was)), len(BLOCK.findall(stored))
        why = "" if does_it(blocks, was) else "were not stored" if not was else "lacked a piece" if pieces[0] < pieces[1] else "stood in another form"
        out.append((month, "JSON" if in_json and words(f) not in in_lines else "lines", any(b.file_path for b in blocks), words(f) in known, why, does_it(blocks, stored)))
    return out


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        rows = [r for part in pool.imap_unordered(compared, answers(), chunksize=16) for r in part]
    times = {"before May": ("0", "202605"), "from May to August": ("202605", "202609"), "since September": ("202609", "9")}
    for written in ("lines", "JSON"):
        those = [r for r in rows if r[1] == written]
        print(f"written as {written}: {len(those)} repairs in blocks, {sum(not r[3] for r in those)} of them of findings that the published reader did not read; of the others")
        for named, what in ((False, "name no file"), (True, "name a file")):
            for when, (a, b) in times.items():
                mine = [r for r in those if r[2] == named and r[3] and a <= r[0] < b]
                bad = [r for r in mine if r[4]]
                if mine:
                    print(f"   {when:18s} {len(mine):4d} {what}: {len(bad)} did not work as they were stored", dict(collections.Counter(r[4] for r in bad).most_common()),
                          f"and {sum(r[5] for r in bad)} of these work now; worked before and not now: {sum(not r[4] and not r[5] for r in mine)}")
