"""What a run actually cost. GAP 2, 2026-08-23.

WHY THIS EXISTS. `bench/FINANCIAL_LEDGER.md` has sat in the repository since March
and NEITHER RUNNER WRITES TO IT. Measured 2026-08-23: zero references to it in
`reference_runner_v3.py` or in the build-experiment harness. So this project has no
record of what any experiment cost, and the founder is spending borrowed money.

The one figure that did exist was an estimate, and it was wrong by 18x -- the build
experiment was projected at about eight dollars and cost about forty-five cents. An
estimate that far out is not a budget, it is a guess with a currency symbol.

WHAT THIS RECORDS, AND WHAT IT REFUSES TO.
It records what is OBSERVABLE from this side: which route each dispatch used,
whether that route is metered, the prompt and response sizes, and the elapsed time.
From those it derives a token estimate and, where a price is supplied, a cost.

It does NOT invent a price. `PRICES` is empty by default and every derived figure is
labelled ESTIMATED. A ledger that quietly asserts a dollar figure it cannot verify
is worse than no ledger, because it would be believed. The provider's own invoice is
the only authority on what was actually charged; this is the usage record you check
it against.

Max-plan routes (the Claude CLI) are recorded with `metered=False` and contribute
zero to any cost total. They are still counted, because "how much did we use" and
"how much were we charged" are different questions.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import pathlib
import re
import sys
import threading
import time
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

REPO = pathlib.Path(__file__).resolve().parent.parent

# Routes that bill. The Claude CLI runs on the founder's Max subscription and does
# not. Anything unknown is treated as METERED, because assuming a route is free is
# the expensive direction to be wrong in.
UNMETERED_ROUTES = frozenset({"claude_cli"})

# Deliberately empty. See the module docstring: no price is asserted that has not
# been supplied. Populate at call time from a config the founder controls, or leave
# it empty and read the token counts.
PRICES: Dict[str, Dict[str, float]] = {}

_LOCK = threading.Lock()


class CostLedger:
    """Append-only usage record for one run."""

    def __init__(self, run_dir: pathlib.Path, prices: Optional[Dict] = None) -> None:
        self.path = pathlib.Path(run_dir) / "cost_ledger.json"
        self.prices = dict(prices or PRICES)
        self.rows: List[Dict[str, Any]] = []
        if self.path.is_file():                     # resume-safe
            try:
                self.rows = json.loads(self.path.read_text()).get("dispatches", [])
            except Exception:                        # noqa: BLE001 — a corrupt
                self.rows = []                       # ledger must not kill a run

    def record(self, *, model: str, route: str, prompt_chars: int,
               response_chars: int, elapsed_s: float, round_idx: Optional[int] = None,
               note: str = "") -> Dict[str, Any]:
        """One dispatch. Never raises: a ledger failure must not fail an experiment."""
        try:
            metered = route not in UNMETERED_ROUTES
            # 4 chars per token is the conventional rough figure and is LABELLED as
            # an estimate everywhere it surfaces. The provider counts differently.
            row = {
                "model": model, "route": route, "metered": metered,
                "round": round_idx,
                "prompt_chars": int(prompt_chars),
                "response_chars": int(response_chars),
                "est_input_tokens": int(prompt_chars) // 4,
                "est_output_tokens": int(response_chars) // 4,
                "elapsed_s": round(float(elapsed_s), 1),
                "ts": int(time.time()),
                "note": note,
            }
            price = self.prices.get(model) or self.prices.get(route)
            if metered and price:
                row["est_cost_usd"] = round(
                    row["est_input_tokens"] / 1e6 * price.get("in", 0.0)
                    + row["est_output_tokens"] / 1e6 * price.get("out", 0.0), 6)
                row["price_source"] = "supplied at call time"
            with _LOCK:
                self.rows.append(row)
                self._flush()
            return row
        except Exception as exc:                     # noqa: BLE001
            return {"error": f"{type(exc).__name__}: {exc}"}

    def totals(self) -> Dict[str, Any]:
        metered = [r for r in self.rows if r.get("metered")]
        free = [r for r in self.rows if not r.get("metered")]
        priced = [r for r in metered if "est_cost_usd" in r]
        out: Dict[str, Any] = {
            "dispatches": len(self.rows),
            "metered_dispatches": len(metered),
            "unmetered_dispatches": len(free),
            "est_input_tokens": sum(r.get("est_input_tokens", 0) for r in metered),
            "est_output_tokens": sum(r.get("est_output_tokens", 0) for r in metered),
            "wall_clock_s": round(sum(r.get("elapsed_s", 0.0) for r in self.rows), 1),
            "priced_dispatches": len(priced),
            "unpriced_dispatches": len(metered) - len(priced),
        }
        if priced:
            out["est_cost_usd"] = round(sum(r["est_cost_usd"] for r in priced), 4)
        out["caveat"] = (
            "ESTIMATED from character counts at 4 chars/token. The provider's "
            "invoice is the authority on what was charged; this is the usage "
            "record to check it against. Unpriced dispatches contribute ZERO to "
            "any cost figure and are counted separately so the gap is visible.")
        return out

    def _flush(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps({"totals": self.totals(), "dispatches": self.rows}, indent=1),
            encoding="utf-8")


# ── THE RECORD OF CALLS, 2026-12-28 ─────────────────────────────────────────────────────────────
#
# A run kept its reviews and nothing else it had paid for: no question and no answer of the ladder, the
# sweep and the arbitration, no command a reviewer ran, no failed call, no sign that an answer had been cut
# off, and no price. Now every call, every request to a service and every command leaves 1 line, written at
# once: what breaks off has left what it did until then, and a run that is carried on goes on in the same
# file. Question, instructions and answer lie beside it whole, each text once.
#
# THE PRICES ARE THE SERVICE'S OWN, out of its answer. The class above estimates from the characters that
# can be seen, and a model that reasons is billed for many times those, so no run goes by it.
#
# IT DECIDES NOTHING AND STOPS NOTHING (the founder, 2026-10-08, on cost: "a recorded/advisory statistic").
# It is on where the environment names its folder. `bench/paid_start.py` does that for the time of a run; in
# the environment, because every question is asked in a process of its own.

CALLS = "CDSFL_CALLS"
_NOW = threading.local()


def _calls_folder() -> Optional[pathlib.Path]:
    named = os.environ.get(CALLS)
    return pathlib.Path(named) if named else None


def current_call() -> str:
    """The call that this thread, or this whole process, is busy with."""
    return getattr(_NOW, "call", "") or os.environ.get("CDSFL_CALL", "")


def note(what: str, **more: Any) -> None:
    """1 line of the record, written in 1 go: many processes write into the same file."""
    folder = _calls_folder()
    if not folder:
        return
    try:
        line = json.dumps({"utc": f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", "what": what,
                           "call": current_call(), **more}, ensure_ascii=False, default=str)
        folder.mkdir(parents=True, exist_ok=True)
        out = os.open(folder / "calls.jsonl", os.O_RDWR | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            size = os.fstat(out).st_size
            broken = size and os.pread(out, 1, size - 1) != b"\n"        # the last one was cut: disk full, or killed
            os.write(out, (("\n" if broken else "") + line + "\n").encode("utf-8", "replace"))
        finally:
            os.close(out)
    except Exception:                                # noqa: BLE001 — a record must never cost an answer
        pass


def keep(text: Any) -> str:
    """The name of the file that holds this text, whole, beside the record."""
    folder, data = _calls_folder(), str(text or "").encode("utf-8", "replace")
    if not (folder and data):
        return ""
    held = folder / "texts" / f"{hashlib.sha256(data).hexdigest()[:16]}.txt"
    try:
        held.parent.mkdir(parents=True, exist_ok=True)
        if not held.exists() or held.stat().st_size != len(data):
            half = held.with_name(f"{held.name}.{os.getpid()}.{threading.get_ident()}")
            half.write_bytes(data)
            os.replace(half, held)
    except OSError:
        pass
    return held.name


def quiet_for(call: str) -> float:
    """Seconds since the last line of this call in the record; without one, for ever."""
    try:
        for line in reversed((_calls_folder() / "calls.jsonl").read_bytes()[-4_000_000:].split(b"\n")):
            if call and call.encode() in line:
                at = datetime.strptime(json.loads(line)["utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                return (datetime.now(timezone.utc) - at).total_seconds()
    except Exception:       # noqa: BLE001
        pass
    return float("inf")


#: What the Claude program says in the place of an answer when the plan's share is used up, for example "You've hit your
#: session limit · resets 3am (Europe/London)". Its notices for a week, for 1 model and for credits begin in the same way.
_USED_UP_RE = re.compile(r"You.(?:ve hit your|re out of) [^\n\"]{0,40}?\b(?:limit|usage|credits)\b[^\n\"]{0,80}")


def plan_used_up() -> str:
    """The Claude program's own notice that the plan's share is used up, where a question of this round met it; or "".

    The free reviewers and every calculation live on that plan. Only what stands in the place of an answer counts: a
    review may quote such words. `hil_review_trigger` decides what follows from it.
    """
    folder = _calls_folder()
    if not (folder and (folder / "calls.jsonl").is_file()):
        return ""
    for line in reversed((folder / "calls.jsonl").read_text(encoding="utf-8", errors="replace").split("\n")):
        try:
            row = json.loads(line)
        except ValueError:                           # the last line of a process that was killed
            continue
        what, words = row.get("what"), row.get("error") or ""
        if what == "round":
            break
        held = folder / "texts" / (row.get("said") or row.get("text") or "none")
        if what in ("cell", "said", "stream") and held.is_file() and (row.get("ended") or held.stat().st_size < 200):
            words = held.read_text(encoding="utf-8", errors="replace")
        notice = _USED_UP_RE.search(words)
        if notice:
            return notice.group(0)
    return ""


def recorded(ask):
    """Around `runner_core.dispatch_to_model`, which every question of a run goes through."""
    @functools.wraps(ask)
    def asked(model_config, prompt, cdsfl_text, *rest, **named):
        if not _calls_folder():
            return ask(model_config, prompt, cdsfl_text, *rest, **named)
        _NOW.call, began = uuid.uuid4().hex[:12], time.monotonic()
        note("asked", by=model_config.label, route=model_config.api, model=model_config.model_id,
             for_=sys._getframe(1).f_code.co_name, question=keep(prompt), instructions=keep(cdsfl_text))
        try:
            answer = ask(model_config, prompt, cdsfl_text, *rest, **named)
            note("failed" if answer is None else "answered", seconds=round(time.monotonic() - began, 1))
            return answer
        except BaseException as e:
            note("failed", seconds=round(time.monotonic() - began, 1), error=f"{type(e).__name__}: {e}"[:900])
            raise
        finally:
            _NOW.call = ""
    return asked


def take_over(call: str) -> Optional[str]:
    """This process answers that call. The file for the commands a Claude program runs in it, or None."""
    os.environ["CDSFL_CALL"] = call
    folder = _calls_folder()
    return str(folder / f"commands_{call}.json") if folder and call else None


def kept(client):
    """The same client, and every request it sends leaves a line: what it cost, and how its answer ended."""
    if not _calls_folder():
        return client
    send = client.chat.completions.create

    def create(**asked):
        began = time.monotonic()
        note("sent", model=asked.get("model"))
        try:
            got = send(**asked)
        except Exception as e:
            note("request", model=asked.get("model"), seconds=round(time.monotonic() - began, 1),
                 error=f"{type(e).__name__}: {e}"[:900])
            raise
        try:
            used, first = getattr(got, "usage", None), (got.choices or [None])[0]
            note("request", model=asked.get("model"), answered_by=getattr(got, "model", None),
                 seconds=round(time.monotonic() - began, 1),
                 ended=getattr(first, "finish_reason", None), usage=used.model_dump() if used else None,
                 said=keep(first.message.content) if first else "")
        except Exception as e:                       # noqa: BLE001
            note("request", model=asked.get("model"), error=f"its answer could not be read: {e}"[:300])
        return got

    client.chat.completions.create = create
    return client


def meter(folder) -> str:
    """What the calls in this folder have come to, 1 line for each reviewer and 1 for all."""
    asked: Dict[str, Dict] = {}
    priced: set = set()
    sums: Dict[str, Counter] = defaultdict(Counter)
    versions: Dict[str, Dict] = defaultdict(dict)
    for line in (pathlib.Path(folder) / "calls.jsonl").read_text(encoding="utf-8", errors="replace").split("\n"):
        try:
            row = json.loads(line)
        except ValueError:                           # the last line of a process that was killed
            continue
        what, call = row.get("what"), row.get("call")
        if what == "asked":
            asked[call] = row
        if what in ("round", "cell"):
            continue
        by = asked.get(call, {}).get("by", "not known")
        s, used = sums[by], row.get("usage") or {}
        versions[by].update(dict.fromkeys(filter(None, (row.get("answered_by") or "").split(", "))))
        s[what] += 1
        s["in"] += used.get("prompt_tokens") or 0
        s["out"] += used.get("completion_tokens") or 0
        s["thought"] += (used.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
        s["cut"] += row.get("ended") == "length"
        try:
            s["dollars"] += float(used["cost"])
            priced.add(call)
            s["priced"] += 1
        except (KeyError, TypeError, ValueError):
            pass
        if what == "answered" and call not in priced and asked.get(call, {}).get("route") not in UNMETERED_ROUTES:
            s["no price"] += 1
    lines = [f"    {by:<10}{s['asked']} calls, {s['failed']} without an answer, {s['cut']} cut off, "
             f"{s['in']:,} tokens in, {s['out']:,} out ({s['thought']:,} of them thinking), ${s['dollars']:.2f}"
             + (f", and {s['no price']} calls whose service named no price" if s["no price"] else "")
             + (f"; {s['sent'] - s['priced']} requests of {s['sent']} without a known price" if s["sent"] > s["priced"] else "")
             + (f"; stopped by a safety filter {s['filter']} times" if s["filter"] else "")
             + (f"; answered by {', '.join(versions[by])}" if versions[by] else "")
             for by, s in sorted(sums.items())]
    return "\n".join([*lines, f"    together  ${sum(s['dollars'] for s in sums.values()):.2f}"])


if __name__ == "__main__":      # python3 bench/cost_ledger.py RUN_FOLDER
    print(meter(pathlib.Path(sys.argv[1]) / "calls"))
