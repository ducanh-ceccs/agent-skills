#!/usr/bin/env python3
"""Checks of stamp.py on invented files. Run: python3 test_stamp.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

STAMP = Path(__file__).with_name("stamp.py")


def run(*args, cwd, env=None):
    r = subprocess.run([sys.executable, str(STAMP), *args], cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def record_of(path):
    return json.loads(Path(path).read_text())["stamp"]


def faults_met_on_real_folders(d: Path) -> None:
    """One invented miniature for each fault that turned up when the script was tried on real work."""
    for name, text in [("visits.csv", "day,n\n1,4\n"), ("rooms.csv", "room\nA\n"), ("count.py", "print(1)\n"), ("table.csv", "n\n4\n")]:
        (d / name).write_text(text)

    # `check` says what it compared and what it cannot know, and `uses` gives one path per line and a status.
    (d / "table.png").write_text("picture")
    assert run("write", "table.csv", "table.png", "--input", "visits.csv", cwd=d)[0] == 0
    code, out = run("check", "table.csv", cwd=d)
    assert code == 0 and "3 files by checksum, 0 by size and date only" in out and "says nothing about whether the result is right" in out, out
    code, out = run("uses", "visits.csv", cwd=d)
    assert code == 0 and out.split() == ["table.csv", "table.png"], out
    code, out = run("uses", "rooms.csv", cwd=d)
    assert code == 1 and "no stamped result" in out, (code, out)

    # A stamp file that is not JSON, or not shaped like a stamp, is named and does not stop the other checks.
    (d / "more").mkdir()
    (d / "more" / "list.csv").write_text("x\n")
    assert run("write", "more/list.csv", "--input", "visits.csv", cwd=d)[0] == 0
    (d / "broken.provenance.json").write_text("{half")
    (d / "odd.provenance.json").write_text('{"stamp": {"outputs": "list.csv"}}')
    code, out = run("check", ".", cwd=d)
    assert code == 1 and "broken.provenance.json: cannot be read as a stamp" in out and "odd.provenance.json: cannot be read as a stamp" in out, out
    assert "Traceback" not in out and "list.provenance.json: note" in out, out
    code, out = run("uses", "visits.csv", cwd=d)
    assert code == 0 and "could not be read and were left out: 2 (broken.provenance.json, odd.provenance.json)" in out and "list.csv" in out, out
    code, out = run("write", "broken.csv", "--input", "visits.csv", cwd=d)
    assert code != 0, out
    (d / "broken.csv").write_text("x\n")
    code, out = run("write", "broken.csv", "--input", "visits.csv", cwd=d)
    assert code != 0 and "left as it is" in out and (d / "broken.provenance.json").read_text() == "{half", out
    (d / "broken.provenance.json").unlink()
    (d / "odd.provenance.json").unlink()

    # A result named as its own input, and a folder given as a result, are refused with the reason.
    code, out = run("write", "table.csv", "--input", "./table.csv", cwd=d)
    assert code != 0 and "its own input" in out, out
    code, out = run("write", "more", "--input", "visits.csv", cwd=d)
    assert code != 0 and "a folder cannot be stamped" in out, out

    # A link is stamped under its own name, and pointing it at another file shows up as a change.
    (d / "visits_b.csv").write_text("day,n\n1,5\n")
    try:
        os.symlink("visits.csv", d / "current.csv")
        os.symlink("table.csv", d / "latest.csv")
    except OSError:
        pass
    else:
        code, out = run("write", "latest.csv", "--input", "current.csv", cwd=d)
        assert code == 0 and (d / "latest.provenance.json").exists(), out
        assert run("check", "latest.csv", cwd=d)[0] == 0
        (d / "current.csv").unlink()
        os.symlink("visits_b.csv", d / "current.csv")
        code, out = run("check", "latest.csv", cwd=d)
        assert code == 1 and "input has changed: current.csv" in out, (code, out)

    # Results moved without an input that lies outside their folder: said to be not found, with the likely reason.
    (d / "report").mkdir()
    (d / "report" / "fig.csv").write_text("y\n")
    assert run("write", "report/fig.csv", "--input", "visits.csv", cwd=d)[0] == 0
    assert run("check", "report", cwd=d)[0] == 0
    (d / "away").mkdir()
    shutil.move(str(d / "report"), str(d / "away" / "report"))
    code, out = run("check", "away/report", cwd=d)
    assert code == 1 and "input is not found: ../visits.csv (it lies outside the stamped folder" in out, (code, out)

    # A file above the limit is compared by size and date, to the nanosecond, and the output says content was not read.
    (d / "big.bin").write_text("aaaaa")
    assert run("write", "table.csv", "--input", "big.bin", "--limit", "4", cwd=d)[0] == 0
    code, out = run("check", "table.csv", cwd=d)
    assert code == 0 and "note: input compared by size and date only: big.bin" in out and "1 by size and date only" in out, out
    before = (d / "big.bin").stat()
    (d / "big.bin").write_text("bbbbb")
    os.utime(d / "big.bin", ns=(before.st_atime_ns, before.st_mtime_ns + 1000))   # same size, same second
    code, out = run("check", "table.csv", cwd=d)
    assert code == 1 and "input has another size or date (content not compared): big.bin" in out, (code, out)

    # Accents written composed in the stamp and decomposed on disk (as after a copy to some systems) still match.
    composed, apart = unicodedata.normalize("NFC", "caf\u00e9.csv"), unicodedata.normalize("NFD", "caf\u00e9.csv")
    (d / composed).write_text("cups\n3\n")
    (d / "menu list.csv").write_text("x\n")
    assert run("write", "menu list.csv", "--input", composed, cwd=d)[0] == 0
    (d / composed).rename(d / apart)
    if not (d / composed).exists():   # a file system that keeps the two spellings apart
        code, out = run("check", "menu list.csv", cwd=d)
        assert code == 0 and "not found" not in out, (code, out)
        assert "menu list.csv" in run("uses", apart, cwd=d)[1]

    # Secrets written as NAME=value and inside a URL are masked too. A short flag is not, and the docstring says so.
    command = "DB_PASSWORD=pw111 fetch --password=pw222 --from https://ann:pw333@example.org/x --api-key pw444"
    assert run("write", "table.csv", "--input", "visits.csv", "--command", command, cwd=d)[0] == 0
    text = (d / "table.provenance.json").read_text()
    assert not any(x in text for x in ("pw111", "pw222", "pw333", "pw444")) and "https://ann:***@example.org/x" in text, text

    # Git: names with spaces or accents and renamed files are listed as they are, and "no git" is told apart.
    if shutil.which("git"):
        g = d / "repo"
        (g / "lib").mkdir(parents=True)
        for name in ("run.py", "lib/first name.py", "lib/b\u1ea3ng.py", "lib/old.py", "lib/same.py"):
            (g / name).write_text("x = 1\n")
        (g / "out.csv").write_text("y\n")
        ident = ["-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false"]
        for args in (["init", "-q"], ["add", "run.py", "lib"], [*ident, "commit", "-q", "-m", "start"]):
            subprocess.run(["git", *args], cwd=g, check=True, capture_output=True)
        assert run("write", "out.csv", "--script", "run.py", cwd=g)[0] == 0
        assert record_of(g / "out.provenance.json")["script"]["script_state"] == "as committed"
        for name in ("lib/first name.py", "lib/b\u1ea3ng.py"):
            (g / name).write_text("x = 2\n")
        subprocess.run(["git", "mv", "lib/old.py", "lib/new.py"], cwd=g, check=True, capture_output=True)
        assert run("write", "out.csv", "--script", "lib/first name.py", cwd=g)[0] == 0
        script = record_of(g / "out.provenance.json")["script"]
        assert script["script_state"] == "changed since the commit" and script["other_changed_code"] == ["lib/b\u1ea3ng.py", "lib/new.py"], script
        # The same folder with no git program to call: the stamp says the state is not known, and check repeats it.
        bare = d / "bin"
        bare.mkdir()
        assert run("write", "out.csv", "--script", "run.py", cwd=g, env={"PATH": str(bare)})[0] == 0
        assert "git could not be run" in record_of(g / "out.provenance.json")["script"]["reason"]
        code, out = run("check", "out.csv", cwd=g)
        assert code == 0 and "note: git could not be run" in out, (code, out)
    code, out = run("write", "table.csv", "--script", "count.py", cwd=d)
    code, out = run("check", "table.csv", cwd=d)
    assert code == 0 and ("note: script is not in a git repository" in out or "note: script was not committed" in out or "note: git could not be run" in out), out


def several_writers(d: Path) -> None:
    """Many sessions at once, a session in another locale, a file nobody may read, secrets with spaces, somebody else's git."""
    (d / "in.csv").write_text("x\n")
    names = [f"run.e{k:02d}" for k in range(16)]
    for n in names:
        (d / n).write_text(n)
    for _ in range(3):
        together = [subprocess.Popen([sys.executable, str(STAMP), "write", n, "--input", "in.csv"], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in names]
        said = [p.communicate()[0] for p in together]
        record = json.loads((d / "run.provenance.json").read_text())
        kept = [o["path"] for b in [record["stamp"], *record["earlier"]] for o in b["outputs"]]
        assert sorted(kept) == names, (len(kept), said)
    assert not [p.name for p in d.iterdir() if p.name.startswith(".")]                     # nothing left beside it
    # A locale without UTF-8 does not empty the record, and a link to it stays a link.
    (d / "far").mkdir()
    (d / "run.provenance.json").rename(d / "far" / "r.json")
    os.symlink("far/r.json", d / "run.provenance.json")
    plain = dict(os.environ, PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", LC_ALL="POSIX")
    run("write", names[0], "--input", "in.csv", "--note", "caf\u00e9", cwd=d, env=plain)
    assert (d / "run.provenance.json").is_symlink() and len(json.loads((d / "far" / "r.json").read_text(encoding="utf-8"))["earlier"]) == 15
    # A stamp that is no table is refused, an input that may not be read is named and the rest is still compared.
    (d / "t.csv").write_text("1\n")
    (d / "t.provenance.json").write_text('{"stamp": "yes"}')
    code, out = run("write", "t.csv", cwd=d)
    assert code != 0 and "left as it is" in out, out
    (d / "t.provenance.json").unlink()
    assert run("write", "t.csv", "--input", "in.csv", cwd=d)[0] == 0
    (d / "in.csv").chmod(0)
    if not os.access(d / "in.csv", os.R_OK):                                              # not so for the administrator
        code, out = run("check", "t.csv", cwd=d)
        assert code == 1 and "input cannot be read: in.csv (Permission denied)" in out and "no script recorded" in out, out
    (d / "in.csv").chmod(0o644)
    # A secret with a space in it, typed in quotes or passed as one argument.
    run("write", "t.csv", "--command", """fetch --password "correct horse" --token='kilo lima' --n 3""", cwd=d)
    (d / "make.py").write_text(f"import sys\nsys.path.insert(0, {str(STAMP.parent)!r})\nsys.dont_write_bytecode = True\nfrom stamp import stamp\nstamp('u.csv')\n")
    (d / "u.csv").write_text("1\n")
    subprocess.run([sys.executable, "make.py", "--password", "tango whiskey", "--api-key=golf hotel", "two words"], cwd=d, check=True)
    text = (d / "t.provenance.json").read_text() + (d / "u.provenance.json").read_text()
    assert not any(w in text for w in ("correct", "horse", "kilo", "lima", "tango", "whiskey", "golf", "hotel")), text
    assert "--password *** --token=*** --n 3" in text and "--password *** --api-key=*** 'two words'" in text, text
    # Looking at the state of the code leaves the index of the repository alone.
    if shutil.which("git"):
        g = d / "repo"
        g.mkdir()
        (g / "a.py").write_text("1\n")
        for args in (["init", "-q"], ["add", "a.py"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x"]):
            subprocess.run(["git", *args], cwd=g, check=True, capture_output=True)
        os.utime(g / "a.py", (1, 1))
        before = (g / ".git" / "index").read_bytes()
        assert run("write", "../t.csv", "--script", "a.py", cwd=g)[0] == 0
        assert (g / ".git" / "index").read_bytes() == before


def places_that_only_name_the_file(tmp: Path) -> None:
    """Without any stamp, `uses` still lists the texts that name the file, and says that this shows no use."""
    d = tmp / "unstamped"
    (d / "notes").mkdir(parents=True)
    (d / "survey.csv").write_text("x\n1\n")
    (d / "plot.py").write_text("import csv\nrows = open('survey.csv')\n")
    (d / "notes" / "report.md").write_text("Table 2 comes from survey.csv.\n")
    (d / "other.md").write_text("nothing here\n")
    code, out = run("uses", "survey.csv", cwd=d)
    assert code == 1 and "also stands in 2 text files" in out and "plot.py:2" in out and "report.md:1" in out and "other.md" not in out, out
    assert "does not show that the file was read" in out and "no stamped result" in out, out


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for name, text in [("a.csv", "x\n1\n"), ("b.csv", "x\n2\n"), ("run.csv", "y\n1\n"), ("run.png", "picture"), ("make.py", "print(1)\n")]:
            (d / name).write_text(text)

        # Two results that share a name keep their own inputs.
        assert run("write", "run.csv", "--input", "a.csv", cwd=d)[0] == 0
        assert run("write", "run.png", "--input", "b.csv", cwd=d)[0] == 0
        record = json.loads((d / "run.provenance.json").read_text())
        assert [o["path"] for o in record["stamp"]["outputs"]] == ["run.png"]
        assert [i["path"] for i in record["earlier"][0]["inputs"]] == ["a.csv"]
        code, out = run("uses", "a.csv", cwd=d)
        assert "run.csv" in out, out
        code, out = run("uses", "b.csv", cwd=d)
        assert "run.png" in out and "run.csv" not in out, out

        # Nothing changed: a stamp without a script gives a note and status 0.
        code, out = run("check", "run.png", cwd=d)
        assert code == 0 and "note: no script recorded" in out, (code, out)

        # A changed input of the earlier result is reported, with status 1.
        (d / "a.csv").write_text("x\n9\n")
        code, out = run("check", "run.png", cwd=d)
        assert code == 1 and "input has changed: a.csv" in out, (code, out)
        (d / "a.csv").write_text("x\n1\n")

        # Stamping one result again replaces its own stamp and keeps the other.
        assert run("write", "run.csv", "--input", "b.csv", "--script", "make.py", cwd=d)[0] == 0
        record = json.loads((d / "run.provenance.json").read_text())
        assert [o["path"] for o in record["stamp"]["outputs"]] == ["run.csv"]
        assert [o["path"] for b in record["earlier"] for o in b["outputs"]] == ["run.png"]
        assert "run.csv" not in run("uses", "a.csv", cwd=d)[1]

        # raw -> clean -> figure: a changed raw file makes the figure stale too, and `uses` follows the chain to its end.
        c = d / "chain"
        c.mkdir()
        for name in ("raw.csv", "clean.csv", "fig.png"):
            (c / name).write_text(name)
        assert run("write", "clean.csv", "--input", "raw.csv", cwd=c)[0] == run("write", "fig.png", "--input", "clean.csv", cwd=c)[0] == 0
        code, out = run("uses", "raw.csv", cwd=c)
        assert "clean.csv\n" in out and "fig.png  (through clean.csv)" in out, out
        assert run("check", "fig.png", cwd=c)[0] == 0
        (c / "raw.csv").write_text("corrected")
        code, out = run("check", "fig.png", cwd=c)
        assert code == 1 and "input clean.csv is itself out of date: input has changed: raw.csv" in out, (code, out)

        # A result that is gone, a secret in the command, a folder given as input.
        assert run("write", "run.csv", "--input", "a.csv", "--command", "make --api-key abc123 --token=xyz", cwd=d)[0] == 0
        text = (d / "run.provenance.json").read_text()
        assert "abc123" not in text and "xyz" not in text
        (d / "run.png").unlink()
        code, out = run("check", ".", cwd=d)
        assert code == 1 and "result is not found: run.png" in out, (code, out)
        code, out = run("write", "run.csv", "--input", ".", cwd=d)
        assert code != 0 and "not files" in out, (code, out)

        # A sidecar written by the first version of this script is still read.
        old = {"stamp": {"outputs": [{"path": "run.csv", "size": 4, "sha256": None, "mtime": 0}], "inputs": [],
                         "stamped_earlier": [{"path": "old.png", "size": 1, "sha256": None, "mtime": 0}]}}
        (d / "run.provenance.json").write_text(json.dumps(old))
        code, out = run("check", "run.csv", cwd=d)
        assert "stamp again" in out and "result is not found: old.png" in out, out
    with tempfile.TemporaryDirectory() as tmp:
        faults_met_on_real_folders(Path(tmp))
        places_that_only_name_the_file(Path(tmp))
    with tempfile.TemporaryDirectory() as tmp:
        several_writers(Path(tmp).resolve())
    print("stamp.py: all checks passed")


if __name__ == "__main__":
    main()
