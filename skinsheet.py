import sys,os,zipfile,io,re
from PIL import Image,ImageDraw,ImageFont
ide,zp=sys.argv[1],sys.argv[2]
sk=[];f=0
for l in open(ide,encoding='latin-1'):
    t=l.strip()
    if t.lower().startswith('peds'): f=1; continue
    if t.lower()=='end': f=0
    if f and re.match(r'^\d',t):
        a=[x.strip() for x in t.split(',')]
        if int(a[0])>311: sk.append((int(a[0]),a[1]))
z=zipfile.ZipFile(zp); nl=z.namelist()
print('zip entries',len(nl)); print('\n'.join(nl[:15]))
by={}
for n in nl:
    s=os.path.splitext(os.path.basename(n))[0].lower()
    if s: by.setdefault(s,n)
sk.sort(key=lambda x:x[1].lower())
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
W,H,C,per=200,260,10,60; os.makedirs('sheets',exist_ok=True); miss=0
open('sheets/list.txt','w').write('\n'.join(f'{i+1}\t{m}\t{n}' for i,(m,n) in enumerate(sk)))
for si in range(0,len(sk),per):
    part=sk[si:si+per]; rows=(len(part)+C-1)//C
    sh=Image.new('RGB',(W*C,56+rows*(H+30)),(18,16,26)); d=ImageDraw.Draw(sh)
    d.text((14,12),f"PRIVATE skins A-Z  sheet {si//per+1}  (#{si+1}-{si+len(part)} of {len(sk)})",fill=(170,120,255),font=F(26))
    for k,(mid,nm) in enumerate(part):
        x=(k%C)*W; y=56+(k//C)*(H+30)
        n=by.get(nm.lower()) or by.get(str(mid))
        if n:
            try:
                im=Image.open(io.BytesIO(z.read(n))).convert('RGB'); im.thumbnail((W-8,H-6)); sh.paste(im,(x+(W-im.width)//2,y+(H-im.height)//2))
            except Exception: n=None
        if not n: miss+=1; d.text((x+50,y+110),"no image",fill=(120,120,120),font=F(15))
        d.text((x+6,y+H+4),f"{si+k+1}. {nm}"[:20],fill=(255,255,255),font=F(15))
    sh.save(f'sheets/skins_{si//per+1}.jpg',quality=78)
print('skins',len(sk),'missing',miss)
