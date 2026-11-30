from core import d
def e(a): return d[a]*0x4000+(d[a+1]|d[a+2]<<8)
def ok(a):
    q=e(a)
    if d[a]<0x2f or d[a]>0x72 or q+3>=len(d): return False
    t,w,h=d[q:q+3]; return 14<=w<=255 and 10<=h<=255 and w*h<=0x4000
i=0x1424f
while ok(i-3): i-=3
j=0x1424f
while ok(j+3): j+=3
B=[e(a) for a in range(i,j+1,3)]
