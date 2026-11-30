import sys
from build import *
sys.stdout.reconfigure(encoding='utf8')
out=sys.argv[1]
tr=load(); buf=bytearray(d); fonts(buf)
L={}; bad=[]
for p in order:
    if p not in tr: L[p]=body(p).split('\n'); continue
    l,e=layout(p,tr[p][0])
    if e: bad.append((IDS[p],e)); l=body(p).split('\n')
    L[p]=l
# blocos: mesma altura nas caixas encadeadas
runs=[];cur=[];end=None
for i,k,a,p in ev:
    if k in('choice','menu'): cur=[];end=None;continue
    if end is None or i-end>7: cur=[];runs.append(cur)
    cur.append(p); end=i+(4 if k=='av' else 3)
for _ in range(6):
    ch=False
    for r in runs:
        m=max(len(L[p]) for p in r)
        if m>3: continue
        for p in r:
            o=T[p][0]
            if len(L[p])<max(m,min(o,3)): L[p]=L[p]+[' ']*(max(m,min(o,3))-len(L[p])); ch=True
    if not ch: break
free=115*0x4000; moved=0; inplace=0
for p in order:
    n=len(L[p]); assert 1<=n<=8
    b=bytes([max(n,2) if kinds[p]<={'av','txt'} else T[p][0]])
    if kinds[p]<={'av','txt'} and n<2: L[p]=L[p]+[' '] if T[p][0]==2 else L[p]
    b=bytes([max(len(L[p]),2)])+enc('\n'.join(L[p]))+b'\0'
    old=len(T[p])+1
    if b[:-1]==T[p]: continue
    if len(b)<=old:
        buf[p:p+len(b)]=b; inplace+=1     # o resto vira lixo inofensivo apos o \0
    else:
        if free//0x4000!=(free+len(b)-1)//0x4000: free=(free//0x4000+1)*0x4000
        assert free+len(b)<=128*0x4000
        q=free; buf[q:q+len(b)]=b; free+=len(b); moved+=1
        for i,k,a in refs[p]:
            assert bytes(buf[i:i+3])==bytes([p//0x4000,p%0x4000>>8,p&255])
            buf[i:i+3]=bytes([q//0x4000,q%0x4000>>8,q&255])
exec(open(HERE+'/gfx.py',encoding='utf8').read()) if glob.glob(HERE+'/gfx.py') else None
buf[0x14e:0x150]=b'\0\0'; s=sum(buf)&0xffff; buf[0x14e]=s>>8; buf[0x14f]=s&255
open(out,'wb').write(buf)
print('no lugar',inplace,'movidas',moved,'livre ate',hex(free),'sobra',128*0x4000-free,'erros',len(bad),bad[:10])
