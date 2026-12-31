"""Textos dibujados en los efectos y en la pantalla de carga: el nombre del lugar al entrar a una
zona, EXIT, la presentación de las misiones GS, «Loading...» y «○ button: Start».

  - simajiri/esd/*.esd: efectos con sus texturas dentro. Cada bloque: tamaño + 64, tamaño, formato,
    número, ancho, alto, bits (4 o 8), nombre con NUL y, desde 0x40, los píxeles sin entrelazar.
    La paleta es otro bloque con el mismo nombre y .clt (de 256 colores, en orden CSM1).
  - yajima/synopsis.bin: dos XTX de 512 x 128 en color directo.
El tamaño de los archivos no cambia.
"""
import re
import struct

from PIL import Image, ImageChops, ImageFilter

import labels as L

ESD = 'simajiri/esd/'
SYNOPSIS = 'yajima/synopsis.bin'
BES, COU, ALE = 'Besley.ttf', 'CourierPrime-Bold.ttf', 'AlegreyaSans-Medium.ttf'


def chunks(data):
    """{nombre: (posición de los píxeles, ancho, alto, bits)}"""
    out = {}
    for m in re.finditer(rb'[\w\-]+\.(?:bmp|clt)', data):
        a = m.start() - 20
        if a < 0:
            continue
        size, pix, _, _, w, h, bits = struct.unpack_from('<IIHHHHI', data, a)
        if size == pix + 64:
            out[m[0].decode()] = (a + 64, w, h, bits & 255)
    return out


class Texture:
    def __init__(self, data, name):
        """data: bytearray del .esd, que se cambia en el lugar."""
        c = chunks(data)
        self.data = data
        self.at, self.w, self.h, self.bits = c[name + '.bmp']
        p, w, h, _ = c[name + '.clt']
        self.clut = [tuple(data[p + 4 * i:p + 4 * i + 4]) for i in range(1 << self.bits)]
        if self.bits == 8:
            self.clut = [self.clut[i & ~24 | (i & 8) << 1 | (i & 16) >> 1] for i in range(256)]

    def image(self):
        raw = self.data[self.at:self.at + self.w * self.h * self.bits // 8]
        idx = raw if self.bits == 8 else [v for b in raw for v in (b & 15, b >> 4)]
        im = Image.new('RGBA', (self.w, self.h))
        im.putdata([self.clut[i] for i in idx])
        return im

    def put(self, pixels):
        pal = L.Palette(self.clut)
        idx = [pal.nearest(p) for p in pixels]
        if self.bits == 4:
            idx = [a | b << 4 for a, b in zip(idx[::2], idx[1::2])]
        self.data[self.at:self.at + len(idx)] = bytes(idx)


def halo(m, top, level, blur, gain):
    """Letra con opacidad top y un halo parejo alrededor, de opacidad level."""
    glow = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, round(v * gain)))
    return [(0, 0, 0, max(level * g / 255, top * c / 255)) for c, g in zip(m.getdata(), glow.getdata())]


PLACE = L.S((BES, (400,), 21.5, 1.05, 24, 0))
EXIT = L.S((L.ORB, (800,), 15, 1.3, 21, 0))
FIRST = L.S((ALE, (), 20, 1.0, 38, 0), 0, .2, 2)
WORDS = L.S((ALE, (), 25, 1.0, 38, 0), 0, .2, 3)
SMALL = L.S((ALE, (), 21, 1.0, 38, 0), 0, .2, 2)
START = L.S((L.ARC, (400, 125), 24, 1.12, 39, 0), 0, .2, 2)
WARN = L.S((L.ROB, (900,), 22, 1.2, 41, 0), 0, .2, 2)

# clave: (archivos, textura, estilo, (izquierda, derecha) del texto, alineación)
_zone = lambda f, t, right=243: ((f'ce{f}',), t, PLACE, (6, right), 'r')
GS = ('ce052_001', 'ce052_002', 'ce052_003', 'ce052_015', 'ce052_016', 'ce052_017')
PLACES = {f'img/rotulos-lugares#{i:02d}': v for i, v in enumerate(
    [_zone(f'{n:03d}_999', f'm{n:02d}-a') for n in range(1, 17)] +
    [_zone(f'017_99{6 + i}', f'm17{c}-a', 247) for i, c in enumerate('abcd')])}
PLACES |= {
    'img/rotulos-efectos#00': (('ce002_002',), 'exit_01-a', EXIT, (5, 59), 'c'),
    'img/rotulos-efectos#01': (GS, 'global_', FIRST, (2, 63), 'l'),
    'img/rotulos-efectos#02': (GS, 'samaritan_', WORDS, (10, 120), 'l'),
    'img/rotulos-efectos#03': (GS, 'campaign_', WORDS, (20, 124), 'l'),
    'img/rotulos-efectos#04': (GS, 'confidential_', SMALL, (22, 124), 'l'),
    'img/rotulos-efectos#05': (GS, 'report_', SMALL, (8, 62), 'l'),
    'img/rotulos-efectos#06': (('ce052_001', 'ce052_015'), 'start_', START, (2, 126), 'c'),
    'img/rotulos-efectos#07': (('ce052_002', 'ce052_016'), 'succeeded_', START, (20, 240), 'c'),
    'img/rotulos-efectos#08': (('ce000_033',), 'layoutwarning_', WARN, (10, 118), 'c'),
}
LOADING = L.S((COU, (), 21, 1.05, 14, 0))
BEGIN = L.S((ALE, (), 20, 1.12, 16, 0))
SCREEN = {'img/rotulos-carga#00': (LOADING, 129), 'img/rotulos-carga#01': (BEGIN, 128)}


def redraw(data, name, s, st, box, align):
    t = Texture(data, name)
    old = t.image()
    alpha = all(p[:3] == (0, 0, 0) for p in t.clut)
    m, _ = L.mask(s, t.w, t.h, st.text, box, align)
    top = max(p[3] for p in old.getdata())
    t.put(halo(m, top, top * .42, 1.7, 2.4) if alpha else L.Look(old, st.blur, st.cut).paint(m))


def over(back, color, cover):
    """Pinta color opaco (alfa 128) con esa cobertura sobre un píxel del juego."""
    k = cover / 255
    a = back[3] * (1 - k) + 128 * k
    return tuple(round((b * back[3] * (1 - k) + c * 128 * k) / a) if a else c for b, c in zip(back, color)) + (round(a),)


def synopsis(data, new):
    out = bytearray(data)
    starts = [m.start() for m in re.finditer(b'XTX\0', data)]
    assert len(starts) == 2, 'otro synopsis.bin'
    for i, start in enumerate(starts):
        s = new.get(f'img/rotulos-carga#{i:02d}')
        if not s:
            continue
        w, h = 512, 128
        at = start + struct.unpack_from('<I', data, start + 4)[0] - w * h * 4
        im = Image.frombytes('RGBA', (w, h), data[at:at + w * h * 4])
        x0, y0, x1, y1 = (310, 11, 439, 32) if i == 0 else (348, 9, 484, 31)
        st, room = SCREEN[f'img/rotulos-carga#{i:02d}']
        m, _ = L.mask(s, x1 - x0, y1 - y0, st.text, (0, room), 'l')
        drop = ImageChops.offset(m, 1 if i == 0 else 2, 1 if i == 0 else 4)
        px = im.load()
        ink = max((px[x, y] for y in range(y0, y1) for x in range(x0, min(x1, 460))),
                  key=lambda p: (p[3] > 120) * sum(p[:3]))[:3]
        for y in range(y1 - y0):
            a, b = px[347, y0 + y], px[467, y0 + y]       # la barra, a los lados del texto
            for x in range(x1 - x0):
                if i == 0:
                    back = (36, 34, 38, 0)
                elif x0 + x < 467:
                    k = (x0 + x - 347) / 120
                    back = tuple(round(p * (1 - k) + q * k) for p, q in zip(a, b))
                else:
                    back = px[x0 + x, y0 + y]
                under = drop.getpixel((x, y)) if x and y else 0
                p = over(back, (18, 10, 13) if i else (70, 74, 90), under * .75)
                px[x0 + x, y0 + y] = over(p, ink, m.getpixel((x, y)))
        out[at:at + w * h * 4] = im.tobytes()
    return bytes(out)


def build(read, new):
    """new: {clave: traducción} -> {ruta: bytes}"""
    out = {}
    for key, (files, name, st, box, align) in PLACES.items():
        if key in new:
            for f in files:
                path = f'{ESD}{f}.esd'
                data = out.setdefault(path, bytearray(read(path)))
                redraw(data, name, new[key], st, box, align)
    if any(k in new for k in SCREEN):
        out[SYNOPSIS] = synopsis(read(SYNOPSIS), new)
    return {p: bytes(d) for p, d in out.items()}


def check(key, es):
    if key in PLACES:
        _, _, st, box, _ = PLACES[key]
        room = box[1] - box[0]
    elif key in SCREEN:
        st, room = SCREEN[key]
    else:
        return []
    fit = room / L.natural(es, st.text)
    return ([f'la fuente del rótulo no tiene «{bad}»'] if (bad := L.absent(es, *st.text[:2])) else []) + (
        [f'se angosta al {fit:.0%} (mínimo {L.TIGHT:.0%})'] if fit < L.TIGHT else [])
