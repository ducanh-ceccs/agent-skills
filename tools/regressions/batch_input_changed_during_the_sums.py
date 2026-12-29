"""batch.sh: an input that changes while the sums of the other, large ones are taken at the end of a job is not seen, then or later."""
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

d = batch('cat a_table > "$2"', "echo a_table; echo large")
(d / "a_table").write_text("1\n")
with open(d / "large", "wb") as f:
    f.truncate(1_500_000_000)
(d / "jobs.txt").write_text("a\n")
# a sha256sum that says when it has read the small file for the second time, so that the moment does not hang on the speed of this machine
(d / "bin").mkdir()
(d / "bin/sha256sum").write_text("""#!/bin/bash
/usr/bin/sha256sum "$@"; s=$?
if [[ "$*" == *large* && -s out/.a.part && ! -e changed ]]; then touch changed; sleep 0.1; echo 2 > a_table; fi
exit $s
""")
(d / "bin/sha256sum").chmod(0o755)
run(["bash", "batch.sh", "start"], d, env={"PATH": f"{d / 'bin'}:{os.environ['PATH']}"})
out = settle(d)
(d / "large").unlink() if "1 done" not in out else None
verdict((d / "changed").exists() and "1 done" not in out, "the result was made from the old table and is not done", out)
