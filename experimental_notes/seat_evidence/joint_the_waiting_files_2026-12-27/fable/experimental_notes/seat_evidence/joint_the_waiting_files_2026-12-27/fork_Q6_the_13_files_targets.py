# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d67999dddedb5d62c623419e37540a0b328102eae7dcdd4e97d8b63ff7b820f8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(a): the target key of each of the 13 waiting settings files through the runner's own
`repo_relative_target`, with the staged folder as his machine has it. Paths and permission bits only:
no text is opened.   CDSFL_SHADOW_LOG_DIR=$(mktemp -d) python3 fork_Q6_the_13_files_targets.py"""
import glob, json, os, pathlib, stat, sys
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as rr
files = sorted(glob.glob(str(REPO / "bench/exp5[012]_configs/*.json")) + [str(REPO / "bench/exp53_configs/53_control_zero_restart_2026-12-27.json")]
               + glob.glob(str(REPO / "bench/exp56_configs/*.json")))
print("staged folder the runner knows:", rr._staged_root())
outside = kept = 0
for f in files:
    d = json.load(open(f))
    t, cwd = d.get("test_article", ""), d.get("panel_cwd", "")
    try:
        got = rr.repo_relative_target(t)
    except ValueError as e:
        got = "ValueError: " + str(e)[:60]
    is_abs = os.path.isabs(t)
    outside += is_abs
    kept += is_abs and got == t
    p = pathlib.Path(t if is_abs else REPO / t)
    try:
        st = p.stat(); mode = stat.filemode(st.st_mode); exists = True
    except OSError as e:
        mode, exists = type(e).__name__, False
    below_cwd = (os.path.dirname(t) == cwd) if cwd else None
    print(f"{pathlib.Path(f).name:58} outside={is_abs!s:5} taken_as_typed={got == t!s:5} exists={exists!s:5} {mode} target_in_panel_cwd={below_cwd}")
print(f"{outside} of {len(files)} name an absolute target outside the project; {kept} of {outside} are taken as typed")
for folder in {json.load(open(f)).get("panel_cwd", "") for f in files} - {""}:
    try:
        st = os.lstat(folder)
        print(f"panel_cwd {folder}: {stat.filemode(st.st_mode)} symlink={stat.S_ISLNK(st.st_mode)} realpath={os.path.realpath(folder)}")
    except OSError as e:
        print(f"panel_cwd {folder}: {type(e).__name__}: {e}")
