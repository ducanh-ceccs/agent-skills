"""figure_check.py: a script that saves into a file it opened itself, or into a buffer, gets nothing: an older picture is left with 0 bytes, status 0."""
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

d, code, out = check("fig, ax = plt.subplots(); ax.plot(range(10))\nwith open('a.png', 'wb') as f:\n    fig.savefig(f)\n", "a.png")
size = (d / "a.png").stat().st_size
d, second, out = check("""from PIL import Image
fig, ax = plt.subplots(); ax.plot(range(10)); b = io.BytesIO(); fig.savefig(b); Image.open(b).size
fig, ax = plt.subplots(); ax.plot(range(10)); ax.set_ylim(0, 3); fig.savefig('later.png')
""")
verdict(size > 0 and second == 1 and "later.png" in out, "the file is whole, and a script that goes on with its buffer comes to its end", f"a.png has {size} bytes; status {second}\n{out}")
