"""figure_check.py: three panels share one colour bar with a pointed end, and two of them are said to hide values about which nothing on the figure says so."""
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

d, code, out = check("""z = np.random.default_rng(1).uniform(0, 2, (3, 9, 9)); fig, axs = plt.subplots(1, 3)
for a, v in zip(axs, z): im = a.imshow(v, vmin=0, vmax=1)
fig.colorbar(im, ax=axs, extend='max', label='mm'); fig.savefig('a.png')
""")
d, other, alone = check("""z = np.random.default_rng(1).uniform(0, 2, (3, 9, 9)); fig, axs = plt.subplots(1, 3)
for a, v in zip(axs, z): im = a.imshow(v, vmin=0, vmax=1)
fig.colorbar(im, ax=axs, label='mm'); fig.savefig('a.png')
""")
verdict("nothing on the figure says so" not in out and "nothing on the figure says so" in alone, "the pointed end speaks for all three, and a bar without one for none", out)
