import sys, glob, re
from core import *
LOW = 'áàâãéêíóôõúç'
UP = LOW.upper()
SLOT = {}
for ch, c in zip(LOW + UP, list(range(0xA0, 0xB6)) + [0xE0, 0xE1]):
    SLOT[ch] = c
BOLD = {}
for i, ch in enumerate('ABCDEFGHIJ'): BOLD[ch] = 0xB6 + i
for i, ch in enumerate('KLMNOPQRST'): BOLD[ch] = 0xC6 + i
for i, ch in enumerate('UVWXYZ'): BOLD[ch] = 0xD6 + i
for i, ch in enumerate('0123456789'): BOLD[ch] = 0xF6 + i
BOLD['!'] = 0xEF; BOLD['Á'] = 0xE2; BOLD['Ã'] = 0xE3
F = 0x18000

def get(buf, c):
    k = buf[F + (c - 32) * 16:F + (c - 32) * 16 + 16]
    return [[((k[2*y] >> 7-x) & 1) + 2*((k[2*y+1] >> 7-x) & 1) for x in range(8)] for y in range(8)]

def put(buf, c, g):
    for y in range(8):
        a = b = 0
        for x in range(8):
            a |= (g[y][x] & 1) << 7-x
            b |= (g[y][x] >> 1) << 7-x
        buf[F + (c-32)*16 + 2*y] = a
        buf[F + (c-32)*16 + 2*y + 1] = b

ACC = {'acute': ((0,5),(1,4)), 'grave': ((0,3),(1,4)), 'circ': ((0,4),(1,3),(1,5)),
       'tilde': ((0,3),(0,6),(1,2),(1,4),(1,5))}
DEC = {'á':('a','acute'),'à':('a','grave'),'â':('a','circ'),'ã':('a','tilde'),'é':('e','acute'),'ê':('e','circ'),
       'í':('i','acute'),'ó':('o','acute'),'ô':('o','circ'),'õ':('o','tilde'),'ú':('u','acute')}
CAPS = {'A': ['.111.','1...1','11111','1...1','1...1'], 'E': ['11111','1....','1111.','1....','11111'],
        'I': ['.111.','..1..','..1..','..1..','.111.'], 'O': ['.111.','1...1','1...1','1...1','.111.'],
        'U': ['1...1','1...1','1...1','1...1','.111.']}

def fonts(buf):
    for ch in LOW + UP:
        c = SLOT[ch]
        if ch in 'çÇ':
            g = get(buf, ord('c' if ch == 'ç' else 'C'))
            g[7][4] = 0
            if ch == 'Ç': g[7][3] = 0
        else:
            base, ac = DEC[ch.lower()]
            if ch.islower():
                g = get(buf, ord(base)); g[0] = [3]*8; g[1] = [3]*8
            else:
                g = [[3]*8 for _ in range(8)]
                for y, r in enumerate(CAPS[base.upper()]):
                    for x, v in enumerate(r):
                        if v == '1': g[2+y][2+x] = 0
            for y, x in ACC[ac]: g[y][x] = 0
        put(buf, c, g)
    for ch in 'ÁÃ':
        b = get(buf, BOLD['A'])
        n = [[3]*8, [3]*8, b[0], b[2], b[4], b[5], b[6], [3]*8]
        for y, x in ACC['acute' if ch == 'Á' else 'tilde']: n[y][x] = 1
        put(buf, BOLD[ch], n)

def load():
    tr = {}
    for f in [ROOT + '/traducao/pt-br.txt']:
        for l in open(f, encoding='utf8'):
            l = l.rstrip('\r\n')
            m = re.match(r'([0-9A-F]{5})\s?: ?(.*)$', l)
            if m: tr[int(m[1], 16)] = (re.sub('^Q([0-9]+):', lambda z: 'P'+z[1]+':', m[2].replace('Girt','GIRT')), f.replace(chr(92), '/').split('/')[-1])
    return tr

VAR = re.compile(r'\$[A-Z]?\d+\$')
def vis(s):
    s = VAR.sub('000', s)
    for ch,k in (('①',3),('②',3),('⑨',5)): s=s.replace(ch,'0'*k)
    return len(s.replace('«', '').replace('»', ''))

def wrap(words, w):
    out = []; cur = ''
    for x in words:
        t = (cur + ' ' + x) if cur else x
        if vis(t) <= w: cur = t
        else:
            if cur: out.append(cur)
            cur = x
    if cur: out.append(cur)
    return out

def layout(p, txt):
    k, w, n = limits(p); src = body(p).split('\n')
    if k in ('choice', 'menu'):
        L = txt.split('|')
        if len(L) != n: return L, f'precisa de {n} opcoes, tem {len(L)}'
        bad = [x for x in L if vis(x) > w]
        return L, (f'opcao > {w}: {bad}' if bad else None)
    lead = all(x.startswith(' ') for x in src if x.strip()) and not any(x.startswith('  ') for x in src)
    ml = max(n, len(src))
    if '|' in txt or '  ' in txt:
        L = txt.split('|')
        while len(L) > 1 and not L[-1].strip(): L.pop()
        if any(vis(x) > w for x in L) and not any(x.startswith('  ') for x in L):
            return layout(p, ' '.join(x.strip() for x in L))
    else:
        words = txt.split()
        L = wrap(words, w-1) if lead else wrap(words, w)
        if lead and len(L) <= ml and all(vis(x) <= w-1 for x in L): L = [' ' + x for x in L]
        elif lead: L = wrap(words, w)
    err = None
    if len(L) > ml: err = f'{len(L)} linhas (max {ml} de {w})'
    elif any(vis(x) > w for x in L): err = f'linha > {w}: {[x for x in L if vis(x) > w]}'
    return L, err

def enc(s):
    o = bytearray(); bold = False
    for ch in s:
        if ch == '«': bold = True; continue
        if ch == '»': bold = False; continue
        if bold and ch in BOLD: o.append(BOLD[ch]); continue
        if ch in SLOT: o.append(SLOT[ch]); continue
        q = next((a for a, z in SEQ if z == ch), None)
        if q: o += q; continue
        c = ord(ch)
        if c == 10 or 32 <= c < 127: o.append(c); continue
        raise ValueError(f'char {ch!r} em {s!r}')
    return bytes(o)
