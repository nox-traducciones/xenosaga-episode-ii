"""Formatos de los archivos con texto. Cada uno: read(path, data) -> [Item] y
write(path, data, {id: texto}) -> bytes. Los renglones («\\n» literal) salen como saltos.

  .sbl  cadenas de los guiones: «SBL », versión, cantidad, ..., inicio de la tabla
        (0x14) y de las cadenas (0x18); la tabla son posiciones u32 desde ese inicio.
        «[Nombre]texto»: el nombre va aparte (nombres#...) porque se repite mucho.
  .txd  menús, tutorial y lugares: tabla de posiciones u32 y las cadenas detrás.
  batdat.us  datos del combate: 19 posiciones u32 de sección; las secciones de TABLES son
        registros de largo fijo que empiezan con posiciones u16 (nombre, descripción).
  movie/en/*.txt  subtítulos de las escenas: «HH:MM:SS<tab>texto»; «;» es comentario.
  iwase/*.txt  misiones, ciudadanos y tesoros: Campo:"texto", en Shift-JIS.
"""
import re
import struct
from collections import namedtuple

import text

Item = namedtuple('Item', 'id text speaker note', defaults=(None, None))


def out(raw):
    return text.decode(raw).replace('\\n', '\n')


def back(s):
    return text.encode(s.replace('\n', '\\n'))


def cstr(data, pos):
    return data[pos:data.index(b'\0', pos)]


def pad4(raw):
    return raw + b'\0' * (-len(raw) % 4)


# --- .sbl
SPEAKER = re.compile(r'\[([^\]]+)\](.*)', re.S)
INTERNAL = re.compile(rb'[a-z0-9_\-.\\/]+\Z|.*\.(xap|ipu|esd|adx|sfd|pxy|txy)\Z|[\w\-\\/]*[\\/][\w\-\\/]*\Z|[A-Za-z0-9]+_\w*\Z|EMAX\d+\Z|Situation\d\Z|EPSTAFF\Z|EP\d\d\Z', re.S)
DEBUG = re.compile(rb'1[12][\x80-\xff]')


def sbl_strings(data):
    assert data[:4] == b'SBL '
    n = struct.unpack_from('<I', data, 8)[0]
    tab, st = struct.unpack_from('<II', data, 0x14)
    return tab, st, [cstr(data, st + o) for o in struct.unpack_from(f'<{n}I', data, tab)]


def visible(raw):
    return bool(raw.strip()) and not INTERNAL.match(raw) and not DEBUG.match(raw) and re.search(rb'[A-Za-z]', raw)


def sbl_read(path, data):
    for i, raw in enumerate(sbl_strings(data)[2]):
        if visible(raw):
            s = out(raw)
            m = SPEAKER.match(s)
            yield Item(f'{i:04d}', m[2], m[1]) if m else Item(f'{i:04d}', s)


def sbl_write(path, data, new, names):
    tab, st, strs = sbl_strings(data)
    for i, raw in enumerate(strs):
        if visible(raw):
            m = SPEAKER.match(out(raw))
            key = f'{i:04d}'
            if key in new or (m and m[1] in names):
                body = new.get(key, m[2] if m else None)
                strs[i] = back(f'[{names.get(m[1], m[1])}]{body}' if m else body)
    offs, blob = [], bytearray()
    for s in strs:
        offs.append(len(blob))
        blob += s + b'\0'
    return data[:tab] + struct.pack(f'<{len(offs)}I', *offs) + data[tab + 4 * len(offs):st] + pad4(bytes(blob))


# --- .txd
def txd_strings(data):
    n = struct.unpack_from('<I', data)[0] // 4
    return [cstr(data, o) for o in struct.unpack_from(f'<{n}I', data)]


def txd_visible(raw):
    return re.search(rb'[A-Za-z]', re.sub(rb'%[a-z][0-9+\-]*|\$col\w+;', b'', raw))


def txd_read(path, data):
    for i, raw in enumerate(txd_strings(data)):
        if txd_visible(raw):
            yield Item(f'{i:04d}', out(raw))


def txd_write(path, data, new, names):
    strs = txd_strings(data)
    pos = 4 * len(strs)
    end = struct.unpack_from('<I', data, pos - 4)[0] + len(strs[-1]) + 1
    offs, blob = [], bytearray()
    for i, raw in enumerate(strs):
        offs.append(pos + len(blob))
        blob += (back(new[f'{i:04d}']) if f'{i:04d}' in new else raw) + b'\0'
    return struct.pack(f'<{len(offs)}I', *offs) + bytes(blob) + data[end:]


# --- batdat.us: sección -> (tamaño del registro, posiciones por registro)
TABLES = {1: (92, 1), 2: (92, 1), 7: (12, 2), 8: (12, 2), 9: (16, 2), 10: (16, 2), 11: (4, 2),
          12: (8, 2), 13: (16, 2), 14: (16, 2), 15: (16, 2)}
NOTES = {1: 'personaje o E.S.', 2: 'enemigo', 7: 'éter', 8: 'habilidad', 9: 'equipo de los E.S.', 10: 'objeto',
         11: 'llave secreta', 12: 'objeto clave', 13: 'técnica doble', 14: 'ataque de E.S.', 15: 'ataque de E.S.'}




def bat_split(data):
    first = struct.unpack_from('<I', data, 8)[0]
    n = struct.unpack_from('<I', data)[0]
    offs = list(struct.unpack_from(f'<{first // 4 - 1}I', data, 4))
    secs = {}
    bounds = offs[1:]
    for k, o in enumerate(bounds):
        secs[k + 1] = data[o:bounds[k + 1] if k + 1 < len(bounds) else len(data)]
    return n, offs, secs


def bat_ptrs(sec, size, cols):
    first = struct.unpack_from('<H', sec)[0]
    return [(r, c, struct.unpack_from('<H', sec, r * size + 2 * c)[0]) for r in range(first // size) for c in range(cols)]


def bat_read(path, data):
    _, _, secs = bat_split(data)
    for k, (size, cols) in TABLES.items():
        for r, c, p in bat_ptrs(secs[k], size, cols):
            raw = cstr(secs[k], p)
            if re.search(rb'[A-Za-z]', raw):
                yield Item(f'{k:02d}-{r:03d}-{"nd"[c]}', out(raw), None, NOTES[k] + (', descripción' if c else ', nombre'))


def bat_write(path, data, new, names):
    n, offs, secs = bat_split(data)
    for k, (size, cols) in TABLES.items():
        sec, ptrs = secs[k], bat_ptrs(secs[k], size, cols)
        start = ptrs[0][2]
        if not any(i.startswith(f'{k:02d}-') for i in new):
            continue
        head, blob = bytearray(sec[:start]), bytearray()
        for r, c, p in ptrs:
            ident = f'{k:02d}-{r:03d}-{"nd"[c]}'
            at = start + len(blob)
            assert at < 0x10000, 'sección de batdat.us de más de 64 KB'
            struct.pack_into('<H', head, r * size + 2 * c, at)
            blob += (back(new[ident]) if ident in new else cstr(sec, p)) + b'\0'
        secs[k] = pad4(bytes(head + blob))
    pos, table, body = offs[1], [offs[0]], b''
    for k in sorted(secs):
        table.append(pos + len(body))
        body += secs[k]
    table[0] = offs[0] + len(body) + offs[1] - len(data)
    return struct.pack(f'<{1 + len(table)}I', n, *table) + body


# --- subtítulos
SUB = re.compile(rb'^(\d\d:\d\d:\d\d[ \t]+)([^\r\n]*?)([ \t]*\r?)$', re.M)
SUBCODE = re.compile(rb'\$[a-z]+[\d,.\-]*;')


def sub_read(path, data):
    for i, m in enumerate(SUB.finditer(data)):
        if re.search(rb'[A-Za-z]', SUBCODE.sub(b'', m[2])):
            yield Item(f'{i:04d}', out(m[2]), None, m[1].decode().strip())


def sub_write(path, data, new, names):
    it = iter(range(1 << 30))
    return SUB.sub(lambda m: (lambda k: m[1] + back(new[k]) + m[3] if k in new else m[0])(f'{next(it):04d}'), data)


# --- iwase
FIELD = re.compile(rb'([A-Za-z]+):"((?:\\"|[^"])*)"')
BLOCK = re.compile(rb'No\.(\d+)')

# la fila de kana de la fuente USA son ä é ê Ä ® (text.A4)
KANA = {ord(bytes((0xA4, b)).decode('euc_jp')): c for b, c in text.A4.items()}


def iw_out(raw):
    s = raw.decode('cp932').translate(KANA).replace('\r\n', '\n')
    return s.lstrip('\n').replace('\\n\n', '\n').replace('\\n', '\n').replace('\\"', '"')


def iw_fields(data):
    marks = [(m.start(), m[1].decode()) for m in BLOCK.finditer(data)]
    for m in FIELD.finditer(data):
        num = [n for p, n in marks if p < m.start()][-1]
        yield m, f'{int(num):03d}-{m[1].decode()}'


def iw_read(path, data):
    for m, key in iw_fields(data):
        s = iw_out(m[2])
        if re.search('[A-Za-z]', s):
            yield Item(key, s, None, m[1].decode())


def iw_write(path, data, new, names):
    """Todo el archivo pasa de Shift-JIS a la codificación del juego: con los parches
    exe.PATCHES el lector copia los bytes tal cual (sin él, convierte los bytes altos
    de a dos desde Shift-JIS y las letras españolas se rompen)."""
    res, last = bytearray(), 0
    crlf = b'\r\n'
    fields = list(iw_fields(data))
    if not new:
        return data
    new = {k: new.get(k, iw_out(m[2])) for m, k in fields}
    for m, key in fields:
        top = limit(path, key)
        assert not top or len(text.encode(new[key])) <= top, f'{path}#{key}: más de {top} bytes'
        body = b'\\n\r\n'.join(text.encode(x).replace(b'"', b'\\"') for x in new[key].split('\n'))
        res += data[last:m.start(2)] + (crlf if m[2].startswith((b'\r', b'\n')) else b'') + body
        last = m.end(2)
    return bytes(res) + data[last:]


# topes que impone la memoria del juego (TECH.md, «Topes de memoria»), en bytes
FIELDS = {      # iwase: lugar de cada campo en su registro, sin contar el 00 (con exe.PATCHES)
    'iwase/QuestMes.txt': {'Subject': 64, 'Locate': 63, 'Client': 63, 'MesIPG': 256, 'MesSCD': 256, 'MesFLD': 256,
                           'UkunSCD': 1024, 'UkunFLD': 896},
    'iwase/Citizen.txt': {'Name': 39, 'Sex': 15, 'Age': 23, 'Hobby': 47, 'Profile': 191},
    'iwase/Treasure.txt': {'Item': 20, 'Locate': 26, 'Expl': 120},
}
FILES = {'yamamoto/batdat.us': 0x14100, 'yosikawa/MainMenu.txd': 0x4000, 'yosikawa/Tutorial.txd': 0x2000}
SCRIPT = 0x20000        # un guion de campo (.sb) y sus textos (.sbl), juntos


def limit(path, ident):
    return FIELDS.get(path, {}).get(ident.rsplit('-', 1)[-1])


HANDLERS = [
    (re.compile(r'(cf|model/map)/en/[^/]+\.sbl\Z'), sbl_read, sbl_write),
    (re.compile(r'yosikawa/\w+\.txd\Z'), txd_read, txd_write),
    (re.compile(r'yamamoto/batdat\.us\Z'), bat_read, bat_write),
    (re.compile(r'movie/en/\w+\.txt\Z'), sub_read, sub_write),
    (re.compile(r'iwase/(QuestMes|Citizen|Treasure)\.txt\Z'), iw_read, iw_write),   # los *2.txt son la versión japonesa, sin uso
]


def handler(path):
    return next((h[1:] for h in HANDLERS if h[0].match(path)), None)
