"""batch.sh: `places 0`, meant as a pause, takes the limit away: the next start runs every job at once."""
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

d = batch('sleep 3; echo x > "$2"', "echo batch.sh", 2)
(d / "jobs.txt").write_text("".join(f"j{i}\n" for i in range(12)))
said = sh(d, "places", "0")
sh(d, "start")
time.sleep(2)
now = sum(1 for f in (d / "logs").glob("*.log") if "== end" not in f.read_text())
sh(d, "stop")
verdict(now <= 2, "never more than the two at once that were set", f"{now} jobs at once; places 0 said {said}")
