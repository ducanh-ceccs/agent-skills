"""figure_check.py: filled contours whose levels end at 20 leave everything up to 38 unpainted, and there is no remark."""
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

d, code, out = check("""z = np.add.outer(np.arange(20.), np.arange(20.)); fig, ax = plt.subplots()
c = ax.contourf(z, levels=np.linspace(0, 20, 11)); fig.colorbar(c); fig.savefig('a.png')
""")
d, _, whole = check("""z = np.add.outer(np.arange(20.), np.arange(20.)); fig, ax = plt.subplots()
c = ax.contourf(z, levels=np.linspace(0, 20, 11), extend='max'); fig.colorbar(c); fig.savefig('a.png')
""")
verdict("LOOK  colour" in out and "38" in out and "LOOK  colour" not in whole, "says that the levels end below the data", out)
