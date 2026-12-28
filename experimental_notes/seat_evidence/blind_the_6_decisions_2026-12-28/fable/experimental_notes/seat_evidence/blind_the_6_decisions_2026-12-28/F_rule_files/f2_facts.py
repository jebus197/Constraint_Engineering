# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fac1b715131f85fb94c9f34205aa3af9e5c123e98a5b3002b8b9ee9dd4cd42ec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, os, io
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
files = """experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md
resources/RECOVERY.md
experimental_notes/CDSFL_MASTER_TASK_LIST.md
scripts/the_claude_md_index_2026-11-26.py
bench/development_standard.py
hooks/pre-commit
hooks/ffafp_stop_gate.py
hooks/work_not_narrate.py
hooks/ticket_queue_gate.py
experimental_notes/advisories/ASSESSMENT_Orchestrator_Advisory_Commit_Board_Refusals_2026-11-24.md
bench/directives/universal/panel_brief_template.md
bench/tests/test_the_brief_template_states_composability_his_way_2026-11-01.py
bench/tests/test_both_gates_must_agree_2026-11-08.py
scripts/is_depth_alone_blinkered_2026-11-04.py
scripts/wolfram_licence_renew_2026-09-17.py
scripts/dev_board_2026-11-26.py
bench/tests/test_two_sided_gate.py
experimental_notes/Exp36_Ground_Truth_Reference_2026-04-08.md
bench/reference_runner_v3.py
bench/runner_core.py
bench/evidence.py
bench/convergence_location.py
scripts/cdsfl_recover.py""".split("\n")
for f in files:
    p = R + f
    print("EXISTS" if os.path.exists(p) else "MISSING", f, os.path.getsize(p) if os.path.exists(p) else "")
def g(f, pat, maxn=12, w=170, flags=0):
    p = R + f
    if not os.path.exists(p):
        print("  [missing]", f); return
    rx = re.compile(pat, flags); n = 0; tot = 0
    for i, l in enumerate(io.open(p, encoding="utf-8", errors="replace")):
        m = rx.search(l)
        if m:
            tot += 1
            if n < maxn:
                s = max(0, m.start() - 60)
                print("  %s:%d: %s" % (f, i + 1, l[s:s + w].rstrip("\n")))
                n += 1
    print("  -> %s /%s/ total matching lines: %d" % (f, pat, tot))
rr = "bench/reference_runner_v3.py"
for pat in [r"def _derive_critical_cut", r"def _resolve_run_cut", r"domain_cut_enforced\b.*[:=]", r"def _check_hardened_convergence", r"def _check_gamma_alt_convergence", r"hardened_gate_enabled\b.*[:=] *(True|False)", r"gamma_alt_threshold\b.*[:=] *0\.\d+", r"both_gates_agree", r"sev\s*>=\s*0\.7", r"CRITICAL_SEVERITY_THRESHOLD\s*[:=]", r"STAGE 0"]:
    g(rr, pat, maxn=6)
g("bench/evidence.py", r"LEDGER_CRITICAL_SEVERITY", 4)
g("bench/convergence_location.py", r"0\.7\b", 8)
g("bench/runner_core.py", r"0\.7\b", 8)
g("hooks/pre-commit", r"CDSFL_MILESTONE_GATE", 14)
g("hooks/pre-commit", r"durations", 10)
g("bench/development_standard.py", r"UNENFORCED|PARTIAL|ENFORCED|\bP[1-6]\b", 40, 150)
g("hooks/work_not_narrate.py", r"(?i)switched off|disabled|retired|paused|2026-11-25|his instruction", 12)
g("hooks/ffafp_stop_gate.py", r"(?i)switched off|disabled|retired|paused|PAUSE", 12)
g("scripts/wolfram_licence_renew_2026-09-17.py", r"cdsfl_wolfram_renew|days|WINDOW", 10)
g("scripts/is_depth_alone_blinkered_2026-11-04.py", r"(?i)4 of 22|0\.1818|0\.0730|0\.3851|2026-11-04|2026-10-16|B127|second|verdict", 20)
ml = "experimental_notes/CDSFL_MASTER_TASK_LIST.md"
for pat in [r"^\W*\**B20\b", r"^\W*\**B127\b", r"^\W*\**B218\b", r"^\W*\**W1\b"]:
    g(ml, pat, 5, 260)
