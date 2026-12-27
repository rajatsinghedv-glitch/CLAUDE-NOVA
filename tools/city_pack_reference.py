import struct, zlib, os, numpy as np
from PIL import Image
OUT='/home/claude/nc/out'; TEX='/home/claude/pd/tex'; D='/home/claude/nc/pack/files'
os.makedirs(D+'/texdb/nova', exist_ok=True); os.makedirs(D+'/SAMP', exist_ok=True)
names=open(OUT+'/texnames.txt').read().split('\n')
for n in open('/home/claude/nc2/out/tex.txt').read().split('\n')+open('/home/claude/nc3/out/tex.txt').read().split('\n')+open('/home/claude/nc3/outa/tex.txt').read().split('\n')+['nvx_ad_newyear']:
    if n and n not in names: names.append(n)
lines=['cat=0 name=Default onfoot=5 slow=5 fast=5 defaultformat=2 defaultstream=0']; dat=b''; tmb=b''
for n in names:
    im=Image.open(f'{TEX}/{n}.png').convert('RGBA'); w,h=im.size
    lim=1024 if 'ad_' in n else (512 if 'sign' in n else 256)
    while w>lim: w//=2
    while h>lim: h//=2
    im=im.resize((w,h),Image.LANCZOS); px=np.asarray(im,np.uint8).tobytes(); hs=zlib.crc32(n.encode())&0xffff
    dat+=struct.pack('<HHHHI',hs,0x1401,w,h,4+len(px))+b'\0'*4+px
    tw,th=max(1,min(8,w*8//max(w,h))),max(1,min(8,h*8//max(w,h))); tp=np.asarray(im.resize((tw,th),Image.BOX),np.uint8).tobytes()
    tmb+=struct.pack('<HHHHI',hs,0x1401,tw,th,4+len(tp))+b'\0'*4+tp
    lines.append(f'"{n}" width={w} height={h} img={zlib.crc32(px):08x} mipmode=0')
open(D+'/texdb/nova/nova.txt','wb').write(('\r\n'.join(lines)+'\r\n').encode())
open(D+'/texdb/nova/nova.dxt.dat','wb').write(dat); open(D+'/texdb/nova/nova.dxt.tmb','wb').write(tmb)
# IMG v2
files=[(f[:-4]+'.dff',open(f'{d}/{f}','rb').read()) for d in (OUT,'/home/claude/nc2/out','/home/claude/nc3/out','/home/claude/nc3/outa') for f in sorted(os.listdir(d)) if f.endswith('.dff')]
n=len(files); dirsec=(8+n*32+2047)//2048; off=dirsec; hdr=b'VER2'+struct.pack('<I',n); body=b''
for name,data in files:
    sec=(len(data)+2047)//2048; hdr+=struct.pack('<IHH',off,sec,0)+name.encode().ljust(24,b'\0'); body+=data.ljust(sec*2048,b'\0'); off+=sec
open(D+'/texdb/nova.img','wb').write(hdr.ljust(dirsec*2048,b'\0')+body)
# IDE: user's current ENDLESS_OBJECTS.IDE + new lines before 'end'
src=open('/home/claude/rel/final/files/SAMP/ENDLESS_OBJECTS.IDE','rb').read().decode('latin1').replace('\r\n','\n').rstrip('\n').split('\n')
assert src[-1].strip()=='end'
new=[l for l in (open(OUT+'/nova_ide.txt').read().strip().split('\n')+open('/home/claude/nc2/out/ide.txt').read().strip().split('\n')+open('/home/claude/nc3/out/ide.txt').read().strip().split('\n')+open('/home/claude/nc3/outa/ide.txt').read().strip().split('\n')) if l.split(',')[1].strip() not in '\n'.join(src)]
out=src[:-1]+new+['end']
open(D+'/SAMP/ENDLESS_OBJECTS.IDE','wb').write(('\r\n'.join(out)+'\r\n').encode('latin1'))
print('textures',len(names),'dat %.1f MB'%(len(dat)/1e6),'img',n,'files; ide +',len(new))
