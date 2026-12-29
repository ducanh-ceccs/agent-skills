"""batch.sh: made_from asks a program for the inputs, the program breaks off, and the result is `done` with no input watched."""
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

d = batch('cat in > "$2"', "echo batch.sh; python3 inputs_of.py")
(d / "in").write_text("1")
(d / "inputs_of.py").write_text("import a_module_that_is_not_here")
(d / "jobs.txt").write_text("a\n")
sh(d, "start")
settle(d)
(d / "in").write_text("2")
out = sh(d, "status")[1]
verdict("1 done" not in out, "a job whose inputs nobody knows is not done", out)
