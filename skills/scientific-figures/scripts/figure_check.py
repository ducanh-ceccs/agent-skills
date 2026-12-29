#!/usr/bin/env python3
"""What did the drawing do to the data? Reads a matplotlib figure and lists what nobody can see by looking at it.

    python3 figure_check.py plot.py --png seen/          run a plotting script; report on each figure, and put a picture of it in seen/
    python3 figure_check.py plot.py --width-mm 85        and judge line and letter size at the width it will be printed
    python3 figure_check.py plot.py -- --year 2024       arguments after -- go to the script

or, inside your own code, before saving:   from figure_check import report; report(fig)

  colour   values beyond the ends of a colour scale, all painted alike; blank cells that look like the lowest value
  cut      points outside the axes; bars whose foot or top is cut off; error bars, bands and step histograms that run off
  gap      missing values, single values that vanish between two gaps, a line drawn straight across missing steps
  zero     exact zeros far below everything else (none, or not measured?); values a log axis has no place for
  scale    panels with the same label whose ranges differ by more than a quarter
  gate     colours some readers cannot tell apart, letter size, text on text, labels on data, pies, 3D, two scales in one frame: from
           figure-gate (MIT, `pip install figure-gate`), when it is installed in the same Python

LOOK  the figure hides or changes something and does not say so.
ASK   may well be intended. Be able to answer, or tell the reader.
NOTE  a fact to have in mind.

It sees only what is in the figure: rows dropped before plotting show up at most as a gap, and images that are already coloured (RGB),
3D axes and other plotting libraries are not read. It cannot tell whether the figure answers its question or whether the numbers are
right. So look at the picture as well: names that overlap, a band nobody explains and an odd shape are seen there at once.

The script runs as it always does, except that its figures are not saved; films, buffers and files it opened itself are. plt.show() closes
the figures, as a window does. Figures drawn in processes that the script starts anew (subprocess, joblib) are not seen. Other files it writes are written, so run only a script you
wrote or read. Needs matplotlib and numpy. Status, by how each file was left at the end, 0: no LOOK. 1: at least one. 2: the script failed
or drew nothing, or a figure could not be read.
"""
from __future__ import annotations

import argparse
import io
import logging
import os
import re
import runpy
import sys
import tempfile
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
    """Maps and diagrams: lines there are outlines, and running off the frame is normal. Two named axes of one unit (observed and modelled) are neither."""
    named = [s.strip() for s in (ax.get_xlabel(), ax.get_ylabel())]
    plot = all(named) and not re.search(r"(?i)\b(lon|lat|east|north)", " ".join(named))
    return type(ax).__name__ == "GeoAxes" or not isinstance(ax.get_aspect(), str) and not plot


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


def bar_of(art, ax):
    """The colour bar that speaks for this map: its own, or one of another map with the same colours and ends."""
    if getattr(art, "colorbar", None) is not None:
        return art.colorbar
    for other in panels(getattr(ax.figure, "figure", None) or ax.figure):
        bar = getattr(other, "_colorbar", None)
        if bar is not None and bar.cmap.name == art.cmap.name and (bar.norm is art.norm or type(bar.norm) is type(art.norm) and (bar.norm.vmin, bar.norm.vmax) == (art.norm.vmin, art.norm.vmax)):
            return bar
    return None


def check_contours(ax, where):
    """Filled contours leave what lies beyond the first and the last level unpainted."""
    for cs in ax.collections:
        if cs.get_visible() and getattr(cs, "filled", False) and hasattr(cs, "zmax"):
            for side, past, end, reach in (("max", cs.zmax > max(cs.levels), max(cs.levels), cs.zmax), ("min", cs.zmin < min(cs.levels), min(cs.levels), cs.zmin)):
                if past and cs.extend not in ("both", side):
                    yield Finding("LOOK", "colour", where, f"the filled contours end at {num(end)} and the data go to {num(reach)}: what lies beyond is left blank")


def check_colour(ax, where):
    yield from check_contours(ax, where)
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
        bar = bar_of(art, ax)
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
                          f"{side} colour" + (", and the pointed end of the colour bar says so" if said else ", and the colour bar has no pointed end to say so"))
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
        marked = ln.get_marker() not in (None, "None", "", " ")
        if x.size != y.size or x.size < (3 if str(ln.get_label()).startswith("_") and not marked else 1):
            continue
        name = label_of(ln, i, "line")
        joined = ln.get_linestyle() not in ("None", "none", "", " ")
        ok = np.isfinite(x) & np.isfinite(y)
        k = int((~ok).sum())
        if k and ok.any() and (k < x.size * 0.6 or not str(ln.get_label()).startswith("_")):   # more than that in a line without a name is a pen being lifted, as in outlines and whiskers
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


def check_areas(ax, where):
    """Error bars, bands and step histograms that run off the axis. An area that leaves it at both ends is a background."""
    whiskers = [c for box in ax.containers if type(box).__name__ == "ErrorbarContainer" for c in box[2]]
    areas = [c for c in ax.collections if type(c).__name__ in ("PolyCollection", "FillBetweenPolyCollection") and c.get_array() is None]
    areas += [p for p in ax.patches if type(p).__name__ == "Polygon"]
    lo, hi = sorted(ax.get_ylim())
    for noun, arts in (("error bar", whiskers), ("band or area", areas)):
        ends = [(np.nanmin(y), np.nanmax(y)) for a in arts if a.get_visible() and (a.get_transform() if noun == "error bar" or hasattr(a, "get_paths") else a.get_data_transform()).contains_branch(ax.transData)
                for path in (a.get_paths() if hasattr(a, "get_paths") else [a.get_path()]) for y in [floats(path.vertices[:, 1])] if np.isfinite(y).any()]
        past = [(a < lo - 0.02 * (hi - lo), b > hi + 0.02 * (hi - lo)) for a, b in ends]
        off = [e for e, (under, over) in zip(ends, past) if (under or over if noun == "error bar" else under != over)]
        if off and not is_drawing(ax):
            yield Finding("ASK", "cut", where, f"{some(len(off), noun)} of {len(ends)} run{'s' * (len(off) == 1)} beyond the y axis ({num(lo)} to {num(hi)}), as far as "
                                               f"{num(max((v for e in off for v in e), key=lambda v: abs(v - (lo + hi) / 2)))}. Does the reader see that it goes on?")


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
    if (ax.yaxis if axis == "y" else ax.xaxis).get_scale() == "log" and (end <= 0).any():
        yield Finding("LOOK", "zero", where, f"{some(int((end <= 0).sum()), 'bar')} of 0 or less, for which a log axis has no place")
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


# ---------------------------------------------------------------- the whole

def check(fig, width_mm=None) -> list:
    """List of findings."""
    fig.canvas.draw()
    if not panels(fig) and len(fig.get_children()) < 2:
        return [Finding("LOOK", "gap", "the figure", "nothing is drawn in it. Was it saved after plt.show(), which closes the one that was drawn?")]
    name, out = names(fig), []
    for ax, where in name.items():
        if hasattr(ax, "get_zlim"):
            out.append(Finding("NOTE", "scale", where, "3D panel, not read"))
            continue
        for part in (check_colour, check_points, check_lines, check_bars, check_areas):
            out.extend(part(ax, where))
    out.extend(check_scales(fig, name))
    return sorted(gather(out) + gate(fig, width_mm), key=lambda f: LEVELS.index(f.level))


def gather(found) -> list:
    """The same remark about ten lines or eight panels is one remark."""
    alike = defaultdict(list)
    for f in dict.fromkeys(found):
        alike[(f.level, f.kind, re.sub(r"'[^']*'|[-\d.,]+", "#", f.text), f.where if f.kind == "scale" else "")].append(f)
    out = []
    for group in alike.values():
        first, panels = group[0], list(dict.fromkeys(f.where for f in group))
        if len(panels) > 1:
            first = first._replace(where=f"{len(panels)} panels ({', '.join(panels[:4])}{', ...' if len(panels) > 4 else ''}), with the numbers of the first")
        elif len(group) > 1:
            first = first._replace(text=first.text + f" (and {len(group) - 1} more like this)")
        out.append(first)
    return out


def show(found, title="") -> int:
    n = {k: sum(f.level == k for f in found) for k in LEVELS}
    print(f"{title or 'figure'}: {n['LOOK']} to look at, {n['ASK']} to answer")
    for f in found:
        print(f"  {f.level:4}  {f.kind:6}  {f.where}: {f.text}")
    return n["LOOK"]


def gate(fig, width_mm=None) -> list:
    """What figure-gate (MIT, pip install figure-gate) finds and this program does not look for. Nothing when it is not installed."""
    try:
        from figure_gate.check_figure import audit
    except ImportError:
        return [Finding("NOTE", "gate", "the figure", "figure-gate is not installed, so colour-blind safety, letter size, text on text and labels on data were not checked")]
    skip = {"Style sheet", "Alt text", "Ink coverage", "Fonts", "Banking", "Axis redundancy"}
    scale = width_mm / 25.4 / fig.get_figwidth() if width_mm else None
    try:
        rows = audit(fig, scale)[1]
        return [Finding("LOOK" if state is False else "ASK", "gate", str(name).lower(), str(text).replace("\n", " ")[:200])
                for name, state, text in rows if state is not True and name not in skip]
    except Exception as e:                  # another version may answer in another form; our own remarks must not be lost with it
        return [Finding("NOTE", "gate", "the figure", f"figure-gate stopped ({type(e).__name__}), so colour-blind safety, letter size, text on text and labels on data were not checked")]


def report(fig, **kw) -> list:
    found = check(fig, **kw)
    show(found)
    return found


# ---------------------------------------------------------------- running a script

def run(script, args, width_mm=None, png=None) -> int:
    matplotlib.use("Agg", force=True)
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    import matplotlib.pyplot as plt
    from matplotlib.figure import Figure
    from matplotlib.backend_bases import FigureCanvasBase
    from matplotlib.backends.backend_pdf import PdfPages
    save, nameless, busy, me = Figure.savefig, 0, False, os.getpid()
    elsewhere = tempfile.TemporaryFile("a+")        # what a process that the script forks off found
    numbered = weakref.WeakKeyDictionary()          # the name of a figure that has no file
    left, last = {}, weakref.WeakKeyDictionary()    # what the last look at each file, and at each figure, found; None when it could not be read
    said, pictures = {}, {}                         # by path without its ending: the remarks printed last, and the picture

    def look(fig, path, **k):
        """Every save is looked at, so a file saved again counts as it was left. The same remarks about the same file are not printed twice."""
        nonlocal busy
        stem, ending = os.path.splitext(os.path.abspath(path))
        stem, title = stem if ending[1:].lower() in fig.canvas.get_supported_filetypes() else stem + ending, min(path, os.path.relpath(path), key=len)      # "alpha=0.5" has no ending
        try:
            found = check(fig, width_mm)
            if stem not in said or said[stem] != found:
                show(found, title + (", saved again" if stem in said else ""))
            said[stem] = found
        except Exception as e:                      # a figure this program cannot read must not stop the script
            found = None
            print(f"{title}: could not be read ({type(e).__name__}: {e})")
        left[os.path.abspath(path)] = last[fig] = found
        if os.getpid() != me:
            elsewhere.write("unread\n" if found is None else "LOOK\n" if any(f.level == "LOOK" for f in found) else "")
            elsewhere.flush()
            sys.stdout.flush()                      # a pool ends its processes without asking
        if png:
            name = os.path.basename(stem)
            while pictures.setdefault(name, stem) != stem:                        # another file of this name in another folder
                name += "_"
            os.makedirs(png, exist_ok=True)
            busy = True
            try:
                save(fig, os.path.join(png, f"{name}.png"), dpi=min(fig.dpi, 150), **k)
            finally:
                busy = False

    def known(fig):
        """Was it looked at as it is now?"""
        try:
            return fig in last and last[fig] == check(fig, width_mm)
        except Exception:
            return last.get(fig, 0) is None

    def savefig(fig, fname, *a, **k):
        nonlocal nameless, busy
        if isinstance(fname, (str, os.PathLike)):
            return look(fig, os.fspath(fname), bbox_inches=k.get("bbox_inches"))
        if isinstance(fname, PdfPages) or not known(fig):                         # a page of a PDF, a buffer, a frame that brings something new: a figure of its own
            nameless += 1
            look(fig, f"figure without a file name {nameless}", bbox_inches=k.get("bbox_inches"))
        if not isinstance(fname, PdfPages):                                       # a buffer, a film or a file the script holds open: it goes on with what is in it
            busy = True
            try:
                return save(fig, fname, *a, **k)
            finally:
                busy = False

    def print_figure(canvas, filename, *a, **k):
        """Below savefig, and called by itself in some scripts."""
        return printed(canvas, filename, *a, **k) if busy else savefig(canvas.figure, filename, *a, **k)

    def by_number(n, fig):
        if fig not in numbered:                                                   # the number is given again once a figure is closed
            same = sum(x.split(",")[0] == f"figure {n}" for x in names_given)
            names_given.append(f"figure {n}" + (f", number {same + 1} of this name" if same else ""))
            numbered[fig] = names_given[-1]
        look(fig, numbered[fig])

    def shown(*a, **k):
        for n in plt.get_fignums():
            if not known(plt.figure(n)):
                by_number(n, plt.figure(n))
        if k.get("block", a[0] if a else None) is not False:
            plt.close("all")                                                      # as a window does that the reader has closed: what is drawn next is a new figure

    pages = PdfPages.__init__
    PdfPages.__init__ = lambda self, filename, *a, **k: pages(self, io.BytesIO(), *a, **k)      # older versions empty the file when they open it
    png = os.path.abspath(png) if png else None
    names_given, printed = [], FigureCanvasBase.print_figure
    Figure.savefig, FigureCanvasBase.print_figure, plt.show = savefig, print_figure, shown
    sys.argv = [script, *args]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    failed = ""
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        failed = "" if e.code in (0, None) else f"it ended with status {e.code}"
    except Exception as e:
        failed = f"{type(e).__name__}: {e}"
    for n in plt.get_fignums():                     # never saved nor shown in a way this program sees
        if plt.figure(n) not in last:
            print(f"figure {n} was left open, neither shown nor saved by savefig:")
            by_number(n, plt.figure(n))
    elsewhere.seek(0)
    others = elsewhere.read().split()
    if failed:
        print(f"The script stopped before its end, so later figures were not seen. {failed}")
    elif not left and not others:
        print("The script drew no matplotlib figure.")
    print("Not checked: whether the figure answers its question, and whether the numbers are right. Look at the picture.")
    return 2 if failed or not left and not others or None in left.values() or "unread" in others else int("LOOK" in others or any(f.level == "LOOK" for found in left.values() for f in found))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                usage="figure_check.py script.py [options] [-- arguments of the script]")
    p.add_argument("script", help="a Python script that draws with matplotlib (or seaborn, pandas)")
    p.add_argument("--width-mm", type=float, help="width of the figure on the printed page")
    p.add_argument("--png", metavar="DIR", help="put a picture of each figure into this folder, to look at")
    given = sys.argv[1:]                            # split by hand: older versions of argparse lose what follows --
    at = given.index("--") if "--" in given else len(given)
    a = p.parse_args(given[:at])
    if not os.path.isfile(a.script):
        p.error(f"no such file: {a.script}")
    return run(a.script, given[at + 1:], a.width_mm, a.png)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
