"""batch.sh: AT_ONCE is set from what `try` showed, as the file says, and `start` still runs the four of before."""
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

d = batch('sleep 3; echo x > "$2"', "echo batch.sh", 4)
(d / "jobs.txt").write_text("".join(f"j{i}\n" for i in range(9)))
sh(d, "try")
f = d / "batch.sh"
f.write_text(f.read_text().replace("AT_ONCE=4", "AT_ONCE=1"))
(d / "out/j0.csv").unlink(missing_ok=True)
sh(d, "start")
time.sleep(2)
now = len(list((d / "out").glob(".*.part"))) or sum(1 for f in (d / "logs").glob("*.log") if "== end" not in f.read_text().split("== start")[-1])
sh(d, "stop")
verdict(now == 1, "one job at once after AT_ONCE=1", f"{now} jobs at once")
