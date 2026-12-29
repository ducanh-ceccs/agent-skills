"""figure_check.py: a figure saved by canvas.print_figure or taken from the canvas as pixels is not looked at, status 0, and the first is written although no figure should be."""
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

bad = []
START = "fig, ax = plt.subplots(); ax.plot(range(10)); fig.savefig('a.png')\nfig, ax = plt.subplots(); ax.plot(range(10)); ax.set_ylim(0, 3)\n"
d, code, out = check(START + "fig.canvas.print_figure('b.png')\n", "b.png")
if code != 1:
    bad.append(f"print_figure: status {code}")
if (d / "b.png").read_text(errors="replace") != "an older picture":
    bad.append("b.png was written over")
d, code, out = check(START + "fig.canvas.draw(); plt.imsave('c.png', np.asarray(fig.canvas.buffer_rgba()))\n")
if code != 1:
    bad.append(f"buffer_rgba: status {code}")
verdict(not bad, "the second figure is looked at, whichever way it is saved", "; ".join(bad))
