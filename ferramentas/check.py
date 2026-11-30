import sys
sys.stdout.reconfigure(encoding='utf8')
from build import *
tr = load()
ids = order
miss = [p for p in ids if p not in tr]; n = 0
for p in ids:
    if p in tr:
        L, e = layout(p, tr[p][0])
        if not e:
            try: enc('\n'.join(L))
            except ValueError as x: e = str(x)
        v1 = Counter(VAR.findall(body(p))); v2 = Counter(VAR.findall(tr[p][0]))
        if not e and v1 != v2: e = f'variaveis {dict(v1)} != {dict(v2)}'
        if e: n += 1; print(IDS[p], e, '::', tr[p][0])
print('faltando', len(miss), [IDS[p] for p in miss][:60])
print('erros', n, 'de', len(ids))
extra = [hex(q) for q in tr if q not in first]
if extra: print('ids desconhecidos', extra[:20])
