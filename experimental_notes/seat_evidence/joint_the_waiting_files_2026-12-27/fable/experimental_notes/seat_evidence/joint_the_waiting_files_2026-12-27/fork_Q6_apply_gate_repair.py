# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c169cdef4434b2e965f3a1396eb8e0fe1108859f2cc7ccb2e2d7b1372843ebc5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6: the repair of hooks/cy_monitor_gate.py as 2 exact replacements, so it can be applied again.

    python3 fork_Q6_apply_gate_repair.py <cy_monitor_gate.py as dispatched> <where to write the repaired file>
"""
import pathlib
import sys

OLD_1 = '''    if not key:
        return MAX_REFUSALS + 1
    st = _read_state()
    if st.get("key") != key:
        st["key"] = key
        st["n"] = 0
    if st.get("sess") != _session_of(key):
        st["sess"] = _session_of(key)
        st["total"] = 0
    st["n"] = int(st.get("n", 0)) + 1
    st["total"] = int(st.get("total", 0)) + 1
    if not _write_state(st):
        return MAX_REFUSALS + 1      # cannot count -> allow the stop
    return int(st["n"])


def session_spent() -> int:
    """Refusals spent in this session across ALL epochs. Reset by nothing."""
    return int(_read_state().get("total") or 0)
'''

NEW_1 = '''    if not key:
        return MAX_REFUSALS + 1
    st = _read_state()
    sess = _session_of(key)
    #: ★ EACH SESSION HAS ITS OWN COUNT, 2026-12-27. The state held 1 `key`, 1 `n`,
    #: 1 `sess` and 1 `total`, so the Stop of a 2nd live session reset all of them
    #: and NEITHER limit could bind while 2 sessions took turns. That is why this
    #: gate was parked on 2026-11-25: 795 refusals against a ceiling of 180. Played
    #: on the code as it stood: 400 of 400 Stop events refused, for each of 2 and of
    #: 3 sessions. `act` and `epoch` stay shared, because what is running is a fact
    #: about the machine and not about a session.
    book = st.get("by_session")
    book = dict(book) if isinstance(book, dict) else {}
    mine = book.get(sess)
    if not isinstance(mine, dict):
        #: a state written before this layout held 1 session at the top level
        mine = ({"key": st.get("key"), "n": st.get("n"), "total": st.get("total")}
                if st.get("sess") == sess else {})
    if mine.get("key") != key:
        mine["key"] = key
        mine["n"] = 0
    mine["n"] = _count(mine.get("n")) + 1
    mine["total"] = _count(mine.get("total")) + 1
    mine["at"] = time.time()
    book[sess] = mine
    #: A session not refused for as long as a pulse may count is forgotten, so the
    #: file stays small. It is a matter of TIME and not of how many sessions there
    #: are, so no number of sessions taking turns can push one out and renew it.
    limit = mine["at"] - MAX_PULSE_AGE_HOURS * 3600
    st["by_session"] = {s: r for s, r in book.items() if isinstance(r, dict)
                        and isinstance(r.get("at"), (int, float)) and r["at"] >= limit}
    #: the top level goes on naming the session that spent LAST, as it always did
    st["key"], st["n"], st["sess"], st["total"] = key, mine["n"], sess, mine["total"]
    if not _write_state(st):
        return MAX_REFUSALS + 1      # cannot count -> allow the stop
    return int(mine["n"])


def _count(value) -> int:
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def session_spent(sess=None) -> int:
    """Refusals spent in a session across ALL epochs. Reset by nothing.

    With no session named it is the session that spent LAST, which is what this
    returned before each session had its own count.
    """
    st = _read_state()
    if sess is None:
        return _count(st.get("total"))
    book = st.get("by_session")
    mine = book.get(sess) if isinstance(book, dict) else None
    return _count(mine.get("total")) if isinstance(mine, dict) else 0
'''

OLD_2 = '''    used = spend(key)
    total = session_spent()
'''
NEW_2 = '''    used = spend(key)
    total = session_spent(_session_of(key))
'''

src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
for old in (OLD_1, OLD_2):
    assert src.count(old) == 1, f"expected exactly 1 place, found {src.count(old)}"
out = src.replace(OLD_1, NEW_1).replace(OLD_2, NEW_2)
pathlib.Path(sys.argv[2]).write_text(out, encoding="utf-8")
print(f"written {sys.argv[2]}: {len(src.splitlines())} -> {len(out.splitlines())} lines")
