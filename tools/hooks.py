"""Ganchos del kit para Xenosaga II (ver loc.json). La codificación está en text.py (T-5).

check: opciones de un menú: una por renglón, tantas como el original (T-3); los anchos
se agregan cuando la prueba en PCSX2 los mida.
excluded: relleno de misiones que el juego nunca muestra (T-6).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exe      # noqa: E402
import text     # noqa: E402


def encode(key, es):
    if key.startswith('exe/'):
        return exe.encode(es)
    return text.encode(es.replace('\n', '\\n'))


def missing_chars(key, es):
    return text.missing(re.sub(r'\{[0-9A-F]+\}', '', es))


def excluded(key, item):
    return bool(item) and 'xxxxxxxxxx' in (item.get('en') or item.get('src') or '')


def check(key, item, es):
    en = item['src']
    if '\n' in en and '/cf/en/' in key and not item.get('speaker') and en.startswith('Yes\nNo') and es.count('\n') != en.count('\n'):
        return [('opciones', 'T-3', f'{es.count(chr(10)) + 1} opciones; el original tiene {en.count(chr(10)) + 1}')]
    return []
