#!/usr/bin/env python3
"""Checks of try_measure.py. Run: python3 test_try_measure.py"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("try_measure.py")
TEMPLATE = SCRIPT.parent.parent / "templates" / "measure_to_try.py"

SMALL = '''
MEASURES = {"mean": lambda x: sum(x) / len(x), "total": sum}
def case(rng):
    return [rng.randint(1, 9) for _ in range(rng.randint(1, 5))]
KNOWN = [("all threes", [3, 3], {"mean": 3})]
CHANGES = [("one more of the same", lambda x, rng: x * 2, "same"), ("never applies", lambda x, rng: None, "up")]
ESTABLISHED = {"total": sum}
NUISANCE = {"rows": len, "total turned round": lambda x: -sum(x)}
'''


def run(*args):
    r = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def block(text, head):
    """The lines under a change or a measure in use, up to the next one."""
    m = re.search(re.escape(head) + r".*?\n((?:     .*\n)*)", text)
    return m.group(1) if m else ""


def main() -> None:
    # The template runs as it is, and each of its three candidates breaks one property and no other.
    code, out, err = run(TEMPLATE)
    assert code == 1 and "3 properties not kept" in out, (out, err)
    for change, loser in (("served sooner", "mean excess"), ("quick questions", "excess per caller"), ("two equal helplines", "excess minutes")):
        part = block(out, next(l.strip() for l in out.splitlines() if change in l and "must" in l))
        assert re.search(rf"{loser}\s+fails in", part) and part.count("fails in") == 1, (change, part)
    assert block(out, "another order: must stay the same").count("holds in all") == 3, out

    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "m.py"
        f.write_text(SMALL)
        code, out, err = run(f, "--cases", 300)
        assert code == 1 and "1 property not kept" in out and "applied to no case" in out, (out, err)
        # The simplest counterexample is a case of one number.
        assert re.search(r"total\s+fails in 300 of 300.*\n\s+\[\d\] gives \d, \[\d, \d\] gives", out), out
        assert re.search(r"total\s+0 %.*nearly the same order turned round", out), out
        # The same numbers for the same seed; a property given up on purpose is not counted.
        assert run(f, "--cases", 300)[1] == out
        f.write_text(SMALL + 'GIVEN_UP = {("total", "one more of the same"): "size is what we ask about"}\n')
        code, out, err = run(f)
        assert code == 0 and "given up: size is what we ask about" in out, (out, err)
        # A wrong known answer is a fault.
        f.write_text(SMALL.replace('{"mean": 3}', '{"mean": 4}'))
        assert "expected 4" in run(f, "--only", "mean")[1]
        # Own cases alone, and files that cannot be used.
        f.write_text('MEASURES = {"m": max}\nCASES = {"first": [1, 2], "second": [5]}\nESTABLISHED = {"min": min}\n')
        code, out, err = run(f)
        assert code == 0 and "2 of them your own" in out, (out, err)
        for text in ("x = 1\n", 'MEASURES = {"m": max}\n', "MEASURES = {\n", 'MEASURES = {"m": lambda x: x["a"]}\nCASES = {"a": [1], "b": [2]}\n'):
            f.write_text(text)
            assert run(f)[0] == 2, text
        assert run(Path(tmp) / "none.py")[0] == 2

        # A change that writes into the case it is given: the case before and after were once the same list, and "n" passed.
        head = 'def case(rng):\n    return [rng.randint(1, 9) for _ in range(rng.randint(2, 6))]\n'
        f.write_text(head + 'MEASURES = {"n": len}\ndef add(x, rng):\n    x.append(1)\n    return x\nCHANGES = [("one more", add, "same")]\n')
        code, out, err = run(f, "--cases", 50)
        assert code == 1 and "fails in 50 of 50" in out, (out, err)
        # A measure that sorts the case for all that come after it is named, not used.
        f.write_text(head + 'def top(x):\n    x.sort()\n    return x[-1]\nMEASURES = {"largest": top, "first": lambda x: x[0]}\n')
        code, out, err = run(f)
        assert code == 2 and '"largest" changes the case it is given' in err, (out, err)
        # Small numbers are judged at their own size, and one that stays infinite stays the same.
        f.write_text(head + 'MEASURES = {"p": lambda x: 0.0}\nKNOWN = [("k", [1], 2e-7)]\n')
        assert run(f)[0] == 1
        f.write_text(head + 'MEASURES = {"p": lambda x: sum(x) * 1e-12}\nCHANGES = [("more", lambda x, rng: x + [5], "same")]\n')
        code, out, err = run(f)
        assert code == 1 and "tell nothing apart" not in out, (out, err)
        f.write_text(head + 'MEASURES = {"p": lambda x: sum(x) / 3 + 0.1}\nCHANGES = [("order", lambda x, rng: rng.sample(x, len(x)), "same")]\n')
        assert run(f)[0] == 0
        f.write_text(head + 'MEASURES = {"p": lambda x: float("inf"), "q": len}\nCHANGES = [("order", lambda x, rng: x[::-1], "same")]\n')
        code, out, err = run(f)
        assert code == 0 and "holds in all" in out, (out, err)
        # Rounding noise around zero is no difference.
        f.write_text('def case(rng):\n    return [rng.random() for _ in range(rng.randint(3, 9))]\nMEASURES = {"gap": lambda x: sum(x) / len(x) - sum(x[::-1]) / len(x) + (len(x) > 8)}\n'
                     'CHANGES = [("order", lambda x, rng: rng.sample(x, len(x)), "same")]\n')
        code, out, err = run(f)
        assert code == 0, (out, err)
        # A file that stops by itself, or holds what cannot be used, is no pass and no traceback.
        for text in ("import sys\nMEASURES = {'n': len}\nsys.exit(0)\n", "MEASURES = {'n': len}\ndef case(rng):\n    return [][3]\n",
                     head + "MEASURES = {'n': len}\nCHANGES = [('x', lambda x, r: x)]\n", head + "MEASURES = {'n': len}\nKNOWN = [('x', [1], None)]\n",
                     head + "MEASURES = [len]\n"):
            f.write_text(text)
            code, out, err = run(f)
            assert code == 2 and "Traceback" not in err and err.strip(), (text, out, err)
    print("try_measure.py: all checks passed")


if __name__ == "__main__":
    main()
