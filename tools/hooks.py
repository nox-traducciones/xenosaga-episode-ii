"""Ganchos del kit para Xenosaga II (ver loc.json). La codificación está en text.py (T-5).

check: opciones de un menú: una por renglón, tantas como el original; ancho de los
renglones que el juego no parte solo (T-3); textos dibujados que no entran (T-3); letras que un lector del juego junta (T-5).
excluded: relleno de misiones y huecos de los menús, que el juego nunca muestra (T-6).
"""
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exe      # noqa: E402
import iso      # noqa: E402
import labels   # noqa: E402
import pictures # noqa: E402
import text     # noqa: E402

# ancho de cada letra de la fuente proporcional, medido con las funciones del juego
WIDTHS = dict(zip(
    ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~'
    'áéíóúüñÁÉÍÓÚÜÑ¡¿«»—–…“”‘’ªº·°×®äêÄ',
    (5, 4, 7, 13, 12, 15, 14, 6, 6, 6, 10, 12, 5, 6, 4, 8, 11, 6, 12, 10, 12, 11, 11, 11, 11, 12, 5, 4, 13, 12, 12, 9,
     19, 14, 10, 13, 14, 10, 9, 14, 13, 5, 7, 12, 10, 16, 13, 15, 11, 15, 12, 10, 12, 12, 13, 18, 14, 14, 12, 6, 8, 6,
     10, 5, 8, 11, 11, 10, 11, 10, 9, 11, 10, 5, 6, 10, 4, 15, 11, 11, 11, 11, 7, 8, 8, 10, 10, 14, 10, 10, 10, 9, 5,
     9, 15,
     11, 11, 5, 12, 10, 10, 10, 14, 10, 5, 16, 13, 13, 13, 5, 9, 9, 9, 20, 11, 17, 9, 9, 5, 5, 8, 9, 4, 7, 15, 16,
     11, 11, 14)))
RESERVE = re.compile(r'\breserve-?$')       # huecos sin uso de MainMenu.txd («Shion reserve»)
CODE = re.compile(r'\$[a-z]+[\w,.\-]*;|\{[0-9A-F]+\}|●')
BOXES = [       # (textos, ancho del renglón, separación entre letras)
    (re.compile(r'0/cf/en/sc8|\d/movie/'), 478, 0.5),       # escenas: más ancho, se descuadra y se corta
    (re.compile(r'0/model/map/'), 445, 0),                  # combate: se corta en el borde de la caja
    (re.compile(r'0/yosikawa/MainMenu\.txd#0(37[89]|38|39|4[0-3]|44[0-3])'), 540, 0),    # barra de ayuda: borde de la pantalla
    (re.compile(r'0/yosikawa/MainMenu\.txd#0(34[2-9]|35[01])'), 210, 0),     # opciones: pisa la columna de los valores
    (re.compile(r'0/yosikawa/MainMenu\.txd#0(35[5-9]|36|37[01])'), 205, 0),  # valores: borde de la ventana
    (re.compile(r'0/yosikawa/MainMenu\.txd#0(20[6-9]|21[0-6])'), 500, 0),    # avisos del principio: borde de la caja
    (re.compile(r'0/yosikawa/MainMenu\.txd#0(53|54|55)'), 611, 0),           # tarjeta de memoria: el más largo del original
]


def width(s, gap=0):
    zoom = re.search(r'\$zoom(\d+);', s)
    s = CODE.sub('', re.sub(r'&\d\d|<[○□△×]>', '@', s))
    return sum(WIDTHS.get(c, 19) + gap for c in s) * (int(zoom[1]) / 16 if zoom else 1)


def encode(key, es):
    if key.startswith('exe/'):
        return exe.encode(es)
    return text.encode(es.replace('\n', '\\n'))


def missing_chars(key, es):
    if key.startswith('img/'):
        return ''       # tienen su propia fuente: las revisa check
    return text.missing(re.sub(r'\{[0-9A-F]+\}', '', es))


def excluded(key, item):
    en = (item or {}).get('en') or (item or {}).get('src') or ''
    if 'yosikawa/' in key and (RESERVE.search(en) or not re.search('[A-Za-z]', re.sub(r'\$[^;]*;|%P', '', en))):
        return True
    return 'xxxxxxxxxx' in en


@lru_cache(None)
def tables():
    """El ejecutable y OV01.OVL, con el lugar de cada rótulo dibujado."""
    disc = iso.Iso(str(Path(__file__).resolve().parent / '../../local/xenosaga-episode-ii/original-1.iso'))
    return disc.read('SLUS_208.92'), disc.read('OV01.OVL')


def check(key, item, es):
    en, res = item['src'], []
    if key.startswith('img/'):
        bad = pictures.check(key, es) + (labels.check(key, es, *tables()) if key in labels.LABELS else [])
        return [('dibujado', 'T-3', m) for m in bad]
    if '\n' in en and '/cf/en/' in key and not item.get('speaker') and en.startswith('Yes\nNo') and es.count('\n') != en.count('\n'):
        res.append(('opciones', 'T-3', f'{es.count(chr(10)) + 1} opciones; el original tiene {en.count(chr(10)) + 1}'))
    for pattern, top, gap in BOXES:
        if pattern.match(key):
            zoom = re.search(r'\$zoom\d+;', es)
            for line in es.split('\n'):
                w = width((zoom[0] if zoom and zoom[0] not in line else '') + line, gap)
                if w > top:
                    res.append(('ancho', 'T-3', f'{w:.0f} de {top}: «{line}»'))
    if re.search('[¡«ª®][éäêÄ×]', es):
        res.append(('pares', 'T-5', 'la barra de ayuda no lee bien ¡ « ª ® seguidos de é ä ê Ä ×'))
    return res


# Avisos revisados que no son errores: (chequeo, clave)
ACCEPTED = [
    ("glosario", "0/cf/en/sc1410.sbl#0074"),  # «mass-produced» es aquí un verbo, no el modelo de la serie 100
    ("vosotros", "0/yosikawa/MainMenu.txd#0202"),  # «Reloaded», parte de un título
    ("vosotros", "0/iwase/Citizen.txt#014-Name"),  # «Hirad», nombre propio
    ("vosotros", "nombres#0065"),  # lo mismo
    ("glosario", "0/yosikawa/MainMenu.txd#0210"),  # el resultado de la opción: «Búsqueda de partida completada»
    ("glosario", "0/yosikawa/MainMenu.txd#0424"),  # «Equipa habilidades»: la frase usa el verbo
]


def accepted():
    return ACCEPTED
