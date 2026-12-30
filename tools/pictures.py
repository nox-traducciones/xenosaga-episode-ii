"""Imágenes enteras con texto: los 22 resúmenes, el final, la pantalla de derrota, el ajuste de
pantalla y el menú del título. Se borra el texto original y se compone el español encima.

En los resúmenes el texto está sobre una foto oscura: se detecta por su brillo, se rellena el
hueco con los colores de alrededor y se escribe encima, así que lo que quede del relleno lo tapa
el texto nuevo.
"""
import io

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import arx
import labels as L

DIR = 'yajima/'
BODY = 'AlegreyaSans-Medium.ttf'
AREA, TITLE = (20, 118, 512, 448), (24, 70, 330, 100)      # zona del texto y del título
LEFT, TOP, RIGHT, BOTTOM = 37, 150, 496, 434      # primera base, márgenes y renglón


def load(data):
    return Image.open(io.BytesIO(data)).convert('RGB')


def save(im, old):
    """JPEG como el original y sin pasarse de su tamaño (el juego lo lee en un búfer)."""
    sub = 2 if Image.open(io.BytesIO(old)).layer[0][1] == 2 else 0
    for q in range(95, 30, -3):
        out = io.BytesIO()
        im.save(out, 'JPEG', quality=q, subsampling=sub, optimize=True)
        if out.tell() <= len(old):
            return out.getvalue()
    raise ValueError('la imagen no entra en su tamaño original')


def text_mask(im, box, level):
    """Píxeles del texto y de su sombra (blanco) dentro de box."""
    low = ImageChops.darker(ImageChops.darker(*im.split()[:2]), im.split()[2])
    m = Image.new('L', im.size)
    m.paste(low.crop(box).point(lambda v: 255 if v > level else 0), box[:2])
    near = m.filter(ImageFilter.MaxFilter(5))
    # la sombra cae hacia abajo y a la derecha
    out = near
    for d in (1, 2, 3):
        out = ImageChops.lighter(out, ImageChops.offset(near, d, d))
    return out


def heal(im, m):
    """Rellena lo marcado con el promedio de lo que lo rodea, empezando por lo más cercano."""
    known = ImageChops.invert(m)
    black = Image.new('RGB', im.size)
    out, done = im.copy(), known
    src = Image.composite(im, black, known)
    for r in (2, 4, 8, 16, 32):
        n = known.filter(ImageFilter.GaussianBlur(r))
        s = src.filter(ImageFilter.GaussianBlur(r))
        full = Image.new('RGB', im.size)
        full.putdata([tuple(min(255, c * 255 // k) for c in p) if k > 40 else (0, 0, 0)
                      for p, k in zip(s.getdata(), n.getdata())])
        use = ImageChops.darker(n.point(lambda v: 255 if v > 40 else 0), ImageChops.invert(done))
        out.paste(full, (0, 0), use)
        done = ImageChops.lighter(done, use)
        if done.getextrema()[0] == 255:
            break
    # suaviza solo lo rellenado, para que no queden bordes
    return Image.composite(out.filter(ImageFilter.GaussianBlur(1.5)), out, m.filter(ImageFilter.GaussianBlur(1)))


def wrap(s, f, width):
    out = []
    for par in s.split('\n'):
        line = ''
        for word in par.split(' '):
            t = f'{line} {word}' if line else word
            if line and f.getlength(t) > width:
                out.append(line)
                line = word
            else:
                line = t
        out.append(line)
    return out


def compose(s):
    """Renglones, fuente y separación con los que entra un resumen."""
    for size, lead in ((19, 22), (18, 21), (17, 20), (16, 18), (15, 17)):
        f = L.font(BODY, size * L.K, ())
        lines = wrap(s, f, (RIGHT - LEFT) * L.K)
        if TOP + lead * (len(lines) - 1) <= BOTTOM:
            return lines, f, lead
    raise ValueError(f'el resumen no entra: {s[:40]!r}…')


def write(im, items, color):
    """items: [(x, base, texto, fuente)], con la sombra del original."""
    ink = Image.new('L', (im.width * L.K, im.height * L.K))
    d = ImageDraw.Draw(ink)
    for x, y, s, f in items:
        d.text((x * L.K, y * L.K), s, font=f, fill=255, anchor='ls')
    ink = ink.resize(im.size, Image.BOX).point(lambda v: min(255, round(v * 1.2)))
    shade = ImageChops.offset(ink, 2, 2).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: min(255, v * 2))
    im.paste((0, 0, 0), (0, 0), shade)
    im.paste(color, (0, 0), ink)


def synopsis(data, title, body):
    im = load(data)
    im = heal(im, ImageChops.lighter(text_mask(im, AREA, 125), text_mask(im, TITLE, 125)))
    lines, f, lead = compose(body)
    write(im, [(LEFT, TOP + lead * i, l, f) for i, l in enumerate(lines)], (236, 222, 222))
    write(im, [(25, 91, title, L.font(BODY, 22 * L.K, ()))], (222, 226, 246))
    return save(im, data)


def swap(im, box, s, style, align='c'):
    """Cambia un rótulo de una imagen de fondo liso con los colores del original."""
    part = im.crop(box).convert('RGBA')
    part.putalpha(128)
    look = L.Look(part, style.blur, style.cut)
    m, _ = L.mask(s, *part.size, style.text, (style.pad, part.width - style.pad), align)
    new = Image.new('RGB', part.size)
    new.putdata([tuple(round(v) for v in p[:3]) for p in look.paint(m)])
    im.paste(new, box[:2])


END = L.S((L.ROB, (600,), 21, 1.2, 28, 2), 2.5, .6, 4)
OVER = L.S((L.ROB, (600,), 21, 1.2, 28, 22), 2.5, .6, 4)
CENTER = L.S((L.ORB, (500,), 9.7, 1.3, 11, 0), 0, .4, 2)
HINT = L.S((BODY, (), 17, 1, 16, 0), 0, .4, 2)
MENU = L.S((L.ROB, (400,), 17.5, 1.2, 15.5, 0), 0, .2, 12)


def title_menu(data, new):
    """yajima/titleobj.xtx: seis rótulos negros de 120 x 18 sobre una placa blanca."""
    raw = bytearray(arx.unpack(data))
    w, h = 120, 108
    at = len(raw) - w * h * 4
    im = Image.frombytes('RGBA', (w, h), bytes(raw[at:]))
    rows = [list(im.crop((0, 18 * i, w, 18 * i + 18)).getdata()) for i in range(6)]
    plate = [max(p, key=lambda c: (c[0] + c[1] + c[2], c[3])) for p in zip(*rows)]     # sin letras
    plate = [max(p, plate[i // w * w + w - 1 - i % w], key=lambda c: (c[0] + c[1] + c[2], c[3]))
             for i, p in enumerate(plate)]
    for y in range(18):         # donde los seis tienen letra: el centro de la placa es liso
        mid = plate[w * y + 20:w * y + 100]
        plate[w * y + 20:w * y + 100] = [max(mid, key=lambda c: c[0] + c[1] + c[2])] * 80
    for i, s in new.items():
        m, _ = L.mask(s, w, 18, MENU.text, (MENU.pad, w - MENU.pad))
        row = Image.new('RGBA', (w, 18))
        row.putdata([tuple(round(v * (255 - c) / 255) for v in p[:3]) + (max(p[3], c // 2),)
                     for p, c in zip(plate, m.getdata())])
        im.paste(row, (0, 18 * i))
    raw[at:] = im.tobytes()        # mismo largo: el del índice (sin comprimir) no cambia
    return arx.pack(bytes(raw))


PLACES = {      # clave: (estilo, ancho útil)
    'fin#00': (END, 384), 'fin#01': (OVER, 428), 'pantalla#00': (CENTER, 79),
    **{f'pantalla#{i:02d}': (HINT, 68) for i in (1, 2, 3)}, **{f'titulo#{i:02d}': (MENU, 96) for i in range(6)}}


def check(key, es):
    if key.startswith('img/sinopsis#'):
        out = [f'la fuente no tiene «{bad}»'] if (bad := L.absent(es, BODY)) else []
        if key.endswith('#00'):
            w = L.font(BODY, 22 * L.K, ()).getlength(es) / L.K
            return out + ([f'el título mide {w:.0f} de 340'] if w > 340 else [])
        try:
            compose(es)
        except ValueError as e:
            out.append(str(e))
        return out
    style, room = PLACES.get(key.removeprefix('img/rotulos-'), (None, 0))
    if not style:
        return []
    fit = room / L.natural(es, style.text)
    bad = L.absent(es, *style.text[:2])
    return ([f'la fuente del rótulo no tiene «{bad}»'] if bad else []) + (
        [f'se angosta al {fit:.0%} (mínimo {L.TIGHT:.0%})'] if fit < L.TIGHT else [])


def build(read, new):
    """new: {clave: traducción} -> {ruta: bytes}"""
    out = {}
    get = lambda g, i: new.get(f'img/{g}#{i:02d}')
    title = get('sinopsis', 0)
    for i in range(1, 23):
        if body := get('sinopsis', i):
            assert title, 'falta el título de los resúmenes (img/sinopsis#00)'
            path = f'{DIR}synopsis/{i:02d}.jpg'
            out[path] = synopsis(read(path), title, body)
    for i, name, box, style in ((0, 'end.jpg', (60, 188, 452, 236), END), (1, 'gameov1.jpg', (40, 188, 476, 236), OVER)):
        if s := get('rotulos-fin', i):
            data = read(DIR + name)
            im = load(data)
            swap(im, box, s, style)
            out[DIR + name] = save(im, data)
    if any(get('rotulos-pantalla', i) for i in range(4)):
        data = read(DIR + 'mnt_set.jpg')
        im = load(data)
        for i, box, style, align in ((0, (213, 217, 296, 231), CENTER, 'c'), (1, (420, 349, 492, 369), HINT, 'l'),
                                     (2, (420, 376, 492, 396), HINT, 'l'), (3, (420, 403, 492, 423), HINT, 'l')):
            if s := get('rotulos-pantalla', i):
                swap(im, box, s, style, align)
        out[DIR + 'mnt_set.jpg'] = save(im, data)
    menu = {i: s for i in range(6) if (s := get('rotulos-titulo', i))}
    if menu:
        path = DIR + 'titleobj.xtx'
        out[path] = title_menu(read(path), menu)
    return out
