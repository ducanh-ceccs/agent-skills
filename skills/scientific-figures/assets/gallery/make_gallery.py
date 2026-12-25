#!/usr/bin/env python3
"""Draw the before-and-after pairs of references/gallery.md. All data are invented here, with fixed seeds.

    python3 make_gallery.py                    draw all pairs into the current folder
    python3 make_gallery.py --out DIR ferry    draw one pair into DIR

Each function makes one dataset and draws it twice, so it can also be read as a pattern for your own data.
Needs numpy and matplotlib.
"""
import argparse
import sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    sys.exit("make_gallery.py needs matplotlib and numpy: python3 -m pip install matplotlib")

BLUE, RED, GREEN, INK, GREY, PALE = "#0072B2", "#D55E00", "#009E73", "#222222", "#8a8a8a", "#d5d5d5"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 9.5, "axes.titlelocation": "left", "axes.labelsize": 9,
                     "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "text.color": INK, "axes.labelcolor": INK, "legend.frameon": False,
                     "legend.fontsize": 8.5, "figure.constrained_layout.use": True})


def pair(height=3.5, ratio=(1, 1.25), width=9.0):
    """Two areas side by side, headed Before and After."""
    fig = plt.figure(figsize=(width, height))
    left, right = fig.subfigures(1, 2, width_ratios=ratio, wspace=0.03)
    left.suptitle("Before", x=0.02, ha="left", fontsize=11, color=GREY, fontweight="bold")
    right.suptitle("After", x=0.02, ha="left", fontsize=11, color=INK, fontweight="bold")
    return fig, left, right


def sleep():
    """The unit of the mark: mean hours per group, or one row per person."""
    rng, n = np.random.default_rng(4), 16
    day, night = [], []
    for _ in range(n):
        start, length = rng.normal(5.0, 0.6), rng.normal(7.1, 0.6)                 # hours after 18:00
        day.append([(start, length)])
        total, k = rng.normal(7.1, 0.7), rng.integers(3, 6)
        part = total * rng.dirichlet(np.full(k, 5.0))
        awake = rng.uniform(0.3, 1.0, k - 1)
        t, blocks = rng.normal(13.0, 0.3), []
        for i, p in enumerate(part):
            blocks.append((t, p))
            t += p + (awake[i] if i < k - 1 else 0)
        late = max(0, t - 23.8)                                                    # keep everyone inside the 24 hours drawn
        blocks = [(b - late, p) for b, p in blocks]
        night.append(blocks)
    scale = np.mean([sum(p for _, p in b) for b in day]) / np.mean([sum(p for _, p in b) for b in night])
    night = [[(s, p * scale) for s, p in b] for b in night]                        # the two means are equal by design
    fig, left, right = pair(3.6, (1, 2.1))
    ax = left.subplots()
    for i, (g, c) in enumerate(((day, BLUE), (night, RED))):
        h = [sum(p for _, p in b) for b in g]
        ax.bar(i, np.mean(h), 0.55, color=c, yerr=np.std(h, ddof=1), capsize=4, ecolor=INK)
    ax.set_xticks([0, 1], ["Day\nworkers", "Night\nworkers"])
    ax.set(ylabel="Sleep in 24 hours (h)", ylim=(0, 9), title="Mean of 16 people\n(whiskers: ±1 SD between people)")
    ax = right.subplots()
    for row, (blocks, c) in enumerate([(b, BLUE) for b in day] + [(b, RED) for b in night]):
        y = row + (1.6 if row >= n else 0)
        ax.broken_barh(blocks, (y, 0.8), color=c, lw=0)
    ax.set_xticks(range(0, 25, 4), ["18:00", "22:00", "02:00", "06:00", "10:00", "14:00", "18:00"])
    ax.set_yticks([n / 2, n * 1.5 + 1.6], ["Day\nworkers", "Night\nworkers"])
    ax.tick_params(axis="y", length=0)
    ax.set(xlim=(0, 24), ylim=(2 * n + 1.7, -0.2), title="One row per person, coloured while asleep\n(both groups: 7.3 hours on average)")
    ax.spines["left"].set_visible(False)
    return fig


def paired():
    """The same unit under two conditions: two clouds, or each one against itself."""
    rng, n = np.random.default_rng(11), 48
    old = np.clip(rng.normal(41, 11, n), 18, None)
    new = old + rng.normal(-2.3, 1.5, n)
    fig, left, right = pair(3.5, (1, 1.45))
    ax = left.subplots()
    for i, v in enumerate((old, new)):
        ax.scatter(i + rng.uniform(-0.16, 0.16, n), v, s=14, color=GREY, alpha=0.8, linewidths=0)
        ax.errorbar(i + 0.3, v.mean(), v.std(ddof=1), fmt="o", color=INK, capsize=4)
    ax.set_xticks([0.1, 1.1], ["Old rule", "New rule"])
    ax.set(xlim=(-0.4, 1.6), ylim=(0, 75), ylabel="Food thrown away (kg a day)", title="48 shops; mean ±1 SD between shops")
    ax = right.subplots()
    d = np.sort(new - old)
    ax.axhline(0, color=INK, lw=1)
    ax.vlines(range(n), 0, d, color=np.where(d < 0, BLUE, RED), lw=1.2, alpha=0.5)
    ax.scatter(range(n), d, s=18, c=np.where(d < 0, BLUE, RED), linewidths=0, zorder=3)
    ax.set(xlabel="The same 48 shops, sorted by change", ylabel="New rule minus old rule (kg a day)", ylim=(-5.6, 2.2),
           title="Each shop against itself")
    ax.set_xticks([])
    ax.text(1, 1.5, f"less waste in {(d < 0).sum()} shops", color=BLUE)
    ax.text(n - 1, 1.5, f"more in {(d >= 0).sum()}", color=RED, ha="right")
    return fig


def origin():
    """A change alone, or the change with what it started from."""
    name = ["Mill Lane", "Harbour", "Station", "Eastfield", "Old Town", "Park Road", "Westgate", "University", "Southside", "Central"]
    old = np.array([0.9, 2.1, 3.4, 5.2, 7.9, 9.6, 13.1, 21.5, 27.4, 63.0])
    new = np.array([1.7, 2.9, 3.9, 5.9, 8.2, 9.4, 13.3, 21.9, 26.8, 53.9])
    pct = 100 * (new / old - 1)
    fig, left, right = pair(3.6, (1, 1.45))
    ax, y = left.subplots(), np.arange(len(name))
    o = np.argsort(pct)
    ax.barh(y, pct[o], color=[BLUE if v > 0 else RED for v in pct[o]], height=0.65)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(y, [name[i] for i in o])
    ax.set(xlabel="Change in visits, 2023 to 2024 (%)", title="Library branches, change alone")
    ax = right.subplots()
    for i in y:
        c = RED if name[i] == "Central" else "#6f6f6f"
        ax.plot([old[i], new[i]], [i, i], color=c, lw=2.2 if c == RED else 1.4, zorder=2)
        ax.plot(old[i], i, "o", ms=7, mfc="white", mec=c, mew=1.3, zorder=3)
        ax.plot(new[i], i, "o", ms=4.5, color=c, zorder=4)
        ax.text(max(old[i], new[i]) + 1.8, i, f"{new[i] - old[i]:+.1f}".replace("-", "−"), va="center", color=c, fontsize=8.5,
                fontweight="bold" if c == RED else "normal")
    ax.set_yticks(y, name)
    ax.set(xlim=(0, 72), ylim=(-0.6, 9.6), xlabel="Visits a year (thousand)", title="Open circle 2023, dot 2024, and the change")
    ax.text(71, 0.1, f"all branches: {(new - old).sum():+.1f}".replace("-", "−"), ha="right", fontsize=9)
    ax.grid(axis="x", color="#eeeeee")
    ax.set_axisbelow(True)
    return fig


def crossing(rng, cancelled=None, deck=40):
    """Cars at a ferry, minute by minute from 14:00 to 21:00, one boat every half hour. Returns arrivals, queue, wait of each car."""
    t = np.arange(420)
    rate = 0.55 + 0.72 * np.exp(-((t - 165) / 75.0) ** 2)
    came = rng.poisson(rate * rng.normal(1, 0.05))
    line, queue, wait, aboard = [], np.zeros(420), [], []
    for m in t:
        line += [m] * came[m]
        if m % 30 == 29:
            k = 0 if (m + 1) // 30 == cancelled else min(deck, len(line))
            aboard.append(k)
            wait += [(a, m - a) for a in line[:k]]
            line = line[k:]
        queue[m] = len(line)
    return came, queue, np.array(wait), np.array(aboard)


def ferry():
    """An average by weekday, or one afternoon on one time axis: the limit, the state, the outcome."""
    rng = np.random.default_rng(3)
    others = [crossing(rng) for _ in range(11)]
    came, queue, wait, aboard = crossing(np.random.default_rng(21), cancelled=5)   # the boat of 16:30 stays in port
    friday = np.mean([w[:, 1].mean() for _, _, w, _ in others] + [wait[:, 1].mean()])
    mean = [15.2, 15.0, 15.4, 16.3, friday, 17.8, 18.4]
    fig, left, right = pair(5.0, (1, 1.9))
    ax = left.subplots()
    ax.bar(range(7), mean, color=[PALE] * 4 + [BLUE] + [PALE] * 2, width=0.7)
    ax.set_xticks(range(7), ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ax.set(ylabel="Mean wait for the ferry (min)", title="Average over 12 weeks", ylim=(0, 21))
    axs = right.subplots(3, 1, sharex=True, height_ratios=[1.1, 1.2, 1])
    hours, half = np.arange(420) / 60 + 14, np.arange(14) / 2 + 14.5
    ax = axs[0]
    ax.bar(half - 0.25, came.reshape(14, 30).sum(1), 0.42, color=PALE, label="cars arriving in the half hour")
    ax.plot(half, np.where(np.arange(14) == 4, np.nan, 40), "_", ms=17, mew=2.6, color=INK, label="places on the boat")
    ax.plot(half[4], 0, "x", color=RED, ms=9, mew=2.6, clip_on=False, zorder=5)
    ax.text(half[4] + 0.12, 66, "16:30 boat\ndoes not sail", color=RED, va="top", ha="left", fontsize=8.5)
    ax.set(ylabel="Cars", ylim=(0, 72), title="The limit")
    ax.legend(loc="upper right", ncols=1, handlelength=1.2, borderaxespad=0)
    ax = axs[1]
    for i, (_, q, _, _) in enumerate(others):
        ax.plot(hours, q, color="#c4c4c4", lw=0.8, label="the 11 other Fridays" if i == 0 else None)
    ax.plot(hours, queue, color=BLUE, lw=1.8, label="this Friday")
    ax.set(ylabel="Cars waiting", title="The state: the queue", ylim=(0, None))
    ax.legend(loc="upper right", borderaxespad=0)
    ax = axs[2]
    ax.scatter(wait[:, 0] / 60 + 14, wait[:, 1], s=5, color=BLUE, linewidths=0, alpha=0.7)
    ax.axhline(30, color=INK, lw=1, ls=":")
    ax.text(21, 33, "on the next boat: 30 at most", ha="right", va="bottom", fontsize=8.5)
    ax.set(ylabel="Wait (min)", title="The outcome: how long each car waited, by time of arrival", xlim=(14, 21.05), ylim=(0, 66))
    ax.set_xticks(range(14, 22), [f"{h}:00" for h in range(14, 22)])
    for a in axs:
        a.axvline(16.5, color=RED, lw=0.9, alpha=0.6, zorder=0)
    return fig


def together():
    """Two quantities whose coincidence is the question: two tables of colour, or one time axis."""
    rng, week = np.random.default_rng(8), np.arange(10, 32)
    region = ["Coast", "Marsh", "Valley", "Forest", "Uplands"]
    peak, late = [17, 18, 19, 20.5, 22], [0.2, -0.3, 0.3, 0.1, 3.2]
    curve = lambda c, w: np.clip(np.exp(-0.5 * ((week - c) / w) ** 2) + rng.normal(0, 0.025, week.size), 0, None)
    food = np.array([curve(p, 2.3) * a for p, a in zip(peak, (90, 140, 70, 110, 60))])
    birds = np.array([curve(p + d, 2.0) * a for p, d, a in zip(peak, late, (300, 520, 210, 260, 150))])
    fig, left, right = pair(4.3, (1, 1.15))
    axs = left.subplots(2, 1, sharex=True)
    for ax, v, cmap, lab in ((axs[0], food, "Greens", "Insects (mg a trap)"), (axs[1], birds, "Oranges", "Birds arriving (a week)")):
        im = ax.pcolormesh(week, range(5), v, cmap=cmap, shading="nearest")
        ax.set_yticks(range(5), region)
        ax.invert_yaxis()
        fig.colorbar(im, ax=ax, label=lab)
    axs[1].set_xlabel("Week of the year")
    axs = right.subplots(5, 1, sharex=True)
    for i, ax in enumerate(axs):
        odd = i == 4
        ax.fill_between(week, food[i] / food[i].max(), color=GREEN, alpha=0.28, lw=0)
        ax.plot(week, birds[i] / birds[i].max(), color=RED, lw=2.2 if odd else 1.5)
        ax.set(yticks=[], ylim=(0, 1.15), xlim=(10, 31))
        ax.spines["left"].set_visible(False)
        ax.text(10.1, 0.62, region[i], fontweight="bold" if odd else "normal")
        ax.set_xticks(range(10, 31, 5))
    axs[0].set_title("Each curve as a share of its own yearly peak")
    axs[0].text(20.2, 0.62, "insects", color="#00704f")
    axs[0].text(23.6, 0.62, "birds", color=RED)
    f, b = week[food[4].argmax()], week[birds[4].argmax()]
    axs[4].annotate("", (b, 1.06), (f, 1.06), arrowprops=dict(arrowstyle="<->", color=INK, lw=1), annotation_clip=False)
    axs[4].text(b + 0.4, 1.06, f"{b - f} weeks late", fontsize=8.5, ha="left", va="center")
    axs[4].set_xlabel("Week of the year")
    return fig


def cutscale():
    """A pattern made by the drawing: a colour scale that ends below the data."""
    rng = np.random.default_rng(2)
    y, x = np.mgrid[0:36, 0:48]
    blob = lambda cx, cy, s, a: a * np.exp(-(((x - cx) / s) ** 2 + ((y - cy) / s) ** 2))
    v = 14 + blob(16, 20, 11, 26) + blob(31, 14, 9, 24) + blob(33, 13, 2.6, 118) + rng.normal(0, 1.6, x.shape)
    end = np.percentile(v, 90)
    fig, left, right = pair(3.5, (1, 1))
    ax = left.subplots()
    im = ax.imshow(v, cmap="magma_r", vmin=0, vmax=end, origin="lower")
    left.colorbar(im, ax=ax, label="Dust (µg/m³)", shrink=0.8)
    ax.set_title(f"Colours end at the 90th percentile ({end:.0f})")
    ax2 = right.subplots()
    im = ax2.imshow(v, cmap="magma_r", vmin=0, vmax=v.max(), origin="lower")
    c = ax2.contour(v, [end], colors="white", linewidths=1.0)
    bar = right.colorbar(im, ax=ax2, label="Dust (µg/m³)", shrink=0.8)
    bar.ax.axhline(end, color="white", lw=1.4)
    ax2.set_title("Colours cover all data (line: the old end)")
    j, i = np.unravel_index(v.argmax(), v.shape)
    ax2.annotate(f"{v.max():.0f}", (i, j), (i + 7, j + 13), arrowprops=dict(arrowstyle="-", color=INK, lw=0.9), ha="center", va="center", fontsize=10)
    for a in (ax, ax2):
        a.set(xticks=[], yticks=[])
        a.spines[:].set_visible(False)
    return fig


def zeros():
    """A pattern made by the drawing: no measurement drawn as zero, and a month that is not over."""
    rng, n = np.random.default_rng(6), 20
    days = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31, 31, 29, 31, 30, 31, 30, 31, 9])
    daily = 118 + 22 * np.sin((np.arange(n) - 1.5) / 12 * 2 * np.pi) + 0.7 * np.arange(n) + rng.normal(0, 3.5, n)
    broken = (np.arange(n) >= 8) & (np.arange(n) <= 10)
    total = np.where(broken, 0, daily * days) / 1000
    lab = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"] * 2
    fig, left, right = pair(3.4, (1, 1.1))
    ax = left.subplots()
    ax.plot(range(n), total, "-o", ms=4, color=BLUE)
    ax.set(ylabel="Thousand m³ a month", title="Water from a spring, as it stood in the table", ylim=(-0.15, 5.2))
    ax2 = right.subplots()
    ax2.axvspan(7.5, 10.5, color="#eeeeee", lw=0)
    ax2.text(9, 30, "meter\nbroken", ha="center", va="center", color="#555555", fontsize=8.5)
    ax2.plot(range(n - 1), np.where(broken, np.nan, daily)[:-1], "-o", ms=4, color=BLUE)
    ax2.plot([n - 2, n - 1], daily[-2:], ":", color=BLUE, lw=1.2)
    ax2.plot(n - 1, daily[-1], "o", ms=6, mfc="white", mec=BLUE, mew=1.5)
    ax2.text(n - 0.6, daily[-1] - 26, "9 days\nso far", ha="center", va="center", fontsize=8.5)
    ax2.set(ylabel="m³ a day", title="Water from a spring, mean of the days measured", ylim=(0, 175))
    for a in (ax, ax2):
        a.set_xticks(range(n), lab[:n])
        a.set_xlim(-0.6, n + 0.5)
        a.set_xlabel("2023" + " " * 34 + "2024")
        a.axvline(11.5, color=PALE, lw=1, zorder=0)
    return fig


def crowded():
    """Too much in one frame: the same 180 numbers in another order, none of them removed."""
    rng = np.random.default_rng(5)
    ward = ["Surgery", "Heart", "Geriatrics", "Lung", "Stroke"]
    kind = ["Out of bed", "On the way to the toilet", "In the corridor"]
    base = np.array([[2, 2, 2], [2, 1.5, 1.5], [4, 7, 2.5], [2, 2, 1], [2.5, 2, 2]])
    mean = np.repeat(base[:, :, None], 12, 2).astype(float)
    mean[4, 0, 6:] = 8.5                                                         # one change, from July, in one ward and one kind
    v = rng.poisson(mean)
    month, tone = "JFMAMJJASOND", ["#0072B2", "#E69F00", "#009E73"]
    fig, left, right = pair(4.6, (1, 1.12))
    ax = left.subplots()
    hatch = ["", "////", "....", "xxxx", "\\\\\\\\"]
    for m in range(12):
        for w in range(5):
            foot = 0
            for k in range(3):
                ax.bar(m + (w - 2) * 0.165, v[w, k, m], 0.15, bottom=foot, color=tone[k], hatch=hatch[w], edgecolor="white", lw=0.2)
                foot += v[w, k, m]
    from matplotlib.patches import Patch
    keys = [Patch(color=c, label=k) for c, k in zip(tone, kind)] + [Patch(fc="#999999", ec="white", hatch=h, label=w) for h, w in zip(hatch, ward)]
    ax.legend(handles=keys, ncols=2, loc="upper center", bbox_to_anchor=(0.5, -0.09))
    ax.set_xticks(range(12), month)
    ax.set(ylabel="Falls a month", title="Falls in hospital: 5 wards, 12 months, 3 kinds", yticks=range(0, 19, 3))
    order = np.argsort(-v.sum((1, 2)))
    axs = right.subplots(5, 4, sharex="col", sharey=False, width_ratios=[1, 1, 1, 0.62])
    for r, w in enumerate(order):
        for k in range(3):
            a, hot = axs[r, k], w == 4 and k == 0
            a.bar(range(12), v[w, k], 0.8, color=[RED if hot and m >= 6 else "#9db9cc" for m in range(12)])
            a.set(ylim=(0, 14), yticks=[0, 10])
            a.set_xticks([0, 6], ["Jan", "Jul"])
            a.tick_params(labelleft=k == 0)
            if r == 0:
                a.set_title(kind[k].replace("way to the toilet", "way to\nthe toilet"), fontsize=8.5, loc="left")
        axs[r, 0].set_ylabel(ward[w], rotation=0, ha="right", va="center", labelpad=6)
        a = axs[r, 3]
        a.barh(0, v[w].sum(), 0.5, color=INK)
        a.text(v[w].sum() + 5, 0, v[w].sum(), va="center", fontsize=8.5)
        a.set(yticks=[], xlim=(0, 270), xticks=[], ylim=(-0.6, 0.6))
        a.spines[["left", "bottom"]].set_visible(False)
        if r == 0:
            a.set_title("Whole\nyear", fontsize=8.5, loc="left")
    return fig


def reason():
    """What, or why: the same bars, cut by the reason behind them."""
    name = ["Northside", "St Anne", "Riverside", "Hill Road", "Market"]
    nurse, bed = np.array([13, 2, 10, 1, 4]), np.array([1, 11, 2, 9, 3])
    used = np.array([212, 148, 176, 121, 154])
    total, y = nurse + bed, np.arange(5)[::-1]
    fig, left, right = pair(3.1, (1, 1.5))
    ax = left.subplots()
    ax.barh(y, total, color=GREY, height=0.6)
    ax.set_yticks(y, name)
    ax.set(xlabel="Patients turned away on a busy day", xlim=(0, 16.5), xticks=[0, 5, 10, 15], title="What happens")
    ax = right.subplots()
    ax.barh(y, nurse, color=BLUE, height=0.6)
    ax.barh(y, bed, left=nurse, color="#E69F00", height=0.6)
    for i in range(5):
        if nurse[i] > 1:
            ax.text(nurse[i] / 2, y[i], nurse[i], ha="center", va="center", color="white", fontweight="bold")
        if bed[i] > 1:
            ax.text(nurse[i] + bed[i] / 2, y[i], bed[i], ha="center", va="center", color=INK, fontweight="bold")
        ax.text(21.5, y[i], f"{used[i]}", ha="right", va="center", color="#555555")
    ax.text(21.5, 4.62, "beds in use", ha="right", va="center", color="#555555", fontsize=8.5)
    ax.text(0, 4.62, "bed empty, no nurse", color=BLUE, va="center", fontsize=8.5, fontweight="bold")
    ax.text(8.2, 4.62, "no bed", color="#9a6a00", va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(y, name)
    ax.set_xticks(range(0, 16, 5))
    ax.set(xlabel="Patients turned away on a busy day", xlim=(0, 22), ylim=(-0.5, 4.95), title="Why: the same bars, cut by reason")
    return fig


PAIRS = [sleep, paired, origin, ferry, together, cutscale, zeros, crowded, reason]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*", help=", ".join(f.__name__ for f in PAIRS))
    p.add_argument("--out", type=Path, default=Path("."))
    a = p.parse_args()
    unknown = set(a.names) - {f.__name__ for f in PAIRS}
    if unknown:
        p.error(f"no pair called {', '.join(sorted(unknown))}; there are {', '.join(f.__name__ for f in PAIRS)}")
    a.out.mkdir(parents=True, exist_ok=True)
    for f in PAIRS:
        if not a.names or f.__name__ in a.names:
            fig = f()
            fig.savefig(a.out / f"{f.__name__}.png", dpi=150)
            plt.close(fig)
            print(a.out / f"{f.__name__}.png")


if __name__ == "__main__":
    main()
