"""What the reader of the reviewers' answers lost, found in the night to 27 December 2026.

Every stored answer is read by the published reader (commit 13831b8f) and by the present one, and the 2 are compared:
  1. answers written as JSON: findings, repairs and tests that nobody ever saw, and empty findings made of a verdict;
  2. repairs whose code holds 2 stars side by side, `f(**kw)`, bold words of a reviewed text, or a listing between fence lines: all of these were
     taken out as marks of the answer, so the gate did not find the old text in the file and refused the repair;
  3. an own heading for each finding, `### Finding 1: title`: a 2nd, empty finding, and the severity below it passed over;
  4. a severity that is no number (`...`, `0.9.`): the whole answer was thrown away, so that only the log of its run tells of it;
  5. a class of fault with more behind it on its line, `5 · ABSTRACTION_INDEX: 0.35`: it was drawn from Python's `hash()`, by chance, another in each process;
  6. the 2 stars of a power or of a call, `z**2/(4*n**2)`, taken out of the words of a finding and of a repair in words;
  7. a severity behind its word, `HIGH (0.75)`: 0.5 was filed instead. The same would have come of those in backticks, had not the backticks
     round their names cost these findings altogether (names_with_a_hyphen.py).
Names that cost a finding are counted by names_with_a_hyphen.py.
Run from the project folder; 4 processes, about 5 minutes. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.gettempdir())
#: The reviewed texts that still stand as they were reviewed, 2 of them in the project, the 3rd only in the folder of staged copies.
TEXTS = {p.name: p.read_text() for p in (
    ROOT / "bench/BUILD_BOT_TEST_BENCH_FIX_SPEC.md", ROOT / "bench/cdsfl_registry/targets/prose_with_computable_listings.md",
    pathlib.Path.home() / "CDSFL_review_targets/current/SW-21-REF-04.md") if p.is_file()}
HEADING = re.compile(r"(?mi)^###\s+finding\s+\d+\s*:")


def load(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


BEFORE = load("before", subprocess.run(["git", "-C", str(ROOT), "show", "13831b8f:bench/runner_core.py"], capture_output=True, text=True, check=True).stdout)
NOW = load("now", (ROOT / "bench/runner_core.py").read_text())
ASKED = []                                  # what the published reader asks chance for
BEFORE.hash = lambda key: ASKED.append(key) or 0


def words(finding):
    """The words of a finding without blanks and stars, by which the 2 readings are matched."""
    return "" if finding.finding_id.endswith("UNSTRUCTURED") else re.sub(r"[\s*]+", "", finding.description or "")


def as_published(part):
    """1 part of a repair as the published reader stored it."""
    return re.sub(r"(?m)^\s*```\w*\s*\n?", "", re.sub(r"\*{2,}", "", part)).strip()


def quiet(reader, seat, reply):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return reader.parse_findings(seat, 0, reply)


def read_twice(path):
    """1 answer: [(what, since when, how often)] and lines worth showing."""
    p = pathlib.Path(path)
    d = json.loads(p.read_text(errors="replace"))
    reply, seat = d.get("response") or "", d.get("model_label") or d.get("model") or "X"
    if not isinstance(reply, str) or not reply:
        return [], []
    day = (re.search(r"20\d{6}", p.name) or re.search(r"20\d{6}", p.parent.name))[0]
    out, shown, where = [], [], f"{p.parent.name[:44]} {p.name[:20]}"

    def add(what, n=1, since=("20260501", "May")):
        out.append((what, f"since {since[1]}" if day >= since[0] else f"before {since[1]}", n))

    ASKED.clear()
    old, new = quiet(BEFORE, seat, reply), quiet(NOW, seat, reply)
    if ASKED:                               # read again with another chance, and with other numbers behind the reviewer's own label
        when, chance = ("20260901", "September"), BEFORE.hash
        BEFORE.hash = lambda key: 1
        drawn = {f.finding_id for f, g in zip(old, quiet(BEFORE, seat, reply)) if f.flaw_class != g.flaw_class}
        BEFORE.hash = chance
        with_7, with_8 = ({f.finding_id: f.flaw_class for f in quiet(NOW, seat, re.sub(r"(FLAW[_ ]CLASS\W*)\d+", rf"\g<1>{n}", reply))} for n in (7, 8))
        add("5. findings whose class was drawn by chance", len(drawn), when)
        add("5. of these: the reviewer had stated its number", sum((with_7.get(i), with_8.get(i)) == (7, 8) for i in drawn), when)
        add("5. answers with such a finding", bool(drawn), when)
        if drawn:
            shown.append(f"5. {p.parent.name[:60]}: {p.name[:20]} {len(drawn)}")
    before = {words(f): f for f in reversed(old) if words(f)}
    for f in new:
        g = before.get(words(f))
        if g:
            add("6. findings whose words lost 2 stars", (f.description or "").count("**") > (g.description or "").count("**"))
            fix, was = f.proposed_fix or "", g.proposed_fix or ""
            add("6. repairs in words that lost 2 stars", "<<<<" not in fix and fix.count("**") > was.count("**") and re.sub(r"[\s*]+", "", fix) == re.sub(r"[\s*]+", "", was))
    with contextlib.redirect_stderr(io.StringIO()):
        in_json = len(list(filter(words, new))) > len(list(filter(words, NOW._parse_findings_core(seat, 0, reply, json_arms=False)))) \
            if re.search(r'"\s*(?i:finding[_ ]id|severity)\s*"\s*:', reply) else False
    if in_json:
        known, first = {words(f): f for f in reversed(old) if words(f)}, {words(f): f for f in reversed(new) if words(f)}
        add("1. answers that hold their findings as JSON")
        add("1. of these: no finding was read", not known)
        add("1. findings with words read before", len(known))
        add("1. findings with words read now", len(first))
        add("1. findings with words read now that brought a test", sum(bool(f.falsifier_code) for f in first.values()))
        add("1. findings read before and not now", len(known.keys() - first.keys()))
        add("1. empty findings filed before", sum(not words(f) and not f.finding_id.endswith("UNSTRUCTURED") for f in old))
        add("1. empty findings filed now", sum(not words(f) and not f.finding_id.endswith("UNSTRUCTURED") for f in new))
        for w in known.keys() & first.keys():
            add("1. findings that both read")
            add("1. of these: no repair before, 1 now", bool(first[w].proposed_fix and not known[w].proposed_fix))
            add("1. of these: no test before, 1 now", bool(first[w].falsifier_code and not known[w].falsifier_code))
        if day >= "20260501" and len(known) < len(first):
            shown.append(f"1. {where} findings {len(known)} -> {len(first)}")
    for f in new:
        parts = [(m.group(1), m.group(2), m.group(3)) for m in NOW._REPAIR_BLOCK.finditer(f.proposed_fix or "")]
        if not parts:
            continue
        when = ("20260901", "September")
        add("2. repairs in blocks", since=when)
        stars, stars_new = any("**" in a for _, a, _ in parts), any("**" in b for _, _, b in parts)
        add("2. of these: 2 stars in the old text, so it was never found in the file", stars, when)
        add("2. of these: 2 stars in the new text only, so wrong code took its place", stars_new and not stars, when)
        fences = any(re.search(r"(?m)^\s*```", a + "\n" + b) for _, a, b in parts)
        add("2. of these: fence lines in a block", fences, when)
        text = TEXTS.get(pathlib.Path(parts[0][0].strip("` ")).name)
        if text and (stars or stars_new or fences):
            fits = [all(text.count(change(a).strip()) == 1 for _, a, _ in parts) for change in (as_published, str)]
            add(f"2. repairs of {len(TEXTS)} reviewed texts with stars or fence lines", since=when)
            add("2. of these: could be put into the text as published", fits[0], when)
            add("2. of these: can be put into the text now", fits[1], when)
    add("7. severities that stand, or whose label stands, in backticks", len(re.findall(r"(?im)^\W*SEVERITY[*\s]*[:=][*\s]*`[*\s`]*\d", reply)))
    if HEADING.search(NOW._without_marks(reply)):
        gone = collections.Counter(f.finding_id for f in old) - collections.Counter(f.finding_id for f in new)
        add("3. answers with a numbered heading for each finding")
        add("3. empty 2nd findings that are gone", gone.total())
        other = [(f.finding_id, f.severity, g.severity) for f in old for g in new if f.finding_id == g.finding_id and f.severity != g.severity
                 and (f.description or "").split("\n")[0] == (g.description or "").split("\n")[0]]
        add("3. severities that were passed over", len(other))
        shown += [f"3. {where} {x}" for x in other]
    else:
        stated = {(f.finding_id, words(f)): f.severity for f in old if words(f)}
        other = [(f.finding_id, was, f.severity) for f in new if (was := stated.get((f.finding_id, words(f)), f.severity)) != f.severity]
        add("7. severities passed over without such a heading", len(other))
        shown += [f"7. {where} {x}" for x in other]
    return out, shown


def looked_for(job):
    """1 run on a text: for each repair whose old text the gate looked for, whether it was found, and whether the reader had changed it."""
    folder, rows = job
    whole = {}                              # the repair as the register holds it -> the same one as the reviewer wrote it
    for p in sorted(pathlib.Path(folder).glob("r[0-9]*_*.json")):
        d = json.loads(p.read_text(errors="replace"))
        reply, seat = d.get("response") or "", d.get("model_label") or "X"
        if "<<<<" in reply:
            now = {words(f): f.proposed_fix for f in quiet(NOW, seat, reply)}
            for f in quiet(BEFORE, seat, reply):
                if f.proposed_fix and now.get(words(f)):
                    whole.setdefault(f.proposed_fix[:1200].rstrip(), now[words(f)])
    out = []
    for fix, refused in rows:
        first = NOW._REPAIR_BLOCK.search(whole.get(fix[:1200].rstrip(), ""))
        if first:
            out.append((pathlib.Path(folder).name, refused, as_published(first.group(2)) != first.group(2).strip()))
    return out


def on_texts():
    """The jobs of `looked_for`: every run whose reviewed file is a Markdown text."""
    for path, report, entries in registers():
        if str(report.get("target_file") or (report.get("config") or {}).get("test_article") or "").endswith(".md"):
            rows = [(e.get("proposed_fix") or "", (e["sk_result"].get("gate_details") or {}).get("error")) for e in entries.values()
                    if e.get("sk_result") and "<<<<" in (e.get("proposed_fix") or "")]
            yield str(path.parent), [(fix, error == "search_not_found") for fix, error in rows if error in (None, "search_not_found")]


if __name__ == "__main__":
    from scipy.stats import fisher_exact, hypergeom
    counts, shown = collections.Counter(), []
    for log in sorted((ROOT / "bench/logs").glob("*/*.log")):
        counts["4. answers thrown away for 1 severity, by the logs of the runs", "in all"] += log.read_text(errors="replace").count("could not convert string to float")
    with multiprocessing.Pool(4) as pool:
        gate = [row for rows in pool.imap(looked_for, on_texts()) for row in rows]
        for rows, lines in pool.imap_unordered(read_twice, answers(), chunksize=24):
            shown += lines
            for what, when, n in rows:
                counts[what, when] += n
    for what in dict.fromkeys(sorted((w for w, _ in counts), key=lambda w: w[0])):
        print(f"{what}: " + ", ".join(f"{when} {n}" for (w, when), n in sorted(counts.items()) if w == what))
    print(*sorted(shown), sep="\n")
    a, b, c, d = (sum((refused, changed) == want for _, refused, changed in gate) for want in ((True, True), (True, False), (False, True), (False, False)))
    print(f"the gate looked for the old text of {len(gate)} repairs of reviewed texts: {a + b} refused as not found, the reader had changed {a} of these;",
          f"{c + d} found, the reader had changed {c} of these; Fisher p = {fisher_exact([[a, b], [c, d]])[1]:.3g},",
          f"its upper tail by the hypergeometric distribution {hypergeom.sf(a - 1, a + b + c + d, a + c, a + b):.3g}")
    for run, n in sorted(collections.Counter(run for run, refused, changed in gate if refused and changed).items()):
        print(f"  {run[:50]:50s} refused and changed by the reader {n}, refused in all {sum(r == run and refused for r, refused, _ in gate)}, looked for {sum(r == run for r, *_ in gate)}")
