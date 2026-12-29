"""batch.sh try: a job that goes into a folder, a batch below a hidden folder, a name with an accent and a program that was compiled: files read and not named, and nothing is said."""
from _take import *  # noqa: F403

import re, time
def batch(job, reads, at_once=2, block=""):
    d = folder()
    t = (SKILLS / "run-a-batch/templates/batch.sh").read_text()
    t = re.sub(r"(?ms)^job\(\) \{.*?^\}", lambda m: f"{block}\njob() {{\n{job}\n}}", t, count=1)
    t = re.sub(r"(?ms)^made_from\(\) \{.*?^\}", lambda m: f"made_from() {{\n{reads}\n}}", t, count=1)
    (d / "batch.sh").write_text(re.sub(r"(?m)^AT_ONCE=4", f"AT_ONCE={at_once}", t, count=1))
    return d
def sh(d, *a):
    code, out, err = run(["bash", "batch.sh", *a], d)
    return code, out + err
def settle(d, seconds=40):
    """Wait until no job is running any more."""
    end = time.time() + seconds
    launcher = Path("/proc") / (d / "launcher.pid").read_text().split()[-1]
    while time.time() < end and (launcher.exists() or re.search(r"running|waiting for a place", sh(d, "status")[1])):
        time.sleep(0.3)
    return sh(d, "status")[1]

def tried(d):
    (d / "jobs.txt").write_text("a\n")
    out = sh(d, "try")[1]
    return out if "1 done" in out else f"did not run: {out}"
READ = "import sys; open(sys.argv[1], 'w').write(open(sys.argv[2]).read())"
missed = []
d = batch('cd model; python3 run.py "../$2" settings.txt', "echo model/run.py")
(d / "model").mkdir()
(d / "model/run.py").write_text(READ)
(d / "model/settings.txt").write_text("3")
if "does not name: " + str((d / "model/settings.txt").resolve()) not in tried(d):
    missed.append("a job that does cd")
d = batch('python3 run.py "$2" donn\u00e9es.txt', "echo run.py")
(d / "run.py").write_text(READ)
(d / "donn\u00e9es.txt").write_text("3")
if "does not name: " not in tried(d):
    missed.append("a name with an accent")
e = d / ".work/batch"
e.mkdir(parents=True)
for f in ("run.py", "donn\u00e9es.txt", "batch.sh"):
    shutil.copy(d / f, e / f)
(e / "batch.sh").write_text((e / "batch.sh").read_text().replace("donn\u00e9es", "data"))
(e / "data.txt").write_text("3")
if "does not name: " not in tried(e):
    missed.append("a batch below a hidden folder")
if shutil.which("gcc"):
    d = batch('./sim "$2"', "echo batch.sh")
    (d / "s.c").write_text('#include <stdio.h>\nint main(int c, char **v) {FILE *f = fopen(v[1], "w"); fputs("7\\n", f); return 0;}\n')
    run(["gcc", "s.c", "-o", "sim"], d)
    if "does not name: " not in tried(d):
        missed.append("the program itself, compiled")
verdict(not missed, "each file that was read and not named is listed", "; ".join(missed))
