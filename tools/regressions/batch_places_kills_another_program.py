"""batch.sh: `places` sends its signal to the number in launcher.pid, which after a restart of the machine belongs to another program, and ends that."""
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

d = batch('echo x > "$2"', "echo batch.sh", 2)
(d / "jobs.txt").write_text("a\n")
other = subprocess.Popen(["sleep", "30"])
(d / "launcher.pid").write_text(f"{other.pid}\n")
sh(d, "places", "2")
sh(d, "places", "3")
time.sleep(0.5)
lives = other.poll() is None
other.kill()
verdict(lives, "leaves a program alone that is no launcher of this batch", "the other program was ended")
