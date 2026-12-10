"""Default: adds the American Convention on Human Rights (Pacto de San José, 1969) in Spanish to
international/convencion-americana-sobre-derechos-humanos/, as a reference text: Article 74(3) of the Constitution
gives the human-rights treaties ratified by the Dominican Republic constitutional rank, and the Republic ratified
the Convention on 1978-04-19 (deposit; OAS register of signatures and ratifications, B-32).

With --part notes it writes constitucion/notes.json instead (Kind: documentation): the Gaceta Oficial publication
note of the 2010 Constitution, read from the masthead of the official Gaceta print the repository's 2010 version
comes from (GACETA_2010_URL, saved as DIR/c2010.pdf; text layer read with `pdftotext -enc UTF-8`). The 2015 and
2024 texts in the same collection carry no Gaceta masthead, so no note is written for them.

Run from the repository root with standard-library Python 3.9 or later:

    python tools/constitution/append.py --src DIR            # write the folder
    python tools/constitution/append.py --src DIR --check    # compare the folder in HEAD with the rebuilt text
    python tools/constitution/append.py --src DIR --commit   # write, then commit the folder and this file
    python tools/constitution/append.py --src DIR --part notes [--check|--commit]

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


GACETA_2010_URL = 'https://www.consultoria.gov.do/uploads/1786127675672-863979729.pdf'
GACETA_2010_SHA256 = '7946d51ac77f2e38f04761640feb9dadbc5d337d202f0c73e1a5f16c8f1b3b82'
NOTES_OUT = Path('constitucion/notes.json')
NOTES_README = Path('constitucion/README.md')
NOTES_LINE = ('Notas de publicación (Gaceta Oficial) y de estado de las disposiciones: [notes.json](notes.json).')


def notes_build(src):
    import json
    pdf = Path(src) / 'c2010.pdf'
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != GACETA_2010_SHA256:
        sys.exit('unexpected source file: c2010.pdf')
    text = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(pdf), '-'], capture_output=True,
                          check=True).stdout.decode('utf-8').replace('\r\n', '\n')
    head = [l.strip() for l in text.split('\n')[:20] if l.strip()]
    if head[1] != '10561' or 'GACETA OFICIAL' not in head or '26 de enero de 2010' not in head:
        sys.exit('Gaceta masthead not found')
    proclaimed = next(l for l in head if l.startswith('Votada y Proclamada'))
    data = {'status': [], 'notes': [{
        'provision': 'Constitución de la República Dominicana (texto de 2010)',
        'note': 'Gaceta Oficial n.º 10561, 26 de enero de 2010: «%s».' % proclaimed,
        'source': GACETA_2010_URL}]}
    return json.dumps(data, ensure_ascii=False, indent=1) + '\n'


def notes_main(args):
    text = notes_build(args.src)
    if args.check:
        held = subprocess.run(['git', 'show', 'HEAD:' + NOTES_OUT.as_posix()], capture_output=True).stdout
        print('notes.json matches HEAD' if held.decode('utf-8') == text else 'notes.json differs from HEAD')
        return
    NOTES_OUT.write_bytes(text.encode('utf-8'))
    readme = NOTES_README.read_bytes().decode('utf-8') if NOTES_README.exists() else ''
    if NOTES_LINE not in readme:
        NOTES_README.write_bytes(((readme.rstrip('\n') + '\n\n') if readme else '').encode('utf-8')
                                 + (NOTES_LINE + '\n').encode('utf-8'))
    print('notes.json written')
    if args.commit:
        head = int(subprocess.run(['git', 'log', '-1', '--format=%ct'], capture_output=True, text=True).stdout)
        now = '@%d +0000' % max(int(time.time()), head + 1)
        env = dict(os.environ, GIT_AUTHOR_NAME='Lexifina', GIT_AUTHOR_EMAIL='dominican-republic-law@lexifina.com',
                   GIT_AUTHOR_DATE=now, GIT_COMMITTER_DATE=now)
        subprocess.run(['git', 'add', '--sparse', '--', NOTES_OUT.as_posix(), NOTES_README.as_posix(),
                        'tools/constitution/append.py'], check=True)
        msg = ('constitucion/notes.json: Gaceta Oficial publication note of the 2010 Constitution\n\n'
               'In-force: %s\nSource: %s\nKind: documentation\n') % (time.strftime('%Y-%m-%d', time.gmtime()),
                                                                       GACETA_2010_URL)
        subprocess.run(['git', '-c', 'user.name=Lexifina', '-c', 'user.email=dominican-republic-law@lexifina.com',
                        'commit', '-q', '-m', msg], check=True, env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--commit', action='store_true')
    ap.add_argument('--part', choices=['cadh', 'notes'], default='cadh')
    args = ap.parse_args()
    if args.part == 'notes':
        return notes_main(args)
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
