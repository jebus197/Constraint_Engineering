# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9c7c7808334345d5dc905fa80413365270311419af2ee8d97e8ec171648ba467
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question D (b): what does `from bench.dm._memory import ImmuneMemory` open, as a stand-in
would run it in the panel's copy? The fence refuses every write below the tree and every read of
data below bench/logs. Prints each opening the fence would refuse; nothing is written."""
import os, sys, tempfile, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
os.chdir(REPO)
sys.path.insert(0, "")
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="cdsfl_stand_in_")
refused = []
def hook(event, args):
    if event == "open":
        path, mode = str(args[0]), str(args[1] or "r")
        try:
            real = str(pathlib.Path(path).resolve())
        except Exception:
            return
        inside = real.startswith(str(REPO))
        writes = any(c in mode for c in "wax+")
        if inside and "__pycache__" not in real and (writes or "/bench/logs" in real):
            refused.append((mode, real.replace(str(REPO), "<tree>")))
    elif event in ("os.mkdir", "os.rename", "os.remove") and str(args[0]).startswith(str(REPO)) and "__pycache__" not in str(args[0]):
        refused.append((event, str(args[0]).replace(str(REPO), "<tree>")))
sys.addaudithook(hook)
from bench.dm._memory import ImmuneMemory   # noqa: E402
import tempfile as t
m = ImmuneMemory()
p = pathlib.Path(t.mkdtemp()) / "m.json"
m.record_experiment("exp_x", {0: (3, 1)})
m.save(str(p)); ImmuneMemory.load(str(p))
print("modules of the project loaded:", sum(1 for k, v in sys.modules.items() if getattr(v, "__file__", None) and str(REPO) in str(v.__file__)))
print("openings the fence would refuse:", len(refused))
for r in refused[:20]:
    print("  ", r)
