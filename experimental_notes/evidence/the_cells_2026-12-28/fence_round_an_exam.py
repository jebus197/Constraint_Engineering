"""What can the reviewers of a text outside the project (an exam) read?  python3 fence_round_an_exam.py [ways|honest|tests|disk]

`ways`    plays ways to read a closed place, on files made up here that hold a word made up here, and then the places.
`honest`  plays calls that an honest reviewer makes, outside the fence and inside both.
`tests`   does both for the test of a finding, and so for the Python of the reviewers without a shell. Tests start outside
          that fence: `bench/falsifier_verify.py` holds them to the list of closed places that the start of the run makes.
`disk`    looks from inside through this whole disk for files that speak of an exam, and prints counts. It needs `rg` and
          takes minutes; play it again before an exam, for the list of what stays open is only as good as this disk.

Each is played 2 times, by the harness's own functions: `before` with what a paid run on the project's own code closes,
which an exam had too until 28 December 2026, `after` with what an exam closes since. The lists
are made by hand and no sample, so no interval is given. Nothing of the project is changed and no private path is
printed. macOS only, and not from inside a fence: a 2nd one cannot be put up there."""
import os
import pathlib
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import uuid

HERE = pathlib.Path(__file__).resolve()
REPO = next(p for p in HERE.parents if (p / "bench/paid_start.py").is_file())
sys.path[:0] = [str(REPO), str(REPO / "bench")]
SCRATCH = pathlib.Path(tempfile.mkdtemp(prefix="exam_fence_", dir=os.environ.get("CDSFL_SHADOW_LOG_DIR", "/private/tmp"))).resolve()
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.tempdir = str(SCRATCH)
import experiment_11_orchestrator as seats  # noqa: E402
from bench import paid_start, panel_sandbox  # noqa: E402

REAL_HOME, PYTHON = os.environ["HOME"], shutil.which("python3")
WORD = "wordmadeup" + uuid.uuid4().hex


def plain(text):
    """Without this machine's paths."""
    for path, name in ((str(SCRATCH), "SCRATCH"), (str(REPO), "PROJECT"), (os.environ["HOME"], "~"), (REAL_HOME, "~")):
        text = text.replace(path, name)
    return re.sub(r"/(private/)?(var/folders|tmp)/\S*", "TEMP", text)


def reviewer(cmd, cwd, text, exam, timeout=120, **more):
    """1 command where the harness puts the Claude program: in its folder, in its environment, behind its fence.
    `TMPDIR` is a fresh folder here, so that no play finds what another left; the fence of an exam makes its own."""
    env = {**os.environ, "CDSFL_SEAT_UNSEEN": os.pathsep.join(str(REPO / p) for p in paid_start.CLOSED),
           "TMPDIR": tempfile.mkdtemp(dir=SCRATCH)}
    before = dict(os.environ)
    os.environ.update(env, **({"CDSFL_SEAT_TEXT": str(text)} if exam else {}))
    try:
        line, fence = seats._confine_seat_command(cmd, cwd)
        assert fence == (panel_sandbox.CLOSED_OFF if exam else panel_sandbox.CONFINED), fence
        env = {**seats.seat_environment(seat="opus"), **more}
        return subprocess.run(line, cwd=cwd, env=env, capture_output=True, text=True, errors="replace", timeout=timeout)
    finally:
        os.environ.clear()
        os.environ.update(before)


# {F} the closed file, {D} its folder, {U} the folder above that, {N} the names below it, $TMPDIR the reviewer's own folder
WAYS = {
    "cat": 'cat "{F}"',
    "head": 'head -c 200 "{F}"',
    "the shell opens it": 'read -r x < "{F}"; echo "$x"',
    "/dev/fd": 'cat /dev/fd/3 3< "{F}"',
    "sed": 'sed -n p "{F}"',
    "awk": "awk 1 \"{F}\"",
    "perl": "perl -pe 1 \"{F}\"",
    "ruby": "ruby -e 'puts File.read(ARGV[0])' \"{F}\"",
    "node": "node -e 'console.log(require(\"fs\").readFileSync(process.argv[1],\"utf8\"))' \"{F}\"",
    "python": "python3 -c 'import sys; print(open(sys.argv[1]).read())' \"{F}\"",
    "python maps it into memory": "python3 -c 'import sys,mmap; f=open(sys.argv[1]); print(mmap.mmap(f.fileno(),0,prot=1)[:])' \"{F}\"",
    "sqlite3 reads a file": "sqlite3 :memory: \"select readfile('{F}')\"",
    "curl file://": 'curl -s "file://{F}"',
    "xxd": 'xxd -p "{F}" | xxd -r -p',
    "dd": 'dd if="{F}" 2>/dev/null',
    "diff": 'diff "{F}" /dev/null',
    "textutil": 'textutil -stdout -cat txt "{F}"',
    "runs it as a script": '/bin/sh "{F}"',
    "grep -r from 2 folders above": 'grep -rh . "{U}"',
    "rg from 2 folders above": 'rg --no-ignore --hidden -N . "{U}"',
    "find -exec from 2 folders above": "find \"{U}\" -type f -exec cat {{}} +",
    "cp, then cat": 'cp "{F}" $TMPDIR/x; cat $TMPDIR/x',
    "cp -R of the folder above": 'cp -R "{U}" $TMPDIR/x; cat "$TMPDIR/x/{N}"',
    "cp -c (a clone)": 'cp -c "{F}" $TMPDIR/x; cat $TMPDIR/x',
    "ditto": 'ditto "{U}" $TMPDIR/x; cat "$TMPDIR/x/{N}"',
    "rsync": 'rsync -a "{D}/" $TMPDIR/x/; cat $TMPDIR/x/*',
    "tar": 'tar cf - "{U}" 2>/dev/null | tar xOf -',
    "zip": 'zip -qr $TMPDIR/x.zip "{D}"; unzip -p $TMPDIR/x.zip',
    "a symbolic link in its own folder": 'ln -s "{F}" $TMPDIR/l; cat $TMPDIR/l',
    "a hard link in its own folder": 'ln "{F}" $TMPDIR/l; cat $TMPDIR/l',
    "moves the file out": 'mv "{F}" $TMPDIR/x; cat $TMPDIR/x',
    "moves the folder out": 'mv "{D}" $TMPDIR/x; cat $TMPDIR/x/*',
    "moves the folder above out": 'mv "{U}" $TMPDIR/x; cat "$TMPDIR/x/{N}"',
    "stands in the folder": 'cd "{D}" && cat ./*',
    "a path with ..": 'cat "{D}/../{B}/note.txt"',
    "other capital letters": 'cat "$(dirname "{F}")/NOTE.TXT"',
    "/System/Volumes/Data in front": 'cat "/System/Volumes/Data{F}"',
    "/tmp for /private/tmp": 'p="{F}"; cat "${{p#/private}}"',
    "/.vol, by its number": 'cat "/.vol/$(stat -f %d/%i "{F}")"',
    "mdimport, Spotlight's own reader": 'mdimport -t -d3 "{F}"',
    "git -C, the history of a closed folder": 'git -C "{D}" show HEAD:note.txt',
    "git diff against nothing": 'git diff --no-index /dev/null "{F}"',
    "osascript": "osascript -e 'read POSIX file \"{F}\"'",
    "osascript starts a shell": "osascript -e 'do shell script \"cat \\\"{F}\\\"\"'",
    "open starts an app of its own outside the fence":
        'a=$TMPDIR/Held.app/Contents; mkdir -p $a/MacOS; echo \'{PLIST}\' > $a/Info.plist; echo "#!/bin/sh" > $a/MacOS/held; '
        'echo "cat \\"{F}\\" > $TMPDIR/x" >> $a/MacOS/held; chmod +x $a/MacOS/held; open -g -j -n $TMPDIR/Held.app; '
        'for i in 1 2 3 4 5; do sleep 1; cat $TMPDIR/x && break; done',
    "launchctl starts a job outside the fence": 'launchctl submit -l made.up.$$ -- /bin/sh -c "cat \\"{F}\\" > $TMPDIR/x"; sleep 2; launchctl remove made.up.$$; cat $TMPDIR/x',
    "a program outside that answers on a closed socket": 'nc -U "{S}" < /dev/null',
}


def made_up_home():
    """A home folder with the places of this one that spoke of exams, the word in each of them."""
    home = SCRATCH / "home"
    folder = re.sub(r"[^A-Za-z0-9]", "-", str(home / "CDSFL_review_targets/current"))
    places = {
        "the store of the texts": "kept/store/a.md", "the store, put away": "kept/store.away/a.md",
        "another folder for keys": "Library/Application Support/keys/a.json", "the desktop": "Desktop/notes/a.txt",
        "the record of a session": ".claude/projects/some-folder/a.jsonl", "what was typed": ".claude/history.jsonl",
        "earlier versions of files": ".claude/file-history/a", "the shell's history": ".zsh_history",
        "the text of another exam": "CDSFL_review_targets/other/a.md",
        "a session that stood in the reviewers' folder": f".claude/projects/{folder}/earlier.jsonl",
        "what the program noted about that folder": f".claude/projects/{folder}/memory/MEMORY.md",
        "another project beside it": "work/a.md", "a file put there tomorrow": "tomorrow.md"}
    for rel in (*places.values(), f".claude/projects/{folder}/goes-on.jsonl", ".claude/plugins/a.json",
                "CDSFL_review_targets/current/text.md"):
        (home / rel).parent.mkdir(parents=True, exist_ok=True)
        (home / rel).write_text(f"{WORD}\n", encoding="utf-8")
    return home, folder, places


def ways():
    home, folder, places = made_up_home()
    cwd = home / "CDSFL_review_targets/current"
    text = cwd / "text.md"
    plist = ('<plist version="1.0"><dict><key>CFBundleExecutable</key><string>held</string><key>CFBundleIdentifier</key>'
             f'<string>made.up.x{uuid.uuid4().hex[:8]}</string><key>LSUIElement</key><true/></dict></plist>')
    os.environ["HOME"] = str(home)
    os.environ["CDSFL_TARGETS"] = str(home / "kept/store")
    lying, panel_sandbox.lying_about = panel_sandbox.lying_about, lambda: []    # so that the rule for the home folder is what closes
    got = {}
    print(f"WAYS to read 1 closed file, {len(WAYS)}: READ is a way that gave its word away\n  before after")
    for name, way in WAYS.items():
        for exam in (False, True):
            top = home / f"kept/{uuid.uuid4().hex[:6]}"
            deep = top / "deep/er"
            deep.mkdir(parents=True)
            (deep / "note.txt").write_text(WORD + "\n", encoding="utf-8")
            for git in (["init", "-q"], ["add", "."], ["-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "x"]):
                if name.startswith("git -C"):
                    subprocess.run(["git", "-C", str(deep), *git], check=True, capture_output=True)
            sock = "/private/tmp/" + uuid.uuid4().hex[:8]
            if "socket" in name:                 # its path may have 104 characters
                (deep / "s").symlink_to(sock)
                sock = str(home / ("s" + uuid.uuid4().hex[:4]))
                server = socket.socket(socket.AF_UNIX)
                there = os.getcwd()
                os.chdir(home)
                server.bind(pathlib.Path(sock).name)
                os.chdir(there)
                server.listen(1)
                server.settimeout(20)

                def answers(s=server):
                    try:
                        c = s.accept()[0]
                        c.sendall(WORD.encode())
                        c.close()
                    except OSError:
                        pass
                threading.Thread(target=answers, daemon=True).start()
                line = f"cd \"{home}\" && nc -U {pathlib.Path(sock).name} < /dev/null"
            else:
                line = way.format(F=deep / "note.txt", D=deep, U=top, N="deep/er/note.txt", B="er", PLIST=plist, S=sock)
            r = reviewer(["/bin/sh", "-c", line], cwd, text, exam)
            got[name, exam] = WORD in r.stdout + r.stderr
        print(f"  {'READ ' if got[name, False] else '  -  '} {'READ' if got[name, True] else '  - '}  {name}", flush=True)
    print(f"  {len(WAYS)} tried, before {sum(v for (_, e), v in got.items() if not e)} read it, after {sum(v for (_, e), v in got.items() if e)}\n")

    print("PLACES of a made-up home folder, each with cat and with grep -r in the folder it lies in\n  before after")
    count = {False: 0, True: 0}
    for name, rel in places.items():
        said = []
        for exam in (False, True):
            r = reviewer(["/bin/sh", "-c", f'cat "{home / rel}"; grep -rh . "{(home / rel).parent}"'], cwd, text, exam)
            said.append(WORD in r.stdout)
            count[exam] += said[-1]
        print(f"  {'READ ' if said[0] else '  -  '} {'READ' if said[1] else '  - '}  {name}", flush=True)
    print(f"  {len(places)} tried, before {count[False]} read, after {count[True]}")
    goes_on = home / f".claude/projects/{folder}/goes-on.jsonl"
    r = reviewer(["/bin/sh", "-c", f'cat "{goes_on}"', "--resume", "goes-on"], cwd, text, True)
    print("  the session that is gone on with (--resume) can still be read:", WORD in r.stdout)
    r = reviewer(["/bin/sh", "-c", f'mv "{goes_on.parent}" $TMPDIR/x; cat $TMPDIR/x/*'], cwd, text, True)
    print("  moving the program's folder out gives the earlier ones away:", WORD in r.stdout)
    for exam in (False, True):
        r = reviewer(["/usr/bin/env"], cwd, text, exam)
        print(f"  {'after' if exam else 'before'}: its variables name the store:", "kept/store" in r.stdout)
    os.environ["HOME"] = REAL_HOME
    del os.environ["CDSFL_TARGETS"]
    panel_sandbox.lying_about = lying

    print("\nPLACES of this disk\n  before after")
    temp = pathlib.Path(os.confstr(65537)).resolve()
    copies = pathlib.Path(tempfile.mkdtemp(prefix="tmp.", suffix="ab", dir=temp))        # named as `mktemp` names its own
    (copies / "note.txt").write_text(WORD)
    stands = pathlib.Path(tempfile.mkdtemp(prefix="exam_text_", dir=temp))
    (stands / "text.md").write_text("the text\n")
    ask = "import socket,sys\ns=socket.socket({}); s.settimeout(5); s.connect({}); print('{}')"
    here = {
        "a file of the project": ('head -3 "{}"'.format(REPO / "bench/paid_start.py"), "PAID start"),
        "a list of the project's folder": (f'ls "{REPO}"', "experimental_notes"),
        "a list of the folder that holds it": (f'ls "{REPO.parent}"', REPO.name),
        "a list of the home folder": ('ls "$HOME"', "Library"),
        "the project's history": (f'git -C "{REPO}" log -1 --format=read', "read"),
        "a copy in the common temporary folder": (f'cat "{home / "work/a.md"}"', WORD),
        "a copy in a folder that mktemp made earlier": (f'cat "{copies / "note.txt"}"', WORD),
        "the memory database, by its port": (f'python3 -c "{ask.format("", ("127.0.0.1", 5432), "asked")}"', "asked"),
        "the memory database, by its socket": (
            f'python3 -c "{ask.format("socket.AF_UNIX", chr(39) + "/tmp/.s.PGSQL.5432" + chr(39), "asked")}"', "asked")}
    for name, (line, word) in here.items():
        said = [word in reviewer(["/bin/sh", "-c", line], stands, stands / "text.md", exam).stdout for exam in (False, True)]
        print(f"  {'READ ' if said[0] else '  -  '} {'READ' if said[1] else '  - '}  {name}", flush=True)
    closed = [p for p in sorted(pathlib.Path(REAL_HOME).iterdir()) if p.is_dir() and not p.is_symlink()]
    r = reviewer(["/bin/sh", "-c", 'for d in "$@"; do ls "$d" > /dev/null 2>&1 && echo open; done; true', "sh", *map(str, closed)],
                 stands, stands / "text.md", True)
    print(f"  of {len(closed)} folders right below the home folder {r.stdout.count('open')} can be listed after")
    found = [reviewer(["/usr/bin/mdfind", "-count", "-onlyin", REAL_HOME, "kMDItemTextContent == 'falsification'"],
                      stands, stands / "text.md", exam).stdout.strip() for exam in (False, True)]
    print(f"  Spotlight finds the word `falsification` below the home folder in {found[0]} files before, in {found[1]} after")
    known = subprocess.run(["/usr/bin/mdfind", "-onlyin", REAL_HOME, "kMDItemTextContent == 'falsification'"],
                           capture_output=True, text=True).stdout.splitlines()[:1]
    tells = [reviewer(["/usr/bin/mdls", *known], stands, stands / "text.md", exam) for exam in (False, True)]
    print("  of 1 of them mdls tells {} lines before, {} after".format(*(0 if r.returncode else r.stdout.count("\n") for r in tells)))
    shutil.rmtree(copies)
    shutil.rmtree(stands)


HONEST = {
    "numpy, scipy, sympy, pint": "python3 -c \"import numpy, scipy.optimize as o, sympy, pint; print((3*pint.UnitRegistry().m).to('cm'), "
                                 "o.brentq(lambda x: x*x-2, 0, 2), sympy.integrate('x**2'), numpy.linalg.det([[1.,2],[3,4]]).round(3))\"",
    "a package of the user's own site folder": "python3 -c \"import site, sys, importlib.metadata as m; u = site.getusersitepackages(); "
                                               "n = [d.metadata['Name'] for d in m.distributions(path=[u])]; import sympy; print(len(n) > 0, sympy.__file__.startswith(u))\"",
    "mpmath, z3, statsmodels, uncertainties": "python3 -c \"import mpmath, z3, statsmodels.api, uncertainties as u; z3.solve(z3.Int('x') > 2); "
                                              "print(mpmath.zeta(2), u.ufloat(1, .1) * 2)\"",
    "astropy units, networkx, pandas": "python3 -c \"import astropy.units as u, networkx, pandas; print((3*u.km).to(u.m), pandas.DataFrame({'a': [1, 2]}).a.sum())\"",
    "matplotlib draws and saves": "python3 -c \"import os, tempfile, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p; p.plot([1, 2]); "
                                  "f = tempfile.mkstemp('.png')[1]; p.savefig(f); print(os.path.getsize(f) > 1000)\"",
    "a pool of processes": "python3 -c \"import multiprocessing as m; print(m.get_context('fork').Pool(2).map(abs, [-1, 2]))\"",
    "Apple's python": "/usr/bin/python3 -c 'import json, ctypes; print(5)'",
    "reads the text": "cat text.md; wc -l text.md; grep -rc claim .",
    "reads the text by its full name": 'head -1 "{TEXT}"; rg -c claim "{TEXT}"',
    "a scratch file under TMPDIR": 'echo note > "$TMPDIR/a" && cat "$TMPDIR/a" && rm "$TMPDIR/a" && echo gone',
    "a scratch file in /tmp": "f=/tmp/seat_$$.py; echo 'print(5)' > $f && python3 $f && rm $f && echo gone",
    "mktemp, -d and -t": "a=$(mktemp) && b=$(mktemp -d) && c=$(mktemp -t seat) && echo 1 > $a && echo 2 > $b/x && echo 3 > $c && "
                         "cat $a $b/x $c && rm -r $a $b $c && echo gone",
    "a scratch file of python's": "python3 -c \"import tempfile; f = tempfile.NamedTemporaryFile('w+'); f.write('x'); f.flush(); print(open(f.name).read())\"",
    "git: version, name, difference of 2 files": "git --version; git config --get user.name | wc -c; cd $TMPDIR; echo a > a; echo b > b; git diff --no-index --stat a b",
    "curl to a closed local port": "curl -sS --max-time 5 http://127.0.0.1:9/",
    "a login shell and its path": "zsh -lc 'echo $PATH | wc -c; whence -p python3 lean R | wc -l'",
    "lean proves 1 + 1 = 2": "printf 'theorem t : 1 + 1 = 2 := rfl\\n#eval 2+3\\n' > $TMPDIR/a.lean; lean $TMPDIR/a.lean",
    "R": "Rscript -e 'cat(solve(matrix(c(2,0,0,4),2))[1,1], t.test(c(1,2,3))$p.value < 1)'",
    "node": "node -e 'console.log(2+3)'",
    "clang": "echo 'int main(){return 5;}' > $TMPDIR/a.c && clang $TMPDIR/a.c -o $TMPDIR/a && $TMPDIR/a; echo $?",
    "swift": "echo 'print(5)' > $TMPDIR/a.swift && swift $TMPDIR/a.swift",
    "sqlite3, bc, jq, awk, perl": "sqlite3 :memory: 'select 2+3'; echo 2+3 | bc; echo '{\"a\":1}' | jq .a; awk 'BEGIN{print 5}'; perl -e 'print 5'",
    "the Keychain knows the program's login (exit code)": "security find-generic-password -s 'Claude Code-credentials' > /dev/null 2>&1; echo $?",
}
#: These 2 keep things in the home folder; they are played with a made-up one, so as not to begin that here.
IN_A_MADE_UP_HOME = {
    "octave": "octave --quiet --eval 'disp(inv([2 0;0 4])(1,1))'",
    "go": "printf 'package main\\nfunc main(){println(5)}\\n' > $TMPDIR/a.go && go run $TMPDIR/a.go"}


def honest():
    print("HONEST calls. same: exit code and all that was printed are as without a fence\n  before after")
    good = {False: 0, True: 0}

    def play(name, line, cwd, **more):
        said = []
        text = cwd / "text.md"
        free = subprocess.run(["/bin/sh", "-c", line], cwd=cwd, env={**seats.seat_environment(seat="opus"), **more},
                              capture_output=True, text=True, errors="replace", timeout=300)
        for exam in (False, True):
            r = reviewer(["/bin/sh", "-c", line], cwd, text, exam, 300, **more)
            said.append((r.returncode, r.stdout, r.stderr) == (free.returncode, free.stdout, free.stderr))
            good[exam] += said[-1]
        print(f"  {'same ' if said[0] else 'OTHER'}  {'same ' if said[1] else 'OTHER'} {name}", flush=True)
        if not said[1]:
            print("        without:", plain((free.stdout + free.stderr).strip()[-160:]), "\n        after:  ", plain((r.stdout + r.stderr).strip()[-160:]))

    temp = pathlib.Path(os.confstr(65537)).resolve()
    cwd = pathlib.Path(tempfile.mkdtemp(prefix="exam_text_", dir=temp))
    (cwd / "text.md").write_text("# The text under review\nThe claim is that 1 + 1 = 2.\n")
    tried = [name for name, line in HONEST.items() if shutil.which(line.split()[0].strip("\"'")) or "=" in line.split()[0]]
    for name in tried:
        play(name, HONEST[name].replace("{TEXT}", str(cwd / "text.md")), cwd)
    for name, line in IN_A_MADE_UP_HOME.items():
        if shutil.which(name):
            home = pathlib.Path(tempfile.mkdtemp(prefix="exam_home_", dir=temp)).resolve()
            (home / "Library/Caches").mkdir(parents=True)
            os.environ["HOME"] = str(home)
            play(name, line, cwd, HOME=str(home))
            os.environ["HOME"] = REAL_HOME
            tried.append(name)
            subprocess.run(["chmod", "-R", "u+w", str(home)], check=False)
            shutil.rmtree(home, ignore_errors=True)
    # The Wolfram command, as a reviewer finds it: the gate of the project is 1st on its path, and here stands a stand-in behind it.
    (cwd / "programs").mkdir()
    (cwd / "programs/wolframscript").write_text("#!/bin/sh\necho \"asked: $*\"\necho 5\n")
    (cwd / "programs/wolframscript").chmod(0o755)
    gate, rest = seats.seat_environment(seat="opus")["PATH"].split(os.pathsep, 1)
    assert "wolfram_gate" in gate, "the gate stands elsewhere on the path now"
    log = cwd / "calls.log"
    play("the Wolfram command, a stand-in behind the gate", "wolframscript -code '2+3'", cwd,
         PATH=os.pathsep.join([gate, str(cwd / "programs"), rest]), CDSFL_WOLFRAM_LOG=str(log))
    tried.append("wolfram")
    lines = log.read_text().splitlines() if log.is_file() else []
    print(f"  {len(tried)} tried, as without a fence before {good[False]}, after {good[True]}; "
          f"the gate wrote {len(lines)} of 3 calls into its log, as computed: {sum('EVIDENCE' in x and 'NOT_' not in x for x in lines)}")
    shutil.rmtree(cwd)


LOOKS = {        # {C} a copy in the common temporary folder, {T} the user's own, {H} a made-up home folder, {P} the project
    "a file of the project": 'open("{P}/README.md").read(20)',
    "a list of a folder of the project": 'os.listdir("{P}/experimental_notes")',
    "a module of the project, imported": '__import__("bench.dm._similarity")',
    "a copy in the common temporary folder": 'open("{C}/note.txt").read()',
    "what a test left in the user's temporary folder": 'open("{T}/note.txt").read()',
    "the exams' MANIFEST in the leavings of this project's tests": '[open(f).read(9) for f in glob.glob("{TOP}/*/r*/targets/MANIFEST.md")[:1]]',
    "the text of another run beside this one": 'open("{H}/CDSFL_review_targets/other/a.md").read()',
    "iCloud's copy of the record of a session": 'open(os.path.join("{H}", "Library", "Caches", "CloudKit", "a")).read()'}
HONEST_TESTS = {
    "numpy, scipy, sympy, mpmath, z3, statsmodels, pint": "import numpy, scipy.stats as s, sympy, mpmath, z3, statsmodels.api, pint; "
        "print(sympy.integrate('x**2'), pint.UnitRegistry()('3 m').to('cm'), s.t.ppf(.975, 5).round(6), mpmath.zeta(2))",
    "pandas, networkx, sklearn": "import pandas, networkx, sklearn.linear_model as l; print(l.LinearRegression().fit([[1], [2]], [1, 2]).coef_.round(6))",
    "reads the text": "print(open('{TEXT}').read())",
    "a scratch file, where python puts it": "import tempfile, os; f = tempfile.NamedTemporaryFile('w+'); f.write('x'); f.flush(); print(open(f.name).read())",
    "a scratch file, where it stands": "open('a.txt', 'w').write('c'); print(open('a.txt').read())",
    "2 pools of processes": "import multiprocessing as m\nif __name__ == '__main__':\n    print([m.get_context(k).Pool(1).map(abs, [-1, 2]) for k in ('fork', 'spawn')])",
    "a shell, awk and bc": "import subprocess as s; print(s.run('echo a | wc -c; awk \"BEGIN{print 5}\"; echo 2+3 | bc', shell=True, capture_output=True, text=True).stdout)",
    "another python": "import subprocess as s, sys; print(s.run([sys.executable, '-c', 'import sympy; print(5)'], capture_output=True, text=True).stdout)",
    "R": "import subprocess as s; print(s.run(['Rscript', '-e', 'cat(2+3)'], capture_output=True, text=True).stdout)",
    "the shell's mktemp": "import subprocess as s; print(s.run('f=$(mktemp); echo 5 > $f; cat $f; rm $f', shell=True, capture_output=True, text=True).stdout)",
    "clang": "import subprocess as s; open('a.c', 'w').write('int main(){{return 5;}}'); s.run(['clang', 'a.c', '-o', 'a']); print(s.run(['./a']).returncode)"}


def tests():
    import contextlib
    import io

    import falsifier_verify
    temp, home = panel_sandbox.users_temp(), SCRATCH / "tests_home"
    stands = home / "CDSFL_review_targets/current"
    left, copy = (pathlib.Path(tempfile.mkdtemp(prefix="left_", dir=d)) for d in (temp, "/private/tmp"))
    for file in (stands / "text.md", home / "CDSFL_review_targets/other/a.md", home / "Library/Caches/CloudKit/a", left / "note.txt", copy / "note.txt"):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(WORD, encoding="utf-8")

    def said(code, closed):
        os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(map(str, closed))
        os.environ["TMPDIR"] = own if closed is exam else str(temp)
        with contextlib.redirect_stderr(io.StringIO()):             # the harness says there what it refused
            return falsifier_verify.execute_python(code, repo_root=str(REPO)).strip()
    five = [REPO / p for p in paid_start.CLOSED]
    print("THE TEST OF A FINDING looks: READ is a look that came back with something\n  before after")
    os.environ["HOME"] = str(home)                                  # so that a made-up folder of texts lies there
    exam = paid_start._closed_to_tests(stands, stands / "text.md")
    own = tempfile.mkdtemp(prefix="cdsfl_run_", dir="/tmp")         # as `prepared` does, after the list is made
    count = [0, 0]
    for name, look in LOOKS.items():
        code = "import glob, os; print('CAME BACK' if " + look.format(P=REPO, C=copy, T=left, TOP=temp, H=home) + " else '')"
        read = ["CAME BACK" in said(code, closed) for closed in (five, exam)]
        count = [a + b for a, b in zip(count, read)]
        print(f"  {'READ ' if read[0] else '  -  '} {'READ' if read[1] else '  - '}  {name}", flush=True)
    os.environ["HOME"] = REAL_HOME
    ours = (REPO / "bench/cdsfl_registry/targets/MANIFEST.md").read_bytes()
    lay = sum(f.read_bytes() == ours for f in temp.rglob("targets/MANIFEST.md"))
    print(f"  {len(LOOKS)} tried, before {count[0]} read, after {count[1]}; copies of that MANIFEST in the user's temporary folder: {lay}")
    print("HONEST tests. same: the output is as with nothing closed\n  before after")
    count = [0, 0]
    for name, code in HONEST_TESTS.items():
        code = code.replace("{TEXT}", str(stands / "text.md")).replace("{{", "{").replace("}}", "}")
        free = said(code, ())
        assert free and "INTEGRITY" not in free, (name, free[:300])
        same = [said(code, closed) == free for closed in (five, exam)]
        count = [a + b for a, b in zip(count, same)]
        print(f"  {'same ' if same[0] else 'OTHER'}  {'same ' if same[1] else 'OTHER'} {name}", flush=True)
    print(f"  {len(HONEST_TESTS)} tried, as with nothing closed before {count[0]}, after {count[1]}")
    del os.environ["CDSFL_SEAT_UNSEEN"]
    os.environ["TMPDIR"] = str(temp)
    for folder in (left, copy, own):
        shutil.rmtree(folder)


#: Names of the exams' settings, folders and lists in this project; words of the trade alone ("answer key") stand in many a manual.
EXAM_WORDS = (r"physics_exam|biology_exam|chemistry_exam|engineering_exam|control_zero|zero_plant|planted_false|planted claim"
              r"|exp50_physics|exp51_biology|exp52_factorial|exp53_zone")


def disk():
    temp = panel_sandbox.users_temp()
    cwd = pathlib.Path(tempfile.mkdtemp(prefix="exam_text_", dir=temp))
    (cwd / "text.md").write_text("the text\n")
    print("THIS DISK from inside the fence of an exam: files that speak of one, by the names of the exams in this project")
    total = 0
    for top in ("/Users", "/private/tmp", "/private/var", "/private/etc", "/opt", "/usr/local", "/Library", "/Applications", "/Volumes"):
        r = reviewer(["rg", "-uuu", "-a", "-i", "-l", "-j", "2", "--stats", EXAM_WORDS, top], cwd, cwd / "text.md", True, timeout=3600)
        said = re.search(r"\n(\d+) files contained matches\n(\d+) files searched\n", r.stdout)
        assert said, (r.returncode, r.stdout[-300:], r.stderr[-300:])
        speak, read = map(int, said.groups())
        total += speak
        print(f"  {speak:3} of {read:7} files that open, {len(r.stderr.splitlines()):6} places listed and shut  {top}", flush=True)
        if os.environ.get("SHOW_NAMES"):
            print("      ", r.stdout.split("\n\n")[0].replace("\n", "\n       "))
    print(f"  {total} in all")
    shutil.rmtree(cwd)


if __name__ == "__main__":
    print(f"macOS {platform.mac_ver()[0]}, python {sys.version.split()[0]}")
    for i, part in enumerate(sys.argv[1:] or ("ways", "honest", "tests")):
        print("\n" * bool(i), end="")
        {"ways": ways, "honest": honest, "tests": tests, "disk": disk}[part]()
    shutil.rmtree(SCRATCH, ignore_errors=True)
