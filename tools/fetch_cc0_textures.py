"""Downloads CC0 photo textures (Poly Haven) for Nova map retexture: diffuse 1k jpg + a contact sheet."""
import json, urllib.request, os
from PIL import Image, ImageDraw
UA={'User-Agent':'NovaMobile-texture-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
import sys
want={'asphalt':['asphalt','road'],'grass':['grass'],'paving':['paving','pavement','tiles','brick'],'concrete':['concrete'],'ground':['ground','dirt','gravel']}
if len(sys.argv)>1 and sys.argv[1]=='interior':
    want={'woodfloor':['wood_floor','parquet','floor_wood','wood_planks','laminate'],'carpet':['carpet'],'fabric':['fabric','leather','velvet'],'plaster':['plaster','painted'],'tile':['floor_tiles','tiles','marble'],'metal':['metal','steel','aluminium'],'wood':['wood_table','veneer','wood']}
os.makedirs('ptex',exist_ok=True)
allt=json.loads(get('https://api.polyhaven.com/assets?t=textures'))
picked=[]
for key,words in want.items():
    c=[a for a,v in allt.items() if any(w in a.lower() or w in ' '.join(v.get('categories',[])+v.get('tags',[])).lower() for w in words)]
    c=sorted(c,key=lambda a:-allt[a].get('download_count',0))[:6]
    for a in c:
        try:
            f=json.loads(get(f'https://api.polyhaven.com/files/{a}'))
            u=f['Diffuse']['1k']['jpg']['url']
            open(f'ptex/{key}__{a}.jpg','wb').write(get(u)); picked.append((key,a)); print('ok',key,a,flush=True)
        except Exception as e: print('skip',a,e)
W=256; cols=6; rows=(len(picked)+cols-1)//cols
sh=Image.new('RGB',(cols*W,rows*(W+24)),(18,18,24)); d=ImageDraw.Draw(sh)
for i,(k,a) in enumerate(picked):
    im=Image.open(f'ptex/{k}__{a}.jpg').convert('RGB').resize((W,W)); x=(i%cols)*W; y=(i//cols)*(W+24)
    sh.paste(im,(x,y)); d.text((x+4,y+W+4),f'{i+1}. {k}: {a}'[:40],fill=(255,255,255))
sh.save('ptex/_sheet.jpg',quality=85)
json.dump(picked,open('ptex/_list.json','w'))
