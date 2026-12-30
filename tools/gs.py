"""Texturas .xtx: se suben a la memoria de la GS como PSMCT32 y se leen como PSMT8 o PSMT4.

XTX\\0, tamaño, cantidad de bloques y, desde 0x10, un registro de 0x14 por bloque: ancho, DBW,
alto, dirección en la memoria (en palabras) y posición en el archivo.
"""
import struct

_B32 = [[0, 1, 4, 5, 16, 17, 20, 21], [2, 3, 6, 7, 18, 19, 22, 23],
        [8, 9, 12, 13, 24, 25, 28, 29], [10, 11, 14, 15, 26, 27, 30, 31]]
_B4 = [[0, 2, 8, 10], [1, 3, 9, 11], [4, 6, 12, 14], [5, 7, 13, 15],
       [16, 18, 24, 26], [17, 19, 25, 27], [20, 22, 28, 30], [21, 23, 29, 31]]
_C8 = [[0, 4, 16, 20, 32, 36, 48, 52, 2, 6, 18, 22, 34, 38, 50, 54],
       [8, 12, 24, 28, 40, 44, 56, 60, 10, 14, 26, 30, 42, 46, 58, 62],
       [33, 37, 49, 53, 1, 5, 17, 21, 35, 39, 51, 55, 3, 7, 19, 23],
       [41, 45, 57, 61, 9, 13, 25, 29, 43, 47, 59, 63, 11, 15, 27, 31]]
_C8 += [[96, 100, 112, 116, 64, 68, 80, 84, 98, 102, 114, 118, 66, 70, 82, 86],
        [104, 108, 120, 124, 72, 76, 88, 92, 106, 110, 122, 126, 74, 78, 90, 94],
        [65, 69, 81, 85, 97, 101, 113, 117, 67, 71, 83, 87, 99, 103, 115, 119],
        [73, 77, 89, 93, 105, 109, 121, 125, 75, 79, 91, 95, 107, 111, 123, 127]]
_C8 += [[v + 128 for v in r] for r in _C8]
_C4 = [[0, 8, 32, 40, 64, 72, 96, 104], [16, 24, 48, 56, 80, 88, 112, 120],
       [65, 73, 97, 105, 1, 9, 33, 41], [81, 89, 113, 121, 17, 25, 49, 57],
       [192, 200, 224, 232, 128, 136, 160, 168], [208, 216, 240, 248, 144, 152, 176, 184],
       [129, 137, 161, 169, 193, 201, 225, 233], [145, 153, 177, 185, 209, 217, 241, 249]]
_C4 = [[v + k for k in (0, 2, 4, 6) for v in r] for r in _C4]
_C4 += [[v + 256 for v in r] for r in _C4]


def _a32(x, y, bw):
    col = (y & 7) // 2 * 16 + (y & 1) * 2 + (x & 1) + (x & 6) * 2
    return (((y >> 5) * bw + (x >> 6)) * 2048 + _B32[y >> 3 & 3][x >> 3 & 7] * 64 + col) * 4


def _a8(x, y, bw):
    return ((y >> 6) * (bw >> 1) + (x >> 7)) * 8192 + _B32[y >> 4 & 3][x >> 4 & 7] * 256 + _C8[y & 15][x & 15]


def _a4(x, y, bw):
    return (((y >> 7) * (bw >> 1) + (x >> 7)) << 14) + (_B4[y >> 4 & 7][x >> 5 & 3] << 9) + _C4[y & 15][x & 31]


class Xtx:
    """bw: ancho del búfer con el que se lee (TBW), en unidades de 64."""
    def __init__(self, data, bw):
        self.data, self.bw = data, bw
        assert data[:4] == b'XTX\0', 'no es un XTX'
        self.map = []                       # (posición en el archivo, posición en la memoria)
        n = struct.unpack_from('<I', data, 8)[0]
        for k in range(n):
            w, dbw, h, base, at = struct.unpack_from('<HHII4xI', data, 0x10 + 0x14 * k)
            at = at + 0x20 if n > 1 else len(data) - w * h * 4
            self.map += [(at + 4 * i, base * 4 + _a32(i % w, i // w, dbw)) for i in range(w * h)]
        self.mem = bytearray(max(a for _, a in self.map) + 8192)
        for p, a in self.map:
            self.mem[a:a + 4] = data[p:p + 4]

    def get8(self, x, y):
        return self.mem[_a8(x, y, self.bw)]

    def set8(self, x, y, v):
        self.mem[_a8(x, y, self.bw)] = v

    def get4(self, x, y):
        a = _a4(x, y, self.bw)
        return self.mem[a >> 1] >> 4 * (a & 1) & 15

    def set4(self, x, y, v):
        a = _a4(x, y, self.bw)
        s = 4 * (a & 1)
        self.mem[a >> 1] = self.mem[a >> 1] & ~(15 << s) & 255 | v << s

    def clut(self, block, n=256):
        """Paleta (RGBA, alfa 0-128) que empieza en ese bloque de 256 bytes (CSM1, 32 bits)."""
        out = []
        for i in range(n):
            x, y = (i & 7) + (i >> 4 & 1) * 8, (i >> 5) * 2 + (i >> 3 & 1)
            a = (block + _B32[y >> 3][x >> 3]) * 256 + _a32(x & 7, y & 7, 1)
            out.append(tuple(self.mem[a:a + 4]))
        return out

    def bytes(self):
        out = bytearray(self.data)
        for p, a in self.map:
            out[p:p + 4] = self.mem[a:a + 4]
        return bytes(out)


class Txy(Xtx):
    """Textura .txy de un modelo: lo mismo con otra cabecera (los bloques, desde 0xB0). Solo se
    abre el primer bloque; la paleta va dentro de la misma imagen."""
    def __init__(self, data, bw):
        self.data, self.bw = data, bw
        assert data[:4] == b'txy\0', 'no es un TXY'
        at, base, w, h = struct.unpack_from('<4I', data, 0xB0)
        self.map = [(at + 0x20 + 4 * i, _a32(i % w, i // w, w // 64)) for i in range(w * h)]
        self.mem = bytearray(max(a for _, a in self.map) + 8192)
        for p, a in self.map:
            self.mem[a:a + 4] = data[p:p + 4]
