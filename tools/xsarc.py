"""Índices de los contenedores de Xenosaga II (XENOSAGA.00, .10, .20).

El primer byte es el tamaño del índice en sectores. Después, las entradas:
  - Carpeta: 0x80|L, byte de nivel, nombre codificado (L-2 bytes).
  - Archivo: L (bit 0x40: comprimido), nombre codificado ((L & 0x3f)-1 bytes),
    sector (3 bytes LE), tamaño (4 bytes LE) y, si está comprimido, el tamaño
    sin comprimir (3 bytes LE).
El nivel de una carpeta es cuántas carpetas abiertas se cierran antes, y su
nombre se codifica respecto a la primera de ellas; el de un archivo, respecto
al archivo anterior.
Nombre codificado: un byte de control 0 y el nombre entero con NUL, o
(alto, bajo): sobre el nombre anterior se escriben `bajo` caracteres desde la
posición largo-1-alto (un NUL lo acorta).
"""
import struct
import sys

SECTOR = 2048


def name_of(raw, prev):
    if raw[0] == 0:
        return raw[1:].split(b'\0')[0]
    pos = len(prev) - 1 - (raw[0] >> 4)
    assert (raw[0] & 15) == len(raw) - 1 and pos >= 0, (raw, prev)
    return (prev[:pos] + raw[1:] + prev[pos + len(raw) - 1:]).split(b'\0')[0]


def parse(data):
    """[(ruta, sector, tamaño, tamaño sin comprimir, posición de la entrada)]."""
    pos, prev, stack, out = 1, b'', [], []
    while pos < len(data) and data[pos]:
        b = data[pos]
        if b & 0x80:
            n, pops = b & 0x7f, data[pos + 1]
            old = stack[-pops] if pops else b''
            if pops:
                del stack[-pops:]
            stack.append(name_of(data[pos + 2:pos + n], old))
            pos += n
        else:
            n = b & 0x3f
            prev = name_of(data[pos + 1:pos + n], prev)
            q = pos + n
            size = struct.unpack_from('<I', data, q + 3)[0]
            full = int.from_bytes(data[q + 7:q + 10], 'little') if b & 0x40 else 0
            out.append((b'/'.join(stack + [prev]).decode('ascii'), int.from_bytes(data[q:q + 3], 'little'), size, full, pos))
            pos = q + (10 if b & 0x40 else 7)
    return out


if __name__ == '__main__':
    for path, sector, size, full, _ in parse(open(sys.argv[1], 'rb').read()):
        print(f'{sector:8d} {size:10d} {full:8d} {path}')
