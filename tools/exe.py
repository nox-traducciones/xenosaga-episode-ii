"""Textos fijos del ejecutable y de OV02.OVL (tarjeta de memoria al arrancar).

El ejecutable es el mismo en los dos discos. Trae una copia de OV02.OVL (sección ov02):
se escriben las dos.

Un texto que entra en su lugar se escribe ahí. Uno más largo se muda a POOL, el espacio de los
mensajes de error de las bibliotecas (CRI, libmpeg, libcdvd), que el jugador nunca ve; se corrigen
sus referencias y el original queda donde estaba. El juego carga cada texto con lui/addiu: la zona
nueva se elige con el mismo lui, así que solo cambia el addiu. Los que no se pueden mudar llevan max.

Claves: exe/menu#, exe/misiones#, exe/combate#, exe/disco#, exe/memoria# + dirección.
"""
import re
import struct

import text

BASE = 0x120000 - 0x1000        # dirección - posición (.text a .sdata)
TEXT = (0x120000, 0x2B3740)
DATA = (0x2B5D80, 0x69E17C)
OV_ELF, OV_ADDR, OV_SIZE, OV_FILE = 0x580000, 0xA80000, 0x3E28, 0x1000     # ov02: en el ELF y en OV02.OVL

# Rótulos vistos en el código que los dibuja. Se dejan fuera los de depuración (0x1ec000-0x1ee000,
# STEREO y MONAURAL en 0x1ea240) y los nombres internos de los guiones.
GROUPS = {
    'menu': ('menú principal', [
        0x69D530, 0x69D548, 0x69D610, 0x69D618, 0x69D620, 0x69D628, 0x69D630, 0x69D638, 0x69D640, 0x69D648, 0x69D650,
        0x69D658, 0x69D660, 0x69D668, 0x69D670, 0x69D678, 0x69D688, 0x68AA10, 0x69D690, 0x68AA20, 0x69D698,
        0x68AA30, 0x68AA40, 0x68AA50, 0x68AA70, 0x68AA88, 0x68AA98, 0x68AAA8, 0x69D6A0, 0x68AAB8, 0x69D6B0,
        0x69D6B8, 0x69D6C0, 0x69D6C8, 0x69D6D0, 0x68AAD8, 0x68AAE8, 0x69D6D8, 0x69D6F0, 0x69D6F8, 0x69D700,
        0x69D708, 0x68AAF8, 0x69D710, 0x68AB08, 0x69D718, 0x68AB18, 0x69D720, 0x69D728, 0x69D730, 0x69D738,
        0x68AB28, 0x68AB38, 0x68AB48, 0x69D740, 0x69D748, 0x69DA58, 0x69DA60, 0x69DA70, 0x68B678, 0x68B688, 0x68B800,
        0x68D430, 0x68D3D8, 0x68D4C0, 0x69DD00, 0x69DD08]),
    'misiones': ('GS, ciudadanos y Segment File', [
        0x68AC90, 0x68ACB8, 0x68ACF0, 0x68AF80, 0x68B128, 0x68B178, 0x68B258, 0x68B448, 0x68B038, 0x68B0D0,
        0x69D838, 0x69D840, 0x69D848, 0x69D850, 0x69D858, 0x69D860, 0x69D868, 0x69D870, 0x69D878, 0x69D8C8,
        0x68B3A0, 0x68B3C0, 0x68B3B0, 0x68B3D0, 0x69D8D0, 0x69D8D8]),
    'combate': ('ayuda y resultados del combate', [
        0x69D938, 0x68B4E0, 0x69D970, 0x69D968, 0x69D960, 0x69D958, 0x69D950, 0x69D940, 0x68B500, 0x69D9A8, 0x69D9B0,
        0x69D9B8, 0x69D9C0, 0x69D9C8, 0x69D9D0, 0x69D9D8, 0x69D9E0]),
    'disco': ('cambio de disco y pausa de las escenas', [0x2BD0F0, 0x2BD030, 0x2BD060, 0x2BD0A0, 0x2B78C0, 0x2B7950, 0x2B7980]),
    'memoria': ('aviso de la tarjeta de memoria al arrancar', [
        0xA83180, 0xA831C8, 0xA83228, 0xA83280, 0xA832D8, 0xA83348, 0xA83390]),
}
SLOTS = {0x2B78C0: 0x10, 0x2B7950: 0x30, 0x2B7980: 0x30, 0xA83348: 0x48}       # llevan un 00 como parámetro: el largo va a mano
SIZES = {0x0B: 0, 0x0C: 3, 0x0D: 1, 0x19: 1}                   # órdenes de xglFont: cuántos parámetros llevan
FIXED = {'disco', 'memoria'}                                   # otro lui, o en ov02: no se mudan
POOL = [(0x691438, 0x691C60), (0x6940C8, 0x694680), (0x6983E8, 0x6986B8), (0x699128, 0x6992C8)]
# (0x694680-0x6949B0 lo usa menufont.py)
POOL_MARK = re.compile(rb'E\d{5,}|W\d{5,}|HTCI: |_\w+Ext|Unsup|Unknown|Invalid|Too |vertical|_chroma|slice_|odd|= Skip|\([abc]\) |sk|the sec')

# (dirección, instrucción original, nueva). El juego lee el texto por bytes en varios sitios y
# da por hecho que un byte alto siempre es el primero de dos (TECH.md, «Lectores que van de a
# dos»): con letras españolas sueltas parte los signos o se salta el 00 del final.
PATCHES = [
    (0x22ED0C, 0x0441000C, 0x1000000C),     # iwase: copia los bytes tal cual, sin pasar de Shift-JIS
    (0x227844, 0x04410004, 0x10000004),     # barra de ayuda: cuenta por bytes (de más con é; el dibujo para en el 00)
    (0x227BEC, 0x04410004, 0x10000004),     # barra de ayuda: busca el «;» por bytes
    (0x227F54, 0x04410003, 0x10000003),     # barra de ayuda: agrega texto al búfer por bytes
    (0x227F9C, 0x04410008, 0x10000008),
    # barra de ayuda, dibujo: solo A1–AF son el primero de dos; con 00 termina
    (0x227B28, 0x0000982D, 0xA3A00002),     # sb zero, 2(sp)
    (0x227B48, 0xA3A40000, 0x2493FF5F),     # addiu s3, a0, -0xa1
    (0x227B4C, 0x26100001, 0x2E73000F),     # sltiu s3, s3, 0xf
    (0x227B50, 0x24130010, 0x12600050),     # beqz s3, letra suelta (0x227c94)
    (0x227B54, 0x92020000, 0xA3A40000),     # sb a0, 0(sp)
    (0x227B58, 0x26100001, 0x92020001),     # lbu v0, 1(s0)
    (0x227B5C, 0xA3A00002, 0x26100002),     # addiu s0, s0, 2
    (0x227B68, 0x92020000, 0x1040009F),     # beqz v0, fin (0x227de8)
    # iwase, ancho del texto: igual, solo A1–AF
    (0x235400, 0x00031600, 0x2462FF5F),     # addiu v0, v1, -0xa1
    (0x235404, 0x00000000, 0x2C42000F),     # sltiu v0, v0, 0xf
    (0x235408, 0x0441000B, 0x1040000B),     # beqz v0, letra suelta
    (0x235560, 0x1460FFA9, 0x1460FFA8),
    (0x235564, 0x00031600, 0x2462FF5F),
    (0x236938, 0x04410005, 0x10000005),     # iwase: alto del renglón
    (0x2369C4, 0x0440003D, 0x00000000),     # iwase: saltos de línea e iconos
    (0x237C4C, 0x04610006, 0x10000006),     # une nombres en un búfer de 0x40 bytes (tres copias)
    (0x237CC0, 0x04810007, 0x10000007),
    (0x237D34, 0x04610006, 0x10000006),
    (0x237DA8, 0x28420000, 0x0000102D),     # strcat y strlen propios
    (0x237DDC, 0x04430006, 0x10000006),
    (0x237E2C, 0x04410003, 0x10000003),
    # misiones: lugar y cliente pasan al final del registro, que sobra (formats.FIELDS)
    (0x22EF14, 0x24C6001F, 0x24C60AC6), (0x2304CC, 0x24C6001F, 0x24C60AC6),
    (0x22EF30, 0x24C60030, 0x24C60B06), (0x2304F0, 0x24C60030, 0x24C60B06),
    # ciudadanos: registro de 0xd7 a 0x140 bytes (50 registros)
    (0x22F014, 0x240429FE, 0x24043E80), (0x22F060, 0x240629FE, 0x24063E80),
    (0x22F12C, 0x261000D7, 0x26100140), (0x230BE8, 0x241000D7, 0x24100140),
    (0x22F0E0, 0x24C60011, 0x24C60028), (0x230C28, 0x24C60011, 0x24C60028),
    (0x22F0FC, 0x24C60018, 0x24C60038), (0x230C4C, 0x24C60018, 0x24C60038),
    (0x22F118, 0x24C60029, 0x24C60050), (0x230C70, 0x24C60029, 0x24C60050),
    (0x22F130, 0x24C60040, 0x24C60080), (0x230C94, 0x24C60040, 0x24C60080),
]


def token(raw):
    return '{%s}' % raw.hex().upper()


def decode(raw):
    out, i, keep = [], 0, 0
    while i < len(raw):
        if raw[i] in SIZES:
            n = 1 + SIZES[raw[i]]
            out += [text.decode(raw[keep:i]), token(raw[i:i + n])]
            i += n
            keep = i
        else:
            i += 1
    return ''.join(out) + text.decode(raw[keep:])


def encode(s):
    return b''.join(bytes.fromhex(p[1:-1]) if p.startswith('{') else text.encode(p)
                    for p in re.split(r'(\{[0-9A-F]+\})', s))


class Exe:
    def __init__(self, elf, ovl):
        self.elf, self.ovl = bytearray(elf), bytearray(ovl)
        assert self.elf[OV_ELF:OV_ELF + OV_SIZE] == self.ovl[OV_FILE:OV_FILE + OV_SIZE], 'otro OV02.OVL'
        self.refs = None

    def pos(self, addr):
        return addr - OV_ADDR + OV_ELF if addr >= OV_ADDR else addr - BASE

    def raw(self, addr):
        """(bytes del texto, bytes que tiene su lugar contando el 00 final)"""
        p = self.pos(addr)
        if addr in SLOTS:
            n = SLOTS[addr]
            raw = bytes(self.elf[p:p + n]).rstrip(b'\0')
            return raw + (b'\0' if raw[-1] in SIZES and SIZES[raw[-1]] == 1 else b''), n
        end = self.elf.index(0, p)
        stop = end
        while not self.elf[stop]:
            stop += 1
        return bytes(self.elf[p:end]), min(stop, (end | 7) + 1) - p     # cada cadena está alineada a 8

    def lines(self):
        """(clave, texto, max o None, nota). El espacio inicial (hueco del icono) queda fuera."""
        for g, (note, addrs) in GROUPS.items():
            for a in addrs:
                raw, slot = self.raw(a)
                s = decode(raw)
                if g not in FIXED:
                    s = s.replace('\\n', '\n').lstrip(' ')
                yield f'exe/{g}#{a:06x}', s, slot - 1 if g in FIXED else None, note

    def _find_refs(self):
        self.refs, hi = {}, {}
        words = struct.unpack(f'<{(TEXT[1] - TEXT[0]) // 4}I', self.elf[TEXT[0] - BASE:TEXT[1] - BASE])
        for i, w in enumerate(words):
            op, rs, rt, im = w >> 26, w >> 21 & 31, w >> 16 & 31, w & 0xFFFF
            if op == 15:
                hi[rt] = (im << 16, i)
            elif op == 9 and rs in hi and i - hi[rs][1] < 40:
                v = hi[rs][0] + im - (im >> 15 << 16)
                self.refs.setdefault(v, []).append(('addiu', TEXT[0] + 4 * i))
        for p in range(DATA[0] - BASE, DATA[1] - BASE, 4):
            v = struct.unpack_from('<I', self.elf, p)[0]
            if DATA[0] <= v < DATA[1]:
                self.refs.setdefault(v, []).append(('ptr', p + BASE))

    def _pools(self):
        res = []
        for lo, hi in POOL:
            for s in re.split(rb'\0+', bytes(self.elf[lo - BASE:hi - BASE])):
                assert not s or POOL_MARK.match(s), f'{s!r}: POOL {lo:#x} no es de mensajes de error'
            res.append([lo, hi])
        return res

    def apply(self, new):
        """new: {clave: traducción}. Cambia self.elf y self.ovl."""
        pools = self._pools()
        for g, (_, addrs) in GROUPS.items():
            for a in addrs:
                key = f'exe/{g}#{a:06x}'
                if key not in new:
                    continue
                raw, slot = self.raw(a)
                s = new[key]
                if g not in FIXED:
                    lead = len(raw) - len(raw.lstrip(b' '))
                    s = ' ' * lead + (s.replace('\n', '\\n') if b'\\n' in raw else s)
                data = encode(s)
                p = self.pos(a)
                if len(data) < slot:
                    self.elf[p:p + slot] = data.ljust(slot, b'\0')
                    if a >= OV_ADDR:
                        q = p - OV_ELF + OV_FILE
                        self.ovl[q:q + slot] = data.ljust(slot, b'\0')
                    continue
                if g in FIXED:
                    raise ValueError(f'{key}: {len(data)} bytes; caben {slot - 1}')
                if self.refs is None:
                    self._find_refs()
                refs = self.refs.get(a)
                assert refs, f'{key}: sin referencias'
                high = lambda v: (v + 0x8000) >> 16
                pool = next((q for q in pools if high(q[0]) == high(a) and q[1] - q[0] > len(data)), None)
                if not pool:
                    raise ValueError(f'{key}: no queda lugar en POOL')
                at = pool[0]
                self.elf[at - BASE:at - BASE + len(data) + 1] = data + b'\0'
                pool[0] = (at + len(data) + 8) & ~7
                for kind, r in refs:
                    if kind == 'addiu':
                        struct.pack_into('<H', self.elf, r - BASE, at & 0xFFFF)
                    else:
                        struct.pack_into('<I', self.elf, r - BASE, at)
        return bytes(self.elf), bytes(self.ovl)
