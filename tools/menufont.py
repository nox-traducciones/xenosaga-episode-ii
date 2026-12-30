"""Letras españolas para las tres fuentes pequeñas de los menús.

Las usan los nombres, el lugar y los títulos de las ventanas (TECH.md, «Fuentes pequeñas del
menú»). En las dos primeras cada letra son dos dibujos: el brillo (8 bits) y la letra nítida
encima (4 bits), en font.xtx. La de los títulos tiene solo la letra, en font.xtx (4 bits) y otra
vez en battle01.xtx (8 bits). Aquí se componen con la letra original más la tilde, se ponen en
zonas libres de las texturas y se agrega una rutina que las busca cuando las del juego
(0x21a7d8, 0x21abe8 y 0x21afe8) no reconocen un byte.
"""
import struct

import gs
import text

FONT, BATTLE = 'yosikawa/font.xtx', 'yosikawa/battle01.xtx'
CAVE = (0x694680, 0x6949B0)         # final de una zona de mensajes de error (exe.POOL)
SPRITES = 0x3E7EE0                  # tabla de sprites: textura, u, v, ancho, alto, clut
UPPER, LOWER = 'ÁÉÍÓÚÜÑ', 'áéíóúüñ'
PLAIN = dict(zip(UPPER + LOWER, 'AEIOUUNaeiouun'))
LEVELS = ' .:-=+*#%@ABCDEF'
ACUTE = {4: ['  *F=', ' :FC ', ' :*  '], 3: ['  @B', ' -F-', ' .: ']}
DIAER = {4: ['BB BB', 'BB BB', '.. ..'], 3: ['F= F=', 'F= F=', '']}
TILDE = {4: [' *F@:B*', ':C:%FF:', '   . . '], 3: ['=FA-B', 'B-DF=', '']}

# (sprite de la letra nítida, primera letra, renglones de la letra, renglón donde empieza,
#  alto del dibujo, corrimiento vertical, margen del brillo, ancho de la tilde, u que se recorta y ancho de la i)
FONTS = [
    (0xA0, 'A', 14, 0, 14, 0, 4, 4, 1, 2), (0x16, 'a', 14, 0, 14, 0, 4, 4, 1, 2),
    (0x7A, 'A', 11, 3, 14, -3, 2, 3, 1, 2), (0x7C, 'a', 10, 2, 12, 0, 2, 3, 2, 3),
]
AT8, AT4 = (0, 168), (0, 186)       # zonas libres: ningún sprite las lee y están en cero
TITLES = [      # títulos: sprite en font.xtx y en battle01.xtx, recorte y ancho de la i, zona libre en cada una
    (0x18, 0x2BA, 1, 2, (128, 186), (160, 130)),
    (0x19, 0x2BB, 1, 2, (128, 200), (118, 190)),
]


def sprite(elf, i):
    return struct.unpack_from('<BBHHHH2xI', elf, SPRITES - 0x11F000 + 16 * i)


def compose(x, elf, font, ch):
    """Dibujo nítido de la letra: renglones de valores 0-15."""
    ids, first, rows, top, height, _, _, size, _, _ = font
    _, _, u, v, w, _, _ = sprite(elf, ids)
    base = PLAIN[ch]
    g = [[x.get4(u + w * (ord(base) - ord(first)) + i, v + j) for i in range(w)] for j in range(rows)]
    if base == 'i':
        for j in range(3 if size == 4 else 1):
            g[j] = [0] * w
    if ch in UPPER and not top:
        g = shrink(g, 13, 10)
    g = [[0] * w for _ in range(top)] + g
    accent(g, ch, size)
    return g[:height]


def shrink(g, rows, new):
    """Mayúscula sin lugar arriba para la tilde: de rows renglones a new."""
    w = len(g[0])
    out = [[0] * w for _ in range(rows - new)]
    for j in range(new):
        a, b = j * rows / new, (j + 1) * rows / new
        part = [(k, min(b, k + 1) - max(a, k)) for k in range(int(a), min(rows, int(b) + 1))]
        out.append([round(sum(g[k][i] * f for k, f in part if f > 0) / (b - a)) for i in range(w)])
    return out + g[rows:]


def accent(g, ch, size):
    w = len(g[0])
    mark = (TILDE if ch in 'Ññ' else DIAER if ch in 'Üü' else ACUTE)[size]
    ink = [i for i in range(w) if any(r[i] > 7 for r in g)]
    left = round((min(ink) + max(ink) + 1 - max(map(len, mark))) / 2)
    for j, r in enumerate(mark):
        for i, c in enumerate(r):
            if c != ' ' and 0 <= left + i < w:
                g[j][left + i] = max(g[j][left + i], LEVELS.index(c))


def title(get, elf, ids, ch):
    """Letra de los títulos; get lee la textura."""
    _, _, u, v, w, _, _ = sprite(elf, ids)
    base = PLAIN[ch]
    u += w * (ord(base) - ord('A' if ch in UPPER else 'a'))
    g = [[get(u + i, v + j) for i in range(w)] for j in range(11)]
    if ch in UPPER:
        g = shrink([[0] * w] + g[1:10], 10, 7) + [[0] * w]
        g[2] = [0] * w
    if base == 'i':
        g[:3] = [[0] * w for _ in range(3)]
    accent(g, ch, 3)
    return g


GAIN, TOP = {4: 20.2, 2: 17.5}, 96     # medidos en las letras originales


def glow(g, m):
    """El brillo original: la letra desenfocada con un triángulo de m píxeles por lado."""
    w, h, k = len(g[0]), len(g), [m + 1 - abs(i) for i in range(-m, m + 1)]
    total = sum(k) ** 2
    out = []
    for y in range(h + 2 * m):
        out.append([])
        for x in range(w + 2 * m):
            s = sum(k[b] * k[a] * g[y - b][x - a] for b in range(2 * m + 1) for a in range(2 * m + 1)
                    if 0 <= y - b < h and 0 <= x - a < w)
            out[-1].append(min(TOP, round(s / total * GAIN[m])))
    return out


def layout():
    """[(fuente, letras, u8, v8, u4, v4)]"""
    out, v8, v4 = [], AT8[1], AT4[1]
    for f, letters in zip(FONTS, (UPPER, LOWER, UPPER, LOWER)):
        out.append((f, letters, AT8[0], v8, AT4[0], v4))
        v8 += f[4] + 2 * f[6]
        v4 += f[4]
    assert v8 <= 256 and v4 <= 256
    return out


def paint(get, put, u, v, g):
    for j, r in enumerate(g):
        for i, c in enumerate(r):
            assert not get(u + i, v + j), 'zona ocupada'
            put(u + i, v + j, c)


def textures(read, elf):
    """{ruta: bytes} de las texturas cambiadas; read(ruta) da la original."""
    x, b = gs.Xtx(read(FONT), 8), gs.Xtx(read(BATTLE), 16)
    for f, letters, u8, v8, u4, v4 in layout():
        w, m = sprite(elf, f[0])[4], f[6]
        for n, ch in enumerate(letters):
            g = compose(x, elf, f, ch)
            paint(x.get4, x.set4, u4 + n * w, v4, g)
            paint(x.get8, x.set8, u8 + n * (w + 2 * m), v8, glow(g, m))
    for (small, big, _, _, at4, at8), letters in zip(TITLES, (UPPER, LOWER)):
        for n, ch in enumerate(letters):
            step = 9 if letters is UPPER else 8
            paint(x.get4, x.set4, at4[0] + n * step, at4[1], title(x.get4, elf, small, ch))
            paint(b.get8, b.set8, at8[0] + n * step, at8[1], title(b.get8, elf, big, ch))
    return {FONT: x.bytes(), BATTLE: b.bytes()}


# --- rutina ---
V0, V1, A0, A1, A2, A3, T0, T1 = range(2, 10)
S0, S1, S2, S3, S4, S5, RA = 16, 17, 18, 19, 20, 21, 31


def _i(op, rs, rt, im):
    return op << 26 | rs << 21 | rt << 16 | im & 0xFFFF


def assemble(base, lines):
    """lines: etiquetas (str) o instrucciones; un destino es ('b'|'j'|'jal', ...)."""
    labels, pc = {}, base
    for l in lines:
        if isinstance(l, str):
            labels[l] = pc
        else:
            pc += 4
    out = []
    for l in lines:
        if isinstance(l, str):
            continue
        if isinstance(l, tuple):
            kind, a, b, to = l
            to = labels.get(to, to)
            if kind in ('beq', 'bne'):
                l = _i(4 if kind == 'beq' else 5, a, b, (to - base - 4 * len(out) - 4) >> 2)
            else:
                l = (2 if kind == 'j' else 3) << 26 | (to & 0x0FFFFFFF) >> 2
        out.append(l)
    return out


def lui(r, v): return _i(15, 0, r, v)
def ori(r, s, v): return _i(13, s, r, v)
def addiu(r, s, v): return _i(9, s, r, v)
def lbu(r, off, s): return _i(36, s, r, off)
def lb(r, off, s): return _i(32, s, r, off)
def sw(r, off, s): return _i(43, s, r, off)


def addu(d, s, t): return s << 21 | t << 16 | d << 11 | 0x21
def move(d, s): return addu(d, s, 0)


NOP = 0


def routine(elf):
    """{dirección: bytes} de la rutina, sus tablas y los dos desvíos."""
    entries, index, records = [], {}, []
    for k, (f, letters, u8, v8, u4, v4) in enumerate(layout()):
        w, h, m, cut, less = sprite(elf, f[0])[4], f[4], f[6], f[8], f[9]
        clut4 = sprite(elf, f[0])[6]
        clut8 = sprite(elf, 0x12)[6]
        for narrow in (0, 1):               # la i va aparte: es más angosta
            n = letters.index('Íí'[k % 2]) if narrow else 0
            index[k, narrow] = len(entries)
            c, d = (cut, less) if narrow else (0, 0)
            entries.append(struct.pack('<BBHHHH2xI', 0, 0, u8 + n * (w + 2 * m) + c, v8, w + 2 * m - d, h + 2 * m, clut8))
            entries.append(struct.pack('<BBHHHH2xI', 0, 0, u4 + n * w + c, v4, w - d, h, clut4))
    for k, (small, big, cut, less, at4, at8) in enumerate(TITLES):
        step = 9 if k == 0 else 8           # el juego suma 1 después de cada mayúscula
        for narrow in (0, 1):
            n = (UPPER, LOWER)[k].index('Íí'[k]) if narrow else 0
            index[k + 4, narrow] = len(entries)
            c, d = (cut, less) if narrow else (0, 0)
            for ids, at in ((small, at4), (big, at8)):
                tex, clut = sprite(elf, ids)[0], sprite(elf, ids)[6]
                entries.append(struct.pack('<BBHHHH2xI', tex, 0, at[0] + n * step + c, at[1], step - d, 11, clut))
    for k, letters in enumerate((UPPER, LOWER)):
        for n, ch in enumerate(letters):
            thin = ch in 'Íí'
            b = text.encode(ch)
            assert len(b) == 1 or b == b'\xa4\xa2'
            records.append(struct.pack('<BBBb', b[0], 0 if thin else n, index[k, thin], FONTS[k + 2][5]))
    at = CAVE[0]
    first = (at - SPRITES) // 16
    assert (at - SPRITES) % 16 == 0
    data = b''.join(entries) + b''.join(records) + bytes(4)
    table = at + 16 * len(entries)
    code_at = at + len(data)
    hi, lo = (table + 0x8000) >> 16, table & 0xFFFF

    def two(tag, fonts, ascii_, fail, hit, shift):
        return [
            tag,
            _i(11, V0, V1, 0x1B),                       # sltiu v1, v0, 0x1b (lo que hacía el juego)
            ('bne', V1, 0, tag + 'a'), NOP,
            move(T0, S0), ('jal', 0, 0, 'find'), addiu(T1, 0, index[fonts, 0]),
            ('beq', V0, 0, tag + 'f'), move(S0, T0),
            sw(V0, -0x4DF0, S4), addiu(S3, V0, 1), move(S2, A3),
            ('j', 0, 0, hit), shift,
            tag + 'f', ('j', 0, 0, fail), NOP,
            tag + 'a', ('j', 0, 0, ascii_), NOP]

    lines = (two('d1', 0, 0x21A8C0, 0x21A828, 0x21A978, NOP)
             + two('d2', 2, 0x21ACE8, 0x21AC40, 0x21AD94, move(S5, V1)) + [
        'd3', move(T0, S2), ('jal', 0, 0, 'find'), addiu(T1, 0, index[4, 0]),
        ('beq', V0, 0, 'd3f'), move(S2, T0),
        S4 << 16 | V1 << 11 | 0x2B, addu(V0, V0, V1),               # sltu v1, zero, s4: battle01
        sw(V0, -0x4DF0, S3),
        ('j', 0, 0, 0x21B170), move(S1, A3),
        'd3f', ('j', 0, 0, 0x21B304), NOP,
        # t0: texto; t1: primer sprite -> v0: sprite (0 si no está), a3: cuadro, v1: corrimiento
        'find', lbu(A0, 0, T0), lui(A1, hi), addiu(A1, A1, lo),
        'loop', lbu(V0, 0, A1), NOP,
        ('beq', V0, 0, 'fail'), NOP,
        ('beq', V0, A0, 'found'), NOP,
        ('beq', 0, 0, 'loop'), addiu(A1, A1, 4),
        'found', addiu(V0, 0, 0xA4),
        ('bne', A0, V0, 'ok'), NOP,
        addiu(T0, T0, 1), lbu(V0, 0, T0), addiu(A2, 0, 0xA2),       # é = A4 A2
        ('bne', V0, A2, 'fail'), NOP,
        'ok', lbu(A3, 1, A1), lbu(V0, 2, A1), lb(V1, 3, A1),
        addu(V0, V0, T1), lui(A2, first >> 16), ori(A2, A2, first & 0xFFFF),
        RA << 21 | 8, addu(V0, V0, A2),
        'fail', addiu(T0, T0, 1), RA << 21 | 8, move(V0, 0)])
    code = assemble(code_at, lines)
    starts, pc = {}, code_at
    for l in lines:
        if isinstance(l, str):
            starts[l] = pc
        else:
            pc += 4
    assert pc <= CAVE[1], f'la rutina no cabe: {pc:#x}'
    out = {at: data + struct.pack(f'<{len(code)}I', *code)}
    for addr, tag, was, slot in ((0x21A8B0, 'd1', (0x2442FFE0, 0x2C43001B), 0x2442FFE0),
                                 (0x21ACD8, 'd2', (0x2442FFE0, 0x2C43001B), 0x2442FFE0),
                                 (0x21B118, 'd3', (0x1000007A, 0x26520001), NOP)):
        assert struct.unpack_from('<2I', elf, addr - 0x11F000) == was, f'otro ejecutable: {addr:#x}'
        out[addr] = struct.pack('<2I', 2 << 26 | starts[tag] >> 2, slot)
    return out
