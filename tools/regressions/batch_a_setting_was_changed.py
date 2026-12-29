"""batch.sh: a setting that stands as a variable in the block is changed, and the results made with the old one stay `done`."""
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

d = batch('python3 sim.py "$2" "$DAYS"', "echo sim.py", block="export DAYS=10")
(d / "sim.py").write_text("import sys; open(sys.argv[1], 'w').write(f'days {sys.argv[2]}')")
(d / "jobs.txt").write_text("a\n")
sh(d, "start")
first = settle(d)
f = d / "batch.sh"
f.write_text(f.read_text().replace("DAYS=10", "DAYS=20"))
between = sh(d, "status")[1]
sh(d, "start")
settle(d)
got = (d / "out/a.csv").read_text()
verdict("1 done" in first and "old" in between and got == "days 20", "says that the result is old, and makes it again with 20 days", between + got)
