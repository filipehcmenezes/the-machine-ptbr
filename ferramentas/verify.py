import sys
from build import *
nb=open(sys.argv[1],'rb').read()
tr=load(); bad=0
for p in order:
    L,e=layout(p,tr[p][0]); want=' '.join(enc('\n'.join(L)).decode('latin1').split())
    for i,k,a in refs[p]:
        q=nb[i]*0x4000+nb[i+1]*256+nb[i+2]
        z=nb.index(0,q); s=nb[q:z]
        got=' '.join(s[1:].decode('latin1').split())
        if got!=want or s[0]!=max(2,s[1:].count(b'\n')+1): bad+=1; print(IDS[p],hex(i),s[:60],want[:60]) if bad<10 else 0
print('refs verificadas',sum(map(len,refs.values())),'ruins',bad,'sha ok', (sum(nb)-nb[0x14e]-nb[0x14f])&0xffff==nb[0x14e]*256+nb[0x14f])
# nada alterado fora das areas esperadas
ch=[i for i in range(len(d)) if d[i]!=nb[i]]
from collections import Counter
print(sorted(Counter(i//0x4000 for i in ch).items()))
