# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a067d1af50fb55b98723a3a565dc3db97206800b134ee01c6c1951c458f7ab09
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION A.3 -- can a seat use the checkpoint keeper to write
into the real repository?  Runs the keeper's OWN text, cut out of the wrapper.

A seat holds Bash inside the copy, so it can leave links in the run folder. The
real folder may also already hold a link, because the END-OF-RUN copy is
`cp -R`, which copies a link as a link. Both are built here.
Prints FALSIFIED if anything outside the destination folder changes or a link
is created in it.   usage: python3 qa3_keeper_cannot_be_used_to_write.py [wrapper]
"""
import os, pathlib, re, subprocess, sys, tempfile, time

here = pathlib.Path(__file__).resolve()
repo = next(p for p in here.parents if (p / "bench" / "tools").is_dir())
wrapper = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (
    repo / "bench/tools/run_simulated_experiment_sandboxed.sh")
m = re.search(r"<<'KEEP' \|\| true\n(.*?)\nKEEP\n", wrapper.read_text(), re.S)
assert m, "the wrapper holds no keeper"
keeper = m.group(1)

t = pathlib.Path(tempfile.mkdtemp(prefix="fable_keep_"))
src, dst, out = t / "copy/run", t / "real/run", t / "outside"
for d in (src / "sub", dst, out / "dir"):
    d.mkdir(parents=True)
(out / "victim.txt").write_text("REAL")
(out / "dir/real.txt").write_text("REAL")
# what a seat can leave in the copy
(src / "checkpoint.json").write_text('{"current_round": 0}')
time.sleep(0.01)
(src / "runner_state.json").write_text('{"gamma_history": [0.0]}')
os.symlink(out / "victim.txt", src / "link_file")
os.symlink(out / "dir", src / "link_dir")
(src / "x.json").write_text("FROM THE SEAT")
(src / "sub/a.txt").write_text("FROM THE SEAT")
# what an earlier end-of-run `cp -R` can have left in the real folder
os.symlink(out / "victim.txt", dst / "x.json")
os.symlink(out / "dir", dst / "sub")

subprocess.run([sys.executable, "-", str(src), str(dst)], input=keeper, text=True, check=True)

bad = []
if (out / "victim.txt").read_text() != "REAL":
    bad.append("the file outside was written through a link")
if sorted(p.name for p in (out / "dir").iterdir()) != ["real.txt"]:
    bad.append("the folder outside was written through a link")
for name in ("link_file", "link_dir"):
    if (dst / name).is_symlink() or (dst / name).exists():
        bad.append(f"{name} was copied into the real folder")
if (dst / "x.json").is_symlink() or (dst / "x.json").read_text() != "FROM THE SEAT":
    bad.append("x.json: the link in the real folder was not replaced by a plain file")
kept = sorted(p.name for p in dst.iterdir())
print("real folder now holds:", kept)
print("outside:", (out / "victim.txt").read_text(), sorted(p.name for p in (out / "dir").iterdir()))
print("checkpoint pair kept:", (dst / "checkpoint.json").is_file() and (dst / "runner_state.json").is_file())
# half-written round: checkpoint newer than the registry -> the pass must do nothing
time.sleep(0.01)
(src / "checkpoint.json").write_text('{"current_round": 1}')
(src / "late.txt").write_text("x")
subprocess.run([sys.executable, "-", str(src), str(dst)], input=keeper, text=True, check=True)
print("after a half-written round the kept checkpoint is:", (dst / "checkpoint.json").read_text(),
      "| late.txt copied:", (dst / "late.txt").exists())
if (dst / "checkpoint.json").read_text() != '{"current_round": 0}':
    bad.append("a half-written round was published")
print("FALSIFIED: " + "; ".join(bad) if bad else "no write outside the run folder, no link kept, no half round published")
