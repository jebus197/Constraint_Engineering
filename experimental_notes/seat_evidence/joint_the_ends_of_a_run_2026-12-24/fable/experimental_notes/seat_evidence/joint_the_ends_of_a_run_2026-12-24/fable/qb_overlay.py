# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1b251c6131281d2b2f70a3aac61c507e949df526d980a370a08727080bec6644
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A tree that is this project in everything but the files named: links to all the rest.
usage: python3 -B qb_overlay.py <new folder> <path in the project>=<file to put there> [...]"""
import pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve()
REPO = next(p for p in HERE.parents if (p / "bench/runner_core.py").is_file())


def overlay(root, swaps):
    root = pathlib.Path(root)
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    def fill(real, new, rel):
        for entry in real.iterdir():
            r = f"{rel}/{entry.name}".lstrip("/")
            if r in swaps:
                shutil.copy(swaps[r], new / entry.name)
            elif entry.is_dir() and any(s.startswith(r + "/") for s in swaps):
                (new / entry.name).mkdir()
                fill(entry, new / entry.name, r)
            else:
                (new / entry.name).symlink_to(entry)
    fill(REPO, root, "")
    return root


if __name__ == "__main__":
    print(overlay(sys.argv[1], dict(a.split("=", 1) for a in sys.argv[2:])))
