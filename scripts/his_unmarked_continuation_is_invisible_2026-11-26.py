#!/usr/bin/env python3
"""HOW MUCH OF HIS 2026-11-25 REPLY IS INVISIBLE TO THE PROJECT'S OWN READER?

★ FIND. `scripts/read_founder_responses_2026-10-11.py` recovered all 20 of his
'#' annotations from `Responses/Current_Status_2026-11-25.txt` at 0 characters
lost -- measured, not assumed. But annotation 11 ends on the words "The full
list of ticket statuses are as follows:" and his 7-item list, plus his closing
question, continue on the NEXT lines with NO '#' prefix. A marker-keyed reader
stops at the end of the marked line by contract, so that text is invisible.

★ THE CONTROL IS MY OWN DELIVERED FILE, not a guess at what he typed.
`~/Desktop/CDSFL_tts/Current_Status_2026-11-25.txt` is the exact text handed to
him. Any line present in his returned copy and absent from mine is HIS writing.
That is the subject's own output used as the control, per
`feedback_the_subjects_own_output_is_the_control_2026-11-23`.

HYPOTHESIS: a non-trivial share of his returned words sit on UNMARKED lines and
are therefore dropped by every marker-keyed route, including the one the
recovery script instructs the reader to use.

FALSIFIED BY: finding that every line he added carries a '#', in which case the
reader sees all of it and there is nothing to repair.

NOTE ON ENCODING. Word re-saved his copy as MacRoman with CR-only line endings.
Decoding it as UTF-8 raises; decoding as cp1252 silently turns his curly quotes
into 'O'-accents. Both are wrong. mac_roman is the only decoding that round-trips
his quotation marks, which matters because `never-paraphrase-inside-quotation-marks`
requires a byte-exact lift.
"""
from __future__ import annotations
import pathlib, sys, difflib, json

HIS = pathlib.Path("/Users/georgejackson/Developer_Projects/Responses/Current_Status_2026-11-25.txt")
MINE = pathlib.Path("/Users/georgejackson/Desktop/CDSFL_tts/Current_Status_2026-11-25.txt")

for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)


def decode_his(raw: bytes) -> list[str]:
    """CR-only, MacRoman. Asserted rather than sniffed, and the assertion is the test."""
    assert b"\n" not in raw, "expected CR-only line endings from Word"
    try:
        raw.decode("utf-8")
        raise AssertionError("file decoded as UTF-8; the MacRoman path is untested")
    except UnicodeDecodeError:
        pass
    return raw.decode("mac_roman").split("\r")


def main() -> int:
    his = decode_his(HIS.read_bytes())
    mine = MINE.read_text(encoding="utf-8").split("\n")

    sm = difflib.SequenceMatcher(a=mine, b=his, autojunk=False)
    added: list[tuple[int, str]] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("insert", "replace"):
            for j in range(j1, j2):
                added.append((j, his[j]))

    marked = [(j, l) for j, l in added if l.lstrip().startswith("#")]
    unmarked = [(j, l) for j, l in added if l.strip() and not l.lstrip().startswith("#")]

    # attribute each unmarked addition to the nearest PRECEDING marked line
    marked_idx = sorted(j for j, _ in marked)
    attribution: dict[int, list[tuple[int, str]]] = {j: [] for j in marked_idx}
    orphans: list[tuple[int, str]] = []
    for j, l in unmarked:
        prior = [m for m in marked_idx if m < j]
        if prior:
            attribution[prior[-1]].append((j, l))
        else:
            orphans.append((j, l))

    def body(line: str) -> str:
        return line.lstrip()[1:].strip() if line.lstrip().startswith("#") else line.strip()

    vis = sum(len(body(l)) for _, l in marked)
    inv = sum(len(l.strip()) for _, l in unmarked)
    tot = vis + inv

    print("HIS 2026-11-25 REPLY: WHAT A MARKER-KEYED READER SEES AND WHAT IT DOES NOT")
    print()
    print(f"  his returned file   {len(his):>5} CR lines, {HIS.stat().st_size} bytes, mac_roman")
    print(f"  my delivered file   {len(mine):>5} LF lines, {MINE.stat().st_size} bytes, utf-8")
    print(f"  lines he ADDED      {len(added):>5}  ({len(marked)} carry '#', "
          f"{len(unmarked)} are non-empty and unmarked)")
    print()
    print(f"  VISIBLE   to a marker-keyed reader : {vis:>6} chars")
    print(f"  INVISIBLE to a marker-keyed reader : {inv:>6} chars")
    print(f"  TOTAL of his words                 : {tot:>6} chars")
    print()

    k, n = inv, tot
    try:
        from statsmodels.stats.proportion import proportion_confint
        lw, hw = proportion_confint(k, n, 0.05, "wilson")
        lc, hc = proportion_confint(k, n, 0.05, "beta")
    except Exception as exc:  # pragma: no cover
        print(f"  statsmodels unavailable: {exc}"); return 1
    from scipy.stats import beta as sbeta
    ls = 0.0 if k == 0 else float(sbeta.ppf(0.025, k, n - k + 1))
    hs = 1.0 if k == n else float(sbeta.ppf(0.975, k + 1, n - k))
    from sympy import Rational, nsimplify
    exact = Rational(k, n)
    print(f"  INVISIBLE SHARE of his words = {k} of {n} = {float(exact):.6f}")
    print(f"      SymPy exact rational      {exact}  -> {float(exact):.6f}")
    print(f"      Wilson 95%                [{lw:.6f}, {hw:.6f}]")
    print(f"      Clopper-Pearson 95%       [{lc:.6f}, {hc:.6f}]")
    print(f"      2nd C-P route (scipy beta) [{ls:.6f}, {hs:.6f}]  agree to "
          f"{max(abs(lc-ls), abs(hc-hs)):.2e}")
    print()
    print("PER-ANNOTATION: which marked lines carry UNMARKED continuation")
    hit = 0
    for j in marked_idx:
        cont = attribution[j]
        if not cont:
            continue
        hit += 1
        lost = sum(len(l.strip()) for _, l in cont)
        print(f"  line {j:>4}  marked={len(body(his[j])):>5} chars  "
              f"+{len(cont)} unmarked lines = {lost} chars LOST")
        print(f"      marked tail ...{body(his[j])[-78:]!r}")
        for jj, l in cont:
            print(f"      [{jj:>4}] {l.strip()[:110]!r}")
    if orphans:
        print(f"  {len(orphans)} orphan addition(s) before any marked line:")
        for jj, l in orphans:
            print(f"      [{jj:>4}] {l.strip()[:110]!r}")
    print()
    print(f"VERDICT: {hit} of {len(marked_idx)} annotations carry unmarked continuation.")
    if inv == 0:
        print("  HYPOTHESIS REFUTED -- every word he added carries a marker.")
    else:
        print(f"  HYPOTHESIS HOLDS. {inv} chars of his writing, including his own")
        print("  closing question, are dropped by the route the recovery script names.")
        print("  The repair is to attach unmarked non-empty additions to the preceding")
        print("  annotation, which is what this script's attribution pass does.")
    print()
    print("★ WHAT THIS DOES NOT ESTABLISH: whether earlier reply files carry the same")
    print("  defect. This measures ONE file against ONE control. The 66 other annotated")
    print("  files have no delivered twin recorded, so the control does not exist for them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
