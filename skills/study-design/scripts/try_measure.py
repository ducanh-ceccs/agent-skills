#!/usr/bin/env python3
r"""Try a measure before you trust it: known answers, what must and must not move it, its own settings, and what else it could be.

    try_measure.py my_measure.py
    try_measure.py my_measure.py --cases 5000 --seed 3 --only "gap per caller"

my_measure.py is a Python file you write (copy templates/measure_to_try.py, which holds a complete example and
runs as it is). It names:

    MEASURES     {name: function}   the candidates; each takes a case and gives a number
    case(rng)    a plausible case made at random (rng is a random.Random), or
    CASES        {name: case}       your own cases; both may be given
  and, where you have them:
    ESTABLISHED  {name: function}   the measures in use, to stand beside
    NUISANCE     {name: function}   simple things the measure must not merely repeat, such as the number of rows
    KNOWN        [(label, case, answer)]            answer: a number, or {measure name: number}
    CHANGES      [(label, change, "same" | "up" | "down" | "not up" | "not down")]
                 change(case, rng) gives the changed case, or None where it does not apply
    CHOICES      {keyword: [values]}  settings that you chose yourself; the functions take them as keywords
    GIVEN_UP     {(measure name, label): "reason"}  a property you do without on purpose

What it prints:
  1. The cases with a known answer, and where a measure gives another one.
  2. For each change, whether the measure moves as it must over many random cases, and the simplest case where it does not.
  3. How often two cases change their order when one of your own settings is changed.
  4. How often it puts two cases in the same order as an established measure, and the simplest pair on which they
     disagree: look at that pair and say which of the two is right, and why.
  5. How often it orders them as a nuisance would. Close to 100 % means that it may be measuring that.

What this gives that thinking it through does not: the counterexample you did not think of. Ends with status 0 when
every known answer and every change came out as named or was given up on purpose, 1 when not, 2 when the file cannot
be used. The file is run as a program, so use only one you wrote or read.

What it cannot tell you: whether you named the right properties, whether the random cases look like the real ones, and
whether the number means what you call it. That a measure passes says that it behaves; that it measures the thing needs
evidence from outside it, such as people who judged the same cases, or something it should foretell.
"""
from __future__ import annotations

import argparse
import copy
import inspect
import math
import random
import re
import runpy
import sys
from pathlib import Path

WANT = {
    "same": ("stay the same", lambda a, b, t: a == b or abs(b - a) <= t),
    "up": ("go up", lambda a, b, t: b > a + t),
    "down": ("go down", lambda a, b, t: b < a - t),
    "not up": ("not go up", lambda a, b, t: b <= a + t),
    "not down": ("not go down", lambda a, b, t: b >= a - t),
}


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def show(case, limit: int = 110) -> str:
    text = re.sub(r"-?\d+\.\d{4,}(?:e-?\d+)?", lambda m: num(float(m.group())), repr(case))
    return text if len(text) <= limit else text[:limit - 20] + " ... " + text[-12:]


def num(x: float) -> str:
    return f"{x:.4g}"


def value(f, case, name: str) -> float:
    try:
        v = float(f(case))
    except Exception as e:
        stop(f'"{name}" fails on the case {show(case)}: {type(e).__name__}: {e}')
    if math.isnan(v):
        stop(f'"{name}" gives no number (nan) on the case {show(case)}; say in the function what it should be there')
    return v


def largest(values) -> float:
    return max((abs(v) for v in values if math.isfinite(v)), default=0.0)


def tolerance(a: float, b: float, scale: float) -> float:
    """What rounding alone can do to two numbers of a measure whose largest value is `scale`."""
    return max(1e-9 * largest((a, b)), 1e-12 * scale)


def first_look(f, cases: list, name: str) -> list[float]:
    """The measure on every case. One that changes the case it is given would spoil it for all that come after."""
    out = []
    for c in cases:
        before = repr(c)
        out.append(value(f, c, name))
        if repr(c) != before:
            stop(f'"{name}" changes the case it is given ({show(c)}). Let it work on a copy, such as sorted(x) in place of x.sort()')
    return out


def entries(got: dict, name: str, size: int) -> list:
    """The entries of KNOWN or CHANGES."""
    found = got.get(name) or []
    if any(not isinstance(e, (tuple, list)) or len(e) != size for e in found):
        stop(f"{name}: each entry holds {size} things, see --help")
    return found


def order(a: float, b: float, scale: float) -> int:
    return 0 if a == b or abs(a - b) <= tolerance(a, b, scale) else (1 if a > b else -1)


def pairs_of(n: int, rng: random.Random, most: int) -> list[tuple[int, int]]:
    if n * (n - 1) // 2 <= most:
        return [(i, j) for i in range(n) for j in range(i)]
    out = set()
    while len(out) < most:
        i, j = rng.randrange(n), rng.randrange(n)
        if i != j:
            out.add((max(i, j), min(i, j)))
    return sorted(out)


def agreement(u: list[float], v: list[float], pairs: list[tuple[int, int]]) -> tuple[float | None, float, list[tuple[int, int]]]:
    """Share of pairs put in the same order among those that both tell apart, share that v calls equal and u does not,
    and the pairs on which they disagree (opposite order, or equal for v only)."""
    same = opposite = tied = 0
    differ, x, y = [], largest(u), largest(v)
    for i, j in pairs:
        a, b = order(u[i], u[j], x), order(v[i], v[j], y)
        if a and b:
            same += a == b
            opposite += a != b
        elif a and not b:
            tied += 1
        if a and a != b:
            differ.append((i, j))
    both = same + opposite
    return (same / both if both else None), tied / len(pairs), differ


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path, metavar="my_measure.py")
    ap.add_argument("--cases", type=int, default=2000, metavar="N", help="random cases to try (default 2000)")
    ap.add_argument("--seed", type=int, default=1, metavar="N", help="start of the random numbers (default 1); try a second one before you rely on a pass")
    ap.add_argument("--only", action="append", metavar="NAME", help="try only this measure (may be repeated)")
    a = ap.parse_args()
    if not a.file.is_file():
        stop(f"{a.file}: no such file")
    sys.path.insert(0, str(a.file.resolve().parent))
    try:
        got = runpy.run_path(str(a.file))
    except SystemExit:
        stop(f"{a.file}: ends the program itself (sys.exit), so nothing was tried")
    except Exception as e:
        stop(f"{a.file}: could not be run ({type(e).__name__}: {e})")
    measures = got.get("MEASURES")
    if not measures or not isinstance(measures, dict):
        stop(f"{a.file}: names no MEASURES {{name: function}}")
    if a.only:
        missing = [n for n in a.only if n not in measures]
        if missing:
            stop(f"no measure called {', '.join(missing)}; there are {', '.join(measures)}")
        measures = {n: f for n, f in measures.items() if n in a.only}
    rng = random.Random(a.seed)
    make, named = got.get("case"), dict(got.get("CASES") or {})
    if not make and not named:
        stop(f"{a.file}: names neither case(rng) nor CASES")
    label = {}
    cases = []
    for k, c in named.items():
        label[len(cases)] = k
        cases.append(c)
    if make:
        try:
            cases += [make(rng) for _ in range(max(2, a.cases))]
        except Exception as e:
            stop(f"case(rng) fails: {type(e).__name__}: {e}")
    title = lambda i: f"{label[i]} {show(cases[i], 70)}" if i in label else show(cases[i])
    given_up = got.get("GIVEN_UP") or {}
    unknown = [k for k in given_up if k[0] not in got["MEASURES"]]
    if unknown:
        stop(f"GIVEN_UP names a measure that is not there: {unknown[0][0]}")
    faults = 0
    width = max(map(len, measures))
    values = {n: first_look(f, cases, n) for n, f in measures.items()}
    print(f"{len(cases)} cases" + (f", {len(named)} of them your own" if named else "") + f", for instance {show(cases[-1])}")
    scale = {n: largest(v) for n, v in values.items()}
    flat = [n for n, v in values.items() if order(min(v), max(v), scale[n]) == 0]
    if flat:
        print(f"These give the same number for every case and tell nothing apart: {', '.join(flat)}")

    known, changes = entries(got, "KNOWN", 3), entries(got, "CHANGES", 3)
    if known:
        print("\n1. Cases with a known answer")
        for what, c, answer in known:
            print(f"   {what}: {show(c)}")
            for n, f in measures.items():
                if isinstance(answer, dict) and n not in answer:
                    continue
                want, v = answer[n] if isinstance(answer, dict) else answer, value(f, c, n)
                try:
                    want = float(want)
                except (TypeError, ValueError):
                    stop(f'KNOWN, "{what}": the answer is a number or {{measure name: number}}, not {want!r}')
                fits = v == want or abs(v - want) <= (1e-6 * abs(want) or 1e-9)
                if not fits and (n, what) not in given_up:
                    faults += 1
                print(f"     {n:<{width}}  {num(v)}" + ("" if fits else f", expected {num(want)}" + (f" (given up: {given_up[n, what]})" if (n, what) in given_up else "  <-- not as expected")))

    if changes:
        print("\n2. What must move it, and what must not")
        for what, change, wanted in changes:
            if wanted not in WANT:
                stop(f'CHANGES, "{what}": the last entry is one of {", ".join(WANT)}, not {wanted!r}')
            says, holds = WANT[wanted]
            tried = []
            for c in cases:
                try:
                    new = change(copy.deepcopy(c), rng)     # so that a change may write into what it is given
                except Exception as e:
                    stop(f'the change "{what}" fails on the case {show(c)}: {type(e).__name__}: {e}')
                if new is not None:
                    tried.append((c, new))
            print(f"   {what}: must {says}" + ("" if tried else "; it applied to no case, so nothing was tried"))
            for n, f in measures.items():
                broken = []
                for c, new in tried:
                    v, w = value(f, c, n), value(f, new, n)
                    if not holds(v, w, tolerance(v, w, scale[n])):
                        broken.append((len(repr(c)), c, new, v, w))
                if not tried:
                    continue
                if not broken:
                    print(f"     {n:<{width}}  holds in all {len(tried)}")
                    continue
                on_purpose = given_up.get((n, what))
                faults += not on_purpose
                _, c, new, v, w = min(broken, key=lambda b: b[0])
                print(f"     {n:<{width}}  fails in {len(broken)} of {len(tried)}" + (f", given up: {on_purpose}" if on_purpose else "  <--"))
                print(f"     {'':<{width}}  {show(c)} gives {num(v)}, {show(new)} gives {num(w)}")

    few = pairs_of(len(cases), rng, 20000) if len(cases) > 1 else []
    if got.get("CHOICES") and few:
        print("\n3. Your own settings: how often two cases change their order")
        for word, settings in got["CHOICES"].items():
            for n, f in measures.items():
                try:
                    takes = word in inspect.signature(f).parameters
                except (TypeError, ValueError):
                    takes = False
                if not takes:
                    print(f"     {n:<{width}}  has no setting called {word}")
                    continue
                parts = []
                for s in settings:
                    other = [value(lambda c, f=f, s=s: f(c, **{word: s}), c, n) for c in cases]
                    turned, top = 0, largest(other)
                    for i, j in few:
                        turned += order(values[n][i], values[n][j], scale[n]) * order(other[i], other[j], top) < 0
                    parts.append(f"{word}={s}: {100 * turned / len(few):.0f} %")
                print(f"     {n:<{width}}  " + ", ".join(parts))

    for number, key, heading in ((4, "ESTABLISHED", "Beside the measures in use"), (5, "NUISANCE", "What else it could be")):
        others = got.get(key) or {}
        if not others or not few:
            continue
        print(f"\n{number}. {heading}: share of pairs of cases put in the same order")
        for o, g in others.items():
            theirs = first_look(g, cases, o)
            print(f"   {o}")
            for n in measures:
                if n == o:
                    continue
                same, tied, differ = agreement(values[n], theirs, few)
                said = "never both tell a pair apart" if same is None else f"{100 * same:.0f} %" + \
                    (f"; {100 * tied:.0f} % of all pairs are equal for {o} and not for this one" if tied >= 0.005 else "")
                if key == "NUISANCE" and same is not None and max(same, 1 - same) >= 0.95:
                    said += "  <-- nearly the same order" + (" turned round" if same < 0.5 else "")
                print(f"     {n:<{width}}  {said}")
                if key == "ESTABLISHED" and differ:
                    i, j = min(differ, key=lambda p: (len(repr(cases[p[0]])) + len(repr(cases[p[1]]))))
                    print(f"     {'':<{width}}  they disagree on {title(i)} ({o} {num(theirs[i])}, this {num(values[n][i])})")
                    print(f"     {'':<{width}}  and {title(j)} ({o} {num(theirs[j])}, this {num(values[n][j])})")

    print(f"\n{faults} propert{'y' if faults == 1 else 'ies'} not kept." + (" Repair the measure, or decide to do without the property and say so (GIVEN_UP) and where that will mislead." if faults
          else " Next: evidence from outside the measure that it follows the thing you name it after."))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
