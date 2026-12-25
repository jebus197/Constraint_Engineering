# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7bd09ce2e55d3d9d212994263bd40c1d4b05792d5db57d272389b46d2dad5708
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Plays 1 kind of end with 6 stand-in seats and 6 rounds, and prints the 4 records of it.
usage: python3 -B q_play_an_end.py <kind> [--repo TREE] [--played FOLDER]      1 kind at a time; 30 s to 2 min; no model is asked

two_silent    A(d), C(c): the allowance of 2 of 6 seats is used up after round 1
four_silent   B(a): of 4 of 6 seats; the quiet window is then 9 rounds and the run has 6
back_again    C(b): a critical fault in round 1; 2 seats silent in rounds 2 and 3 only, back in round 4
steady        B(b): 1 seat finds a critical fault in every round; paused, and carried on 3 times
clock         E: stopped by its clock after round 0; once left to close and once cut off in its close;
              both carried on, and the 2 final reports compared with the test's own `_differs`
honest_short  A(c): 2 of 6 seats say "nothing new" in 1 short line from round 2 on; both routes refuse it
crit_waits    B(b): 1 critical finding for which no test is written; the state gate dissents in every round
stale         a clock stop carried on into a leg in which no seat answers: which reason does it give?
"""
import importlib.util, json, pathlib, shutil, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import play

WHAT = {
    "two_silent": '("notice1" if rnd > 1 and seat >= 4 else "small" if rnd < 2 else "none")',
    "four_silent": '("notice1" if rnd > 1 and seat >= 2 else "small" if rnd < 2 else "none")',
    "back_again": '("notice1" if rnd in (2, 3) and seat >= 4 else "crit" if rnd == 1 and seat == 0 '
                  'else "small" if rnd < 2 else "none")',
    "steady": '("crit" if seat == 0 else "small" if rnd < 2 else "none")',
    "clock": '("small" if rnd < 2 else "none")',
    "honest_short": '("Nothing new in this round. I read the target again from its first line to its last and '
                    'stand by the registry as it is." if rnd > 1 and seat >= 4 else "small" if rnd < 2 else "none")',
    "crit_waits": '("FINDING_ID: F900\\nFLAW_CLASS: 1\\nSEVERITY: 0.9\\nTARGET_FILE: bench/dm/_types.py\\n'
                  'DESCRIPTION: the registry of types can be emptied by a reader while a writer holds it, and nothing '
                  'shows it; I could not write a test for it\\nPROPOSED_FIX: take the lock in the reader" '
                  'if rnd == 0 and seat == 0 else "small" if rnd < 2 else "none")',
    "stale": '("notice1" if how.startswith("again") else "small" if rnd < 2 else "none")',
}
CLOCK = ['    if HOW == "clock":=>    if HOW in ("clock", "clockcut"):',
         'if HOW in ("close", "halt"):=>if HOW in ("close", "halt", "clockcut"):']


def main():
    a = sys.argv[1:]
    repo = pathlib.Path(a[a.index("--repo") + 1]).resolve() if "--repo" in a else play.REPO
    kind = a[0]
    tmp = (pathlib.Path(a[a.index("--played") + 1]) if "--played" in a
           else pathlib.Path(tempfile.mkdtemp(prefix=f"q_{kind}_")))
    standin = tmp / "standin.py"
    standin.write_text((HERE / "standin_template.py").read_text().replace(
        "#WHAT#", f"WHAT = lambda seat, rnd, how: {WHAT[kind]}"))

    def leg(name, how, subs=()):
        if "--played" in a:                      # read what an earlier call played
            return None
        code, _said = play.play(tmp, name, how, standin, seats=6, repo=repo, subs=subs)
        print(f"--- {name}, leg {how!r}")
        play.summary(tmp, name, code)
        return code

    if kind in ("two_silent", "four_silent", "back_again", "honest_short", "crit_waits"):
        leg("run", "fresh")
    elif kind == "steady":
        codes = [leg("run", how) for how in ("fresh", "again", "again2", "again3")]
        print("exit codes of the 4 legs:", codes)
    elif kind == "stale":
        leg("run", "clock", CLOCK)
        leg("run", "again_dead", CLOCK)
    elif kind == "clock":
        leg("uncut", "clock", CLOCK)
        leg("uncut", "again", CLOCK)
        leg("cut", "clockcut", CLOCK)
        leg("cut", "again", CLOCK)
        # 6 seats answer side by side, so the order in which their findings are registered differs
        # from run to run, and with it every name: the test's `_differs` gave 315 differences between
        # 2 runs that ended alike. What is compared here does not depend on that order.
        def told(name):
            r = json.loads((tmp / name / "played_report.json").read_text())
            s = json.loads((tmp / name / "completion_signal.json").read_text())
            entries = (r.get("registry") or {}).get("entries") or {}
            return {
                "converged_at": r.get("converged_at"), "carried_on_at": r.get("carried_on_at"),
                "halted": r.get("halted"), "terminated": r.get("terminated"),
                "stop_reason": r.get("stop_reason"), "paused": r.get("hil_paused_at", {}).get("rounds"),
                "signal": (s.get("status"), s.get("reason"), s.get("total_rounds"), s.get("total_findings")),
                "rounds": [(x["round"], sorted(x["models_responded"]), x.get("findings_count"),
                            x.get("novel_this_round"), (x.get("hardened_gate_telemetry") or {}).get("mode"),
                            (x.get("hardened_gate_telemetry") or {}).get("n_live")) for x in r["rounds"]],
                "registry": sorted((e.get("description"), e.get("severity"), e.get("status"))
                                   for e in entries.values()),
            }
        a, b = told("uncut"), told("cut")
        differs = [k for k in a if a[k] != b[k]]
        print("converged_at, rounds, carried_on_at, registry entries:",
              [(t["converged_at"], len(t["rounds"]), t["carried_on_at"], len(t["registry"])) for t in (a, b)])
        assert not differs, f"FALSIFIED: the 2 carried-on runs differ in {differs}: {[(a[k], b[k]) for k in differs]}"
        print("clean: cut off in its close or not, a clock-stopped run that is carried on is the same run:",
              f"{len(a)} parts compared, 0 differ")
    print("folder:", tmp)


if __name__ == "__main__":
    main()
