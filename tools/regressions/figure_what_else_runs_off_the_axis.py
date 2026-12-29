"""figure_check.py: error bars, a band, a step histogram and a line of two points run far off the axis, and a bar of 0 has no place on a log axis: no remark."""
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

CASES = {"error bar": "ax.errorbar(range(5), range(5), yerr=[1, 1, 1, 1, 30], fmt='o'); ax.set_ylim(-2, 6)", "band": "ax.fill_between(np.arange(20), 0, np.arange(20) * 5.); ax.set_ylim(0, 40)",
         "step histogram": "ax.hist(np.random.default_rng(1).normal(size=1000), histtype='step'); ax.set_ylim(0, 50)",
         "line of two points": "ax.plot([0, 1], [1, 2], label='a'); ax.plot([0, 1], [1, 50], label='b'); ax.set_ylim(0, 3)", "bar of 0 on a log axis": "ax.bar(range(4), [0, 1, 10, 100]); ax.set_yscale('log')"}
missed = []
for what, draw in CASES.items():
    d, code, out = check(f"fig, ax = plt.subplots(); {draw}; fig.savefig('a.png')\n")
    if not re.search(r"(LOOK|ASK ) +(cut|zero) .*(beyond|outside|no place)", out):
        missed.append(what)
d, code, quiet = check("fig, ax = plt.subplots(); ax.plot(range(9), range(9)); ax.axvspan(2, 4); ax.fill_between([5, 6], -1e6, 1e6); ax.set_ylim(0, 9); fig.savefig('a.png')\n")
if "beyond" in quiet:
    missed.append("and a shaded background is taken for data")
verdict(not missed, "each of the five is named", "; ".join(missed))
