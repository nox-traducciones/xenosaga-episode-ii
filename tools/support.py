"""Versión de apoyo: la japonesa (SLPS-25368 y SLPS-25369), solo para género, sujeto
omitido y trato (E-1, DECISIONS.md).

  support.py      ISO japonesas -> ../local/xenosaga-episode-ii/support.jsonl ({key, ja})

En la japonesa el texto de los guiones va dentro del propio guion (cf/*.sb y model/map/*.bin),
en el mismo orden que en los .sbl de la USA, con cadenas de depuración de más. Se emparejan
con un alineamiento: las cadenas internas iguales y quien habla son las anclas. Lo demás:
  menús (.txd), batdat e iwase     por su número (Tutorial.txd: alineado, tiene una de menos)
  subtítulos                       por el tiempo en pantalla: las dos versiones no los parten igual
  nombres de quien habla           por el nombre japonés con el que más se emparejan
Sin apoyo: el ejecutable, los textos de las imágenes y los guiones que solo tiene la USA.
"""
import collections
import json
import math
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import adapter      # noqa: E402
import formats as F     # noqa: E402
import iso as isomod    # noqa: E402

OUT = adapter.LOCAL / 'support.jsonl'
JAPANESE = re.compile('[぀-ヿ一-鿿々]')
RUBY = re.compile(r'\[([^\]/]+)/[^\]]*\]')
RATIO = 2.3         # letras del inglés por cada una del japonés


def ja(raw):
    return RUBY.sub(r'\1', raw.decode('euc_jis_2004', 'replace').replace('\\n', '\n'))


CODE = re.compile(r'\$[a-z]+[\w.,+\-]*;')


def flat(s):
    return CODE.sub('', s).replace('\n', '').strip('\u3000 ')


def script_strings(data):
    """Las cadenas de un guion japonés (.sb, .bin): entre las posiciones 0x1c y 0x20 de la cabecera."""
    a, b = struct.unpack_from('<II', data, 0x1c)
    return data[a:b].split(b'\0')


class Line:
    """Una cadena: su texto, quién habla y si es interna (nombre de archivo, número...)."""
    def __init__(self, s, internal):
        m = F.SPEAKER.match(s)
        self.speaker, self.text = (m[1], m[2]) if m else (None, s)
        self.internal, self.raw = internal, s
        self.size = max(len(re.sub(r'\s', '', CODE.sub('', self.text))), 1)


def score(a, b, names):
    if a.internal or b.internal:
        return 4.0 if a.raw == b.raw else -9.0
    if (a.speaker is None) != (b.speaker is None):
        return -6.0
    s = 1.5 - min(abs(math.log(a.size / b.size / RATIO)), 3)
    if a.speaker:
        s += 2.0 if names.get(a.speaker) == b.speaker else 0.0 if a.speaker not in names else -2.0
    for sign in ('?？', '!！', '★', '$zoom', '【', '●'):
        x, y = (any(c in t.text for c in ([sign] if sign[0] == '$' else sign)) for t in (a, b))
        s += 0.4 if x and y else -0.4 if x != y else 0
    return s


def align(us, jp, names, gap=-0.6):
    n, m = len(us), len(jp)
    dp = [[j * gap for j in range(m + 1)]]
    how = [[2] * (m + 1)]
    for i in range(1, n + 1):
        prev, row, h = dp[-1], [i * gap * 3], [1]
        for j in range(1, m + 1):
            best = max((prev[j - 1] + score(us[i - 1], jp[j - 1], names), 0), (row[j - 1] + gap, 2),
                       (prev[j] + gap * 3, 1), key=lambda t: t[0])
            row.append(best[0])
            h.append(best[1])
        dp.append(row)
        how.append(h)
    out, i, j = [], n, m
    while i and j:
        k = how[i][j]
        if k == 0:
            out.append((i - 1, j - 1))
        i, j = i - (k != 2), j - (k != 1)
    return out[::-1]


def scripts(us, jp):
    """[(ruta, [Line], [Line])] de cada guion; y los que la japonesa no tiene."""
    out, missing = [], []
    for path in adapter.text_files(us):
        if not path.endswith('.sbl'):
            continue
        other = path.replace('/en/', '/')[:-3] + ('sb' if path.startswith('cf') else 'bin')
        if other not in jp.entries:
            missing.append(path)
            continue
        a = [Line(F.out(r), False) if F.visible(r) else Line(ja(r), True) for r in F.sbl_strings(us.read(path))[2]]
        b = [Line(ja(r), not JAPANESE.search(ja(r)) and bool(F.INTERNAL.match(r) or not r.strip()))
             for r in script_strings(jp.read(other))]
        out.append((path, a, b))
    return out, missing


def common_names(pairs):
    seen = collections.defaultdict(collections.Counter)
    for a, b in pairs:
        if a.speaker and b.speaker:
            seen[a.speaker][b.speaker] += 1
    return {k: c.most_common(1)[0][0] for k, c in seen.items()}


def seconds(raw):
    a, b, c = map(int, raw.split()[0].split(b':'))
    return a * 60 + b + c / 30


def subtitles(a, b):
    """{id: japonés}: los subtítulos japoneses que comparten pantalla con cada uno de los ingleses."""
    def spans(data, dec):
        rows = [(seconds(m[1]), dec(m[2])) for m in F.SUB.finditer(data)]
        ends = [t for t, _ in rows[1:]] + [rows[-1][0] + 3 if rows else 0]
        return [(t, min(e, t + 12), flat(s)) for (t, s), e in zip(rows, ends)]
    us, jp = spans(a, F.out), spans(b, ja)
    out = {}
    for i, (t, e, s) in enumerate(us):
        hits = [y for u, v, y in jp if y and min(e, v) - max(t, u) > 0.4 * min(e - t, v - u)]
        if s and hits:
            out[f'{i:04d}'] = ' / '.join(hits)
    return out


def main():
    iso = {(v, d): isomod.Iso(str(adapter.LOCAL / v / f'original-{d}.iso')) for v in ('', 'ja') for d in adapter.DISCS}
    group = lambda v, d, n: adapter.Group(iso[v, d], n)    # noqa: E731
    us, jp = group('', 1, '0'), group('ja', 1, '0')
    found = {}

    todo, missing = scripts(us, jp)
    names = {}
    for _ in range(3):      # los nombres de una vuelta afinan la siguiente
        done = [(p, a, b, align(a, b, names)) for p, a, b in todo]
        names = common_names((a[i], b[j]) for _, a, b, pairs in done for i, j in pairs)
    odd = 0
    for path, a, b, pairs in done:
        for i, j in pairs:
            if a[i].internal or not JAPANESE.search(b[j].text):
                continue
            if a[i].speaker and names[a[i].speaker] != b[j].speaker:
                odd += 1
            found[f'0/{path}#{i:04d}'] = flat(b[j].text)

    for path in adapter.text_files(us):
        x = us.read(path)
        if path.endswith('.txd'):
            p, q = F.txd_strings(x), F.txd_strings(jp.read(path))
            if len(p) == len(q):
                pairs = [(i, i) for i in range(len(p))]
            else:
                pairs = align([Line(F.out(r), False) for r in p], [Line(ja(r), False) for r in q], {})
            new = {f'{i:04d}': ja(q[j]) for i, j in pairs}
        elif path.startswith('yamamoto/'):
            secs, new = F.bat_split(jp.read('yamamoto/batdat.bin'))[2], {}
            for k, (size, cols) in F.TABLES.items():
                for r, c, pos in F.bat_ptrs(secs[k], size, cols):
                    new[f'{k:02d}-{r:03d}-{"nd"[c]}'] = ja(F.cstr(secs[k], pos))
        elif path.startswith('iwase/'):
            new = {k: re.sub(r'\\n|\s*\r\n\s*', '', m[2].decode('cp932', 'replace')) for m, k in F.iw_fields(jp.read(path))}
        else:
            continue
        found |= {f'0/{path}#{k}': flat(v) for k, v in new.items()}

    for d in adapter.DISCS:
        a, b = group('', d, str(d)), group('ja', d, str(d))
        for path in adapter.text_files(a):
            other = path.replace('/en/', '/')
            if other in b.entries:
                found |= {f'{d}/{path}#{k}': v for k, v in subtitles(a.read(path), b.read(other)).items()}
            else:
                missing.append(path)

    rows, total = [], collections.Counter()
    for l in (adapter.LOCAL / 'source.jsonl').read_text(encoding='utf-8').splitlines():
        r = json.loads(l)
        k = r['key']
        s = names.get(r['en']) if k.startswith('nombres#') else found.get(k)
        kind = '/'.join(k.split('#')[0].split('/')[:2])
        total[kind, bool(s and JAPANESE.search(s))] += 1
        if s and JAPANESE.search(s):
            rows.append({'key': k, 'ja': s})
    OUT.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    for kind in sorted({k for k, _ in total}):
        print(f'{kind:24} {total[kind, True]:5} con apoyo, {total[kind, False]:4} sin')
    print(f'{len(rows)} líneas en {OUT}; {odd} con otro nombre de quien habla; sin versión japonesa: {", ".join(missing) or "nada"}')


if __name__ == '__main__':
    main()
