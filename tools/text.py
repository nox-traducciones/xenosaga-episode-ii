"""Texto del juego: bytes <-> Unicode (TECH.md, «Fuente»).

El texto mezcla ASCII, signos EUC-JP y letras sueltas. xglFont (0x194dd0) solo
lee dos bytes juntos en estos casos; cualquier otro byte alto es una letra
Latin-1/CP1252 de la fuente proporcional:
  - primero A4, A6 o AD, con cualquier segundo;
  - primero A1 y segundo FB, BD, DA, DB, DF, F9 o FA;
    (A1 FC, «●», no se dibuja: los mensajes del combate la usan para esperar el botón);
  - primero A2 y segundo A2, A3, A4 o F6.
La fila A4 (kana) fue reemplazada en la versión USA por ä é ê Ä ®.
Los .txt de iwase (misiones, ciudadanos, tesoros) guardan los signos en Shift-JIS.
"""
A1 = {0xFC, 0xFB, 0xBD, 0xDA, 0xDB, 0xDF, 0xF9, 0xFA}
A2 = {0xA2, 0xA3, 0xA4, 0xF6}
A4 = {0xA1: 'ä', 0xA2: 'é', 0xA3: 'ê', 0xA4: 'Ä', 0xA5: '®'}

PAIR4 = {c: bytes((0xA4, b)) for b, c in A4.items()} | {'×': b'\xa1\xdf'}


def is_pair(a, b):
    return bool(b) and (a in (0xA4, 0xA6, 0xAD) or (a == 0xA1 and b in A1) or (a == 0xA2 and b in A2))


def decode(raw):
    out, i = [], 0
    while i < len(raw):
        a = raw[i]
        if a < 0x80:
            out.append(chr(a))
        elif i + 1 < len(raw) and is_pair(a, raw[i + 1]):
            b = raw[i + 1]
            out.append(A4[b] if a == 0xA4 and b in A4 else raw[i:i + 2].decode('euc_jp'))
            i += 1
        else:
            out.append(raw[i:i + 1].decode('cp1252'))
        i += 1
    return ''.join(out)


def encode_char(ch):
    if ord(ch) < 0x80:
        return ch.encode('ascii')
    if ch in PAIR4:         # como el original
        return PAIR4[ch]
    try:
        return ch.encode('cp1252')
    except UnicodeEncodeError:
        raw = ch.encode('euc_jp')
        if len(raw) != 2 or not is_pair(*raw):
            raise UnicodeEncodeError('xenosaga2', ch, 0, 1, 'el juego no lee ese signo') from None
        return raw


def encode(s):
    parts = [encode_char(c) for c in s]
    for c, p, q in zip(s, parts, parts[1:]):
        if len(p) == 1 and is_pair(p[0], q[0]):
            raise ValueError(f'«{c}» y la letra que sigue se leen como un solo signo: {s!r}')
    return b''.join(parts)


def missing(s):
    bad = set()
    for c in s:
        try:
            encode_char(c)
        except UnicodeEncodeError:
            bad.add(c)
    try:
        if not bad:
            encode(s)
    except ValueError:
        bad.add('¡ seguida de ú/Ú')
    return sorted(bad)
