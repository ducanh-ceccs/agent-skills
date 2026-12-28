#!/usr/bin/env python3
"""Look through a folder of Markdown notes for the places where it no longer tells the truth about itself.

  python3 check_notes.py FOLDER                     report on every check
  python3 check_notes.py FOLDER --base ../src       paths in the notes may also start from this folder (repeatable)
  python3 check_notes.py FOLDER --only date retired run some checks
  python3 check_notes.py FOLDER --json              for another program

What it looks for:
  gone      a link or path to a file that is not there, or a "file.md:120" that lies beyond the end of the file
  heading   a hand-written list of contents that gives line numbers, where a heading has moved
  date      a note that says "last updated 3 May" and was changed later, or holds something dated later
  retired   a note marked as replaced or closed that another note still points to without saying so
  twins     a passage that stands in two notes nearly word for word
  clash     the same row and column in two notes, with two different numbers
  orphan    a note that no other note, index or list mentions

What it cannot tell: whether a statement is true, whether two notes disagree in other words, or whether a note is
still wanted. "retired", "twins", "clash" and "orphan" are candidates to look at, and several will be fine as they are.
Notes in a folder named archive, old or history, and notes that say at the top that they are replaced or closed, are
used as targets and not checked themselves. It reads and never writes. When the folder is under git, the date of the
last change comes from git, otherwise from the file system; the report says which was used.

Exit status: 0 nothing found, 1 something found, 2 the call was wrong.
"""
import argparse
import collections
import datetime
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.parse

CHECKS = ['gone', 'heading', 'date', 'retired', 'twins', 'clash', 'orphan']
TITLES = {
    'gone': 'Points to something that is not there (or is in another repository or branch)',
    'heading': 'Contents list gives the wrong line',
    'date': 'Changed after the date it states',
    'retired': 'Marked as replaced or closed, and still pointed to without a word about it (candidates)',
    'twins': 'Nearly the same passage in two places (candidates)',
    'clash': 'Same row and column, different numbers (candidates)',
    'orphan': 'No other note mentions it (candidates)',
}
SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv'}
HISTORY_DIRS = {'archive', '_archive', 'archived', 'old', 'history', 'attic'}
INDEX_NAMES = {'readme.md', 'index.md', 'memory.md', 'claude.md', 'agents.md', 'contents.md', 'home.md', '_index.md'}
NOTE_EXT = ('.md', '.markdown')
FILE_EXT = (r'(?:md|markdown|py|jl|r|m|csv|tsv|json|ya?ml|toml|txt|tex|pdf|png|svg|jpg|xlsx|docx|pptx|sh|h5|nc|parquet|'
            r'ipynb|js|ts|html|bib|log|sql)')
# English and Vietnamese. Add others with --retired-words.
RETIRED = (r'superseded|replaced by|obsolete|deprecated|no longer (?:valid|current|maintained|in use)|archived\b|'
           r'closed (?:on|since|archive)|historical only|bị thay|thay bằng|được thay|đã đóng|lưu trữ|lịch sử|không còn hiện hành|lỗi thời')
UPDATED = r'(?:last[ _-]?updated?|updated|last[ _-]?reviewed|reviewed|as of|cập nhật(?: lần cuối)?)'
DATE = re.compile(r'(?<!\d)(?:(\d{4})-(\d{1,2})-(\d{1,2})|(\d{1,2})[/.](\d{1,2})[/.](\d{4})|'
                  r'(\d{1,2}) (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? (\d{4}))(?!\d)', re.I)
MONTHS = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}


def nfc(text):
    """An accent can be written in two ways, and a disk or an editor may hold the other one."""
    return unicodedata.normalize('NFC', text)


def all_dates(text):
    return [d for d in (as_date(m.groups()) for m in DATE.finditer(text)) if d]


def first_date(text):
    m = DATE.search(text)
    return as_date(m.groups()) if m else None


def as_date(g):
    try:
        if g[0]:
            return datetime.date(int(g[0]), int(g[1]), int(g[2]))
        if g[3]:
            return datetime.date(int(g[5]), int(g[4]), int(g[3]))
        return datetime.date(int(g[8]), MONTHS[g[7].lower()[:3]], int(g[6]))
    except ValueError:
        return None


class Note:
    def __init__(self, path, root):
        self.path = path
        self.rel = os.path.relpath(path, root)
        self.name = nfc(os.path.basename(path))
        with open(path, encoding='utf-8-sig', errors='replace') as f:
            self.text = nfc(f.read())
        self.lines = self.text.split('\n')
        start = 0                             # front matter describes the note, it is not part of what it says
        if self.lines[0].strip() == '---':
            start = next((i for i, x in enumerate(self.lines[1:60], 2) if x.strip() == '---'), 0)
        self.start = start
        self.code = set(range(1, start + 1))
        fence = ''                            # the marks that opened a block; only as many of the same kind close it
        for i, line in enumerate(self.lines, 1):
            m = re.match(r'\s*(`{3,}|~{3,})([^`]*)$', line)
            if m and not fence:
                fence = m.group(1)
                self.code.add(i)
            elif fence:
                self.code.add(i)
                if m and m.group(1).startswith(fence) and not m.group(2).strip():
                    fence = ''
        parts = {p.lower() for p in self.rel.split(os.sep)[:-1]}
        self.history = bool(parts & HISTORY_DIRS)
        self.retired = None

    def top(self, n=12):
        """The first lines after the front matter, with their number."""
        return list(enumerate(self.lines, 1))[self.start:self.start + n]

    def prose(self):
        """Lines outside code blocks and front matter, with their number."""
        return ((i, x) for i, x in enumerate(self.lines, 1) if i not in self.code)


def collect(root, skip):
    notes, tree, unread = [], collections.defaultdict(list), []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and x not in skip)
        for n in files + dirs:
            tree[nfc(n)].append(os.path.join(d, n))
        for n in sorted(files):
            if n.lower().endswith(NOTE_EXT):
                try:
                    notes.append(Note(os.path.join(d, n), root))
                except OSError as e:
                    unread.append(f'{os.path.relpath(os.path.join(d, n), root)} ({e.strerror})')
    return notes, tree, unread


# ---------------------------------------------------------------- pointers

LINK = re.compile(r'\]\((?:<([^<>\n]+)>|((?:[^()<>\s]|\([^()\s]*\))+))(?:\s+"[^"]*")?\)')
REFERENCE = re.compile(r'\s{0,3}\[(?!\^)[^\]]+\]:\s*<?([^>\s]*(?:/|\.' + FILE_EXT + r'\b)[^>\s]*)', re.I)      # [name]: path.md
HTML_LINK = re.compile(r'<(?:img|a|source)\b[^>]*?\s(?:src|href)\s*=\s*["\']([^"\'\n]+)["\']', re.I)
PLACEHOLDER = re.compile(r'[*{}<>$|…\s=(),;"\'\\]|\.\.(?!/)|YYYY|(?:^|/)x\.\w+$')


def pointers(note):
    """(line number, kind, target, line given after the target) for each link or path in the note."""
    for i, line in note.prose():
        # An example of a link inside code is not a link. The marks are paired from the left, or `a`](x) would hide what follows.
        bare = re.sub(r'`[^`\n]*`(\]?)', lambda m: m.group(0) if m.group(1) else ' ', line)
        found = [('link', m.group(1) or m.group(2)) for m in LINK.finditer(bare)] + [('link', m.group(1)) for m in [REFERENCE.match(bare)] if m]
        found += [('link', m.group(1)) for m in HTML_LINK.finditer(bare)]
        found += [('wiki', m.group(1).split('|')[0]) for m in re.finditer(r'\[\[([^\]\n]+)\]\]', bare)]
        found += [('path', m.group(1)) for m in re.finditer(r'`([^`\n]+)`', line)]
        for kind, raw in found:
            target = raw.split('#')[0].strip()
            if not target or re.match(r'[a-z][a-z0-9+.-]*:(?!\d)', target, re.I):
                continue
            m = re.match(r'(.*?\.\w+):L?(\d+)(?:[-–\u2014,:L\d ]*)$', target)
            at = int(m.group(2)) if m else None
            target = m.group(1) if m else target
            if kind == 'wiki':
                yield i, kind, target.strip(), at
                continue
            target = urllib.parse.unquote(target) if kind == 'link' else target
            if kind == 'path' and (PLACEHOLDER.search(target) or target.startswith('.') and '/' not in target):
                continue
            if kind == 'path' and not re.search(r'\.' + FILE_EXT + r'$', target, re.I) and not (
                    '/' in target and target.endswith('/')):
                continue
            yield i, kind, target, at


class Finder:
    """Where does a path written in a note lead?"""

    def __init__(self, root, bases, tree):
        self.root, self.bases, self.tree, self.start = root, bases, tree, None

    def resolve(self, target, note, kind):
        """The path; 'gone' when its folder is there and it is not; None when the note does not say from where."""
        if kind == 'wiki':
            stem = target.split('/')[-1]
            for n in (stem, stem + '.md'):
                if self.tree.get(n):
                    return self.tree[n][0]
            return None                       # many vaults use [[...]] for notes still to be written
        if target[0] in '~/':
            p = os.path.expanduser(target)
            if os.path.exists(p):
                return p
            parent = os.path.dirname(p.rstrip('/'))
            return 'gone' if os.path.isdir(parent) and parent.count('/') >= 3 else None
        starts = [os.path.dirname(note.path), self.root] + self.bases
        for b in starts:
            for t in dict.fromkeys((target, nfc(target), unicodedata.normalize('NFD', target))):
                p = os.path.normpath(os.path.join(b, t))
                if os.path.exists(p):
                    self.start = b
                    return p
        if kind == 'link':
            return 'gone'
        tail = re.sub(r'^\./', '', target).rstrip('/')
        for p in self.tree.get(tail.split('/')[-1], ()):
            if nfc(p).endswith('/' + tail):
                return p
        parent = os.path.dirname(tail)
        if parent.count('/') >= 1 and any(os.path.isdir(os.path.join(b, parent)) for b in starts):
            return 'gone'
        return None


def missing_part(target, note, kind, starts):
    """The topmost folder that is missing on the way to a link, so that one lost folder is one finding."""
    if kind != 'link':
        return target, False
    best = None
    for b in starts:
        whole = p = os.path.normpath(os.path.join(b, target))
        last = p
        while not os.path.exists(p) and p != os.path.dirname(p):
            p, last = os.path.dirname(p), p
        if best is None or len(p) - len(b) > best[0]:
            best = (len(p) - len(b), os.path.relpath(last, b), last != whole)
    return best[1], best[2]


def check_gone(notes, finder, stats):
    lengths, lost = {}, {}
    for note in notes:
        if note.history or note.retired:
            continue
        astray = []
        for i, kind, target, at in pointers(note):
            finder.start = None
            where = finder.resolve(target, note, kind)
            if kind == 'link' and finder.start == finder.root != os.path.dirname(note.path):
                astray.append((i, target))
            if where == 'gone':
                line = note.lines[i - 1]
                if kind == 'link' or not re.search(RETIRED + r'|moved|renamed|removed|deleted|đã (?:chuyển|xoá|xóa|đổi tên)|không có', line, re.I):
                    lost.setdefault(missing_part(target, note, kind, [os.path.dirname(note.path), finder.root] + finder.bases), []).append((note.rel, i, target))
            elif where is None:
                stats['no_start'][note.rel] += 1
            elif at and where.lower().endswith(NOTE_EXT + ('.txt', '.py', '.jl', '.csv', '.r', '.sh')):
                if where not in lengths:
                    try:
                        with open(where, encoding='utf-8', errors='replace') as f:
                            lengths[where] = sum(1 for _ in f)
                    except OSError:
                        lengths[where] = 10 ** 9
                if at > lengths[where]:
                    yield dict(check='gone', file=note.rel, line=i, text=f'{target}:{at}',
                               note=f'that file has {lengths[where]} lines')
            stats['pointers'] += 1
        if astray:
            more = f' and {len(astray) - 1} more links' if len(astray) > 1 else ''
            yield dict(check='gone', file=note.rel, line=astray[0][0], text=astray[0][1] + more,
                       note='a click leads nowhere: written as from the top folder and not from the folder of this note')
    for (what, folder), places in lost.items():
        files, more = {x[2] for x in places}, ''
        if len(places) > 1:
            more = f'; {len(places)} pointers from {len({x[0] for x in places})} note(s)' + (f' to {len(files)} files' if len(files) > 1 else '')
        yield dict(check='gone', file=places[0][0], line=places[0][1], text=places[0][2],
                   note=(f'the whole folder {what} is not there' if folder else 'its folder is there, the file is not') + more)


# ---------------------------------------------------------------- the note about itself

def headings(note):
    for i, line in note.prose():
        m = re.match(r'#{1,6}\s+(.*?)\s*#*$', line)
        if m:
            yield i, re.sub(r'[*`_]', '', m.group(1))


def check_heading(notes, *_):
    for note in notes:
        heads = [(i, h) for i, h in headings(note) if len(h) >= 6 and re.search(r'[^\W\d_]{3}', h)]
        if not heads:
            continue
        first = heads[1][0] if len(heads) > 1 else heads[0][0] + 1
        for i, line in note.prose():
            if i >= first + 40:
                break
            plain = re.sub(r'[*`_]', '', line)
            if not re.search(r'[:(]\s*(?:lines?\s*)?\d', plain, re.I):
                continue
            for at, h in heads:
                m = re.search(re.escape(h) + r'\s*[:(]\s*(?:lines?\s*)?(\d+)', plain, re.I)
                if m and i != at and int(m.group(1)) != at:
                    yield dict(check='heading', file=note.rel, line=i, text=h[:70],
                               note=f'the list says line {m.group(1)}, it is at {at}')


def git_dates(root):
    """Date of the last commit that touched each file, or None when the folder is not under git."""
    env = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}      # only looks, and does not get in the way of a commit
    try:
        top = subprocess.run(['git', '-C', root, 'rev-parse', '--show-toplevel'], capture_output=True, text=True, timeout=20)
        if top.returncode:
            return None
        out = subprocess.run(['git', '-C', root, '-c', 'core.quotepath=off', 'log', '--format=%x01%cs', '--name-only', '--', '.'],
                             capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')
        dirty = subprocess.run(['git', '-C', root, '-c', 'core.quotepath=off', 'status', '--porcelain', '-z', '--', '.'],
                               capture_output=True, timeout=60, env=env).stdout.decode('utf-8', 'replace')
    except (OSError, subprocess.SubprocessError):
        return None
    base, dates, day = top.stdout.strip(), {}, None
    for line in out.split('\n'):
        if line.startswith('\x01'):
            day = line[1:]
        elif line.strip():
            dates.setdefault(os.path.realpath(os.path.join(base, line.strip())), day)
    for entry in dirty.split('\0'):
        dates.pop(os.path.realpath(os.path.join(base, entry[3:])), None)    # changed since: ask the file system
    return dates


def last_change(note, dates):
    if dates and os.path.realpath(note.path) in dates:
        return datetime.date.fromisoformat(dates[os.path.realpath(note.path)])
    return datetime.date.fromtimestamp(os.path.getmtime(note.path))


def check_date(notes, finder, stats, slack=2):
    dates = git_dates(finder.root)
    tracked = dates is not None and any(os.path.realpath(n.path) in dates for n in notes)
    stats['date'] = 'date of change from git' if tracked else 'date of change from the file system'
    for note in notes:
        if note.history or note.retired:
            continue
        for i, line in enumerate(note.lines[:20], 1):
            m = re.search(r'\b' + UPDATED + r'\b[^0-9\n]{0,25}', line, re.I)
            said = first_date(line[m.end() - 1:m.end() + 24]) if m else None
            if said:
                real = last_change(note, dates)
                # A file date also moves when a file is copied or edited by a script, so without git the note itself
                # has to hold a later date.
                inside = max((d for d in all_dates('\n'.join(x for _, x in note.top(10 ** 6))) if d <= real), default=said)
                if tracked and (real - said).days > slack:
                    yield dict(check='date', file=note.rel, line=i, text=line.strip()[:90],
                               note=f'last changed {real.isoformat()}, {(real - said).days} days after the date it states')
                elif (inside - said).days > slack and (real - said).days > slack:
                    yield dict(check='date', file=note.rel, line=i, text=line.strip()[:90],
                               note=f'and it holds something dated {inside.isoformat()}, {(inside - said).days} days later')
                break


def is_retired(note, words):
    """A line near the top says so about the note itself, not about something in it."""
    for i, line in note.top():
        s = re.sub(r'[*`_>#|]', ' ', line).strip()
        if re.match(r'(?:status|trạng thái|state)?\s*[:\s]*(?:this (?:note|file|page|document) (?:is|was|has been) )?(?:' + words + ')', s, re.I):
            return i
    return None


def check_retired(notes, finder, stats, words=RETIRED):
    old = {os.path.realpath(n.path): n for n in notes if n.retired and not n.history}
    met = collections.defaultdict(dict)
    for note in notes:
        if note.history or note.retired:
            continue
        for i, kind, target, _ in pointers(note):
            where = finder.resolve(target, note, kind)
            hit = os.path.realpath(where) if where and where != 'gone' else None
            if hit not in old:
                continue
            near = ' '.join(note.lines[max(0, i - 2):i + 1])
            if not re.search(words + r'|histor|\bold|former|previous|current|now in|cũ|bản trước|hiện hành', near, re.I):
                met[hit].setdefault(note.rel, i)
    for hit, places in met.items():
        (first, line), more = next(iter(places.items())), len(places) - 1
        n = old[hit]
        yield dict(check='retired', file=first, line=line, text='-> ' + n.rel + (f', and {more} more notes point there' if more else ''),
                   note=f'its line {n.retired} says: {n.lines[n.retired - 1].strip()[:80]}')


# ---------------------------------------------------------------- the same thing in two places

def words_of(s):
    s = re.sub(r'\]\([^)]*\)', ' ', s)
    return re.findall(r'\w+', s.lower())


def passages(note, least):
    """Paragraphs, list items and table rows long enough to compare."""
    block, start = [], 0
    for i, line in list(note.prose()) + [(len(note.lines) + 1, '')]:
        new = not line.strip() or re.match(r'\s*(?:[-*+]|\d+[.)])\s|\s*\|', line) or line.startswith('#')
        if new and block:
            w = words_of(' '.join(block))
            if len(w) >= least:
                yield start, w
            block = []
        if line.strip() and not line.startswith('#'):
            if not block:
                start = i
            block.append(line)


def check_twins(notes, finder, stats, least=25, alike=0.75):
    grams = collections.defaultdict(set)
    items = []
    for note in notes:
        if note.history or note.retired:
            continue
        for start, w in passages(note, least):
            g = {hash(tuple(w[k:k + 4])) for k in range(len(w) - 3)}
            items.append((note, start, g, ' '.join(w[:14])))
            for x in g:
                grams[x].add(len(items) - 1)
    shared = collections.Counter()
    for ids in grams.values():
        if 2 <= len(ids) <= 12:
            ids = sorted(ids)
            for a in range(len(ids)):
                for b in ids[a + 1:]:
                    shared[(ids[a], b)] += 1
    twin = collections.defaultdict(set)
    for (a, b), n in shared.items():
        la, lb = len(items[a][2]), len(items[b][2])
        if items[a][0] is not items[b][0] and (n >= alike * (la + lb - n) or n >= 0.85 * min(la, lb)):
            twin[a].add(b)
            twin[b].add(a)
    sets, done = {}, set()                    # the same notes sharing many passages are one finding
    for a in sorted(twin):
        if a not in done:
            group = {a} | twin[a]
            done |= group
            places = {}
            for x in sorted(group):
                places.setdefault(items[x][0].rel, items[x][1])
            sets.setdefault(tuple(sorted(places)), []).append((places, items[a][3]))
    for files, hits in sorted(sets.items(), key=lambda x: -len(x[1])):
        places, text = hits[0]
        (first, line), *rest = places.items()
        others = ', '.join(f'{f}:{n}' for f, n in rest[:2]) + (f' and {len(rest) - 2} more notes' if len(rest) > 2 else '')
        yield dict(check='twins', file=first, line=line, text=text + ' ...',
                   note=f'also in {others}' + (f'; {len(hits)} passages are shared this way' if len(hits) > 1 else ''))


NUMBER = re.compile(r'^[~≈<>≤≥±+−-]?\s?\d[\d.,  ]*(?:\s?[%°\w/·²³]{1,12})?$')


def cells(line):
    return [re.sub(r'[*`_]', '', c).strip() for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def table_values(note):
    head = None
    lines = list(note.prose())
    for k, (i, line) in enumerate(lines):
        if not line.lstrip().startswith('|'):
            head = None
            continue
        if head is None:
            nxt = lines[k + 1][1] if k + 1 < len(lines) else ''
            head = cells(line) if re.match(r'\s*\|?\s*:?-{2,}', nxt) else []
            continue
        if re.match(r'\s*\|?\s*:?-{2,}', line) or not head:
            continue
        row = cells(line)
        for c, v in zip(head[1:], row[1:]):
            if len(words_of(row[0])) >= 2 and len(c) >= 3 and NUMBER.match(v):
                yield i, ' '.join(words_of(row[0])), ' '.join(words_of(c)), v


def readings(v):
    """The unit of a cell, and every way to read its number, with the decimals it has: 1,234 can be a thousand or a decimal."""
    m = re.search(r'-?\s?\d(?:[\d.,\s]*\d)?', v.replace('−', '-'))
    text, out = re.sub(r'\s', '', m.group()), []
    whole = re.fullmatch(r'(-?\d{1,3}(?:[.,]\d{3})+)(?:[.,](\d+))?', text)
    if whole:
        out.append((float(re.sub(r'[.,]', '', whole.group(1)) + '.' + (whole.group(2) or '0')), len(whole.group(2) or '')))
    if len(re.findall('[.,]', text)) < 2:
        out.append((float(text.replace(',', '.')), len(re.split('[.,]', text + '.')[1])))
    return v[m.end():].strip(' .,').lower().translate({0xb2: '2', 0xb3: '3'}), out


def same(a, b):
    """Equal, or one is the other rounded, or not to be compared because the units differ."""
    (unit_a, x), (unit_b, y) = readings(a), readings(b)
    return unit_a != unit_b or not x or not y or any(abs(p - q) <= 0.5 * 10 ** -min(m, n) + 1e-9 for p, m in x for q, n in y)


def check_clash(notes, finder, stats):
    seen = collections.defaultdict(list)
    for note in notes:
        if note.history or note.retired:
            continue
        for i, row, col, v in table_values(note):
            if not DATE.search(v):
                seen[(row, col)].append((note, i, v))
    told = set()
    for (row, col), hits in seen.items():
        files = {}
        for note, i, v in hits:
            files.setdefault(note.rel, []).append((i, v))
        if len(files) != len(hits) or not 2 <= len(files) <= 4:
            continue                          # the same label many times in one note is a list of cases
        (fa, a), (fb, b) = [(f, h[0]) for f, h in files.items()][:2]
        if not same(a[1], b[1]) and (fa, fb, row) not in told:
            told.add((fa, fb, row))
            yield dict(check='clash', file=fa, line=a[0], text=f'{row} / {col}: {a[1]}', note=f'{b[1]} in {fb}:{b[0]}')


def check_orphan(notes, finder, stats):
    words, numbers = collections.defaultdict(set), collections.defaultdict(set)      # who holds a word; two names are enough
    for n in notes:
        for x in set(re.findall(r'[\w-]+', n.text)):
            if len(words[x]) < 2:
                words[x].add(n)
        # "0007-use-postgres" is often called "ADR 7", "19_costs" is "doc 19"
        for x in re.findall(r'\b(?:doc|document|note|adr|decision|no\.?|part)[ -]?0*(\d+[a-z]?)\b', n.text, re.I):
            numbers[x.lower()].add(n)
    for note in notes:
        if note.history or note.retired or note.name.lower() in INDEX_NAMES:
            continue
        stem = os.path.splitext(note.name)[0]
        m = re.match(r'(\d+[a-z]?)[_\-. ]', stem)
        if re.fullmatch(r'[\w-]+', stem):
            by = words.get(stem, set())
        else:
            pat = re.compile(r'(?<![\w-])' + re.escape(stem) + r'(?![\w-])')
            by = {o for o in notes if stem in o.text and pat.search(o.text)}
        if m:
            by = by | numbers.get((m.group(1).lstrip('0') or '0').lower(), set())
        if not by - {note}:
            yield dict(check='orphan', file=note.rel, line=1, text=next((x.strip('# ') for x in note.lines if x.startswith('#')), stem)[:80],
                       note='nothing in this folder leads a reader here')


RUN = dict(gone=check_gone, heading=check_heading, date=check_date, retired=check_retired, twins=check_twins,
           clash=check_clash, orphan=check_orphan)


def run(root, bases=(), only=CHECKS, skip=(), least=25, words=RETIRED):
    root = os.path.realpath(root)
    notes, tree, unread = collect(root, set(skip))
    for n in notes:
        n.retired = is_retired(n, words)
    finder = Finder(root, [os.path.realpath(os.path.expanduser(b)) for b in bases], tree)
    stats = dict(notes=len(notes), pointers=0, no_start=collections.Counter(), date='', unread=unread)
    found = []
    for c in only:
        extra = {'twins': dict(least=least), 'retired': dict(words=words)}.get(c, {})
        found += list(RUN[c](notes, finder, stats, **extra))
    return found, stats


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('folder')
    p.add_argument('--base', action='append', default=[], metavar='DIR', help='paths in the notes may also start here (repeatable)')
    p.add_argument('--only', nargs='+', choices=CHECKS, default=CHECKS, metavar='CHECK', help=' '.join(CHECKS))
    p.add_argument('--skip', action='append', default=[], metavar='NAME', help='leave out folders of this name (repeatable)')
    p.add_argument('--show', type=int, default=15, metavar='N', help='findings shown per check (default 15, 0 for all)')
    p.add_argument('--min-words', type=int, default=25, metavar='N', help='shortest passage compared by "twins" (default 25)')
    p.add_argument('--retired-words', metavar='REGEX', help='further words that mark a note as replaced or closed')
    p.add_argument('--json', action='store_true')
    a = p.parse_args(argv)
    if not os.path.isdir(a.folder):
        print(f'check_notes: no such folder: {a.folder}', file=sys.stderr)
        return 2
    for b in a.base:
        if not os.path.isdir(os.path.expanduser(b)):
            print(f'check_notes: --base is not a folder: {b}', file=sys.stderr)
            return 2
    words = RETIRED + ('|' + a.retired_words if a.retired_words else '')
    try:
        re.compile(words)
    except re.error as e:
        print(f'check_notes: --retired-words is no pattern: {e}', file=sys.stderr)
        return 2
    found, stats = run(a.folder, a.base, a.only, a.skip, a.min_words, words)
    if not stats['notes']:
        print(f'check_notes: no Markdown notes under {a.folder}', file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(dict(notes=stats['notes'], findings=found, no_start=dict(stats['no_start']), dates=stats['date'], unread=stats['unread']),
                         ensure_ascii=False, indent=1))
        return 1 if found else 0
    print(f'{stats["notes"]} notes in {a.folder}' + (f', {stats["date"]}' if stats['date'] else ''))
    if stats['unread']:
        print(f'could not be read, and left out: {", ".join(stats["unread"][:8])}' + (f' and {len(stats["unread"]) - 8} more' if len(stats['unread']) > 8 else ''))
    for c in a.only:
        hits = [f for f in found if f['check'] == c]
        print(f'\n{TITLES[c]}: {len(hits)}')
        for f in hits[:a.show or None]:
            print(f'  {f["file"]}:{f["line"]}  {f["text"]}\n      {f["note"]}')
        if a.show and len(hits) > a.show:
            print(f'  ... and {len(hits) - a.show} more (--show 0)')
    n = sum(stats['no_start'].values())
    if n:
        worst = ', '.join(f'{f} ({k})' for f, k in stats['no_start'].most_common(3))
        print(f'\n{n} of {stats["pointers"]} pointers name a file without saying from which folder, so they were not judged. '
              f'Most in: {worst}. Give the folder with --base, or write the path in full if a stranger has to follow it.')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
