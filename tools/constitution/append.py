"""Adds the American Convention on Human Rights (Pacto de San José, 1969) in Spanish to
international/convencion-americana-sobre-derechos-humanos/, as a reference text: Article 74(3) of the Constitution
gives the human-rights treaties ratified by the Dominican Republic constitutional rank, and the Republic ratified
the Convention on 1978-04-19 (deposit; OAS register of signatures and ratifications, B-32).

Run from the repository root with standard-library Python 3.9 or later:

    python tools/constitution/append.py --src DIR            # write the folder
    python tools/constitution/append.py --src DIR --check    # compare the folder in HEAD with the rebuilt text
    python tools/constitution/append.py --src DIR --commit   # write, then commit the folder and this file

What it does:

1. Source. The Spanish text published by the OAS Department of International Law (PAGE_URL), saved as
   DIR/cadh.html if absent (the site may need a browser-like client) and checked against PAGE_SHA256; decoded as
   windows-1252.
2. Text. Every <p> of the page (split at <br>) from "PREAMBULO" to the closing "EN FE DE LO CUAL" paragraph is one paragraph
   (its line breaks and the leading non-breaking spaces are dropped). A paragraph "Artículo N" (with or without a
   title) opens an article; "PARTE", "CAPITULO" and "Sección" paragraphs are headings (a chapter title in
   capitals printed under the chapter number is joined to it with " - ").
3. Files, in the repository's layout for the Constitution: preambulo.md, articulo-NNN.md (the article line as printed, then
   one line per paragraph), firma.md (the closing paragraph), estructura.md (each heading with the file it opens
   on) and README.md. The Convention has 82 articles; the build stops if any is missing or out of order.
4. --commit: author the Convention, with an address that cannot exist, dated noon (-04:00) on 1978-07-18, the day
   it entered into force under Article 74(2) (OAS register); committer Lexifina, dated now (never before HEAD's
   committer date); trailers In-force, Source and Kind: reference.
"""
import argparse
import hashlib
import html
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PAGE_URL = 'https://www.oas.org/dil/esp/tratados_b-32_convencion_americana_sobre_derechos_humanos.htm'
REGISTER_URL = 'https://www.oas.org/dil/esp/tratados_b-32_convencion_americana_sobre_derechos_humanos_firmas.htm'
PAGE_SHA256 = '6ccfdcb4cbebaa2cfcd28d75a1241dc5569751ec64229f275b2b02de31d09ae9'
OUT = Path('international/convencion-americana-sobre-derechos-humanos')
AUTHOR = ('Convencion Americana sobre Derechos Humanos 1969', 'convencion-americana-1969@oas.invalid')
README = """# Convención Americana sobre Derechos Humanos (Pacto de San José), 1969

Reference text named by the Constitution: under Article 74(3), the human-rights treaties ratified by the Dominican
Republic have constitutional rank and are directly applicable.

- Adopted at San José, Costa Rica, on 22 November 1969 at the Inter-American Specialized Conference on Human
  Rights; in force on 18 July 1978 (Article 74(2)). The Dominican Republic signed on 7 September 1977 and deposited
  its ratification on 19 April 1978 (OAS register, <{register}>).
- Text: Spanish, as published by the OAS Department of International Law, <{url}> (sha256 `{sha}`), retrieved
  2026-12-10. The Republic's declarations and its acceptance of the Court's jurisdiction are in the register, not
  reproduced here.
- Files: `preambulo.md`, `articulo-NNN.md` (Articles 1 to 82), `firma.md` (closing clause) and `estructura.md`
  (parts, chapters and sections with the article each opens on).

Rebuilt by `tools/constitution/append.py`.
"""


def paragraphs(src):
    page = Path(src) / 'cadh.html'
    if not page.exists():
        req = urllib.request.Request(PAGE_URL, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        page.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    raw = page.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PAGE_SHA256:
        sys.exit('unexpected source file: sha256 ' + hashlib.sha256(raw).hexdigest())
    text = raw.decode('windows-1252')
    out = []
    for block in re.findall(r'<p\b[^>]*>(.*?)</p>', text, re.S | re.I):
        for piece in re.split(r'<br\s*/?>', block, flags=re.I):
            t = html.unescape(re.sub(r'<[^>]+>', ' ', piece))
            t = re.sub(r'\s+', ' ', t.replace('\xa0', ' ')).strip()
            if t:
                out.append(t)
    start = out.index('PREAMBULO')
    end = next(i for i, t in enumerate(out) if t.startswith('EN FE DE LO CUAL'))
    return out[start:end + 1]


def build(src):
    paras = paragraphs(src)
    files, structure, current, expected = {}, [], None, 1
    pending = []
    for t in paras[1:]:
        m = re.match(r'^Artículo (\d+)\.?\s*(.*)$', t)
        if m:
            n = int(m.group(1))
            if n != expected:
                sys.exit('article %d found where %d expected' % (n, expected))
            expected += 1
            current = 'articulo-%03d.md' % n
            files[current] = [t]
            structure += ['%s [%s]' % (h, current) for h in pending]
            pending = []
        elif re.match(r'^(PARTE|CAPITULO|Sección) ', t):
            pending.append(t)
        elif pending and not re.search(r'[a-zà-ÿ]', t):
            pending[-1] += ' - ' + t  # a chapter's title, printed under its number
        elif t.startswith('EN FE DE LO CUAL'):
            files['firma.md'] = [t]
        elif current is None:
            files.setdefault('preambulo.md', ['PREAMBULO']).append(t)
        else:
            files[current].append(t)
    if expected != 83 or pending:
        sys.exit('expected 82 articles, found %d' % (expected - 1))
    files['estructura.md'] = structure
    files = {k: '\n'.join(v) + '\n' for k, v in files.items()}
    files['README.md'] = README.format(url=PAGE_URL, register=REGISTER_URL, sha=PAGE_SHA256)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--commit', action='store_true')
    args = ap.parse_args()
    files = build(args.src)
    if args.check:
        ok = sum(subprocess.run(['git', 'show', 'HEAD:%s/%s' % (OUT.as_posix(), name)],
                                capture_output=True).stdout.decode('utf-8') == text for name, text in files.items())
        print('%d/%d files match HEAD' % (ok, len(files)))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_bytes(text.encode('utf-8'))
    print(len(files), 'files written')
    if args.commit:
        head = int(subprocess.run(['git', 'log', '-1', '--format=%ct'], capture_output=True, text=True).stdout)
        env = dict(os.environ, GIT_AUTHOR_NAME=AUTHOR[0], GIT_AUTHOR_EMAIL=AUTHOR[1],
                   GIT_AUTHOR_DATE='1978-07-18T12:00:00-04:00',
                   GIT_COMMITTER_DATE='@%d +0000' % max(int(time.time()), head + 1))
        subprocess.run(['git', 'add', '--sparse', '--', OUT.as_posix(), 'tools/constitution/append.py'], check=True)
        msg = ('Convención Americana sobre Derechos Humanos (Pacto de San José), in force 1978-07-18: reference '
               'text named by the Constitution (Article 74(3))\n\n'
               'Spanish text published by the OAS Department of International Law.\n\n'
               'In-force: 1978-07-18\nSource: %s\nKind: reference\n') % PAGE_URL
        subprocess.run(['git', '-c', 'user.name=Lexifina', '-c', 'user.email=dominican-republic-law@lexifina.com',
                        'commit', '-q', '-m', msg], check=True, env=env)


if __name__ == '__main__':
    main()
