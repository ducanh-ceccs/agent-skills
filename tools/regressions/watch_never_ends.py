"""run-a-batch/SKILL.md: the launcher is gone and jobs are left, so nothing moves, and the watch is silent for ever."""
from _take import *  # noqa: F403

import shutil
d = folder()
shutil.copy(SKILLS / "run-a-batch/templates/batch.sh", d)
(d / "sim.py").write_text("import sys; open(sys.argv[3], 'w').write('ok')")
(d / "jobs.txt").write_text("a\nb\n")
run(["bash", "batch.sh", "try"], d)
(d / "batch.sh").chmod(0o755)
watch = block("run-a-batch/SKILL.md", "watch.alive").replace("sleep 300", "sleep 1").replace("sleep 9", "sleep 1")
code, out, err = run(["timeout", "20", "bash", "-c", watch], d)
verdict(code != 124, "one job waits and none runs: the watch ends and shows it", "still silent after 20 looks")
