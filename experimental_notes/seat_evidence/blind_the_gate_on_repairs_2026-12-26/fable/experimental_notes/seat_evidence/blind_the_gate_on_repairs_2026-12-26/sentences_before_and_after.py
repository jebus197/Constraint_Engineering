# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bde97107d26112fc72159e9fac7660f800b81cdd5ec58fb0ab7b3c91fcb4e17d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 4 sentences of the analysis that this seat corrected, each against what is measured.
usage: sentences_before_and_after.py NOTE COPY      NOTE = the analysis to judge; COPY = a copy of the project outside the tree.
It prints FALSIFIED for every sentence of NOTE that the measurement contradicts, and ends cleanly when there is none."""
import pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "bench/logs/orchestrator_sim_20261225T234012Z").is_dir())
note, COPY = pathlib.Path(sys.argv[1]).read_text(), sys.argv[2]


def out(script, *a):
    r = subprocess.run([sys.executable, "-B", str(HERE / script), *a], capture_output=True, text=True, timeout=900)
    return r.stdout + r.stderr


c7 = re.search(r"C0007 on the file the run's stored repair: .* checker: (\w+)", out("c0007_other_repair.py", COPY)).group(1)
forms = dict(re.findall(r"^([ABC]): (\d+) \|", out("form_attack.py"), re.M))
more = int(forms["B"]) + 1                              # form B, and of form A the 1 that confirms on both sides (exp43 C0023)
every, refused = map(int, re.search(r"earlier decisions of every kind (\d+), of them refused (\d+)", out("earlier_refusals.py")).groups())
red = int(re.search(r"red: (\d+) of", out("the_file_that_stays_red.py", str(ROOT))).group(1))
print(f"measured: C0007's test on the run's stored repair -> {c7} | tests of the form {forms['C']}, of 2 more forms that confirm on both sides {more}"
      f" | earlier decisions {every}, refused {refused} | red functions in the 4th file {red}")
bad = []
if "could not have done otherwise" in note and c7 != "CONFIRMED":
    bad.append("'3 of them could not have done otherwise': C0007's test gives no verdict on the run's own stored repair")
if re.search(r"(?<!at least )102\s+of\s+1,138 tests are built so", note) and more:
    bad.append(f"'102 of 1,138 tests are built so': {more} more are, by 2 other forms")
if "refused a repair for the first time in this project" in note and refused:
    bad.append(f"'refused a repair for the first time in this project': {refused} of {every} earlier decisions were refusals")
if red and "5f31a349111a" not in note:
    bad.append("the note does not say that 1 test file stays red (pf:5f31a349111a)")
for b in bad:
    print("FALSIFIED:", b)
print("sentences contradicted:", len(bad))
