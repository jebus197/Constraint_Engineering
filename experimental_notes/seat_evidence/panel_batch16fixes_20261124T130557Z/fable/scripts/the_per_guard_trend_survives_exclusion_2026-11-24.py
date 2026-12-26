# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16fixes_20261124T130557Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1962ab239f834e1d3a0009122ca61a7668e4588d2a820474e5fce03f50c71514
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does B218's per-guard growth survive EXCLUDING the contaminated boards?

WHY THIS EXISTS. Entry B218 claims the board's per-guard cost grows. Board
attempt 4 of batch 16 (ledger row 2026-11-24T11:52:24Z) ran with competing
pytest processes alongside it, which lengthens that board and inflates its
per-guard cost in the direction that SUPPORTS the claim. The row was flagged
rather than excluded, and a flag on a row that stays in the sample does not
answer the contamination question. EXCLUSION, COMPUTED, does: this producer
reports the rank trend over the uniformly-recorded window (rows carrying a
`guards` field) three ways -- all rows, without the flagged row, and without
every long board of the contaminated day -- so a reader sees whether the
conclusion depends on the contaminated evidence. It is a sensitivity analysis,
the standard construct; no new vocabulary is coined for it.

AND THE STOP CRITERION IS REPLACED WITH ONE THAT CAN FIRE. The previous
falsification criterion required 2 consecutive boards with per-guard cost below
a pre-registered figure sitting BELOW the ledger's entire historical range --
2 observations outside all recorded history, which under the measured trend is
close to unfalsifiable. The replacement: 2 consecutive boards each below the
MEDIAN per-guard cost of the 10 boards preceding them. Under exchangeability
(no growth) each board is below that median with probability about 1/2, so the
criterion fires readily when growth has stopped, and under monotone growth it
stays silent. It tests "the growth stopped", not "the growth reversed below
every value ever seen".

Run: python3 scripts/the_per_guard_trend_survives_exclusion_2026-11-24.py
"""
from __future__ import annotations

import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
INTERRUPTED_UNDER_SECONDS = 120

#: The row contaminated by competing pytest processes, flagged in the batch 16
#: panel brief, named here so exclusion is reproducible.
CONTAMINATED_AT = "2026-11-24T11:52:24Z"


def _cli(doc: str) -> None:
    import argparse                                        # noqa: PLC0415
    argparse.ArgumentParser(
        description=doc.strip().split("\n")[0],
        epilog="Takes no options. Running it performs the measurement.",
    ).parse_args()


def guard_rows() -> list[dict]:
    if not LEDGER.is_file():
        return []
    out = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        s = r.get("seconds")
        if (isinstance(s, (int, float)) and float(s) >= INTERRUPTED_UNDER_SECONDS
                and isinstance(r.get("guards"), int) and r["guards"] > 0):
            out.append(r)
    return out


def trend(series):
    from scipy import stats as st                          # noqa: PLC0415
    import numpy as np                                     # noqa: PLC0415
    y = np.asarray(series, dtype=float)
    tau, p = st.kendalltau(np.arange(y.size, dtype=float), y)
    return float(tau), float(p), int(y.size)


def stopped(series, window: int = 10, run: int = 2) -> bool:
    """2 consecutive boards each below the median of the `window` before them."""
    import numpy as np                                     # noqa: PLC0415
    y = list(map(float, series))
    consec = 0
    for i in range(window, len(y)):
        med = float(np.median(y[i - window:i]))
        consec = consec + 1 if y[i] < med else 0
        if consec >= run:
            return True
    return False


def main() -> int:
    _cli(__doc__)
    print(__doc__.strip().split("\n")[0])
    rows = guard_rows()
    if len(rows) < 12:
        print(f"  only {len(rows)} usable rows; nothing to measure")
        return 1
    per = [float(r["seconds"]) / r["guards"] for r in rows]
    print(f"\n  uniformly-recorded window: {len(rows)} rows carrying a `guards` field")
    print(f"  per-guard range [{min(per):.4f}, {max(per):.4f}] s/guard")

    t_all = trend(per)
    print(f"\n  trend, ALL rows                 : Kendall tau {t_all[0]:.6f} "
          f"p {t_all[1]:.6e} (n={t_all[2]})")
    no_flag = [p for r, p in zip(rows, per) if r.get("at") != CONTAMINATED_AT]
    t_nf = trend(no_flag)
    print(f"  trend, WITHOUT the flagged row  : Kendall tau {t_nf[0]:.6f} "
          f"p {t_nf[1]:.6e} (n={t_nf[2]})")
    day = CONTAMINATED_AT[:10]
    strict = [p for r, p in zip(rows, per)
              if not (str(r.get("at", "")).startswith(day)
                      and float(r["seconds"]) >= 3000)]
    t_st = trend(strict)
    print(f"  trend, WITHOUT every >=3000 s board of {day}: "
          f"Kendall tau {t_st[0]:.6f} p {t_st[1]:.6e} (n={t_st[2]})")

    survives = all(t[0] > 0 and t[1] < 0.05 for t in (t_all, t_nf, t_st))
    print(f"\n  the positive trend survives exclusion at alpha 0.05: {survives}")
    print(f"  growth stopped per the median-run criterion: {stopped(per)}")
    print("\n  LIMIT: the window begins where the `guards` field first appeared,")
    print("  so nothing here speaks to per-guard cost before that recording")
    print("  change; the whole-history decomposition is B218's own and is not")
    print("  re-derived from rows that never carried a guard count.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
