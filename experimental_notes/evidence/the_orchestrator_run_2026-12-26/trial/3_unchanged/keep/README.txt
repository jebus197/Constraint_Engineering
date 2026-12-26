Orchestrator-SIM, end-of-run turn, 2026-12-26. Everything here ran on COPIES inside the orchestrator folder.
crossprobe.py <run> <logs>   every novelty-discount edge (codiscovery occasion) put to the harness's own SAME
                             test (fix_efficacy.py:293): does each finding's fix silence BOTH falsifiers?
                             -> crossprobe_edges.json. Run 3 times, identical verdicts each time.
series.py                    novelty series recomputed from crossprobe_edges.json under each reading of the edges.
final_copy.py <run> <logs>   all 52 registered falsifiers against a copy of logs/working/_memory.py
                             -> falsifiers_on_final_working_copy.json
nondict.py <run> <logs>      is the behaviour the sweep demonstrated on C0048/C0049 cured by any registered fix?
Verdict rule used everywhere: CONFIRMED = printed FALSIFIED or raised AssertionError; REFUTED = clean exit; else ERROR.
