"""Prints the Constitution of the Dominican Republic, or one provision of it, as it stood on a given day, from this
repository.

    python tools/in_force_on.py 2020-01-01 constitucion/articulo-124.md   # article 124 on 1 January 2020
    python tools/in_force_on.py 2020-01-01 constitucion 124               # the same
    python tools/in_force_on.py 2020-01-01 constitucion transitoria-20    # a transitory provision
    python tools/in_force_on.py 2020-01-01 constitucion                   # the whole text, in reading order

Each commit carries the day its text took effect in an `In-force:` trailer. The text in force on a day is the last
commit on or before it, read by that trailer (not by commit time, so the reader's time zone does not matter).
Standard library only.
"""
import datetime as dt
import re
import subprocess
import sys

FOLDER = 'constitucion'  # or the first part of the path given (e.g. codigos/codigo-penal)


def moved() -> dict:
    """{old folder: folder now} from data/paths.json on main: the codes moved from the top of the repository into
    codigos/ on 2026-12-17, so commits before then hold them at their old folders ({} without the file)."""
    import json
    p = subprocess.run(['git', 'show', 'main:data/paths.json'], capture_output=True, text=True, encoding='utf-8')
    try:
        return (json.loads(p.stdout).get('paths') or {}) if p.returncode == 0 else {}
    except ValueError:
        return {}


def git(*args: str) -> str:
    return subprocess.run(['git', *args], capture_output=True, text=True, encoding='utf-8', check=True).stdout


def commit_on(day: str) -> tuple:
    out = git('log', '--first-parent', '--format=%H%x09%(trailers:key=In-force,valueonly,separator=)%x09%(trailers:'
              'key=Kind,valueonly,separator=)', 'main')
    for line in out.splitlines():
        h, d, kind = (line.split('\t') + ['', ''])[:3]
        if kind.strip() == 'documentation':
            continue
        if d.strip() and d.strip() <= day:
            return h, d.strip()
    return '', ''


def fname(key: str) -> str:
    key = key.split('/')[-1]
    if key.isdigit():
        return f'articulo-{int(key):03d}.md'
    return key if key.endswith('.md') else key + '.md'


def order(name: str) -> tuple:
    for i, (pre, n) in enumerate((('articulo-', 3), ('transitoria-', 2))):
        if name.startswith(pre):
            return (i, int(name[len(pre):len(pre) + n]))
    return (2, 0)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    day = sys.argv[1]
    dt.date.fromisoformat(day)
    global FOLDER
    target = sys.argv[2].rstrip('/')
    last = target.rsplit('/', 1)[-1]
    if len(sys.argv) > 3:
        FOLDER, one = target, sys.argv[3]
    elif '/' in target and (last.endswith('.md') or last.split('-')[0] in ('articulo', 'transitoria', 'disposicion', 'preambulo', 'estructura')):
        FOLDER, one = target.rsplit('/', 1)
    else:
        FOLDER, one = target, ''
    c, since = commit_on(day)
    if not c:
        sys.exit(f'{FOLDER} is not in the record on {day}.')
    paths = moved()
    FOLDER = paths.get(FOLDER, FOLDER)  # an old folder name reads as the folder now
    old = {v: k for k, v in paths.items()}.get(FOLDER)
    if old and not git('ls-tree', '--name-only', c, FOLDER + '/').strip():
        FOLDER = old  # a commit before the move holds the folder at its old name
    if not git('ls-tree', '--name-only', c, FOLDER + '/').strip():
        sys.exit(f'{FOLDER} is not in the record on {day}.')
    if one:
        name = fname(one)
        try:
            sys.stdout.write(git('show', f'{c}:{FOLDER}/{name}'))
        except subprocess.CalledProcessError:
            sys.exit(f'{FOLDER}/{name} was not in the text in force on {day} (text in force since {since}).')
        return
    names = [n[len(FOLDER) + 1:] for n in git('ls-tree', '-r', '--name-only', c, FOLDER + '/').split('\n') if n]
    if not names:
        sys.exit(f'{FOLDER} is not in the record on {day}.')
    text = blobs(c, names)
    heads = {}
    for line in text['estructura.md'].splitlines():
        m = re.fullmatch(r'(.*) \[([a-z0-9-]+\.md)\]', line)
        if m:
            heads.setdefault(m.group(2), []).append(m.group(1))
    sys.stdout.write(('PREÁMBULO\n' if FOLDER == 'constitucion' else '') + text.get('preambulo.md', ''))
    for n in sorted((n for n in names if order(n)[0] < 2 or n == 'disposicion-final.md'), key=order):
        for h in heads.get(n, []):
            sys.stdout.write(h + '\n')
        sys.stdout.write(text[n])


def blobs(commit: str, names: list) -> dict:
    """Every file in one `git cat-file --batch` call (one process, not one per file)."""
    p = subprocess.run(['git', 'cat-file', '--batch'], input=''.join(f'{commit}:{FOLDER}/{n}\n' for n in names).encode(),
                       capture_output=True, check=True)
    out, buf, i = {}, p.stdout, 0
    for n in names:
        j = buf.index(b'\n', i)
        size = int(buf[i:j].split()[2])
        out[n] = buf[j + 1:j + 1 + size].decode('utf-8')
        i = j + 1 + size + 1
    return out


if __name__ == '__main__':
    main()
