"""figure_check.py: two files of one name in two folders are reported under one name, and two panels with the same fault under the name and the numbers of the first."""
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

d, code, out = check("""import os
for d, top in (('north', 3), ('south', 11)):
    os.makedirs(d, exist_ok=True); fig, ax = plt.subplots(); ax.plot(range(10)); ax.set_ylim(0, top); fig.savefig(d + '/a.png')
""")
d, _, two = check("""fig, axs = plt.subplots(1, 2)
for ax, top in zip(axs, (3.1, 3000)): ax.plot(np.linspace(0, top, 10)); ax.set_ylim(0, 3)
fig.savefig('a.png')
""")
verdict("north/a.png: 1" in out and "south/a.png: 0" in out and "panel 2" in two, "says which file, and names both panels", out + "\n" + two)
