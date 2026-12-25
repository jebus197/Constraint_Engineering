# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e25c2b54b58656a04b305159bc7b74b0beee04e03d2efd1128062435cc4ce049
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF8. `scripts/task_list_burndown_2026-09-11.py` WAS MADE FASTER, AND THE MORNING REPORT
NOW SAYS HOW THE LIST GROWS. Both read git history, and this copy of the project has none,
so every case builds a TINY git repository of its own in a temporary folder.

1. old == new: the old `snapshots` and `per_day` are rebuilt from the minus lines of the diff
   (1 `git show` for each commit) and compared with the new ones (1 `git cat-file --batch`).
2. a commit named by a prefix that 2 objects share (`per_day` hands over 7 characters).
3. the growth sentence, through `morning_report_build.list_growth()` itself, on a history
   with 1 commit and on a history where he WITHDREW entries.
Nothing in the project is written. Exit 1 if old and new differ, or a sentence is untrue.
"""
import collections
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

before = Q.real_digests()
#: the burn-down program under test: the project's own, or a pristine copy given by path
SRC = (pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1
       else Q.REPO / "scripts" / "task_list_burndown_2026-09-11.py")
LIST = "experimental_notes/CDSFL_MASTER_TASK_LIST.md"
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "qf", "GIT_AUTHOR_EMAIL": "qf@example.invalid",
       "GIT_COMMITTER_NAME": "qf", "GIT_COMMITTER_EMAIL": "qf@example.invalid"}
os.environ.update({k: ENV[k] for k in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM")})


def git(repo, *a):
    r = subprocess.run(["git", *a], cwd=repo, env=ENV, capture_output=True, text=True)
    assert r.returncode == 0, (a, r.stderr)
    return r.stdout


def entries(spec):
    """spec: [(id, STATE)] -> the text of a list."""
    return "".join(f"**{i}. TITLE OF {i}** text.\n<!-- task: {i} | state: {s} | status: TESTED -->\n\n"
                   for i, s in spec)


def repo_with(history):
    """history: [text of the list, or None to delete it] -> a repository, 1 commit each."""
    d = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_git_")).resolve()
    git(d, "init", "-q")
    (d / "experimental_notes").mkdir()
    (d / "scripts").mkdir()
    shutil.copyfile(SRC, d / "scripts" / "task_list_burndown_2026-09-11.py")
    for n, text in enumerate(history):
        p = d / LIST
        if text is None:
            git(d, "rm", "-q", LIST)
        else:
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(text.encode("utf-8"))
            git(d, "add", LIST)
        day = f"2026-12-{10 + n // 2:02d}T12:{n:02d}:00"
        subprocess.run(["git", "commit", "-q", "-m", f"c{n}", "--allow-empty"], cwd=d, check=True,
                       env={**ENV, "GIT_AUTHOR_DATE": day, "GIT_COMMITTER_DATE": day})
    return d


def burndown(repo):
    b = Q.load_closer(repo / "scripts" / "task_list_burndown_2026-09-11.py", f"qf_bd_{repo.name}")
    assert pathlib.Path(b.REPO) == repo, (b.REPO, repo)
    return b


def old_snapshots(b, repo):
    r = subprocess.run(["git", "log", "--reverse", "--format=%H|%ad",
                        "--date=format:%Y-%m-%d %H:%M", "--", LIST],
                       capture_output=True, text=True, cwd=repo)
    out = []
    for line in r.stdout.strip().splitlines():
        sha, when = line.split("|", 1)
        blob = subprocess.run(["git", "show", f"{sha}:{LIST}"],
                              capture_output=True, text=True, cwd=repo).stdout
        ids = {i.strip(): st for i, st in b.MARK.findall(blob)}
        out.append((when, sha[:7], len(ids),
                    sum(1 for st in ids.values() if st == "DONE"),
                    sum(1 for st in ids.values() if st == "WITHDRAWN")))
    return out


def old_per_day(b, repo, rows):
    seen, done_seen = set(), set()
    disc, clo = collections.Counter(), collections.Counter()
    for when, sha, *_rest in rows:
        blob = subprocess.run(["git", "show", f"{sha}:{LIST}"],
                              capture_output=True, text=True, cwd=repo).stdout
        ids = {i.strip(): st for i, st in b.MARK.findall(blob)}
        day = when[:10]
        for i, st in ids.items():
            if i not in seen:
                seen.add(i); disc[day] += 1
            if st == "DONE" and i not in done_seen:
                done_seen.add(i); clo[day] += 1
    return dict(disc), dict(clo)


bad, made = 0, []
try:
    # ── 1. old == new ────────────────────────────────────────────────────────────────
    h = [entries([("A1", "OPEN"), ("A2", "OPEN"), ("A3", "DONE")])
         + "A line quoting `<!-- task: Z9 | state: DONE | status: COMMITTED -->` in its middle.\n"
         + "<!-- task: A1 | state: DONE | status: COMMITTED -->\n",          # an id twice
         entries([("A1", "DONE"), ("A2", "OPEN"), ("A3", "DONE"), ("A4", "OPEN"), ("A5", "WITHDRAWN")]),
         None,                                                               # the list deleted
         entries([(f"B{n}", "DONE" if n % 3 == 0 else "OPEN") for n in range(1, 31)]),
         entries([(f"B{n}", "DONE" if n % 2 == 0 else "OPEN") for n in range(1, 41)])
         .replace("\n", "\r\n")]                                             # Windows line endings
    r1 = repo_with(h); made.append(r1)
    b = burndown(r1)
    o, n = old_snapshots(b, r1), b.snapshots()
    print(f"burn-down program under test: {SRC.name}")
    print(f"1. snapshots, old against new: {len(o)} commits compared, "
          f"{sum(x != y for x, y in zip(o, n)) + abs(len(o) - len(n))} differ")
    print(f"   rows (when, sha, ids, DONE, WITHDRAWN): {[r[2:] for r in n]}")
    po, pn = old_per_day(b, r1, o), b.per_day(n)
    print(f"   per_day, old against new: equal {po == pn}  {pn}")
    ends = b.snapshots(ends_only=True)
    print(f"   ends_only gives the first populated and the newest: {ends == [n[0], n[-1]]}")
    bad += (o != n) + (po != pn) + (ends != [n[0], n[-1]])

    # ── 2. a commit named by a prefix 2 objects share ───────────────────────────────
    # 700 more commits on a side branch, so that 2 of them share their first 4 characters
    stream = "".join(
        f"commit refs/heads/side\nmark :{i + 1}\ncommitter qf <qf@example.invalid> {1700000000 + i} +0000\n"
        f"data {len(str(i))}\n{i}\n" + (f"from :{i}\n" if i else "") + "\n" for i in range(700))
    subprocess.run(["git", "fast-import", "--quiet"], cwd=r1, env=ENV, input=stream.encode(),
                   check=True, capture_output=True)
    objs = [l.split()[0] for l in git(r1, "rev-list", "--all", "--objects").splitlines()]
    kinds = {o_: git(r1, "cat-file", "-t", o_).strip() for o_ in objs}
    treeish = [o_ for o_ in objs if kinds[o_] in ("commit", "tree")]
    by = collections.defaultdict(list)
    for o_ in treeish:
        by[o_[:4]].append(o_)          # git refuses a name shorter than 4 characters
    shared = next((k for k, v in sorted(by.items()) if len(v) > 1), None)
    if shared is None:
        by = collections.defaultdict(list)
        for o_ in objs:
            by[o_[:4]].append(o_)
        shared = next((k for k, v in sorted(by.items()) if len(v) > 1), None)
    if shared is None:
        print("2. UNTESTED: no 2 objects of this small repository share 4 characters")
    else:
        raw = subprocess.run(["git", "cat-file", "--batch"], cwd=r1, capture_output=True,
                             input=f"{shared}:{LIST}\n".encode()).stdout
        try:
            got = f"returned {b.states_at([shared])}"
        except Exception as exc:                               # noqa: BLE001
            got = f"RAISED {type(exc).__name__}: {exc}"
        oldgot = subprocess.run(["git", "show", f"{shared}:{LIST}"], capture_output=True,
                                text=True, cwd=r1)
        print(f"2. a name 2 objects share ({shared!r}): git answers {raw[:60]!r}; "
              f"new states_at {got}; old `git show` gave {len(oldgot.stdout)} bytes, exit {oldgot.returncode}")

    # ── 3. the sentence, through the morning report's own function ──────────────────
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "qf_mrb", Q.REPO / "scripts" / "morning_report_build_2026-10-12.py")
    mrb = importlib.util.module_from_spec(spec); sys.modules["qf_mrb"] = mrb
    spec.loader.exec_module(mrb)

    def sentence(repo):
        keep, mrb.REPO = mrb.REPO, repo
        try:
            return mrb.list_growth()
        except BaseException as exc:                           # noqa: BLE001
            return f"RAISED {type(exc).__name__}: {exc}"
        finally:
            mrb.REPO = keep

    print(f"3a. the 5-commit history above: {sentence(r1)!r}")
    r2 = repo_with([entries([("A1", "OPEN"), ("A2", "DONE")])]); made.append(r2)
    s2 = sentence(r2)
    print(f"3b. a history of 1 commit (a new clone cut to depth 1): {s2!r}")
    bad += s2.startswith("RAISED")
    first = [(f"C{n}", "OPEN") for n in range(1, 41)]
    last = ([(f"C{n}", "DONE") for n in range(1, 21)] + [(f"C{n}", "WITHDRAWN") for n in range(21, 41)]
            + [(f"C{n}", "WITHDRAWN") for n in range(41, 61)] + [(f"C{n}", "OPEN") for n in range(61, 81)])
    r3 = repo_with([entries(first), entries(last)]); made.append(r3)
    s3 = sentence(r3)
    opens = (sum(s == "OPEN" for _i, s in first), sum(s == "OPEN" for _i, s in last))
    print(f"3c. 40 entries, all open; then 40 more are added, 20 are DONE and he WITHDRAWS 40:")
    print(f"    entries still open: {opens[0]} -> {opens[1]}; the report says: {s3!r}")
    untrue = "It is growing." in s3 and opens[1] < opens[0]
    print(f"    says the list is growing while the open entries fell: {untrue}")
    bad += untrue
finally:
    for d in made:
        shutil.rmtree(d, ignore_errors=True)
Q.guard(before)
if bad:
    print("FALSIFIED")
    raise SystemExit(1)
print("NOT FALSIFIED")
