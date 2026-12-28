#!/usr/bin/env python3
"""What did the drawing do to the data? Reads a matplotlib figure and lists what a viewer cannot see.

    python3 figure_check.py plot.py                      run a plotting script, report on every figure it saves
    python3 figure_check.py plot.py --width-mm 85        and judge the text at the width it will be printed
    python3 figure_check.py plot.py --png seen/          and put a picture of each figure in seen/ to look at
    python3 figure_check.py plot.py -- --year 2024       arguments after -- go to the script

or, inside your own code, before saving:

    from figure_check import report
    report(fig, width_mm=85, data=df)

It looks for
  colour   values beyond the ends of a colour scale, all painted alike; blank cells that look like the lowest value
  cut      points outside the axes; bars whose foot is cut off
  gap      missing values, single values that vanish between two gaps, a line drawn straight across missing steps
  zero     exact zeros far below everything else (none, or not measured?); values a log axis has no place for
  scale    panels with the same label and different ranges; one name in two colours
  marks    how many rows were read for how many marks drawn; bands and whiskers nobody explains
  text     text on text, off the page, too small at the final width; a font that was replaced, letters it lacks

LOOK  the figure hides or changes something and does not say so.
ASK   may well be intended. Be able to answer, or tell the reader.
NOTE  a fact to have in mind.
Lines marked "gate" come from figure-gate (MIT, `pip install figure-gate`) when it is installed in the same Python.

It cannot tell whether the figure answers its question, whether the numbers are right, or whether anyone
understands it. It sees only what is in the figure: rows dropped before plotting show up at most as a gap, and
images that are already coloured (RGB), 3D axes and other plotting libraries are not read. So look at the picture
as well.

Running a script: it runs as usual, but figures are not saved, and files it writes with Python go to a scratch
folder that is deleted at the end (the script itself can read them again). Moving and deleting files does nothing.
So its outputs stay as they are, and the only files written are those of --png. NOT held back: programs it starts,
compiled writers (Parquet, NetCDF, HDF5, SQLite), and what it sends over the network. Run only a script you wrote or
read, and one with such writers on a copy. --allow-writes lets everything through. Needs matplotlib and numpy.

Status 0: no LOOK. 1: at least one. 2: the script failed or drew nothing, or a figure could not be read.
"""
# The way of running a script with savefig replaced, and the comparison of text boxes, follow
# figure_layout_probe.py in WUBING2023/PaperSpine (MIT, (c) 2026 PaperSpine contributors).
from __future__ import annotations

import argparse
import builtins
import bz2
import io
import logging
import os
import pathlib
import re
import runpy
import shutil
import sys
import tempfile
import warnings
import weakref
from collections import defaultdict
from typing import NamedTuple

try:
    import numpy as np
    import matplotlib
except ImportError as e:
    print(f"figure_check.py needs matplotlib and numpy: {e}", file=sys.stderr)
    raise SystemExit(2)

LEVELS = ("LOOK", "ASK", "NOTE")
BAND_WORDS = re.compile(
    r"\b(s\.?d\.?|s\.?e\.?m?\.?|std|c\.?i\.?|iqr|intervals?|ranges?|min|max|percentiles?|quantiles?|quartiles?|errors?|spread"
    r"|deviations?|p\d{1,2}|between|across|khoảng|lệch|phân vị|sai số|dao động)\b|±|\d ?%", re.I)


class Finding(NamedTuple):
    level: str
    kind: str
    where: str
    text: str


def num(v) -> str:
    return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:.3g}"


def some(k: int, noun: str) -> str:
    return f"{k:,} {noun}" + ("" if k == 1 else "s")


def share(k: int, n: int) -> str:
    pc = 100 * k / n
    return f"{k:,} of {n:,} ({pc:.0f} %)" if 1 <= pc < 99.5 else f"{k:,} of {n:,}"


def floats(a) -> np.ndarray:
    """1-D float array, masked and unusable entries as NaN."""
    try:
        return np.ma.filled(np.ma.asarray(a).astype(float), np.nan).ravel()
    except (TypeError, ValueError):
        return np.array([])


def panels(fig) -> list:
    """All panels, also those placed inside or beside another one (inset_axes, secondary axes), which fig.axes leaves out."""
    out = list(fig.axes)
    for ax in out:
        out.extend(c for c in ax.child_axes if c not in out)
    return out


def is_colorbar(ax) -> bool:
    return hasattr(ax, "_colorbar") or ax.get_label() == "<colorbar>"


def is_drawing(ax) -> bool:
    """Maps and diagrams: lines there are outlines, and running off the frame is normal."""
    return not isinstance(ax.get_aspect(), str) or type(ax).__name__ == "GeoAxes"


def names(fig) -> dict:
    """A name for each panel that a person can find: its letter or title, else its label, else its place."""
    out, axes = {}, [a for a in panels(fig) if a.get_visible() and not is_colorbar(a) and type(a).__name__ != "SecondaryAxis"]
    for i, ax in enumerate(axes, 1):
        title = next((t for t in (ax.get_title(loc=k).strip() for k in ("left", "center", "right")) if t), "")
        title = (title or ax.get_ylabel().strip() or ax.get_xlabel().strip()).replace("\n", " ")
        if len(axes) == 1:
            out[ax] = "the figure"
        else:
            out[ax] = f"panel {i}" + (f" '{title[:40]}'" if title else "")
    return out


# ---------------------------------------------------------------- colour

def mappables(ax):
    for art in [*ax.collections, *ax.images]:
        if art.get_visible() and art.get_array() is not None and hasattr(art, "norm") and not hasattr(art, "levels"):
            arr = np.ma.masked_invalid(art.get_array())
            if arr.ndim <= 2 and arr.size > 1 and np.issubdtype(arr.dtype, np.number):
                yield art, arr


def check_colour(ax, where):
    for art, arr in mappables(ax):
        good, n = arr.compressed().astype(float), arr.size
        lo, hi = art.norm.vmin, art.norm.vmax
        if not good.size or lo is None or hi is None:
            continue
        lo, hi = sorted((float(lo), float(hi)))
        tol = 1e-6 * ((hi - lo) or 1)
        if isinstance(art.norm, matplotlib.colors.LogNorm) and (good <= 0).any():
            yield Finding("ASK", "zero", where, f"{share(int((good <= 0).sum()), good.size)} cells are 0 or less, and a logarithmic colour scale has no "
                                                "colour for them. Does the reader learn how they are shown?")
            good = good[good > 0]
            if not good.size:
                continue
        bar = getattr(art, "colorbar", None)
        extend = getattr(bar, "extend", "neither") if bar is not None else "neither"
        for side, k, limit, reach in (("top", int((good > hi + tol).sum()), hi, good.max()),
                                      ("bottom", int((good < lo - tol).sum()), lo, good.min())):
            past = floats(art.norm(np.ma.array([good.max() if side == "top" else good.min()]), clip=False))[0] if k else 0
            if isinstance(art.norm, matplotlib.colors.BoundaryNorm):
                past = np.inf               # it gives class numbers and no share of the scale
            if k and np.isfinite(past) and -0.02 < past < 1.02:
                continue                    # a hair beyond the end, no eye could tell
            if not k:                       # clipped before drawing leaves a pile of values exactly at the end
                pile = int(np.isclose(good, limit, rtol=0, atol=tol).sum())
                rest = good[(good != 0) & ~np.isclose(good, limit, rtol=0, atol=tol)]
                if pile >= 2 and limit != 0 and rest.size >= 8 and np.unique(rest).size > 0.8 * rest.size:
                    yield Finding("ASK", "colour", where, f"{pile} values sit exactly at the {side} end of the scale ({num(limit)}). Were larger ones "
                                                          "clipped before drawing, and does the reader know?")
                continue
            said = extend in ("both", "max" if side == "top" else "min")
            yield Finding("NOTE" if said else "LOOK", "colour", where,
                          f"the scale ends at {num(limit)} and the data go to {num(reach)}: {share(k, good.size)} values get the "
                          f"{side} colour" + (", and the pointed end of the colour bar says so" if said else ", and nothing on the figure says so"))
        blank = n - good.size
        if blank:
            bad = np.array(art.cmap(np.ma.masked_all(1))[0])
            ground = np.array(matplotlib.colors.to_rgb(ax.get_facecolor()))
            seen = bad[:3] * bad[3] + ground * (1 - bad[3])
            at = np.linspace(0, 1, 21)                              # is this the colour of a value? In a two-sided scale it is often the middle
            far = np.linalg.norm(art.cmap(at)[:, :3] - seen, axis=1)
            try:
                twin = float(np.ma.filled(art.norm.inverse(at[far.argmin()]), np.nan)) if far.min() < 0.15 else None
            except ValueError:                                      # classes cannot be turned back into a value
                twin = None
            yield Finding("ASK", "gap", where, f"{share(blank, n)} cells have no value" +
                          (f" and look just like {num(twin)}. Is blank the same as that here, or not measured?" if twin is not None
                           else ". Does the reader learn what a blank cell means?"))
        yield from zeros(good, where, "cells")


# ---------------------------------------------------------------- points, lines, bars

def zeros(v, where, what):
    """Exact zeros with a wide empty space above them. Counts such as 0, 1, 2 do not trigger it."""
    v = np.abs(v[np.isfinite(v)])
    k, rest = int((v == 0).sum()), v[v > 0]
    if k and v.size >= 8 and rest.size >= 4 and k < rest.size and rest.min() > 0.2 * np.median(rest) \
            and not (np.all(rest == np.round(rest)) and rest.min() < 5):
        yield Finding("ASK", "zero", where, f"{k} of {v.size:,} {what} are exactly 0 and the next smallest is {num(rest.min())}. "
                                            "None, or not measured?")


def outside(x, y, ax):
    (x0, x1), (y0, y1) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    tx, ty = 1e-6 * (x1 - x0), 1e-6 * (y1 - y0)
    ok = np.isfinite(x) & np.isfinite(y)
    inx, iny = (x >= x0 - tx) & (x <= x1 + tx), (y >= y0 - ty) & (y <= y1 + ty)
    return ok, ok & inx & ~iny, ok & ~inx


def cut(name, x, y, ax, where, guide=False):
    for v, axis in ((x, ax.xaxis), (y, ax.yaxis)):
        if axis.get_scale() == "log":
            v[v <= 0] = np.nan
    ok, off_y, off_x = outside(x, y, ax)
    n = int(ok.sum())
    if off_y.any():
        v = y[off_y]
        far = v[np.argmax(np.abs(v - np.mean(ax.get_ylim())))]
        lo, hi = sorted(ax.get_ylim())
        yield Finding("ASK" if guide else "LOOK", "cut", where, f"{name}: {share(int(off_y.sum()), n)} points lie outside the y axis "
                                            f"({num(lo)} to {num(hi)}), as far as {num(far)}")
    if off_x.any() and ok.any():
        yield Finding("ASK", "cut", where, f"{name}: the x axis shows a part, {share(int(off_x.sum()), n)} points lie beyond it")


def on_log(name, x, y, ax, where):
    for v, axis in ((x, ax.xaxis), (y, ax.yaxis)):
        k = int((v[np.isfinite(v)] <= 0).sum()) if axis.get_scale() == "log" else 0
        if k:
            yield Finding("LOOK", "zero", where, f"{name}: {some(k, 'value')} of 0 or less, for which a log axis has no place")


def label_of(art, i, noun):
    s = str(art.get_label() or "")
    return f"{noun} {i}" if not s or s.startswith("_") else f"{noun} '{s[:30]}'"


def check_lines(ax, where):
    if is_drawing(ax):
        return
    company = bool(ax.collections) or any(not str(o.get_label()).startswith("_") for o in ax.lines)   # then a nameless line is a guide
    for i, ln in enumerate(ax.lines, 1):
        if not ln.get_visible() or not ln.get_transform().contains_branch(ax.transData):
            continue
        x, y = floats(ln.get_xdata(orig=False)), floats(ln.get_ydata(orig=False))
        if x.size != y.size or x.size < 3:
            continue
        name = label_of(ln, i, "line")
        marked = ln.get_marker() not in (None, "None", "", " ")
        joined = ln.get_linestyle() not in ("None", "none", "", " ")
        ok = np.isfinite(x) & np.isfinite(y)
        k = int((~ok).sum())
        if k and ok.any() and k < x.size * 0.6:   # more than that is a pen being lifted, as in outlines and whiskers
            alone = ok & ~np.r_[False, ok[:-1]] & ~np.r_[ok[1:], False]
            if alone.any() and joined and not marked:
                yield Finding("LOOK", "gap", where, f"{name}: {some(int(alone.sum()), 'value')} with nothing on either side cannot be "
                                                    "seen, because a line needs two points")
            if ok[:-k].all():
                yield Finding("ASK", "gap", where, f"{name}: the last {some(k, 'value')} of {x.size} are missing, so it ends before the others. Is the reader told?")
            else:
                yield Finding("NOTE", "gap", where, f"{name}: {share(k, x.size)} values are missing and the line breaks there")
        yield from on_log(name, x, y, ax, where)
        yield from zeros(y, where, f"values of {name}")
        yield from cut(name, x.copy(), y.copy(), ax, where, guide=str(ln.get_label()).startswith("_") and not marked and company)
        d = np.diff(x)[ok[1:] & ok[:-1]]
        if joined and d.size >= 7 and (d > 0).all():
            step = np.median(d)
            holes = d > 1.7 * step
            if holes.any() and (np.abs(d - step) < 0.15 * step).mean() > 0.75:
                yield Finding("ASK", "gap", where, f"{name}: about {int(round((d[holes] / step - 1).sum()))} steps are missing "
                                                   f"in {some(int(holes.sum()), 'place')} and the line runs straight across")


def check_points(ax, where):
    if is_drawing(ax):
        return
    for i, col in enumerate((c for c in ax.collections if type(c).__name__ == "PathCollection" and c.get_visible()), 1):
        if not col.get_offset_transform().contains_branch(ax.transData):
            continue
        xy = np.ma.filled(np.ma.asarray(col.get_offsets()).astype(float), np.nan)
        if len(xy) < 2:
            continue
        name = label_of(col, i, "points")
        k = int((~np.isfinite(xy).all(axis=1)).sum())
        if k:
            yield Finding("ASK", "gap", where, f"{name}: {share(k, len(xy))} have no value and are not drawn. Which ones?")
        yield from on_log(name, xy[:, 0], xy[:, 1], ax, where)
        yield from cut(name, xy[:, 0].copy(), xy[:, 1].copy(), ax, where)


def bars_of(ax):
    """(foot, end, axis) of every bar in the panel, axis being the one along which bars have their length."""
    for c in ax.containers:
        if type(c).__name__ != "BarContainer" or not len(c.patches):
            continue
        flat = getattr(c, "orientation", "vertical") == "horizontal"
        for p in c.patches:
            foot, length = (p.get_x(), p.get_width()) if flat else (p.get_y(), p.get_height())
            yield float(foot), float(foot) + float(length), "x" if flat else "y"


def check_bars(ax, where):
    bars = list(bars_of(ax))
    if not bars:
        return
    axis = bars[0][2]
    foot, end = np.array([b[0] for b in bars]), np.array([b[1] for b in bars])
    lo, hi = sorted(ax.get_ylim() if axis == "y" else ax.get_xlim())
    tol = 1e-6 * (hi - lo)
    none = int((~np.isfinite(end)).sum())
    if none:
        yield Finding("LOOK", "gap", where, f"{none} of {len(bars)} bars have no value. An empty place reads as zero")
    foot, end = foot[np.isfinite(end)], end[np.isfinite(end)]
    if not foot.size:
        return
    log = (ax.yaxis if axis == "y" else ax.xaxis).get_scale() in ("log", "symlog")
    if log:
        yield Finding("ASK", "cut", where, "bars on a log axis: their length depends on where the axis starts, not on the value")
    elif np.minimum(foot, end).min() < lo - 0.01 * (hi - lo):
        yield Finding("LOOK", "cut", where, f"the {axis} axis starts at {num(lo)} and cuts the foot of the bars off, so their lengths "
                                            "no longer compare")
    elif foot.min() > tol and np.ptp(foot) <= tol:
        yield Finding("LOOK", "cut", where, f"all bars start at {num(foot.min())}, so their lengths do not compare as the values do")
    top = np.maximum(foot, end)
    over = top > hi + 0.02 * (hi - lo)
    if over.any():
        yield Finding("LOOK", "cut", where, f"{some(int(over.sum()), 'bar')} cut off at the end of the axis ({num(hi)}); the value is {num(top.max())}")
    yield from zeros(end - foot, where, "bars")


# ---------------------------------------------------------------- between panels

def check_scales(fig, name):
    """Panels a reader will hold against each other: same axis label, or same row or column with a label only at the edge."""
    axes = [a for a in name if not hasattr(a, "get_zlim") and not is_drawing(a)]
    for which in ("y", "x"):
        groups = defaultdict(list)
        for ax in axes:
            label = getattr(ax, f"get_{which}label")().strip()
            spec = ax.get_subplotspec()
            if not label and spec is not None:      # small multiples: the label of the outer panel speaks for its row or column
                line = [o for o in axes if o.get_subplotspec() is not None and o.get_subplotspec().get_gridspec() is spec.get_gridspec()
                        and ((o.get_subplotspec().rowspan == spec.rowspan) if which == "y" else (o.get_subplotspec().colspan == spec.colspan))]
                edge = min(line, key=lambda o: o.get_subplotspec().colspan.start) if which == "y" else \
                    max(line, key=lambda o: o.get_subplotspec().rowspan.start)
                said = {getattr(o, f"get_{which}label")().strip() for o in line} - {""}
                at = edge.get_subplotspec()
                outer = at.colspan.start == 0 if which == "y" else at.rowspan.stop == at.get_gridspec().nrows
                label = getattr(edge, f"get_{which}label")().strip() if len(said) == 1 and outer else ""
            label = " ".join(label.split())
            if label and ax.has_data() and len(getattr(ax, f"get_{which}ticks")()) and getattr(ax, f"{which}axis").get_units() is None:
                groups[label].append(ax)
        for label, group in groups.items():
            group = [a for a in group if not any(a is not b and a.bbox.bounds == b.bbox.bounds for b in group)]
            lims = [tuple(sorted(getattr(a, f"get_{which}lim")())) for a in group]
            if len(set(lims)) < 2:
                continue
            spans = [b - a for a, b in lims]
            lo, hi = min(a for a, _ in lims), max(b for _, b in lims)
            if max(spans) > 1.25 * min(spans) or (hi - lo) > 1.25 * max(spans):
                a, b = int(np.argmin(spans)), int(np.argmax(spans))
                if a == b:
                    a, b = 0, len(lims) - 1
                yield Finding("ASK", "scale", f"{len(group)} panels", f"'{label[:50]}' runs from {num(lims[a][0])} to {num(lims[a][1])} in {name[group[a]]} "
                              f"and from {num(lims[b][0])} to {num(lims[b][1])} in {name[group[b]]}. Will they be compared by eye?")
    maps = defaultdict(list)
    for ax in name:
        for art, _ in mappables(ax):
            bar = getattr(art, "colorbar", None)
            label = (bar.ax.get_ylabel() or bar.ax.get_xlabel()).strip() if bar is not None else ""
            maps[(art.cmap.name, label)].append((name[ax], float(art.norm.vmin or 0), float(art.norm.vmax or 0)))
    for (cmap, label), found in maps.items():
        ends = {(a, b) for _, a, b in found}
        if len(ends) > 1 and len({w for w, _, _ in found}) > 1:
            tops = sorted(found, key=lambda f: f[2])
            yield Finding("LOOK", "scale", f"{len(found)} maps", f"the same colours{f' for {label!r}' if label else ''} stand for {num(tops[0][1])} to "
                          f"{num(tops[0][2])} in {tops[0][0]} and for {num(tops[-1][1])} to {num(tops[-1][2])} in {tops[-1][0]}")


def handle_colour(h):
    for get in ("get_facecolor", "get_color", "get_edgecolor"):
        try:
            c = np.atleast_2d(matplotlib.colors.to_rgba_array(getattr(h, get)()))
            if len(c) and c[0][3] > 0:
                return matplotlib.colors.to_hex(c[0][:3])
        except (AttributeError, ValueError, TypeError):
            continue
    return None


def colours(name):
    out = defaultdict(dict)
    for ax in name:
        for h, label in zip(*ax.get_legend_handles_labels()):
            h = h[0] if isinstance(h, tuple) and len(h) else h
            c = handle_colour(h)
            if c and not (getattr(h, "get_array", lambda: None)() is not None):
                out[label].setdefault(c, name[ax])
    return out


def check_names(name):
    for label, seen in colours(name).items():
        if len(seen) > 1 and len(set(seen.values())) > 1:
            yield Finding("ASK", "scale", "between panels", f"the name '{label[:40]}' is " + " and ".join(f"{c} in {w}" for c, w in list(seen.items())[:3]))


# ---------------------------------------------------------------- marks and bands

def count_marks(ax) -> dict:
    n = defaultdict(int)
    if is_drawing(ax):
        return n
    for ln in ax.lines:
        if ln.get_visible() and ln.get_transform().contains_branch(ax.transData) and len(ln.get_xdata()) >= 3:
            n["points on lines"] += len(ln.get_xdata())
    n["bars"] = sum(1 for _ in bars_of(ax))
    for c in ax.collections:
        if type(c).__name__ == "PathCollection":
            n["points"] += len(c.get_offsets())
    for _, arr in mappables(ax):
        if arr.ndim == 2 or arr.size > 50:
            n["coloured cells"] += arr.size if arr.ndim == 2 else 0
    return {k: v for k, v in n.items() if v}


def bands(ax) -> list:
    found = []
    for c in ax.containers:
        if type(c).__name__ == "ErrorbarContainer" and (c.has_xerr or c.has_yerr):
            found.append("whiskers")
    has_bars = any(True for _ in bars_of(ax))
    for ln in ax.lines:
        x = floats(ln.get_xdata(orig=False))
        if has_bars and "whiskers" not in found and x.size in (2, 3) and np.ptp(x) == 0 and ln.get_transform().contains_branch(ax.transData):
            found.append("whiskers")
    for c in ax.collections:
        if type(c).__name__ not in ("FillBetweenPolyCollection", "PolyCollection") or c.get_array() is not None:
            continue
        rgba, paths = c.get_facecolor(), [p.vertices for p in c.get_paths() if len(p.vertices) > 8]
        foot = [np.isclose(v[:, 1], v[:, 1].min()).mean() > 0.4 for v in paths]       # filled down to a level: an area, not a band
        if len(rgba) and rgba[0][3] < 0.75 and paths and not all(foot) and ax.lines:
            found.append("a band")
    return found


def figure_text(fig) -> str:
    return "\n".join(t.get_text() for t in fig.findobj(matplotlib.text.Text) if t.get_visible())


def check_marks(fig, name, rows):
    total = defaultdict(int)
    for ax in name:
        for k, v in count_marks(ax).items():
            total[k] += v
    drawn = ", ".join(f"{v:,} {k}" for k, v in total.items())
    if rows and drawn:
        big = max(rows.values())
        marks = sum(v for k, v in total.items())
        read = "; ".join(f"{k} {v:,} rows" for k, v in list(rows.items())[:3]) + (f"; {len(rows) - 3} more" if len(rows) > 3 else "")
        many = f". About {big / marks:,.0f} rows stand behind one mark: could the answer lie in what was put together?" if big >= 5 * marks else ""
        yield Finding("NOTE", "marks", "the figure", f"read {read}; drawn {drawn}{many}")
    elif drawn:
        yield Finding("NOTE", "marks", "the figure", f"drawn {drawn}")
    kinds = [b for ax in name for b in bands(ax)]
    if kinds and not BAND_WORDS.search(figure_text(fig)):
        yield Finding("ASK", "marks", "the figure", f"{' and '.join(sorted(set(kinds)))}, and no word on the figure says how much varies between what")


# ---------------------------------------------------------------- text

def texts(fig):
    """Text that is really drawn, with its panel. Matplotlib keeps labels of ticks outside the axes, which never reach the page."""
    hidden, home = set(), {}
    for ax in panels(fig):
        for axis in (getattr(ax, f"{k}axis", None) for k in "xyz"):
            if axis is None:
                continue
            shown = {id(t) for t in axis._update_ticks()} if ax.get_visible() and ax.axison and axis.get_visible() else set()
            home[id(axis.label)] = ax
            for tick in [*axis.majorTicks, *axis.minorTicks]:
                home[id(tick.label1)] = home[id(tick.label2)] = ax
                if id(tick) not in shown:
                    hidden.update((id(tick.label1), id(tick.label2)))
            if not (ax.get_visible() and ax.axison and axis.get_visible()):
                hidden.update((id(axis.label), id(axis.offsetText)))
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_visible() and t.get_text().strip() and id(t) not in hidden and (t.axes is None or t.axes.get_visible()):
            yield t, t.axes or home.get(id(t))


def ink(t, renderer_class, w, h, dpi):
    r = renderer_class(w, h, dpi)
    t.draw(r)
    return np.asarray(r.buffer_rgba())[..., 3] > 0


def check_text(fig, name, width_mm, min_pt, tight):
    from matplotlib.backends.backend_agg import FigureCanvasAgg, RendererAgg
    FigureCanvasAgg(fig) if not hasattr(fig.canvas, "get_renderer") else None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fig.canvas.draw()
    lost = sorted({m.group(1) for w in caught for m in [re.search(r"\(\\N\{(.+?)\}\) missing from", str(w.message))] if m})
    if lost:
        yield Finding("LOOK", "text", "the figure", f"the font lacks {len(lost)} letters, drawn as boxes: {', '.join(lost[:3])}")
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    width_in = fig.get_tightbbox(r).width if tight else fig.get_figwidth()
    scale = width_mm / 25.4 / width_in if width_mm else 1.0
    boxes, small, swapped = [], [], {}
    fm = matplotlib.font_manager
    for t, panel in texts(fig):
        s = " ".join(t.get_text().split())[:40]
        try:
            b = t.get_window_extent(r)
        except (ValueError, RuntimeError):
            continue
        if b.width <= 0 or b.height <= 0:
            continue
        boxes.append((b, s, t, panel))
        small.append((t.get_fontsize() * scale, s))
        wanted = t.get_fontproperties().get_family()[0]
        if wanted in fm.font_family_aliases:
            wanted = (matplotlib.rcParams.get(f"font.{'sans-serif' if wanted in ('sans', 'sans serif', 'sans-serif') else wanted}") or [wanted])[0]
        if wanted not in swapped and wanted not in fm.font_family_aliases:
            got = fm.get_font(fm.findfont(t.get_fontproperties())).family_name
            swapped[wanted] = got if got.lower() != wanted.lower() else None
    for wanted, got in swapped.items():
        if got:
            yield Finding("LOOK", "text", "the figure", f"asked for the font {wanted}, drawn in {got}")
    if not tight:
        off = [s for b, s, _, _ in boxes if b.x0 < -1 or b.y0 < -1 or b.x1 > W + 1 or b.y1 > H + 1]
        if off:
            yield Finding("LOOK", "text", "the figure", f"{some(len(off), 'text')} off the page: {'; '.join(repr(s) for s in off[:4])}")
    across = defaultdict(list)                  # labels of one panel that lie over the data of another
    for b, s, t, panel in boxes:
        for ax in panels(fig):
            if panel is None or ax is panel or not ax.get_visible() or ax.bbox.bounds == panel.bbox.bounds or not ax.has_data():
                continue
            if ax in panel.child_axes or panel in ax.child_axes or ax.bbox.fully_contains(*panel.bbox.get_points().mean(0)):
                continue                        # an inset lies there on purpose
            dx, dy = min(ax.bbox.x1, b.x1) - max(ax.bbox.x0, b.x0), min(ax.bbox.y1, b.y1) - max(ax.bbox.y0, b.y0)
            if dx > 0.25 * b.width and dy > 0.5 * b.height:
                across[(name.get(panel, "a colour bar"), name.get(ax, "a colour bar"))].append(s)
    for (of, over), what in across.items():
        yield Finding("LOOK", "text", over, f"covered by {some(len(what), 'label')} of {of}: {'; '.join(repr(w) for w in what[:3])}")
    hits, budget = [], 400
    cls, w, h = RendererAgg, int(W) + 1, int(H) + 1
    for i, (a, sa, ta, _) in enumerate(boxes):
        for b, sb, tb, _ in boxes[i + 1:]:
            dx, dy = min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)
            if dx <= 1 or dy <= 1 or budget <= 0:
                continue
            budget -= 1                    # boxes of slanted labels cross without the letters touching, so compare the ink
            if (ink(ta, cls, w, h, fig.dpi) & ink(tb, cls, w, h, fig.dpi)).sum() > 2:
                hits.append(f"{sa!r} and {sb!r}" + (" (the same text twice)" if sa == sb else ""))
    if hits:
        yield Finding("LOOK", "text", "the figure", f"{some(len(hits), 'pair')} of texts overlap: {'; '.join(hits[:4])}")
    if small:
        low = sorted(small)
        tiny = [s for p, s in low if p < min_pt - 0.05]
        size = f"at {width_mm:.0f} mm wide" if width_mm else f"as drawn, {width_in * 25.4:.0f} mm wide"
        if tiny:
            yield Finding("LOOK", "text", "the figure", f"{some(len(tiny), 'text')} below {min_pt:g} pt {size}, the smallest {low[0][0]:.1f} pt: "
                                                        + "; ".join(repr(s) for s in dict.fromkeys(tiny[:12]))[:110])
        else:
            yield Finding("NOTE", "text", "the figure", f"smallest text {low[0][0]:.1f} pt {size}" + ("" if width_mm else ". Give --width-mm if it will be printed smaller"))


# ---------------------------------------------------------------- the whole

def check(fig, data=None, width_mm=None, min_pt=6.0, tight=False) -> list:
    """List of findings. `data`: the table behind the figure (anything with len), or {name: number of rows}."""
    rows = data if isinstance(data, dict) else {"the table given": len(data)} if data is not None else {}
    fig.canvas.draw()
    name, out = names(fig), []
    for ax, where in name.items():
        if hasattr(ax, "get_zlim"):
            out.append(Finding("NOTE", "marks", where, "3D panel, not read"))
            continue
        for part in (check_colour, check_points, check_lines, check_bars):
            out.extend(part(ax, where))
    out.extend(check_scales(fig, name))
    out.extend(check_names(name))
    out.extend(check_marks(fig, name, rows))
    out.extend(check_text(fig, name, width_mm, min_pt, tight))
    return sorted(gather(out), key=lambda f: LEVELS.index(f.level))


def gather(found) -> list:
    """The same remark about ten lines or eight panels is one remark."""
    alike = defaultdict(list)
    for f in dict.fromkeys(found):
        alike[(f.level, f.kind, re.sub(r"'[^']*'|[-\d.,]+", "#", f.text), f.where if f.kind in ("scale", "text") else "")].append(f)
    out = []
    for group in alike.values():
        first, panels = group[0], list(dict.fromkeys(f.where for f in group))
        if len(panels) > 1:
            first = first._replace(where=f"{len(panels)} panels, the first {panels[0]}")
        elif len(group) > 1:
            first = first._replace(text=first.text + f" (and {len(group) - 1} more like this)")
        out.append(first)
    return out


def show(found, title="", quiet=False) -> int:
    n = {k: sum(f.level == k for f in found) for k in LEVELS}
    print(f"{title or 'figure'}: {n['LOOK']} to look at, {n['ASK']} to answer")
    for f in found:
        if not (quiet and f.level == "NOTE"):
            print(f"  {f.level:4}  {f.kind:6}  {f.where}: {f.text}")
    return n["LOOK"]


def gate(fig, width_mm=None) -> list:
    """What figure-gate (MIT, pip install figure-gate) finds and this program does not look for. Nothing when it is not installed."""
    try:
        from figure_gate.check_figure import audit
    except ImportError:
        return [Finding("NOTE", "gate", "the figure", "figure-gate is not installed, so colour-blind safety, contrast, line weight and labels on data were not checked")]
    skip = {"Style sheet", "Alt text", "Ink coverage", "Fonts", "Banking", "Type size", "Text collision", "Clipping", "Axis redundancy"}
    scale = width_mm / 25.4 / fig.get_figwidth() if width_mm else None
    try:
        rows = audit(fig, scale)[1]
        return [Finding("LOOK" if state is False else "ASK", "gate", str(name).lower(), str(text).replace("\n", " ")[:200])
                for name, state, text in rows if state is not True and name not in skip]
    except Exception as e:                  # another version may answer in another form; our own remarks must not be lost with it
        return [Finding("NOTE", "gate", "the figure", f"figure-gate stopped ({type(e).__name__}), so colour-blind safety, contrast, line weight and labels on data were not checked")]


def report(fig, **kw) -> list:
    found = check(fig, **kw)
    show(found)
    return found


# ---------------------------------------------------------------- running a script

READERS = {"pandas": ("read_csv", "read_table", "read_excel", "read_parquet", "read_feather", "read_json", "read_pickle", "read_hdf", "read_stata", "read_fwf"),
           "polars": ("read_csv", "read_parquet", "read_excel", "read_json", "read_ipc"),
           "numpy": ("loadtxt", "genfromtxt")}


def watch_readers(source: str, rows: dict):
    """Note how many rows each table had that the script reads through pandas, polars or numpy."""
    for lib, functions in READERS.items():
        if lib != "numpy" and lib not in source and "import" in source and not re.search(r"\b(seaborn|geopandas)\b", source):
            continue
        try:
            module = __import__(lib)
        except ImportError:
            continue
        for fn in functions:
            original = getattr(module, fn, None)
            if original is None:
                continue

            def wrapped(*a, _original=original, **k):
                got = _original(*a, **k)
                try:
                    if len(got) > 1:
                        src = str(a[0]) if a and isinstance(a[0], (str, os.PathLike)) else "a table"
                        rows[os.path.basename(src)[:40]] = max(len(got), rows.get(os.path.basename(src)[:40], 0))
                except TypeError:
                    pass
                return got
            setattr(module, fn, wrapped)


class HELD:
    off = False             # lifted for a moment while a picture for --png is written


def hold_writes(scratch):
    """Send what Python writes to the scratch folder, and let moving and deleting do nothing. Gives the way back."""
    real, real_low, made = builtins.open, os.open, {}

    def away(file, keep):
        """The file in the scratch folder that stands for one the script writes."""
        name = os.path.abspath(os.fsdecode(file))
        if name not in made:
            made[name] = os.path.join(scratch, str(len(made)))
            if keep and os.path.isfile(name):
                with real(name, "rb") as f, real(made[name], "wb") as g:
                    shutil.copyfileobj(f, g)
        return made[name]

    def opened(file, mode="r", *a, **k):
        if not HELD.off and isinstance(file, (str, bytes, os.PathLike)):
            if any(c in str(mode) for c in "wax+"):
                file, mode = away(file, "a" in mode or "+" in mode), mode.replace("x", "w")
                k.pop("opener", None)                       # pathlib of Python 3.9 would open the real file with it
            elif os.path.abspath(os.fsdecode(file)) in made:
                file = away(file, False)
                k.pop("opener", None)
        return real(file, mode, *a, **k)

    def opened_low(file, flags, mode=0o777, **k):
        if not HELD.off and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
            return real_low(away(file, True), (flags | os.O_CREAT) & ~os.O_EXCL, 0o600)
        return real_low(file, flags, mode, **k)

    nothing = lambda *a, **k: None
    swaps = [(builtins, "open", opened), (io, "open", opened), (bz2, "_builtin_open", opened), (os, "open", opened_low)]
    swaps += [(os, fn, nothing) for fn in ("makedirs", "mkdir", "remove", "unlink", "rename", "replace", "rmdir", "truncate", "symlink", "link", "chmod", "utime")]
    old = getattr(pathlib, "_NormalAccessor", None)         # Python 3.9 and 3.10 keep their own copies of these functions there
    swaps += [(old, fn, staticmethod(nothing)) for fn in ("mkdir", "unlink", "rename", "replace", "rmdir", "chmod", "utime", "symlink", "link", "touch") if hasattr(old, fn)]
    if old:
        swaps.append((old, "open", staticmethod(opened if old.open is io.open else opened_low)))
    before = [(where, fn, vars(where)[fn]) for where, fn, _ in swaps if fn in vars(where)]
    for where, fn, new in swaps:
        setattr(where, fn, new)

    def back():
        for where, fn, was in before:
            setattr(where, fn, was)
    return back


def run(script, args, width_mm, min_pt, allow_writes, quiet, png=None) -> int:
    matplotlib.use("Agg", force=True)
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)      # a missing font is reported below, once
    import matplotlib.pyplot as plt
    from matplotlib.figure import Figure
    with open(script, encoding="utf-8", errors="replace") as f:
        source = f.read()
    rows, looks, count, unread, all_colours = {}, 0, 0, 0, defaultdict(dict)
    seen = weakref.WeakKeyDictionary()              # figure -> its number of parts, the name it was saved under, what was found
    watch_readers(source, rows)
    save = Figure.savefig

    def look(fig, title, tight, saved=True):
        nonlocal looks, count, unread
        parts, stem = len(fig.findobj()), title.rsplit(".", 1)[0]
        last = seen.get(fig)
        if last and last[0] == parts and (last[1] == stem or not saved):
            return                                  # saved again in another format, or shown after it was saved
        count += 1
        try:
            found = check(fig, data=dict(rows), width_mm=width_mm, min_pt=min_pt, tight=tight)
            found = sorted(found + gate(fig, width_mm), key=lambda f: LEVELS.index(f.level))
        except Exception as e:          # a figure this program cannot read must not stop the script
            print(f"{title}: could not be read ({type(e).__name__}: {e})")
            found = None
        seen[fig] = parts, stem, found
        if found is None:
            unread += 1
            return
        if last and last[2] == found:
            print(f"{title}: the same remarks as {last[1]}")
            return
        looks += show(found, title, quiet)
        if png:
            HELD.off = True
            try:
                save(fig, os.path.join(png, f"{count}_{stem}.png"), dpi=min(fig.dpi, 150), **({"bbox_inches": "tight"} if tight else {}))
            finally:
                HELD.off = False
        for label, cs in colours(names(fig)).items():
            for c in cs:
                all_colours[label].setdefault(c, title)

    def savefig(fig, fname, *a, **k):
        tight = (k.get("bbox_inches") or matplotlib.rcParams["savefig.bbox"]) == "tight"
        look(fig, os.path.basename(str(fname)) if isinstance(fname, (str, os.PathLike)) else "figure", tight)
        if allow_writes:
            return save(fig, fname, *a, **k)

    def shown(*a, **k):
        for n in plt.get_fignums():
            look(plt.figure(n), f"figure {n}", False, saved=False)

    Figure.savefig, plt.show = savefig, shown
    if png:
        png = os.path.abspath(png)
        os.makedirs(png, exist_ok=True)
    scratch = tempfile.mkdtemp(prefix="figure_check_")
    release = (lambda: None) if allow_writes else hold_writes(scratch)
    old, sys.argv = sys.argv, [script, *args]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    failed = None
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        failed = None if e.code in (0, None) else f"it ended with status {e.code}"
    except Exception as e:
        failed = f"{type(e).__name__}: {e}"
    finally:
        sys.argv = old
    if not count:
        shown()
    release()
    shutil.rmtree(scratch, ignore_errors=True)
    for label, cs in all_colours.items():
        if len(set(cs.values())) > 1:
            print(f"  ASK   scale   between figures: '{label[:40]}' is " + " and ".join(f"{c} in {w}" for c, w in list(cs.items())[:3]))
    if failed:
        hint = "" if allow_writes or "FileNotFound" not in failed else "\nIf it needs a file it had just written, try --allow-writes on a copy."
        print(f"The script stopped before its end, so later figures were not seen. {failed}{hint}")
    elif not count:
        print("The script drew no matplotlib figure.")
    print("Not checked: whether the figure answers its question, and whether the numbers are right. Look at the picture.")
    return 2 if failed or unread or not count else int(bool(looks))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                usage="figure_check.py script.py [options] [-- arguments of the script]")
    p.add_argument("script", help="a Python script that draws with matplotlib (or seaborn, pandas)")
    p.add_argument("--width-mm", type=float, help="width of the figure on the printed page")
    p.add_argument("--min-pt", type=float, default=6.0, help="smallest letter size accepted (default 6)")
    p.add_argument("--png", metavar="DIR", help="write a picture of each figure into this folder, to look at")
    p.add_argument("--allow-writes", action="store_true", help="let the script save its figures and files")
    p.add_argument("--quiet", action="store_true", help="leave out the NOTE lines")
    given = sys.argv[1:]                            # split by hand: older versions of argparse lose what follows --
    at = given.index("--") if "--" in given else len(given)
    a = p.parse_args(given[:at])
    if not os.path.isfile(a.script):
        p.error(f"no such file: {a.script}")
    return run(a.script, given[at + 1:], a.width_mm, a.min_pt, a.allow_writes, a.quiet, a.png)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
