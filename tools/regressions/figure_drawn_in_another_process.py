"""figure_check.py: a pool of processes draws two figures with values cut off; they are reported, and the status is 0."""
from _take import *  # noqa: F403

import re
def check(script, *names):
    """Status and report for a script that draws; `names` are files that lie there before it runs."""
    d = folder()
    (d / "plot.py").write_text("import io\nimport matplotlib.pyplot as plt, numpy as np\n" + script)
    for n in names:
        (d / n).write_text("an older picture")
    code, out, err = run([PY, str(SKILLS / "scientific-figures/scripts/figure_check.py"), "plot.py", "--png", "seen"], d)
    return d, code, "\n".join(x for x in (out + err).splitlines() if "  gate  " not in x)

d, code, out = check("""from multiprocessing import get_context
def draw(i):
    fig, ax = plt.subplots(); ax.plot(range(10)); ax.set_ylim(0, 3); fig.savefig(f'p{i}.png')
fig, ax = plt.subplots(); ax.plot(range(10)); fig.savefig('a.png')
with get_context('fork').Pool(2) as p: p.map(draw, range(2))
""")
verdict(out.count("LOOK  cut") == 2 and code == 1, "status 1", f"status {code}\n{out}")
