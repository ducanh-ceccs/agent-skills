"""figure_check.py: modelled against observed on equal axes counts as a map, so 16 of 50 points outside the axes are not named."""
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

DRAW = """x = np.linspace(1, 100, 50)
fig, ax = plt.subplots(); ax.scatter(x, x * 1.5); ax.set(xlim=(0, 100), ylim=(0, 100), aspect='equal', xlabel='%s', ylabel='%s'); fig.savefig('a.png')
"""
d, code, out = check(DRAW % ("observed yield (t/ha)", "modelled yield (t/ha)"))
d, _, a_map = check(DRAW % ("Longitude", "Latitude"))
verdict("LOOK  cut" in out and "LOOK  cut" not in a_map, "the points beyond the axis are named, and a map is still a map", out)
