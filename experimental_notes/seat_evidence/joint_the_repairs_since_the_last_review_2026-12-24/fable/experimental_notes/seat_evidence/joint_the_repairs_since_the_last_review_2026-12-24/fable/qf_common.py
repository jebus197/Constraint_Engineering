# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 80bc38617feaf62a4415307bab601bc69f22422e7d6a8078a2337e58e011fb02
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF, shared by the question-F scripts of seat `fable` (fork), 2026-12-24.

Drives `scripts/close_an_entry_2026-11-02.py` IN A TEMPORARY COPY: the task list, the
authored detail and the ticket store are copied to a folder outside the repository, and
the 3 names the tool resolves them by are pointed there. The real 3 files are digested
before and after every script, and a script that finds one changed FAILS LOUDLY.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[4]
for _p in (REPO, REPO / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

REAL_LIST = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
REAL_DETAIL = REPO / "experimental_notes" / "data" / "morning_report_decisions.json"
REAL_STORE = REPO / "bench" / "tickets" / "tickets.jsonl"
REAL = (REAL_LIST, REAL_DETAIL, REAL_STORE)
CLOSER = REPO / "scripts" / "close_an_entry_2026-11-02.py"


def digest(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def real_digests() -> dict:
    return {p.name: digest(p) for p in REAL}


def load_closer(script: pathlib.Path = CLOSER, name: str = "qf_closer"):
    # a loader is named outright, so a pristine copy kept as `.orig` can be loaded too
    from importlib.machinery import SourceFileLoader
    spec = importlib.util.spec_from_file_location(
        name, script, loader=SourceFileLoader(name, str(script)))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Project:
    """A throwaway copy the close tool is pointed at. Nothing in it is the real file."""

    def __init__(self, list_text: str | None = None, detail: dict | None = None,
                 copy_tickets: bool = True, closer_script: pathlib.Path = CLOSER,
                 list_bytes: bytes | None = None):
        import bench.ticket_store as store
        self.store_mod = store
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_")).resolve()
        assert REPO.resolve() not in self.tmp.parents and self.tmp != REPO.resolve(), \
            "the copy is inside the repository"
        self.list = self.tmp / "CDSFL_MASTER_TASK_LIST.md"
        self.detail = self.tmp / "morning_report_decisions.json"
        self.tickets = self.tmp / "tickets.jsonl"
        if list_bytes is not None:
            self.list.write_bytes(list_bytes)
        elif list_text is None:
            shutil.copyfile(REAL_LIST, self.list)
        else:
            self.list.write_bytes(list_text.encode("utf-8"))
        if detail is None:
            shutil.copyfile(REAL_DETAIL, self.detail)
        else:
            self.detail.write_text(json.dumps(detail, indent=2, ensure_ascii=False) + "\n",
                                   encoding="utf-8")
        if copy_tickets:
            shutil.copyfile(REAL_STORE, self.tickets)
        self.C = load_closer(closer_script)
        self.C.LIST = self.list
        self.C.DETAIL = self.detail
        self._saved_store = store.STORE
        store.STORE = self.tickets
        for p in (self.C.LIST, self.C.DETAIL, store.STORE):
            assert self.tmp in p.parents, f"{p} is not in the temporary copy"

    def store(self):
        return self.store_mod.TicketStore()

    def close(self, ident, **kw):
        kw.setdefault("evidence", "bench/tests/test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py")
        kw.setdefault("resolution", "built and tested (rehearsal in a temporary copy)")
        kw.setdefault("verification", "rehearsed by qf scripts, seat fable")
        kw.setdefault("dry_run", False)
        return self.C.close_entry(ident, **kw)

    def done(self):
        self.store_mod.STORE = self._saved_store
        shutil.rmtree(self.tmp, ignore_errors=True)


def guard(before: dict) -> None:
    after = real_digests()
    if after != before:
        raise SystemExit(f"THE REAL FILES CHANGED, WHICH MUST NEVER HAPPEN: {before} -> {after}")
    print(f"the 3 real files are byte-identical before and after: {sorted(after)}")
