"""batch.sh: the first of two steps in job() fails, the second makes a result from what there is, and the job is done."""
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

d = batch('python3 prepare.py "$1" > "tmp.$1"\nsort "tmp.$1" > "$2"', "echo prepare.py")
(d / "prepare.py").write_text("print('row 1', flush=True)\nraise SystemExit('the file has no column depth')\n")
(d / "jobs.txt").write_text("a\n")
sh(d, "start")
out = settle(d)
verdict("1 failed" in out and not (d / "out/a.csv").exists(), "a job whose first step fails has failed", out)
