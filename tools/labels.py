"""Rótulos dibujados en las texturas de los menús: se borran y se componen con la traducción.

Cada rótulo se rehace con una fuente libre (tools/fonts/) y con los colores del propio original:
la letra toma el color de cada renglón y el brillo se calcula desenfocando la letra, con la
relación entre desenfoque y color que tenía el rótulo en inglés. Todo sale de la textura del
juego al armar la ISO; aquí solo están las posiciones.
"""
import re
import struct
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import gs

FONTS = Path(__file__).resolve().parent / 'fonts'
SPRITES = 0x3E7EE0 - 0x11F000


def sprite(elf, i):
    """textura, corrimiento, u, v, ancho, alto, paleta"""
    return struct.unpack_from('<BbHHHH2xI', elf, SPRITES + 16 * i)


@lru_cache(None)
def font(name, size, axes):
    f = ImageFont.truetype(str(FONTS / name), size)
    if axes:
        f.set_variation_by_axes(list(axes))
    return f


K = 8           # se dibuja K veces más grande y se reduce


def chevrons(right, k):
    """« o » como en los títulos del juego: dos puntas; k: tamaño respecto de esos títulos."""
    im = Image.new('L', (13 * K, 9 * K))
    d = ImageDraw.Draw(im)
    for x in (1, 7):
        pts = [(x + 4, 1), (x + 1, 4), (x + 4, 7)]
        if right:
            pts = [(12.5 - a, b) for a, b in pts]
        d.line([(a * K, b * K) for a, b in pts], fill=255, width=int(2 * K), joint='curve')
    return im.resize((round(im.width * k), round(im.height * k)), Image.BOX) if k != 1 else im


def ribbon(s, h, st):
    """El texto en una tira de alto h, sin angostar: (imagen K veces más grande, ancho)."""
    name, axes, size, wide, base, gap = st
    f = font(name, round(size * K), axes)
    parts, x, big = [], 0, size / 10.5 if size > 12 else 1
    for word in re.split('([«»])', s):
        if word in ('«', '»'):
            im = chevrons(word == '»', big)
            x += 0 if word == '«' else 5 * K
            parts.append((im, x, round((base - 8.5 * big) * K)))
            x += im.width + (4 * K if word == '«' else 0)
        elif word:
            adv = [f.getlength(c) + gap * K for c in word] if gap else [f.getlength(word)]
            im = Image.new('L', (int(sum(adv)) + 4 * K, h * K))
            d, at = ImageDraw.Draw(im), 0
            for c, a in zip(word if gap else [word], adv):
                d.text((at, base * K), c, font=f, fill=255, anchor='ls')
                at += a
            real = (at - gap * K) * wide
            im = im.resize((max(1, round(im.width * wide)), h * K), Image.BOX)
            parts.append((im, x, 0))
            x += real
    out = Image.new('L', (max(1, round(x) + 2 * K), h * K))
    for im, at, y in parts:
        out.paste(ImageChops.lighter(im, out.crop((round(at), y, round(at) + im.width, y + im.height))), (round(at), y))
    return out, x / K


def natural(s, st):
    return max(ribbon(l, 20, st)[1] for l in s.split('\n'))


def mask(s, w, h, st, box, align='c'):
    """Cobertura (0-255) de s en una imagen de w x h; box: (izquierda, derecha) donde va el texto.
    -> (máscara, cuánto hubo que angostar)"""
    big, room, worst = Image.new('L', (w * K, h * K)), box[1] - box[0], 1.0
    for n, line in enumerate(s.split('\n')):
        im, real = ribbon(line, h, st)
        fit = min(1.0, room / real) if real else 1.0
        worst = min(worst, fit)
        im = im.resize((max(1, round(im.width * fit)), im.height), Image.BOX)
        left = box[0] + {'l': 0, 'c': (room - real * fit) / 2, 'r': room - real * fit}[align]
        at = round(left * K), n * STEP * K
        big.paste(ImageChops.lighter(im, big.crop((*at, at[0] + im.width, at[1] + im.height))), at)
    return big.resize((w, h), Image.BOX).point(lambda v: min(255, round(v * 1.25))), worst


STEP = 16       # entre renglones, en los rótulos de dos


def weight(px):
    r, g, b, a = px
    return max(r, g, b) * a / 128


class Look:
    """Colores de un rótulo: aprendidos de sus píxeles originales."""
    def __init__(self, img, blur, cut, cover=None):
        w, h = img.size
        px = list(img.getdata())
        m = [weight(p) for p in px]
        top = sorted(m)[int(len(m) * 0.985)]
        self.cover = Image.new('L', (w, h))
        self.cover.putdata([round(255 * max(0, min(1, (v / top - cut) / (1 - cut)))) for v in m])
        self.only_glow = cover is not None
        if cover:
            self.cover = cover
        self.blur = blur
        glow = self.haze(self.cover)
        cov = list(self.cover.getdata())
        bins = {}
        for p, g, c in zip(px, glow, cov):
            if c == 0 or self.only_glow:
                bins.setdefault(g, []).append(p)
        self.bins = {k: [sorted(p[i] for p in v)[len(v) // 2] for i in range(4)] for k, v in bins.items()}
        rows = {}
        for i, (p, c) in enumerate(zip(px, cov)):
            if c > 130:
                rows.setdefault(i // w, []).append(p)
        assert rows, 'no se encontró la letra'
        self.rows = {}
        for y, v in rows.items():           # el color de cada renglón: su cuarto más brillante
            v = sorted(v, key=weight)[-max(1, len(v) // 4):]
            self.rows[y] = [sum(p[i] for p in v) / len(v) for i in range(4)]

    def haze(self, m):
        """Escalón del brillo de cada píxel: el desenfoque y, donde ya no llega, uno más ancho."""
        if not self.blur:
            return [0] * (m.width * m.height)
        near = m.filter(ImageFilter.GaussianBlur(self.blur)).getdata()
        far = m.filter(ImageFilter.GaussianBlur(self.blur * 2)).getdata()
        return [4 + a // 6 if a >= 4 else min(3, b) for a, b in zip(near, far)]

    def paint(self, m):
        """Máscara -> píxeles RGBA (alfa 0-128)."""
        w, _ = m.size
        glow, out = self.haze(m), []
        for i, (c, g) in enumerate(zip(m.getdata(), glow)):
            k = min(self.bins, key=lambda b: abs(b - g))
            back = self.bins[k]
            ink = self.rows[min(self.rows, key=lambda r: abs(r - i // w))]
            c = 0 if self.only_glow else c / 255
            out.append([a * (1 - c) + b * c for a, b in zip(back, ink)])
        return out


class Shaded:
    """Los mensajes de golpe: letras en degradado con sombra negra. En su paleta, 0 es transparente,
    hasta halo es negro cada vez más opaco y desde ahí, el brillo de la letra."""
    def __init__(self, img, halo):
        w, h = img.size
        px = [p[0] for p in img.getdata()]
        self.halo, self.rows = halo, {}
        for y in range(h):
            v = sorted(px[y * w:y * w + w])[-max(3, w // 12):]
            if v[0] > 3 * halo:
                self.rows[y] = sum(v) / len(v)
        assert self.rows, 'no se encontró la letra'
        top = max(self.rows, key=self.rows.get)
        for y in range(top):            # de ahí para arriba van las tildes
            self.rows[y] = self.rows[top]

    def paint(self, m):
        w, _ = m.size
        near = m.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.3))
        out = []
        for i, (c, g) in enumerate(zip(m.getdata(), near.getdata())):
            ink = self.rows[min(self.rows, key=lambda r: abs(r - i // w))]
            v = self.halo * min(1, g / 230) * (1 - c / 255) + ink * c / 255
            out.append((v, v, v, 128))
        return out


class Carved:
    """«CURRENT»: letras oscuras sobre una barra clara, lisa en cada renglón."""
    def __init__(self, img):
        px, w = [p[0] for p in img.getdata()], img.width
        self.ink, self.rows = min(px), [max(px[i:i + w]) for i in range(0, len(px), w)]

    def paint(self, m):
        out = []
        for i, c in enumerate(m.getdata()):
            v = self.rows[i // m.width] * (1 - c / 255) + self.ink * c / 255
            out.append((v, v, v, 128))
        return out


class Palette:
    def __init__(self, clut):
        self.clut, self.seen = clut, {}

    def nearest(self, px):
        key = tuple(round(v) for v in px)
        if key not in self.seen:
            a = px[3] / 128
            self.seen[key] = min(range(len(self.clut)), key=lambda i: (4 * (self.clut[i][3] - px[3])) ** 2 + sum(
                (self.clut[i][j] * self.clut[i][3] / 128 - px[j] * a) ** 2 for j in range(3)))
        return self.seen[key]


# archivo: (ruta, textura en la tabla de sprites, ancho del búfer, bloque donde se carga, bits)
FILES = {
    'bg': ('yosikawa/bg01.xtx', 2, 8, 0x3C00, 8),
    'obj': ('yosikawa/obj01.xtx', 3, 8, 0x3C00, 8),
    'g2': ('yosikawa/g2_01.xtx', 5, 8, 0x3C00, 8),
    'gs': ('yosikawa/g2_02.xtx', 10, 16, 0x3C00, 8),
    'seg': ('yosikawa/seg01.xtx', 6, 8, 0x3C00, 8),
    'font8': ('yosikawa/font.xtx', 0, 8, 0x3800, 8),
    'font4': ('yosikawa/font.xtx', 0, 8, 0x3800, 4),
    'ctrl': ('yosikawa/ctrl01.xtx', None, 8, 0, 4),       # sin paleta: el índice es el brillo
    'fight': ('yosikawa/model/atk.txy', None, 2, 0, 8),       # paneles inclinados del menú
    'wait': ('yosikawa/model/rsv.txy', None, 2, 0, 8),
    'stat': ('yamamoto/stat/stat.xtx', None, 16, 0, 8),
}

ORB, ARC, ROB, JER = 'Orbitron.ttf', 'Archivo-Italic.ttf', 'RobotoCondensed.ttf', 'Jersey10.ttf'


OV_BASE, HITS = 0xA80000 - 0x1000, 0xAB6608     # OV01.OVL: tabla de los mensajes de golpe (u, v, ancho, alto)


class S:
    """Estilo. text: fuente, ejes, cuerpo, ancho, base y separación (calibrados con el original).
    blur y cut: desenfoque del brillo y nivel desde el que un píxel es letra. pad: margen.
    halo: índice de la paleta de stat.xtx en que la sombra es negro opaco (del 0, transparente)"""
    def __init__(self, text, blur=0, cut=0.1, pad=0, halo=0):
        self.text, self.blur, self.cut, self.pad, self.halo = text, blur, cut, pad, halo


B = (800,)
TAB = S((ORB, B, 10.5, 1.34, 20, 0), 2.2, .6, 8)
TABS = S((ORB, B, 10.5, 1.34, 20, 0), 2.2, .72, 10)
TITLE = S((ORB, B, 10.5, 1.34, 13.5, 0), 2.2, .6, 4)
PANEL = S((ORB, (900,), 16.6, .85, 21.75, 0), 2.2, .6, 2)
CAPS = S((ORB, (900,), 10, 1.06, 12.25, 0), 2.2, .6, 2)
UP = S((ORB, B, 11.25, 1.04, 13, 0), 2.2, .6, 4)
SMALL = S((ORB, (900,), 6.75, 1.2, 13, 0), 2.2, .6, 5)
G2 = S((ORB, B, 10.25, 1.36, 14, 0), 2.2, .6, 4)
PATH = S((ORB, (900,), 8.75, 1.5, 18.25, 2.5), 2.2, .6, 11)
RED = S((ORB, (900,), 9.5, 1.1, 13.5, 0), 2.2, .6, 4)
PLAIN, PLAINS = S((ROB, (400,), 14, 1.3, 12, 0)), S((ROB, (400,), 11.5, 1.3, 12, 0))
STATE, DONE = S((ORB, B, 10.25, 1.52, 12.5, 2.5), 2.2, .6, 4), S((ORB, B, 10.25, 1.4, 12.5, 2.5), 2.2, .6, 4)
SEG = S((ORB, B, 10.5, 1.34, 14, 0), 2.2, .6, 4)
CELL = S((ORB, B, 10.25, 1.4, 13, 0), 2.2, .6, 3)
GS = S((JER, (), 20, 1, 16, 1), 2, .6, 4)
OPEN = S((ROB, (600,), 15, .9, 14, 0), 0, .3)
WORD, NODATA = S((ORB, (900,), 10.25, 1.32, 8.75, 0)), S((ROB, (500,), 12.75, 1.06, 10.25, 1))
ABBR, UNIT = S((ROB, (600,), 15, .9, 15.5, 0), 0, .1, 4), S((ORB, (900,), 8.25, 1.3, 7, 0), 0, .1, 2)
CTRL = S((ROB, (500,), 14.25, .96, 14, 0))
CMD = S((ORB, (900,), 13.5, 1.06, 13, 0), 1.2, .55, 2)
HIT = S((ARC, (900, 112), 17.5, .94, 14, 0), 1.2, .55, 3, 9)
BOOST, BOOSTS = S((ORB, B, 14.75, 1.18, 15, .5), 1.2, .55, 4, 9), S((ORB, (900,), 12.5, .74, 11, 0), 1.2, .55, 2, 9)
SELECT, ARROW = S((ORB, B, 9.25, 1.58, 10.5, 0), 0, .2, 2), S((ORB, (900,), 12.5, .74, 12, 0), 1.2, .55, 2, 9)
TEAM, NOW = S((ORB, (900,), 8.25, 1.14, 8, 0), 0, .2, 1), S((ORB, (800,), 7, 1.25, 7, 0), 0, .3, 2)


class P:
    """Lugar de un rótulo. where: sprite de la tabla del ejecutable, (u, v, ancho, alto) o 'h' y
    el número en HITS. box: tramo que se borra y se compone (el resto queda como está).
    align: c, l o r. form: adornos. wide: hasta qué ancho puede crecer (se muda a una zona libre).
    glow: es la capa de brillo del sprite indicado."""
    def __init__(self, file, where, style, align='c', form='%s', box=None, wide=0, glow=None, cells=None):
        self.file, self.where, self.style, self.align = file, where, style, align
        self.form, self.box, self.wide, self.glow, self.cells = form, box, wide, glow, cells


def _tab(i):
    return [P('bg', i, TAB, wide=88), P('bg', i + 1, TABS, wide=88)]     # el marco mide 78


def _two(sharp, light):
    return [P('font8', sharp, ABBR, 'l'), P('font8', light, ABBR, 'l', glow=sharp)]


CH = '«%s»'
MENU = [_tab(i) for i in range(0xCA, 0xDE, 2)]
TITLES = [
    [P('obj', 0x12B, TITLE, form=CH, wide=190)], [P('obj', 0x12A, TITLE, form=CH, wide=190)],
    [P('obj', 0x12E, TITLE, form=CH, wide=190)], [P('obj', 0x12D, TITLE, form=CH, wide=190)],
    [P('obj', 0x129, TITLE, form=CH, wide=190)], [P('obj', 0x128, TITLE, form=CH, wide=210)],
    [P('obj', 0x12C, TITLE, form=CH, wide=190)], [P('obj', 0x141, TITLE, form=CH, wide=210)],
    [P('obj', 0x139, TITLE, wide=110), P('font4', 0x43, WORD, 'l')],
    [P('obj', 0x114, CAPS, form='- %s -'), P('fight', (0, 0, 128, 32), PANEL, form=CH)],
    [P('obj', 0x115, CAPS, form='- %s -'), P('wait', (0, 0, 128, 32), PANEL, form=CH)],
    [P('obj', 0x18C, UP, wide=110)], [P('obj', 0x140, SMALL, 'r', wide=60)], [P('obj', 0x13F, SMALL, 'r', wide=80)],
    [P('obj', 0x13D, SMALL, wide=80)], [P('obj', 0x13E, SMALL, 'r', wide=80)],
    [P('font4', 0x81, WORD, 'l')], [P('font4', 0x21, WORD, 'l')], [P('font4', 0x22, WORD, 'l')],
    [P('font4', 0x1C, WORD, 'l')], [P('font4', 0x1F, NODATA, 'l')],
    _two(0xAE, 0xA6), _two(0xB0, 0xA8), _two(0xAC, 0xA4), _two(0xAF, 0xA7), _two(0xAA, 0xA2), _two(0xAB, 0xA3),
    _two(0xAD, 0xA5), [P('font8', 0xC1, UNIT)]]
UMN = [
    [P('g2', 0x20B, RED), P('gs', 0x2D9, GS)], [P('g2', 0x1FA, G2, 'l', box=(20, 110))],
    [P('g2', 0x204, G2, 'l', wide=90)], [P('g2', 0x215, G2, 'l', form='« %s', wide=90)],
    [P('g2', 0x216, G2, 'r', form='%s »', wide=100)], [P('g2', 0x203, G2, 'l', wide=170)],
    [P('g2', 0x209, G2, 'l', wide=60)], [P('g2', 0x1EA, G2, 'l')], [P('g2', 0x202, G2, 'l')],
    [P('g2', 0x208, PATH)], [P('g2', 0x1C6, G2, 'l', box=(12, 48)), P('seg', 0x26A, G2, 'l', box=(12, 48))],
    [P('g2', 0x1F0, PLAIN, 'l'), P('g2', 0x1F1, PLAINS)], [P('g2', 0x1F2, PLAIN, 'l'), P('g2', 0x1F3, PLAINS)],
    [P('gs', 0x2D5, GS)], [P('gs', 0x2D2, GS)], [P('gs', 0x2D3, GS)], [P('gs', 0x2D4, GS)],
    [P('gs', 0x2D6, OPEN, 'l', box=(24, 60))]]
SEGMENT = [
    [P('seg', 0x24D, STATE, 'l')], [P('seg', 0x24E, STATE, 'l')], [P('seg', 0x24F, DONE, 'l')],
    [P('seg', None, CELL, cells=(range(0x241, 0x248), range(0x248, 0x24C)))],
    [P('seg', 0x268, SEG, 'l')], [P('seg', 0x27F, SEG, 'r')], []]       # «No.» va con el del U.M.N.
_name = lambda x, y, w=96: [P('ctrl', (x - w // 2, y, w, 17), CTRL)]
_does = lambda x, y, w=150: [P('ctrl', (x - w // 2, y, w, 17), CTRL)]
CONTROLS = [
    _name(82, 24), _name(82, 66), _name(85, 113 - 2, 116), _name(81, 157), _name(83, 203, 106), _name(256, 223),
    _name(425, 203, 112), [P('ctrl', (424, y, 48, 17), CTRL, 'l') for y in (23, 63, 103, 143)],
    _does(82, 330), _does(79, 373), _does(86, 419) + _does(83, 511), _does(81, 465), _does(434, 329), _does(434, 370),
    _does(434, 410), [P('ctrl', (356, 451, 142, 34), CTRL)], [P('ctrl', (190, 531, 130, 34), CTRL)],
    [P('ctrl', (364, 511, 128, 34), CTRL)]]
_cmd = lambda u, v: [P('stat', (u, v, 82, 16), CMD, 'l')]
_hit = lambda i, wide=0: [P('stat', ('h', i), HIT, 'l', wide=wide)]
COMBAT = [
    [P('stat', (156, 0, 88, 16), SELECT)],
    [P('stat', (158, 18, 86, 20), BOOST), P('stat', (210, 199, 46, 13), BOOSTS)],
    _hit(5, 80), _hit(6, 90), _hit(7, 80), [P('stat', (22, 65, 52, 9), NOW)], [P('stat', (72, 157, 46, 8), TEAM, 'l')],
    [P('stat', (120, 157, 46, 8), TEAM, 'l')], [P('stat', (72, 186, 46, 15), ARROW)], [P('stat', (118, 186, 46, 15), ARROW)],
    [P('stat', (165, 186, 45, 15), ARROW)], [P('stat', (146, 106, 46, 12), S((ORB, (900,), 11.5, 1, 10, 0), 0, .2, 1), 'l')],
    _hit(13), _hit(14), _hit(15), _hit(8), _hit(9), _hit(12, 115), [P('stat', (384, 36, 56, 18), HIT, 'l')],
    [P('stat', (384, 54, 100, 20), HIT, 'l')], _hit(10, 145), _hit(0, 70), _hit(11, 105), [], [], _hit(2, 80), _hit(3, 62), _hit(4, 60), _hit(1, 65),
    _cmd(256, 130), _cmd(338, 130), _cmd(256, 147), _cmd(338, 147), _cmd(256, 164), _cmd(338, 164), _cmd(256, 181), _cmd(338, 181)]
LABELS = {f'img/rotulos-{g}#{i:02d}': p for g, l in (
    ('menu', MENU), ('titulos', TITLES), ('umn', UMN), ('segmentos', SEGMENT), ('controles', CONTROLS),
    ('combate', COMBAT)) for i, p in enumerate(l) if p}
CRITICAL = 8                                # en el original es el final de «Hi-Critical»: se separa
PANEL_CLUT = 8                              # bloque de la paleta dentro de esos .txy
SPARE = 752, 1024, 104, 192                 # zona libre de stat.xtx


class Atlas:
    """Una textura abierta para redibujar rótulos."""
    def __init__(self, file, read, elf, ovl, open_files):
        path, self.tex, bw, self.base, self.bits = FILES[file]
        if path not in open_files:
            kind = gs.Txy if path.endswith('.txy') else gs.Xtx
            open_files[path] = kind(read(path), bw)
            open_files[path].old = kind(read(path), bw)
        self.x, self.old = open_files[path], open_files[path].old
        self.panel = path.endswith('.txy')
        self.elf, self.ovl, self.palettes, self.free = elf, ovl, {}, None

    def rect(self, where):
        if isinstance(where, int):
            return sprite(self.elf, where)[2:6]
        if where[0] == 'h':
            return struct.unpack_from('<4I', self.ovl, HITS - OV_BASE + 16 * where[1])
        return where

    def palette(self, where):
        block = sprite(self.elf, where)[6] if isinstance(where, int) else PANEL_CLUT if self.panel else None
        if block not in self.palettes:
            n = 1 << self.bits
            self.palettes[block] = Palette([(i * 255 // (n - 1),) * 3 + (128,) for i in range(n)] if block is None
                                           else self.old.clut(block - self.base, n))
        return self.palettes[block]

    def grab(self, where):
        """Los píxeles originales del rótulo, en color."""
        u, v, w, h = self.rect(where)
        get, clut = self.old.get8 if self.bits == 8 else self.old.get4, self.palette(where).clut
        im = Image.new('RGBA', (w, h))
        im.putdata([clut[get(u + i, v + j)] for j in range(h) for i in range(w)])
        return im

    def put(self, u, v, w, pixels, palette, columns=None):
        put = self.x.set8 if self.bits == 8 else self.x.set4
        for n, p in enumerate(pixels):
            if columns is None or columns[0] <= n % w < columns[1]:
                put(u + n % w, v + n // w, palette.nearest(p))

    def room(self, w, h):
        """Una zona libre de w x h (ningún sprite la usa y está en cero), o None."""
        if self.free is None:
            all_ = [sprite(self.elf, i) for i in range(758)]
            mine = [q for i, q in enumerate(all_) if q[0] == self.tex and not (self.tex == 3 and i in JAPANESE)]
            unused = [q for i, q in enumerate(all_) if self.tex == 3 and i in JAPANESE]
            W, H = self.x.bw * 64, len(self.old.mem) // 8192 * 64 * 2 // self.x.bw
            busy = [bytearray(W) for _ in range(H)]
            def fill(q, v):
                for y in range(q[3], min(H, q[3] + q[5])):
                    for x in range(q[2], min(W, q[2] + q[4])):
                        busy[y][x] = v
            for y in range(H):
                for x in range(W):
                    if self.old.get8(x, y):
                        busy[y][x] = 1
            for q in unused:            # rótulos en japonés que la versión USA no dibuja
                fill(q, 0)
            for q in mine:
                fill(q, 1)
            pal = {(q[6] - self.base) * 256 for q in mine}
            for y in range(H):
                for x in range(W):
                    if any(0 <= gs._a8(x, y, self.x.bw) - p < 1024 for p in pal):
                        busy[y][x] = 1
            self.free = busy
        for y in range(0, len(self.free) - h + 1):
            x = 0
            while x + w <= len(self.free[0]):
                bad = max((self.free[j].rfind(1, x, x + w) for j in range(y, y + h)), default=-1)
                if bad < 0:
                    for j in range(y, y + h):
                        self.free[j][x:x + w] = bytes([1]) * w
                    return x, y
                x = bad + 1
        return None


JAPANESE = range(0x16C, 0x18C)      # de obj01.xtx


def layout(text, place):
    """Texto con sus adornos y ancho que pide con sus márgenes."""
    s = place.form % text
    return s, natural(s, place.style.text) + 2 * place.style.pad


def squeeze(text, place, width):
    """Cuánto hay que angostar text en place (1: entra entero); width: ancho del original."""
    if place.cells:
        return 1.0
    s, need = layout(text, place)
    pad = 2 * place.style.pad
    top = place.box[1] - place.box[0] if place.box else max(width, place.wide)
    return min(1.0, (top - pad * (not place.box)) / (need - pad))


def build(read, elf, ovl, new):
    """new: {clave: traducción} -> ({ruta: textura}, {dirección: bytes} del ejecutable y de OV01.OVL)."""
    opened, atlases, code, hits = {}, {}, {}, {}
    todo = [(p, new[k]) for k, places in LABELS.items() if k in new for p in places]
    shelf = [SPARE[0], SPARE[2]]
    for place, s in todo:
        a = atlases.get(place.file) or atlases.setdefault(place.file, Atlas(place.file, read, elf, ovl, opened))
        if place.cells:
            words = s.split()
            assert len(words) <= len(place.cells), s
            for word, ids in zip(words + [''] * 9, place.cells):
                assert len(word) <= len(ids), f'{s!r}: caben {len(ids)} letras'
                for i, ch in zip(ids, word.ljust(len(ids))):
                    look = Look(a.grab(i), place.style.blur, place.style.cut)
                    u, v, w, h = a.rect(i)
                    a.put(u, v, w, look.paint(mask(ch, w, h, place.style.text, (0, w))[0]), a.palette(i))
            continue
        u, v, w, h = a.rect(place.where)
        im = a.grab(place.where)
        cover = Look(a.grab(place.glow), 0, place.style.cut).cover if place.glow else None
        box = place.box or (0, w)
        if place.box:
            im = im.crop((box[0], 0, box[1], h))
        look = Carved(im) if place.style is NOW else Shaded(im, place.style.halo) if place.style.halo else Look(
            im, 2.2 if place.glow else place.style.blur, place.style.cut, cover)
        s, need = layout(s, place)
        pal, was = a.palette(place.where), w
        if isinstance(place.where, tuple) and place.where[0] == 'h':
            size = max(w, min(place.wide, int(need) + 1))
            if size > w or place.where[1] == CRITICAL:
                if shelf[0] + size > SPARE[1]:
                    shelf = [SPARE[0], shelf[1] + h + 1]
                assert shelf[1] + h <= SPARE[3], 'no queda lugar para los mensajes de golpe'
                u, v, w = *shelf, size
                shelf[0] += size + 1
                hits[HITS + 16 * place.where[1]] = struct.pack('<4I', u, v, w, h)
        elif place.wide > w and need > w:
            for size in range(min(place.wide, int(need) + 1), w, -8):
                if at := a.room(size, h):
                    (u, v), w = at, size
                    dx = {'l': 0, 'c': (was - w) // 2, 'r': was - w}[place.align]
                    code[SPRITES + 0x11F000 + 16 * place.where + 1] = struct.pack('<bHHHH', dx, u, v, w, h)
                    break
        pad = 0 if place.box else place.style.pad
        inner = (0, box[1] - box[0]) if place.box else (pad, w - pad)
        size = box[1] - box[0] if place.box else w
        m, _ = mask(s, size, h, place.style.text, inner, place.align)
        pixels = look.paint(m)
        if place.file == 'stat' and not place.style.blur and place.style is not NOW:        # el fondo, como estaba
            pixels = [o if not c and o[0] < 12 else p for p, o, c in zip(pixels, im.getdata(), m.getdata())]
        a.put(u + box[0], v, size, pixels, pal)
    if code:
        code.update(shift(elf))
    return {p: x.bytes() for p, x in opened.items()}, code, hits


def shift(elf):
    """La rutina que dibuja un sprite (0x21a758) suma a x el corrimiento de la tabla (byte 1, en
    el original siempre 0): un rótulo más ancho sigue centrado."""
    at = 0x21A758
    old = struct.unpack_from('<14I', elf, at - 0x11F000)
    assert old[0] == 0x27BDFFF0 and old[12] == 0x08083528, 'otro ejecutable'
    return {at: struct.pack('<14I', 0x3C02003F, 0x2403FFD7, 0xAC44B210, 0x00E33824, 0xAC46B218, 0xAC47B22C,
                            0x00041900, 0x3C04003E, 0x00832021, 0x80837EE1, 0x00A32821, 0xAC45B214, 0x08083528,
                            0x2444B210)}


def absent(s, name, axes=()):
    """Letras de s que la fuente no tiene."""
    f = font(name, 24, axes)
    none = bytes(f.getmask('\uffff'))
    return ''.join(sorted({c for c in s if c not in ' \n«»' and bytes(f.getmask(c)) == none}))


def check(key, es, elf, ovl):
    """Problemas de un rótulo traducido: letras que faltan en su fuente y cuánto se angosta."""
    out = []
    a = Atlas.__new__(Atlas)
    a.elf, a.ovl = elf, ovl
    for p in LABELS.get(key, ()):
        if bad := absent(p.form % es, *p.style.text[:2]):
            out.append(f'la fuente del rótulo no tiene «{bad}»')
        if p.cells:
            words, room = es.split(), [len(c) for c in p.cells]
            if len(words) > len(room) or any(len(w) > n for w, n in zip(words, room)):
                out.append(f'caben {len(room)} palabras de {room} letras')
        elif (fit := squeeze(es, p, a.rect(p.where)[2])) < TIGHT:
            out.append(f'se angosta al {fit:.0%} (mínimo {TIGHT:.0%})')
    return sorted(set(out))


TIGHT = 0.7     # más angosto que esto ya se lee mal
