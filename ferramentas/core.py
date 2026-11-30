import json,re
from collections import Counter,defaultdict
import os,hashlib,sys
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
ROM=os.environ.get('ROM') or os.path.join(ROOT,'rom','original.gbc')
if not os.path.exists(ROM): sys.exit('ROM original nao encontrada: coloque a sua em rom/original.gbc')
d=open(ROM,'rb').read()
if hashlib.sha1(d).hexdigest()!='cd9a27077ba7ed49d2f2878577cb6ff005d6f785': sys.exit('ROM diferente da esperada (veja o SHA-1 no README)')
st=[]
for b in range(29,48):
    p=0x77760 if b==29 else b*0x4000
    e=0xbe9c1 if b==47 else (b+1)*0x4000
    while p<e and d[p]!=255:
        z=d.index(0,p); st.append((p,d[p:z])); p=z+1
T=dict(st)
M={bytes([p//0x4000,p%0x4000>>8,p&255]):p for p,_ in st}
refs=defaultdict(list) # p -> [(pos,kind,avatar)]
amb=set()
for i in range(0x10000,0x77760):
    p=M.get(d[i:i+3])
    if p is None: continue
    s=T[p]
    if d[i-1]==0x5b and s[0]<=4: refs[p].append((i,'av',d[i+3]))
    elif d[i-1]==1 and s[0]<=4: refs[p].append((i,'txt',None))
    elif d[i-3]==0x27 and s[0]==2: refs[p].append((i,'choice',None))
    elif d[i-3]==0x5c: refs[p].append((i,'menu',None))
    else: amb.add(p)
def nextok(i,k):
    j=i+(4 if k=='av' else 3)
    return d[j]==0x50 or (d[j] in(1,0x5b) and bytes(d[j+1:j+4]) in M)
def _x():pass
def prevok(i):
    if d[i-3]==0x50: return True
    return (d[i-5]==1 and bytes(d[i-4:i-1]) in M) or (d[i-6]==0x5b and bytes(d[i-5:i-2]) in M)
for p in list(refs):
    if p%0x4000<3:
        refs[p]=[r for r in refs[p] if r[1] in('choice','menu') or prevok(r[0])]
    if not refs[p]: del refs[p]
FALSE=set()
for p in list(refs):
    v=refs[p]
    g=[r for r in v if r[1] in('choice','menu') or prevok(r[0]) or nextok(r[0],r[1])]
    if g and len(g)<len(v): FALSE|={(r[0],p) for r in v if r not in g}; refs[p]=g
for p in refs:
    refs[p]=[(i,'choice',None) if k in('av','txt') and d[i-3]==0x27 and T[p][0]==2 and not prevok(i) and not nextok(i,k) else (i,k,a) for i,k,a in refs[p]]
ev=sorted((i,k,a,p) for p,v in refs.items() for i,k,a in v)
first={}
for i,k,a,p in ev: first.setdefault(p,(i,k,a))
kinds=defaultdict(set)
for i,k,a,p in ev:kinds[p].add(k)
order=sorted(first,key=lambda p:first[p][0])
IDS={p:'%05X'%p for p in order}
INV={}
for _i,_c in enumerate('ABCDEFGHIJ'): INV[0xB6+_i]=_c
for _i,_c in enumerate('KLMNOPQRST'): INV[0xC6+_i]=_c
for _i,_c in enumerate('UVWXYZ'): INV[0xD6+_i]=_c
for _i,_c in enumerate('0123456789'): INV[0xF6+_i]=_c
INV[0xEF]='!'
SEQ=[(bytes.fromhex(h),c) for h,c in (('c0c1c2','①'),('c3c4c5','②'),('d0','⑤'),('d1','⑥'),('d2','⑦'),('d3','⑧'),('9b9c9d9e9f','⑨'),('9a','█'),('81','⑩'))]
def body(p):
    s=T[p][1:]; o='';bold=False;i=0
    while i<len(s):
        for q,ch in SEQ:
            if s.startswith(q,i): break
        else: q=None
        c=s[i]
        if q is not None or c<128:
            if bold: o+='»';bold=False
            o+=ch if q else chr(c); i+=len(q) if q else 1
        else:
            if not bold: o+='«';bold=True
            o+=INV[c]; i+=1
    if bold:o+='»'
    return o.replace('» «',' ')
def limits(p):
    """(kind,width,maxlines)"""
    K=kinds[p]
    if K&{'choice','menu'}:
        n=T[p][0]
        if 'menu' in K:
            lay=[d[i+3] for i,k,a,q in ev if q==p and k=='menu']
            m=max(map(len,body(p).split('\n')))
            return 'menu',(max(m,14) if lay and all(x==0 for x in lay) and n<=4 else max(m,7) if lay and all(x==0 for x in lay) else max(m,6)),n
        return 'choice',17,2
    return ('av',16,3) if 'av' in K else ('txt',18,3)
