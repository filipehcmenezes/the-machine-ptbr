# executado dentro do mkrom (usa buf, d, get, SLOT, free)
import bgs, unicodedata
_B = bgs.B
def _hdr(n): q = _B[n]; return q, buf[q], buf[q+1], buf[q+2]
def _ts(t): a = 0x14000+3*t; return a, buf[a]*0x4000+(buf[a+1] | buf[a+2] << 8)
def _tile(ts, v): return bytes(buf[ts+1+v*16:ts+17+v*16])
def G(n):
    q, t, w, h = _hdr(n); _, ts = _ts(t)
    g = [[0]*(w*8) for _ in range(h*8)]
    for y in range(h):
        for x in range(w):
            k = _tile(ts, buf[q+3+y*w+x])
            for yy in range(8):
                for xx in range(8):
                    g[y*8+yy][x*8+xx] = ((k[2*yy] >> 7-xx) & 1)+2*((k[2*yy+1] >> 7-xx) & 1)
    return g
def GP(items):
    global free
    items = list(items); t = buf[_B[items[0][0]]]; a, ts = _ts(t); cnt = buf[ts]
    users = [m for m in range(1, 252) if buf[_B[m]] == t]
    tiles = [_tile(ts, v) for v in range(cnt)]
    use = Counter(); mine = Counter(); new = []
    for m in users:
        qq = _B[m]
        for v in buf[qq+3:qq+3+buf[qq+1]*buf[qq+2]]: use[v] += 1
    for n, g in items:
        q, t2, w, h = _hdr(n); assert t2 == t
        for y in range(h):
            for x in range(w):
                k = bytearray()
                for yy in range(8):
                    r = g[y*8+yy][x*8:x*8+8]
                    k += bytes([sum((v & 1) << 7-i for i, v in enumerate(r)), sum((v >> 1) << 7-i for i, v in enumerate(r))])
                pos = q+3+y*w+x
                if bytes(k) != tiles[buf[pos]]: new.append((pos, bytes(k))); mine[buf[pos]] += 1
    fr = [v for v in sorted(mine) if mine[v] == use[v]]
    need = []
    for _, k in new:
        if (k not in tiles or all(v in fr for v, z in enumerate(tiles) if z == k)) and k not in need: need.append(k)
    base = list(tiles); idx = {}
    assert len(need) <= len(fr)+192-len(tiles), f'tileset {t} cheio: precisa {len(need)}, ha {len(fr)+192-len(tiles)}'
    for k in need:
        if fr: v = fr.pop(0); tiles[v] = k
        else: tiles.append(k); v = len(tiles)-1
        idx[k] = v
    for pos, k in new:
        buf[pos] = idx[k] if k in idx else tiles.index(k)
    blob = bytes([len(tiles)])+b''.join(tiles)
    if len(tiles) == cnt: buf[ts:ts+len(blob)] = blob
    else:
        if free//0x4000 != (free+len(blob)-1)//0x4000: free = (free//0x4000+1)*0x4000
        assert free+len(blob) <= 128*0x4000
        buf[free:free+len(blob)] = blob
        buf[a] = free//0x4000; buf[a+1] = free & 255; buf[a+2] = free % 0x4000 >> 8
        free += len(blob)
    return len(need)
def box(g, x0, y0, x1, y1, v):
    for y in range(y0, y1):
        for x in range(x0, x1): g[y][x] = v
def glyph(ch):
    m = get(buf, SLOT.get(ch, ord(ch) if ord(ch) < 128 else 32))
    return [[1 if m[y][x] in (0,) else 0 for x in range(8)] for y in range(8)]
def txt(g, x, y, s, c, sx=1, sy=1, pitch=8, c2=None, bold=False):
    for ch in s:
        m = glyph(ch)
        for yy in range(8):
            for xx in range(8):
                if m[yy][xx]:
                    for j in range(sy):
                        for i in range(sx+(1 if bold else 0)):
                            X = x+xx*sx+i; Y = y+yy*sy+j
                            if 0 <= X < len(g[0]): g[Y][X] = c
        x += pitch*sx
TINY = {'A':'.#.#.#####.##.#','C':'.###..#..#...##','E':'####..##.#..###','I':'#####','M':None,'N':None,'O':'.#.#.##.##.#.#.',
 'P':'##.#.###.#..#..','Q':'.#.#.##.####.##','S':'.###...#...###.','T':'###.#..#..#..#.','U':'#.##.##.##.####','R':'##.#.###.#.##.#','D':'##.#.##.##.###.',
 'L':'#..#..#..#..###'}
WIDE = {'M': ['#...#','##.##','#.#.#','#...#','#...#'], 'N': ['#..#','##.#','#.##','#..#','#..#'], 'I': ['#']*5}
def tiny(ch):
    if ch in WIDE: return WIDE[ch]
    s = TINY[ch]; return [s[i:i+3] for i in range(0, 15, 3)]
def tw(s): return sum(len(tiny(c)[0])+1 for c in s)-1
def tt(g, x, y, s, c):
    for ch in s:
        for j, r in enumerate(tiny(ch)):
            for i, v in enumerate(r):
                if v == '#': g[y+j][x+i] = c
        x += len(tiny(ch)[0])+1
def tc(g, x0, x1, y, s, c): tt(g, x0+(x1-x0-tw(s))//2, y, s, c)
def lit(g, y0):  # abas no rodape; devolve nada
    pass
done = []
def tabs(g, active, yo=0, dark=False):
    y = 133+yo
    for nm, (x0, x1), s in (('map', (40, 57) if active == 'map' else (40, 57), 'MAPA'),
                            ('items', (65, 87) if active == 'items' else (62, 88), 'ITENS'),
                            ('ach', (94, 147) if active == 'ach' else (96, 149), 'CONQUISTAS')):
        if nm == active:
            b = 2 if dark else 1
            box(g, x0, y, x1, y+7, b); tc(g, x0, x1, y+1, s, 0 if dark else 3)
        else:
            if active == 'map' and nm == 'items': x0, x1 = 62, 90
            box(g, x0, y, x1, y+5, 3); tc(g, x0, x1, y, s, 1)
def job(*pairs):
    its = []
    for n, f in zip(pairs[::2], pairs[1::2]):
        g = G(n); f(g); its.append((n, g))
    try: done.append((pairs[::2], GP(its)))
    except AssertionError as e: print('GFX falhou', pairs[::2], e)

def j79(g):
    box(g, 28, 44, 132, 66, 3); txt(g, 36, 47, 'PAUSADO', 0, 2, 2, 6.0.__int__())
    box(g, 8, 126, 48, 140, 3); box(g, 91, 126, 152, 140, 3)
    txt(g, 9, 128, 'Aperte', 1, pitch=6); txt(g, 91, 128, 'p/voltar', 1, pitch=7)
job(79, j79)
def j108(g):
    box(g, 30, 30, 130, 42, 3); txt(g, 40, 32, 'CONQUISTAS', 1); tabs(g, 'ach', 0, True)
    box(g, 140, 4, 157, 10, 3); tt(g, 141, 5, 'SAIR', 1)
job(108, j108)
def j107(g):
    for base in range(0, len(g)-143):
        pass
    for y in range(len(g)-45):
        # titulo: procura linha 'ACHIEVEMENTS' pelo conjunto de linhas com 1/0 em x 24..120
        pass
    for py in (0, 216, 432):
        box(g, 22, py+30, 122, py+42, 3); txt(g, 32, py+32, 'CONQUISTAS', 1)
        tabs(g, 'ach', py)
        box(g, 14, py+4, 30, py+10, 3); tt(g, 14, py+5, 'SAIR', 1)
job(107, j107)
def j109(g):
    box(g, 32, 31, 110, 41, 0); txt(g, 34, 32, 'ITENS', 3); tabs(g, 'items')
    box(g, 140, 4, 157, 10, 3); tt(g, 141, 5, 'SAIR', 1)
job(109, j109)
def j110(g):
    box(g, 50, 100, 130, 111, 3); txt(g, 51, 101, 'Objetivo', 1); box(g, 72, 115, 112, 124, 3); txt(g, 73, 115, 'Casa', 2); tabs(g, 'map')
    box(g, 140, 4, 157, 10, 3); tt(g, 141, 5, 'SAIR', 2)
job(110, j110)
def j123(g):
    box(g, 48, 24, 156, 64, 0); box(g, 8, 72, 156, 120, 0)
    for y, s in ((24, 'Nome:Yoki'), (32, 'Idade:68'), (40, 'Cargo:chefe'), (48, 'do LAB'), (56, 'M-03')): txt(g, 48, y, s, 2)
    for y, s, c in ((72, 'oStatus:morto', 2), (80, 'oFoi militante', 1), (88, ' na faculdade', 1), (96, 'oSem elo com o', 1), (104, ' crime', 1)): txt(g, 8, y, s, c)
def j121(g):
    box(g, 4, 1, 93, 22, 3); txt(g, 8, 3, 'QUEM É O', 0, 1, 2, 10, bold=True)
    box(g, 105, 7, 128, 16, 1); txt(g, 103, 7, 'RATO', 3, 1, 1, 6, bold=False)
job(123, j123, 121, j121)
def j63(g):
    cell = {' ': [[3]*8 for _ in range(8)]}
    for y, x, t in ((144,1,'ART & GAME DESIGN'),(152,2,'Ben Jelter'),(184,1,'MUSIC'),(192,2,'Lunchz'),(224,1,'SCENARIO & DIALOG'),(264,1,'TESTING'),
                    (272,2,'Dana Jelter'),(280,2,'Frank Lin'),(288,2,'Tom Lockwood'),(304,2,'Scott Crossley'),(328,2,'Mario Pata'),(504,6,'Made with'),(584,1,'Published by'),(712,5,'Thanks for'),(720,6,'playing!')):
        for i, ch in enumerate(t):
            cell.setdefault(ch, [r[(x+i)*8:(x+i)*8+8] for r in g[y:y+8]])
    for y, x, t, w in ((144,1,'ARTE E DESIGN',17),(184,1,'MÚSICA',6),(224,1,'ROTEIRO E TEXTO',17),(264,1,'TESTES',7),(504,6,'Feito com',9),(584,1,'Publicado por',13),(712,5,'Obrigado',11),(720,5,'por jogar!',10)):
        for i, ch in enumerate(t.ljust(w)):
            c = cell.get(ch)
            if c is None: c = [[0 if v else 3 for v in r] for r in glyph(ch)]
            for j in range(8): g[y+j][(x+i)*8:(x+i)*8+8] = c[j]
job(63, j63)
def opt(g, full):
    box(g, 2, 1, 70, 11, 3); txt(g, 2, 2, 'OPÇÕES', 1)
    box(g, 140, 4, 157, 10, 3); tt(g, 141, 5, 'SAIR', 1)
    rows = ((25, 'DICAS'), (49, 'CONQUISTAS'), (73, 'AUTO-SAVE')) if full else ((49, 'CONQUISTAS'),)
    for y, s in rows:
        src = y+4  # linha lisa do trilho
        for yy in range(y, y+15):
            c = g[yy][79]
            for x in range(1, 79): g[yy][x] = c
        txt(g, 1, y-1, s, 0, 1, 2, 7 if len(s) > 9 else 8, bold=True)
    box(g, 38, 112, 144, 120, 2); txt(g, 40, 112, 'SALVAR OPÇÕES', 0)
job(207, lambda g: opt(g, True), 206, lambda g: opt(g, False))
def chap(g, n, sub, y=39, ysub=64):
    box(g, 14, y, 154, y+19, 3); box(g, 8, ysub, 158, ysub+11, 3)
    s = 'Capítulo '+str(n); txt(g, 20, y+1, s, 0, 2, 2, 6)
    X = (160-len(sub)*8)//2; art, rest = sub.split(' ', 1)
    txt(g, X, ysub+1, art, 0); txt(g, X+8*len(art)+8, ysub+1, rest, 1)
job(163, lambda g: chap(g, 1, 'A Recessão'))
job(165, lambda g: chap(g, 3, 'O Conflito'))
job(166, lambda g: chap(g, 4, 'A Purificação'))
job(164, lambda g: chap(g, 2, 'A Eleição'), 167, lambda g: chap(g, 5, 'A Decadência Final', 31, 56))
def j142(g):
    for x0, s in ((25, 'DEMOCRACIA'), (89, 'DITADURA')):
        box(g, x0, 85, x0+46, 95, 2); tc(g, x0, x0+46, 88, s, 0)
job(142, j142)
def j221(g):
    box(g, 90, 39, 119, 57, 0)
    txt(g, 89, 40, 'SIM', 2, 1, 2, 9, bold=True)
job(221, j221)
def j41(g):
    # reaproveita letras: NEW ITEM -> NOVO ITEM nao cabe; "ITEM NOVO" em fonte 2x
    box(g, 0, 6, 160, 28, 3); txt(g, 2, 9, 'ITEM NOVO', 0, 2, 2, 8) if False else txt(g, 14, 9, 'ITEM NOVO', 0, 2, 2, 7)
job(41, j41)
def j80(g):
    box(g, 20, 6, 140, 28, 3); txt(g, 30, 9, 'SALÁRIO!', 0, 2, 2, 6)
job(80, j80)
print('gfx', done)
# sprite "YOU" do mapa -> "EU"
_b = 0x143fad
_rows = ['.##############.', '####111#1#1#####', '####11##1#1#####', '####111#111#####', '.##############.']
for _j, _r in enumerate(_rows):
    for _side, _t in ((0, 1), (8, 3)):
        _lo = _hi = 0
        for _x in range(8):
            _v = {'.': 0, '1': 1, '#': 3}[_r[_side+_x]]
            _lo |= (_v & 1) << 7-_x; _hi |= (_v >> 1) << 7-_x
        buf[_b+_t*16+2*(3+_j)] = _lo; buf[_b+_t*16+2*(3+_j)+1] = _hi
