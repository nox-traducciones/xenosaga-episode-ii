"""Adaptador de Xenosaga Episode II (PS2, USA, dos discos) para el kit de traducción.

  adapter.py export                 ISO originales -> source de loc.json
  adapter.py roundtrip [--rewrite]  importa sin cambios y compara cada archivo; con --rewrite
                                    obliga a rehacer todas las cadenas con su mismo texto
  adapter.py import [--pseudo] [--disc N]
                                    translation/ -> ../local/xenosaga-episode-ii/build/disc{1,2}.iso

El grupo 0 (XENOSAGA.00-.02) es idéntico en los dos discos: su texto se exporta una vez y se
escribe en los dos. Claves: GRUPO/ruta#id; los nombres de quien habla van en nombres#NNNN; los
textos del ejecutable, en exe/ (exe.py); los dibujados en imágenes, en img/ (images.jsonl).
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import captions     # noqa: E402
import exe          # noqa: E402
import formats      # noqa: E402
import iso as isomod    # noqa: E402
import labels       # noqa: E402
import menufont     # noqa: E402
import pictures     # noqa: E402
import xsarc        # noqa: E402

LOCAL = (ROOT / '../local/xenosaga-episode-ii').resolve()
DISCS = {1: 'SLUS_208.92', 2: 'SLUS_211.33'}      # los ejecutables son idénticos
ELF_BASE = 0x120000 - 0x1000    # dirección - posición en el archivo (.text a .sdata)
SECTOR = 2048
VOICES = LOCAL / 'voices.jsonl'     # quién habla en las escenas, deducido con las fichas (el juego no lo dice)
IMAGES = LOCAL / 'images.jsonl'     # texto dibujado en las imágenes, transcrito a mano


class Group:
    def __init__(self, iso, n):
        self.iso, self.n = iso, n
        self.names = sorted(f.name for f in iso.files if re.fullmatch(rf'XENOSAGA\.{n}[0-9]', f.name))
        self.index = iso.read(self.names[0])
        self.entries = {e[0]: e for e in xsarc.parse(self.index)}
        self.parts, pos = [], 0
        for name in self.names:
            f = iso.get(name)
            self.parts.append((pos, f))
            pos += isomod.sectors(f.size)
        self.end = pos

    def read(self, path):
        """Los bytes guardados; de los comprimidos (titleobj.xtx), sin descomprimir: arx.py."""
        _, sector, size, _, _ = self.entries[path]
        base, f = next(p for p in reversed(self.parts) if p[0] <= sector)
        return self.iso.read(f.name, (sector - base) * SECTOR, size)

    def changes(self, files):
        """{contenedor: Change}. Lo que no cabe en sus sectores va al final del último contenedor."""
        out = {f.name: isomod.Change(f.size) for _, f in self.parts}
        last = self.parts[-1][1].name
        for path, data in files.items():
            _, sector, size, _, pos = self.entries[path]
            if isomod.sectors(len(data)) > isomod.sectors(size):
                tail = out[last].tail
                sector = self.end + len(tail) // SECTOR
                out[last].tail = tail + data + b'\0' * (-len(data) % SECTOR)
            else:
                base, f = next(p for p in reversed(self.parts) if p[0] <= sector)
                out[f.name].patches.append(((sector - base) * SECTOR, data + b'\0' * (-len(data) % SECTOR)))
            q = pos + (self.index[pos] & 0x3f)
            out[self.names[0]].patches.append((q, sector.to_bytes(3, 'little') + struct.pack('<I', len(data))))
        return {k: c for k, c in out.items() if c.patches or c.tail}


def open_disc(d):
    iso = isomod.Iso(str(LOCAL / f'original-{d}.iso'))
    return iso, {n: Group(iso, n if n == '0' else str(d)) for n in ('0', str(d))}


def text_files(group):
    return [p for p in sorted(group.entries) if formats.handler(p)]


def config():
    return json.loads((ROOT / 'loc.json').read_text(encoding='utf-8'))


def collect():
    lines, names, first = [], {}, {}
    for d in DISCS:
        _, groups = open_disc(d)
        for n, g in groups.items():
            if n == '0' and d == 2:
                continue
            for path in text_files(g):
                for it in formats.handler(path)[0](path, g.read(path)):
                    if it.speaker is not None:
                        names.setdefault(it.speaker, len(names))
                        first.setdefault(it.speaker, path)
                        if not re.search('[A-Za-z]', it.text):
                            continue
                    row = {'key': f'{n}/{path}#{it.id}', 'en': it.text}
                    if it.speaker:
                        row['speaker'] = it.speaker
                    if it.note:
                        row['note'] = it.note
                    if top := formats.limit(path, it.id):
                        row['max'] = top
                    lines.append(row)
    head = [{'key': f'nombres#{i:04d}', 'en': s, 'note': f'rótulo de quien habla; aparece primero en {first[s]}'}
            for s, i in names.items()]
    iso, _ = open_disc(1)
    for key, s, top, note in exe.Exe(iso.read(DISCS[1]), iso.read('OV02.OVL')).lines():
        lines.append({'key': key, 'en': s, 'note': note} | ({'max': top} if top else {}))
    if IMAGES.exists():
        lines += [json.loads(l) for l in IMAGES.read_text(encoding='utf-8').splitlines() if l.strip()]
    if VOICES.exists():
        voices = {r['key']: r['voice'] for r in map(json.loads, VOICES.read_text(encoding='utf-8').splitlines())}
        for row in lines:
            if v := voices.get(row['key']):
                row['note'] = '; '.join(filter(None, (row.get('note'), f'habla (deducido): {v}')))
    return head + lines


def translations():
    out = {}
    for f in sorted((ROOT / config()['translation']).rglob('*.jsonl')):
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                r = json.loads(l)
                out[r['key']] = r['es']
    return out


def build(d, new, source):
    """{grupo: {ruta: bytes}} con los archivos del disco d que cambian."""
    iso, groups = open_disc(d)
    names = {source[k]: v for k, v in new.items() if k.startswith('nombres#')}
    by_file = {}
    for k, v in new.items():
        path, ident = k.rsplit('#', 1)
        by_file.setdefault(path, {})[ident] = v
    res = {}
    for n, g in groups.items():
        res[n] = {}
        for path in text_files(g):
            mine = by_file.get(f'{n}/{path}', {})
            if mine or names:
                old = g.read(path)
                data = formats.handler(path)[1](path, old, mine, names)
                top = formats.FILES.get(path)
                if path.startswith('cf/en/'):
                    top = formats.SCRIPT - len(g.read(path.replace('/en/', '/')[:-1]))
                assert not top or len(data) <= top, f'{path}: {len(data)} bytes; en la memoria del juego caben {top}'
                if data != old:
                    res[n][path] = data
    return iso, groups, res


def patch_exe(iso, d, new, patches, more=None):
    """{archivo: Change} del ejecutable y de OV02.OVL."""
    old, ovl = iso.read(DISCS[d]), iso.read('OV02.OVL')
    elf, ovl2 = exe.Exe(old, ovl).apply(new)
    if patches:
        elf = bytearray(elf)
        for addr, was, code in exe.PATCHES:
            assert struct.unpack_from('<I', elf, addr - ELF_BASE)[0] == was, f'otro ejecutable: {addr:#x}'
            struct.pack_into('<I', elf, addr - ELF_BASE, code)
        for addr, data in (menufont.routine(old) | (more or {})).items():
            elf[addr - ELF_BASE:addr - ELF_BASE + len(data)] = data
        elf = bytes(elf)
    out = {}
    for name, a, b in ((DISCS[d], old, elf), ('OV02.OVL', ovl, ovl2)):
        if a != b:
            out[name] = isomod.Change(len(a))
            out[name].patches.append((0, b))
    return out


def redraw(iso, d, group, files, new, source):
    """Fuentes chicas con tildes y textos dibujados: agrega a files lo que cambia del grupo 0 y
    devuelve ({dirección: bytes} del ejecutable, {archivo: Change} de OV01.OVL)."""
    elf, ovl = iso.read(DISCS[d]), iso.read('OV01.OVL')
    drawn = {k: v for k, v in new.items() if k.startswith('img/') and v != source[k]}
    read = lambda p: files.get(p) or group.read(p)
    files.update(menufont.textures(read, elf))
    textures, code, hits = labels.build(read, elf, ovl, drawn)
    files.update(textures)
    files.update(pictures.build(read, drawn))
    files.update(captions.build(read, drawn))
    out = {}
    if hits:
        out['OV01.OVL'] = isomod.Change(len(ovl))
        out['OV01.OVL'].patches += [(a - labels.OV_BASE, b) for a, b in sorted(hits.items())]
    return code, out


def pseudo_drawn(key, s):
    """Para los textos dibujados: letras españolas y un 15 % más largo (los resúmenes, hasta un 20 %)."""
    t = s.translate(str.maketrans('aeiounAEIOUN', 'áéíóúñÁÉÍÓÚÑ'))
    if key in labels.LABELS and labels.LABELS[key][0].cells:
        return t
    extra = len(s) * 15 // 100
    return t + (' ' + 'ñandú y pingüino, ' * 9)[:extra] if extra > 9 else t + 'Ñ' * extra


def pseudo(s, top=None, grow=0.4):
    """Un 40 % más largo (o lo que quepa en top) y con letras españolas; los códigos quedan."""
    parts = re.split(r'(\$[a-z]+[\w,.\-]*;?|%[a-zA-Z][0-9+\-]*|&\d\d|<[^>]*>|\{[0-9A-F]+\}|£°|●|%%|\n)', s)
    end = len(parts)            # lo que se agrega va delante de los códigos del final
    while end > 1 and not parts[end - 1]:
        end -= 2
    tail = ''.join(parts[end:])
    parts = parts[:end]
    t = ''.join(p if i % 2 else p.translate(str.maketrans('aeiounAEIOUN', 'áéíóúñÁÉÍÓÚÑ')) for i, p in enumerate(parts))
    for extra in range(max(1, int(len(s) * grow)), 0, -1):
        res = '¿' + t + ('ñandú ' * 99)[:extra] + '»' + tail
        if not top or len(exe.encode(res)) <= top:
            return res
    return (t + tail).replace('é', 'e').replace('É', 'E')        # é ocupa 2 bytes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['export', 'import', 'roundtrip'])
    ap.add_argument('--pseudo', action='store_true')
    ap.add_argument('--rewrite', action='store_true')
    ap.add_argument('--disc', type=int, choices=DISCS, help='solo ese disco (los dos se pueden armar a la vez)')
    a = ap.parse_args()
    rows = collect()
    source = {r['key']: r['en'] for r in rows}
    assert len(source) == len(rows), 'claves repetidas'
    if a.cmd == 'export':
        dest = (ROOT / config()['source']).resolve()
        dest.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
        print(len(rows), 'líneas ->', dest)
        return
    if a.cmd == 'roundtrip':
        bad = 0
        for d in DISCS:
            iso, groups, res = build(d, source if a.rewrite else {}, source)
            for n, files in res.items():
                for path, data in files.items():
                    old = groups[n].read(path)
                    if path.startswith('iwase/') and len(old) == len(data):
                        continue        # solo cambia la codificación de los signos (formats.iw_write)
                    bad += 1
                    at = next((i for i, (x, y) in enumerate(zip(old, data)) if x != y), min(len(old), len(data)))
                    print(f'disco {d} {n}/{path}: distinto en {at:#x}: {old[at-8:at+16]!r} -> {data[at-8:at+16]!r}')
            if patch_exe(iso, d, source if a.rewrite else {}, False):
                bad += 1
                print(f'disco {d}: ejecutable distinto')
            print(f'disco {d}: {sum(len(text_files(g)) for g in groups.values())} archivos con texto')
        print('distintos:', bad)
        sys.exit(bool(bad))
    new = {r['key']: pseudo_drawn(r['key'], r['en']) if r['key'].startswith('img/') else
           pseudo(r['en'], r.get('max'), 0.02 if 'batdat' in r['key'] else 0.4) for r in rows} if a.pseudo else translations()
    (LOCAL / 'build').mkdir(exist_ok=True)
    for d in [a.disc] if a.disc else DISCS:
        iso, groups, res = build(d, new, source)
        code, overlay = redraw(iso, d, groups['0'], res['0'], new, source)
        changes = {}
        for n, g in groups.items():
            changes.update(g.changes(res[n]))
        changes.update(patch_exe(iso, d, new, True, code))
        changes.update(overlay)
        dest = LOCAL / 'build' / f'disc{d}.iso'
        iso.write(str(dest), changes)
        print(dest, sum(map(len, res.values())), 'archivos cambiados')


if __name__ == '__main__':
    main()
