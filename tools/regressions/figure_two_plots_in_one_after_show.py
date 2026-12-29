"""figure_check.py: two plots, each with plt.show(), are drawn into one figure, so the second is held against the axis of the first: a fault nobody made."""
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

d, code, out = check("""plt.plot(range(10), np.linspace(0, 1, 10)); plt.ylim(0, 1); plt.show()
plt.plot(range(10), np.linspace(0, 90, 10)); plt.show()
""")
verdict("LOOK  cut" not in out and len(list((d / "seen").glob("*.png"))) == 2, "two figures, both without a remark, and a picture of each", out)
