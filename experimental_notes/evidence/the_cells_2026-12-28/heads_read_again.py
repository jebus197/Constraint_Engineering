"""Every stored answer, read by the reader before 28 December 2026 (commit 0798b448) and by the present one: what changed, and for the better or the worse.

57 findings of 16 answers were read by no reader, 1 of them without its severity, because they are declared without the field FINDING_ID or in a table
(../the_10_repairs_2026-12-26/forms_not_read.py has the forms). 17 more were read by their name and filed at 0.5, because their severity stands under a
heading of its own. Printed are:
  1. by form: how many of these findings each reader leaves unread, or files with another severity than the answer states;
  2. each answer whose list of findings differs: what differs, and a judgement. JUDGED holds the judgements: every difference was read beside its answer when
     the reader was changed. 5 kinds of 29 December are told by a rule (`by_rule`). An answer that differs in another way and has no judgement is printed as
     NOT JUDGED;
  3. what the log of a run says now and did not say before: heads that begin no finding, and answers that state more severities than findings were read.
Run from the project folder; 4 processes, about 2 minutes. Nothing is written into the project."""
import collections
import json
import multiprocessing
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "the_10_repairs_2026-12-26"))
import forms_not_read as forms  # noqa: E402
import verdicts_not_read  # noqa: E402
import what_the_reader_lost as reader  # noqa: E402

NOW = reader.NOW
BEFORE = reader.load("before_the_heads", subprocess.run(["git", "-C", str(reader.ROOT), "show", "0798b448:bench/runner_core.py"],
                                                        capture_output=True, text=True, check=True).stdout)
UNDER = r"(?m)^#+ *SEVERITY\W*\n\s*(\d?\.?\d+)"           # the 17: a heading, and the number below it
HEADING = "its severity under a heading of its own: read by its name, and filed at 0.5"
FIELDS = ("severity", "flaw_class", "abstraction_index", "target_file", "description", "proposed_fix", "falsifier_code", "verified", "falsification_present",
          "corroboration_present")
NEW = "better: findings that no reader had read"
VALUES = "better: its severity, class and index, which stand under headings of their own; 0.5, 1 and 0.5 were filed"
MARKS = "better: what the answer writes outside its field marks: "
JUDGED = {
    "experiment_15/round6_chatgpt": NEW, "experiment_15/round6_codex": NEW, "exp31_postfix_20260405T041753Z/r12_deepseek": NEW,
    "exp35_pe_20260406T152126Z/r11_deepseek": NEW, "exp39_0_gate_20260413T054642Z/r2_codex": NEW, "exp39_0_gate_20260413T193320Z/r5_deepseek": NEW,
    "exp40_slice_admissibility_20260516T223952Z/r5_deepseek": NEW, "exp40_slice_records_20260518T160503Z/r8_deepseek": NEW,
    "falsifier_matrix_2026-06-06/r0_deepseekwholer4": NEW, "sim45_memory_20260901T001208Z/r0_codex-sim": NEW,
    "sim45_canary_20260901T145630Z_20260901T145632Z/r2_cc2-sim": NEW, "sim45_canary_v2_20260901T214242Z_20260901T214245Z/r0_chatgpt-sim": NEW,
    "sim45_postfix_20260901T231824Z_20260901T231827Z/r0_fable-sim": NEW, "sim45_postfix_20260901T231824Z_20260901T231827Z/r2_fable-sim": NEW,
    "commissioning_arm1_panel_20260929T214647Z/r5_codex-sim": NEW,
    "exp42_composer_locationkey_live_20260609T183659Z/r2_deepseek": "better: its severity, class and index, which stand in a table; 0.5, 1 and 0.5 were filed",
    "falsifier_matrix_2026-06-06_run2/r0_deepseekwholer2": "better: the severities that the titles state; 0.5 was filed for each of the 5",
    "falsifier_matrix_2026-06-06/r0_cxdecomposedr4": VALUES, "falsifier_matrix_2026-06-06_run1/r0_chatgptdecomposedr2": VALUES,
    "falsifier_matrix_2026-06-06_run2/r0_cxdecomposedr2": VALUES + "; its words end before the heading of the next one",
    "falsifier_matrix_2026-06-06_run3aborted/r0_cxdecomposedr2": VALUES + "; its words end before the heading of the next one",
    "commissioning_arm1_panel_20260921T215405Z/r6_gemini-sim": "better: its own words, that it is withdrawn, and no longer those and the repair of the entry below, "
                                                               "`F008 (canonical C0026 - re-emit)`, whose name was taken for code",
    "free_run1_directive_whole_20261015T061123Z_20261015T061124Z/r2_gemini-sim": MARKS + "the words of a 5th finding",
    "free_run1_directive_whole_20261015T061123Z_20261015T061124Z/r3_gemini-sim": "better: the severity, index and marks that stand under another way to write its name",
    "free_run2_severity_spec_20261015T073418Z_20261015T073418Z/r0_cc2-sim": MARKS + "class, index and file",
    "free_run2_severity_spec_20261015T073418Z_20261015T073418Z/r3_gemini-sim": MARKS + "class, index and file",
    "free_run3_no_spec_20261028T235529Z_20261028T235530Z/r0_codex-sim": MARKS + "the words of 2 findings, 0.85 and 0.9, filed as 1 unreadable block at 0.3",
    "orchestrator_sim_20261225T234012Z/r1_cc2-sim": MARKS + "class and index",
    "exp30_endocrine_20260404T235135Z/r2_cc2": "better: its own repair, behind PROPOSED_FIX; a comment of the code that it quotes, `C5-03 fix: ...`, had been taken for it",
    "severity_bounds_validation_20261102T004713Z_20261102T004713Z/r0_chatgpt-sim": MARKS + "class, index and file",
    "study_run1b_rerun_20261102T033919Z_20261102T033920Z/r0_chatgpt-sim": MARKS + "index, file, and that it was tried and holds",
    "study_run1b_rerun_20261102T033919Z_20261102T033920Z/r1_codex-sim": MARKS + "class, index, file, and that it was tried and holds",
    "study_run1b_rerun_20261102T033919Z_20261102T033920Z/r3_cc2-sim": MARKS + "class, index and file",
}


LONGER = "words that were cut off at a word such as Follow or Finding are kept, and what they say of a test with them"
HYPHEN = "the name of a claim is written with the hyphen of the text (claim_names_with_another_hyphen.py)"
NOTHING = "what takes a finding back or names no fault is not filed (quiet_answers.py)"
REPAIR = "a repair in plain words that ends its finding, and had been dropped, is kept"
NO_LABEL = "words behind `fix` in a sentence, in another word or in code no longer pass for its repair, or for the beginning of it"


def repair(reply, was, now):
    """What became of the repair of 1 finding: REPAIR, NO_LABEL, or "" where neither rule tells it."""
    letters = lambda s: re.sub(r"[\W_]", "", re.sub(r"```\w*|\\n", "", s or ""))
    a, b = letters(was.proposed_fix), letters(now.proposed_fix)
    return "" if a == b else REPAIR if not a and b in letters(reply) else NO_LABEL if a and b in a else ""


def by_rule(seat, reply, old, new):
    """The judgement on 1 answer where each of its differences is of 1 of 5 kinds, or ""."""
    plain = lambda f: " ".join(NOW._CLAIM_WITH_ANOTHER_HYPHEN.sub(r"\1-", f.description or "").split())
    kinds = {"" for i in new if i not in old}
    for i, was in old.items():
        if i not in new:
            kinds.add(NOTHING if not NOW._as_filed(seat, [was]) or i.endswith("_UNSTRUCTURED") and NOW.found_nothing(reply, whole=True) else "")
        elif changed := {k for k in FIELDS if getattr(was, k, None) != getattr(new[i], k, None)}:
            if "proposed_fix" in changed:
                if kind := repair(reply, was, new[i]):
                    kinds.add(kind)     # the file and the marks of a finding are read from its words and its repair
                    if not (changed := changed - {"proposed_fix", "target_file", "verified", "falsification_present", "corroboration_present"}):
                        continue
            a, b = plain(was), plain(new[i])
            follows = changed <= {"description", "verified", "falsification_present", "corroboration_present", "falsifier_code"}
            kinds.add(HYPHEN if a == b and changed == {"description"} else LONGER if follows and b.startswith(a) and a != b else "")
    return "" if "" in kinds or not kinds else "better: " + "; ".join(sorted(kinds))


def read_by(program, seat, reply):
    """(its findings, its lines for the log)"""
    program._log = (lines := []).append
    return reader.quiet(program, seat, reply), lines


def told(field, value):
    value = value.rsplit("/", 1)[-1] if field == "target_file" else value
    return f"{len(value)} characters" if isinstance(value, str) and len(value) > 60 else repr(value)


def said_of(seat, reply, found):
    """Does the round say that this answer states more severities than findings were read?"""
    RUN._log = (lines := []).append
    RUN._say_if_fewer_read(seat, reply, found, 0)
    return bool(lines)


def look(path):
    """1 answer: (its short path, what differs, the findings of the forms, the names taken for code, the heads that the log names, does the round say that fewer
    were read: before / now, is it of a stand-in)"""
    stored = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = stored.get("response"), stored.get("model_label") or stored.get("model") or "X"
    if not isinstance(reply, str) or not reply:
        return None
    (before, _), (now, log) = read_by(BEFORE, seat, reply), read_by(NOW, seat, reply)
    old, new = ({f.finding_id: f for f in found} for found in (before, now))
    differs = [f"gone {i} {old[i].severity}" for i in old if i not in new] + [f"new {i} {new[i].severity}" for i in new if i not in old]
    for i in (i for i in new if i in old):
        changed = [f"{k} {told(k, a)} -> {told(k, b)}" for k in FIELDS if (a := getattr(old[i], k, None)) != (b := getattr(new[i], k, None))]
        differs += [f"{i}: " + ", ".join(changed)] if changed else []
    same = {forms.plain(i): f.severity for i, f in new.items()}
    of_form = [(form, any(i.endswith(forms.plain(name)) and s == severity for i, s in same.items())) for form, name, severity in forms.still(reply, before)]
    if under := re.findall(UNDER, reply):
        right = [[f.severity for f in found] == list(map(float, under)) for found in (before, now)]
        of_form += [(HEADING, right[1])] * len(under) if not right[0] else []
    names = [m.group(1).strip("* ") for m in re.finditer(rf"(?m)^[^\w\n(]*{NOW._FINDING_ID}(.+)", reply)
             if NOW._name_given(m.group(1), seat) and not BEFORE._name_given(m.group(1), seat)]
    heads = [h for line in log if "begins no finding" in line for h in re.findall(r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"", line.split("of one: ", 1)[1])]
    repairs = [repair(reply, old[i], new[i]) for i in new if i in old]
    return ("/".join(path.split("/")[-2:]), differs, of_form, names, heads, [said_of(seat, reply, found) for found in (before, now)],
            seat.upper().endswith("-SIM"), by_rule(seat, reply, old, new), [repairs.count(REPAIR), repairs.count(NO_LABEL)])


if __name__ == "__main__":
    RUN = verdicts_not_read.program(False).reference_runner_v3
    with multiprocessing.get_context("fork").Pool(4) as pool:
        rows = [r for r in pool.imap(look, [str(a) for a in reader.answers()], chunksize=24) if r]
    lost = [(r, *f) for r in rows for f in r[2]]
    unread, half = ([x for x in lost if (x[1] == HEADING) == want] for want in (False, True))
    print(f"1. the reader before: {len(unread)} findings of {len({r[0] for r, *_ in unread})} answers not read, {sum(not r[6] for r, *_ in unread)} of them of paid models, "
          f"and {len(half)} of {len({r[0] for r, *_ in half})} more filed at 0.5;\n   the present one reads {sum(x[2] for x in lost)} of these {len(lost)} by the name and with the severity that "
          "the answer states")
    for form, n in collections.Counter(form for _, form, _ in lost).most_common():
        print(f"   {n:>3}  {form}: not read now {sum(not right for _, f, right in lost if f == form)}")
    differ = [r for r in rows if r[1]]
    said = [r[7] or next((v for k, v in JUDGED.items() if r[0].startswith(k)), "NOT JUDGED") for r in differ]
    print(f"\n2. {len(differ)} of {len(rows)} answers give another list of findings: "
          + ", ".join(f"{sum(s.startswith(k) for s in said)} {k}" for k in ("better", "worse", "equal", "NOT JUDGED")))
    print("   told by a rule: " + ", ".join(f"{sum(k in r[7] for r in differ)} {k}" for k in (LONGER, HYPHEN, NOTHING, REPAIR, NO_LABEL)))
    print("   by finding: " + ", ".join(f"{sum(r[8][k] for r in rows)} findings of {sum(bool(r[8][k]) for r in rows)} answers: {what}" for k, what in enumerate((REPAIR, NO_LABEL))))
    kept = [r for r, judgement in zip(differ, said) if judgement == f"better: {REPAIR}"]
    print(f"   {len(kept)} answers differ in kept repairs alone, {sum(len(r[1]) for r in kept)} in all; they are not listed")
    for r, judgement in ((r, judgement) for r, judgement in zip(differ, said) if r not in kept):
        print(f"\n   {r[0]}\n   {judgement}", *r[1], sep="\n      ")
    names, heads = [n for r in rows for n in r[3]], [r for r in rows if r[4]]
    print(f"\n3. {len(names)} names behind the field FINDING_ID were taken for code, for a bracket on their line; {sum(bool(re.search(r'C[0-9]{4}', n)) for n in names)} of them "
          "name an entry of the register and begin no finding now either, but the log names them:", *(n[:90].rstrip() for n in names), sep="\n      ")
    print(f"   the log names {sum(len(r[4]) for r in heads)} heads that begin no finding, in {len(heads)} answers, at most {max(len(r[4]) for r in heads)} in 1 of them")
    of_57 = {r[0] for r, *_ in unread}
    for k, which in enumerate(("before", "now")):
        print(f"   {which}: the round says of {sum(r[5][k] for r in rows)} answers that they state more severities than findings were read, and of {sum(r[5][k] for r in rows if r[0] in of_57)} "
              f"of the {len(of_57)} answers with findings that were not read")
