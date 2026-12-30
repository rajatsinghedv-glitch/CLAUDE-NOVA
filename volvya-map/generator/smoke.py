import sys,time,collections
from vm import textures as t, catalog as c, props
s=time.time();tot=[0,0,0];bad=[]
for n in c.A:
    try:
        r=[c.make(n,d) for d in (0,1,2)]; k=[x.count() for x in r]; lo,hi=r[1].bounds()
        for i in range(3): tot[i]+=k[i]
        v=max(len(x.arrays()[0]) for x in r) if k[2]>25000 else 0
        print(f"{n:11s} {k[0]:5d} {k[1]:6d} {k[2]:7d} {hi[0]-lo[0]:6.1f} {hi[1]-lo[1]:6.1f} {hi[2]:6.1f} {'BIG' if v>65000 else ''}")
    except Exception as e: import traceback; bad.append(n); print("FAIL",n,repr(e)); traceback.print_exc(limit=-2)
print(len(c.A),tot,time.time()-s,bad, collections.Counter(a['cat'] for a in c.A.values()))
