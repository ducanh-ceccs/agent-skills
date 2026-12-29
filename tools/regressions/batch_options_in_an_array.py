"""batch.sh: options kept in an array of the block do not reach the jobs, which then run with the defaults."""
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

d = batch('python3 sim.py "$2" "${OPTIONS[@]}"', "echo sim.py", block="OPTIONS=(--days 20)")
(d / "sim.py").write_text("import sys; open(sys.argv[1], 'w').write('days ' + (sys.argv[3] if len(sys.argv) > 3 else '5, the default'))")
(d / "jobs.txt").write_text("a\n")
said = sh(d, "start")
time.sleep(2)
f = d / "out/a.csv"
got = f.read_text() if f.exists() else ""
verdict(got == "days 20" or (not got and "array" in said[1]), "runs with 20 days, or refuses and says why", got or said)
