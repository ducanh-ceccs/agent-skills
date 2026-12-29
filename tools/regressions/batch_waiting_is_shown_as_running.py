"""batch.sh: jobs that wait for a place are shown as running."""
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

d = batch('sleep 6; echo x > "$2"', "echo batch.sh", 6)
(d / "jobs.txt").write_text("".join(f"j{i}\n" for i in range(6)))
sh(d, "places", "2") if "at_once()" in (d / "batch.sh").read_text() else (d / "places").write_text("2\n")
f = d / "batch.sh"                             # a launcher with six hands, as after `places 2` in a batch that was started with six
f.write_text(re.sub(r'-P "\$\([^)]*\)"', "-P 6", f.read_text()))
sh(d, "start")
time.sleep(2)
out = sh(d, "status")[1]
sh(d, "stop")
verdict(len(re.findall(r"(?m)^ +\d+ running", out)) == 2, "two run and four wait", out)
