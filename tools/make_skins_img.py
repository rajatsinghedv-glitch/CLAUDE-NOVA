"""skout/*.dff/.txd + nova/base/peds.ide -> dist/files/texdb/skins.img (skips bear_u, no texture)."""
import json,struct,os
rows=[r for r in json.load(open('skout/rows.json')) if r[2]!='bear_u']
files=[]
for sid,nn,model,fem in rows: files+=[nn+'.dff',nn+'.txd']
n=len(files); dirsec=(8+n*32+2047)//2048; ent=[]; off=dirsec; blobs=[]
for f in files:
    d=open('skout/'+f,'rb').read(); sec=(len(d)+2047)//2048; blobs.append(d+b'\0'*(sec*2048-len(d)))
    ent.append(struct.pack('<IHH',off,sec,0)+f.encode().ljust(24,b'\0')); off+=sec
os.makedirs('dist/files/texdb',exist_ok=True); os.makedirs('dist/files/data',exist_ok=True)
with open('dist/files/texdb/skins.img','wb') as o:
    h=b'VER2'+struct.pack('<I',n)+b''.join(ent); o.write(h+b'\0'*(dirsec*2048-len(h)))
    for b in blobs: o.write(b)
open('dist/files/data/peds.ide','wb').write(open('nova/base/peds.ide','rb').read())
print('skins.img', n//2, 'skins')
