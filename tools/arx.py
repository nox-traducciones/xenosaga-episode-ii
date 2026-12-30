"""Compresión ARX del juego (0x194a10): palabras de 32 bits con un diccionario de 30.

«ARX\\0», largo final, largo de los datos comprimidos, 0; las 30 palabras del diccionario; y un
flujo de palabras. Los bits se leen del más alto al más bajo y la palabra siguiente se toma solo
cuando hace falta: 0, una palabra suelta (va entera en el flujo); 1 y luego n-1 unos y un 0, un
índice de n bits, sumado a los de los tramos más cortos (2, 4, 8 y 16 entradas).
"""
import struct
from collections import Counter

FIRST = {1: 0, 2: 2, 3: 6, 4: 14}


def unpack(b):
    assert b[:4] == b'ARX\0'
    size = struct.unpack_from('<I', b, 4)[0]
    table = struct.unpack_from('<30I', b, 16)
    words = struct.unpack_from(f'<{(len(b) - 136) // 4}I', b, 136)
    out, p, cur, left = [], 0, 0, 0
    for _ in range((size + 3) // 4):
        def bit():
            nonlocal p, cur, left
            if not left:
                cur, left, p = words[p], 32, p + 1
            left -= 1
            return cur >> left & 1
        if not bit():
            out.append(words[p])
            p += 1
            continue
        n = 1
        while bit():
            n += 1
        v = 0
        for _ in range(n):
            v = v << 1 | bit()
        out.append(table[FIRST[n] + v])
    return struct.pack(f'<{len(out)}I', *out)[:size]


def pack(data):
    size = len(data)
    data += b'\0' * (-size % 4)
    vals = struct.unpack(f'<{len(data) // 4}I', data)
    table = [v for v, _ in Counter(vals).most_common(30)]
    where = {v: i for i, v in enumerate(table)}
    out, slot, cur, left = [], None, 0, 0

    def put(b):
        nonlocal slot, cur, left
        if not left:
            slot, cur, left = len(out), 0, 32
            out.append(0)
        left -= 1
        cur |= b << left
        out[slot] = cur
    for v in vals:
        if v not in where:
            put(0)
            out.append(v)
            continue
        i = where[v]
        n = next(n for n in (4, 3, 2, 1) if i >= FIRST[n])
        for b in [1] * n + [0] + [(i - FIRST[n]) >> k & 1 for k in range(n - 1, -1, -1)]:
            put(b)
    table += [0] * (30 - len(table))
    return b'ARX\0' + struct.pack('<III30I', size, 4 * len(out), 0, *table) + struct.pack(f'<{len(out)}I', *out)
