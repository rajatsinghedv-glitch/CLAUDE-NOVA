"""Downloads CC0 pure-sky HDRIs (Poly Haven) and tonemaps them to 2048x1024 sky images for the Nova skybox."""
import json, urllib.request, os, numpy as np, cv2
UA={'User-Agent':'NovaMobile-sky-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
os.makedirs('psky',exist_ok=True)
allh=json.loads(get('https://api.polyhaven.com/assets?t=hdris'))
open('psky/_all_puresky.txt','w').write('\n'.join(sorted(a for a in allh if 'puresky' in a)))
def pick(words, must=('puresky','pure_sky','pure sky')):
    c=[a for a,v in allh.items() if any(w in a.lower() for w in words)]
    p=[a for a in c if any(m in a.lower() or m in ' '.join(allh[a].get('categories',[])).lower() for m in must)] or c
    return sorted(p,key=lambda a:-allh[a].get('download_count',0))
slots={'day':(['kloofendal_48d_partly_cloudy','kloofendal_43d_clear','partly_cloudy','clear_sky','sunflowers'],1.0),
       'dawn':(['golden_gate_hills','sunrise','dawn'],1.0),
       'eve':(['sunset','evening','dusk'],1.0),
       'night':(['moonless_golf','night','starry'],0.25)}
done={}
for slot,(words,exp) in slots.items():
    for a in pick(words)[:6]:
        if a in done.values(): continue
        try:
            f=json.loads(get(f'https://api.polyhaven.com/files/{a}'))
            u=f['hdri']['4k']['hdr']['url']; open('/tmp/x.hdr','wb').write(get(u))
            h=cv2.imread('/tmp/x.hdr',cv2.IMREAD_UNCHANGED)[:,:,::-1].astype(np.float32)
            h=cv2.resize(h,(2048,1024),interpolation=cv2.INTER_AREA)
            lum=np.percentile(h.mean(-1),50); h=h*(0.18/max(lum,1e-4))*exp*2.2
            a2,b,c,d,e=2.51,0.03,2.43,0.59,0.14; t=np.clip((h*(a2*h+b))/(h*(c*h+d)+e),0,1)**(1/2.2)
            cv2.imwrite(f'psky/{slot}.png',(t[:,:,::-1]*255).astype(np.uint8)); done[slot]=a; print('ok',slot,a,flush=True); break
        except Exception as ex: print('skip',a,ex,flush=True)
json.dump(done,open('psky/_list.json','w'),indent=1)
sh=np.concatenate([cv2.resize(cv2.imread(f'psky/{s}.png'),(1024,512)) for s in done],0); cv2.imwrite('psky/_sheet.jpg',sh)
