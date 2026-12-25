import sys,os,zipfile,io
from PIL import Image,ImageDraw,ImageFont
plan=[l.rstrip('\n').split('\t') for l in open('cars_plan.tsv')]
z=zipfile.ZipFile(sys.argv[1]); names={os.path.basename(n).lower():n for n in z.namelist()}
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
W,H,C=300,170,6; per=48; os.makedirs('sheets',exist_ok=True); miss=[]
for si in range(0,len(plan),per):
    part=plan[si:si+per]; rows=(len(part)+C-1)//C
    sh=Image.new('RGB',(W*C,60+rows*(H+40)),(18,16,26)); d=ImageDraw.Draw(sh)
    d.text((16,14),f"NOVA - new cars preview {si//per+1}  (#{si+1}-{si+len(part)})",fill=(170,120,255),font=F(28))
    for k,(mid,img,nn,spd) in enumerate(part):
        x=(k%C)*W; y=60+(k//C)*(H+40)
        n=names.get(img.lower())
        if n:
            im=Image.open(io.BytesIO(z.read(n))).convert('RGB'); im.thumbnail((W-10,H-6)); sh.paste(im,(x+(W-im.width)//2,y+(H-im.height)//2))
        else: miss.append(img); d.text((x+90,y+70),"no image",fill=(120,120,120),font=F(16))
        d.text((x+8,y+H+2),f"{si+k+1}. {nn}",fill=(255,255,255),font=F(17)); d.text((x+8,y+H+21),f"{spd} km/h" if int(spd) else "",fill=(255,205,0),font=F(14))
    sh.save(f'sheets/sheet_{si//per+1}.jpg',quality=80)
print('missing',len(miss),miss[:10])
