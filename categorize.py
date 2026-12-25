import json,re,zlib,sys
from collections import Counter
M=json.load(open('meta_v3.json'))['cars']
their={}
for l in open(sys.argv[1],encoding='latin-1'):
    p=[x.strip() for x in l.split('#')[0].split(',')]
    if len(p)>=6 and p[0].isdigit(): their[int(p[0])]=p
CATS=[('hyper',r'koenig|konseg|chiron|bugchi|veyron|evija|czinger|sesto|mclarenf1|fxx|sc20|batur|tuatara|aventmnsr|revue|zagato|mazzanti|fenomeno|lterzo|lautent|spedtail|spartcus|xtsl2|pb18|henvenom|henven|asterion|ferapuro|steratto|saleens7|catison|bp94|arstrad|testaros|ferraria|feragto|feraroma|astonv12|carreragt|fordgt|frdgt|gt2rs|720man|amggtm|r8evo|llfa',(3500000,9000000),411),
('lux',r'mayb|bent|bntl|flyspur|arnage|aurus|7alpina|bmwe38|w212|msl65|sl63amg|bmw850|cadxlr|zeekr|lixiang|i5g60|taycan|missionr|citroengt|audietron',(1500000,4000000),409),
('suv',r'g63|g500|g70|x5m|x6m|pcayn|urus|escmn|tahoe|silverad|f150|f15023|hum|gle63|rsq8|dbx|cullinan|merc6x6|fj50|sherp|lc200|t800|t500|landrover|velar|crvteray|macan|gv70|ixdrive|bronco|rivian|tupoivan|machehunt|specmnsr',(600000,2500000),579),
('ru',r'vaz|lada|niva|nexia|lanos|pego|uaz|gaz|volga|zaz|bolide|cresta|bmw2002|2002t|impla|pont|accob|kiadeliv|minibug|fdozer|fcomb|malibu|altz|e92|bmw3e90|mazda6|m5e34',(40000,180000),405)]
def cat(dff):
    for n,rx,rng,b in CATS:
        if re.search(rx,dff,re.I): return n,rng,b
    return 'sport',(500000,2200000),451
plan=[l.rstrip('\n').split('\t') for l in open('full_plan.tsv') if l.strip()]
by_oid={int(r[0]):i for i,r in enumerate(plan)}
prices={}; cc=Counter()
for m in M[239:]:
    p=their[m['orig']]; dff=p[1].lower(); typ=p[3].lower()
    if typ=='bike': c,rng,b=('bike',(60000,250000),522 if re.search(r'h2r|1000|ninja|duc|bs1000|batish',dff) else 463)
    elif typ=='quad': c,rng,b=('quad',(40000,80000),471)
    elif typ=='heli': c,rng,b=('heli',(5000000,5000000),m['base'])
    else: c,rng,b=cat(dff)
    cc[c]+=1
    h=zlib.crc32(dff.encode())%1000/1000.0
    prices[m['id']]=(int(round(rng[0]+(rng[1]-rng[0])*h,-3)),b,c,dff)
    row=plan[by_oid[m['orig']]]
    while len(row)<6: row.append('')
    row[4]=str(b)
open('full_plan_v4.tsv','w').write('\n'.join('\t'.join(r) for r in plan)+'\n')
json.dump(prices,open('extra_prices.json','w'),indent=0)
print(cc)
for k in list(prices)[::15]: print(k,prices[k])
