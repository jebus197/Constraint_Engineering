# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 52b864dfad49e957543d88309796fb330c3a3e5d2371d0a8025c6658d652fd06
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fork Q1, seat `fable`: the repair of `_check_hardened_convergence`, applied as an exact replacement.
LINE-NEUTRAL: 8 lines are replaced by 8 lines, so no line after the hunk moves and no cited line number changes.
Refuses unless the text to replace is found exactly once. Usage: python3 fork_Q1_apply_repair.py <runner.py>"""
import pathlib
import sys

OLD = '''    # A new entry at a place already named counts as 0: the old fault in other words, or another one there.
    _over = [] if quiet_series is None or not zero_crit_ok else sorted(
        c for c, e in registry.entries.items() if e.get("open_since_round") in range(round_idx - W + 1, round_idx + 1)
        and e.get("status") not in _NON_NOVEL_TERMINAL_STATUSES and (e.get("severity") or 0) >= CRITICAL_SEVERITY_THRESHOLD)
    _read = (f" READ {', '.join(_over)}: critical, filed in these {W} rounds at places already named, "
             "so not counted") if _over else ""
    telem.update(gamma_all_settled=round(g_all, 4), gamma_crit_settled=round(g_crit, 4), cum_critical=cum_crit, zero_crit_ok=zero_crit_ok,
                 quiet_rounds_counted="by entry" if quiet_series is None else "by place", critical_not_counted=_over)
'''
NEW = '''    # A new entry at a place already named counts as 0: the old fault in other words, or another one there. An EXTEND of an entry is no entry: no count sees it.
    _closing, _held = range(round_idx - W + 1, round_idx + 1), getattr(registry, "entries", None) or {}     # as the 2 series read it: a dict, or a list of entries
    _stands = [(c, e) for c, e in (_held.items() if isinstance(_held, dict) else [(str(e.get("canonical_id", "")), e) for e in _held]) if e.get("status") not in _NON_NOVEL_TERMINAL_STATUSES and (e.get("severity") or 0) >= CRITICAL_SEVERITY_THRESHOLD]
    _over = [] if quiet_series is None or not zero_crit_ok else sorted(c for c, e in _stands if e.get("open_since_round") in _closing)
    _extended = [] if not zero_crit_ok else sorted(c for c, e in _stands if any(v.get("verdict") == "EXTEND" and v.get("round") in _closing and (v.get("evidence") or "").strip() for v in e.get("verdicts") or [] if isinstance(v, dict)))
    _read = (f" READ {', '.join(_over)}: critical, filed in these {W} rounds at places already named, so not counted" if _over else "") + (
        f" READ {', '.join(_extended)}: critical, EXTENDED in these {W} rounds by a consequence that is recorded on the entry and is no entry, so not counted" if _extended else "")
    telem.update(gamma_all_settled=round(g_all, 4), gamma_crit_settled=round(g_crit, 4), cum_critical=cum_crit, zero_crit_ok=zero_crit_ok, quiet_rounds_counted="by entry" if quiet_series is None else "by place", critical_not_counted=_over, critical_extended_not_counted=_extended)
'''
assert OLD.count("\n") == NEW.count("\n") == 8, (OLD.count("\n"), NEW.count("\n"))
path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
if text.count(OLD) != 1:
    sys.exit(f"REFUSED: the text to replace occurs {text.count(OLD)} time(s) in {path}, not once")
first = text[:text.index(OLD)].count("\n") + 1
out = text.replace(OLD, NEW)
assert out.count("\n") == text.count("\n")
path.write_text(out, encoding="utf-8")
print(f"replaced lines {first} to {first + 7} of {path}: 8 lines -> 8 lines; the file keeps {out.count(chr(10))} lines")
