# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 13d522f4120a61c38519a6dd0a5cc0b084ec53b901e0aa9f6f759e099e992070
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 51aaa06875ba18fd0e99cda24827a309633efd7a9b837b942586dccb0b2f04f4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question H (a): the whole instruction of each reviewer for a text, as `_dispatch_single_model_inner` puts it together, and the
round's question for a made-up text; which words in them tell that the run is an exam. usage: h_compose.py OUTFOLDER"""
import os, pathlib, re, sys
from types import SimpleNamespace as N
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
import json
from bench import reference_runner_v3 as rr
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
cfg = json.load(open(ROOT / "bench/exp53_configs/53_control_zero_restart_2026-12-27.json"))
known = {f.name for f in __import__("dataclasses").fields(rr.RunnerConfig)}
c = rr.RunnerConfig(**{k: v for k, v in cfg.items() if k in known})
rr.wire_module_mirrors(c)
HINT = re.compile(r"(?i)\b(?:exam|seeded|planted|plant(?:s|ing)?\b|answer key|scoring key|ground.?truth|recall|control document|zero-plant|"
                  r"decoy|benchmark|false.positive rate|Exp(?:eriment)? ?\d+)\b[^\n]{0,80}")
for who in ("CC2", "Fable", "Codex", "Gemini", "DeepSeek", "ChatGPT"):
    text = rr._compose_for_model(who, cfg["pattern"], cfg["domain"]).rendered_text
    if rr._OPERATIONAL_DIRECTIVE_TEXT: text += "\n\n" + rr._OPERATIONAL_DIRECTIVE_TEXT
    text = rr._apply_directive_omission(rr._gate_falsifier_directive(text, True))
    (out / f"system_{who}.txt").write_text(text)
    print(f"{who}: {len(text)} characters; words that hint at an exam:")
    for m in list(dict.fromkeys(x.group(0) for x in HINT.finditer(text)))[:14]: print("     ", m[:130])
