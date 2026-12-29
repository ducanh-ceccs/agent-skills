"""batch.sh try: without strace nobody looks what the job read, and nothing says so."""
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

d = batch('cat secret_input > "$2"', "echo batch.sh")
(d / "secret_input").write_text("1")
(d / "jobs.txt").write_text("a\n")
(d / "bin").mkdir()
for p in os.environ["PATH"].split(":") + ["/usr/bin", "/bin"]:
    for f in Path(p).glob("*") if Path(p).is_dir() else ():
        if f.name != "strace" and not (d / "bin" / f.name).is_symlink():
            (d / "bin" / f.name).symlink_to(f)
code, out, err = run(["bash", "batch.sh", "try"], d, env={"PATH": str(d / "bin")})
verdict("1 done" in out and ("strace" in out + err or "secret_input" in out), "says that the list of inputs was not held against anything", out + err)
