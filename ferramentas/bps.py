"""Uso: python bps.py criar ORIGINAL TRADUZIDA SAIDA.bps | aplicar ORIGINAL PATCH.bps SAIDA.gbc"""
import sys, zlib
def num(n):
    o = bytearray()
    while True:
        x = n & 127; n >>= 7
        if n == 0: o.append(x | 128); return bytes(o)
        o.append(x); n -= 1
def criar(a, b):
    # trechos da ROM original sao referenciados (SourceCopy), nunca copiados para o patch
    K = 8; idx = {}
    for i in range(len(a) - K, -1, -1): idx[a[i:i+K]] = i
    o = bytearray(b'BPS1' + num(len(a)) + num(len(b)) + num(0)); lit = bytearray(); src = 0; i = 0
    def flush():
        nonlocal lit
        if lit: o.extend(num((len(lit)-1) << 2 | 1) + lit); lit = bytearray()
    while i < len(b):
        n = 0
        while i+n < len(b) and i+n < len(a) and a[i+n] == b[i+n]: n += 1
        if n >= 4: flush(); o.extend(num((n-1) << 2)); i += n; continue
        s = idx.get(b[i:i+K]); m = 0
        if s is not None:
            while i+m < len(b) and s+m < len(a) and a[s+m] == b[i+m]: m += 1
        if m >= K:
            flush(); x = s - src
            o.extend(num((m-1) << 2 | 2) + num(abs(x) << 1 | (x < 0))); src = s+m; i += m; continue
        lit.append(b[i]); i += 1
    flush()
    o += zlib.crc32(a).to_bytes(4, 'little') + zlib.crc32(b).to_bytes(4, 'little')
    return bytes(o + zlib.crc32(o).to_bytes(4, 'little'))
def aplicar(a, p):
    if p[:4] != b'BPS1' or zlib.crc32(p[:-4]) != int.from_bytes(p[-4:], 'little'): sys.exit('patch corrompido')
    if zlib.crc32(a) != int.from_bytes(p[-12:-8], 'little'): sys.exit('esta ROM nao e a versao esperada')
    i = 4
    def rd():
        nonlocal i
        n = 0; s = 1
        while True:
            x = p[i]; i += 1; n += (x & 127) * s
            if x & 128: return n
            s <<= 7; n += s
    rd(); size = rd(); meta = rd(); i += meta; o = bytearray(); sr = tg = 0
    while i < len(p) - 12:
        v = rd(); n = (v >> 2) + 1; k = v & 3
        if k == 0: o += a[len(o):len(o)+n]
        elif k == 1: o += p[i:i+n]; i += n
        else:
            x = rd(); x = -(x >> 1) if x & 1 else x >> 1
            if k == 2: sr += x; o += a[sr:sr+n]; sr += n
            else:
                tg += x
                for _ in range(n): o.append(o[tg]); tg += 1
    if len(o) != size or zlib.crc32(o) != int.from_bytes(p[-8:-4], 'little'): sys.exit('resultado nao confere')
    return bytes(o)
if __name__ == '__main__':
    if len(sys.argv) != 5 or sys.argv[1] not in ('criar', 'aplicar'): sys.exit(__doc__)
    a, b = (open(f, 'rb').read() for f in sys.argv[2:4])
    r = (criar if sys.argv[1] == 'criar' else aplicar)(a, b)
    open(sys.argv[4], 'wb').write(r)
