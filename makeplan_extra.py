"""full_plan.tsv = combined_plan.tsv (first 239 cars, same order/IDs) + every other usable car of the archive."""
import sys, re, random
SRC = sys.argv[1]
base = [l.rstrip('\n') for l in open('combined_plan.tsv') if l.strip()]
used_ids = {int(l.split('\t')[0]) for l in base}
used_names = {l.split('\t')[2] for l in base}
their = {}
for l in open(f'{SRC}/cache/files/DATA/vehicles.ide', encoding='latin-1'):
    p = [x.strip() for x in l.split('#')[0].split(',')]
    if len(p) >= 6 and p[0].isdigit(): their[int(p[0])] = p
used_dff = {their[i][1].lower() for i in used_ids if i in their}
hand = {}
for l in open(f'{SRC}/cache/files/DATA/handling.cfg', encoding='latin-1'):
    t = l.split()
    if len(t) > 13 and re.match(r'^[A-Za-z0-9_]+$', t[0]) and not l.startswith(('!', '$', '%', '^', ';', '#')):
        try: hand[t[0].upper()] = int(float(t[12]))
        except ValueError: pass
A = ["Astra","Blaze","Corsa","Drift","Ember","Falcon","Glide","Halo","Ion","Jet","Krono","Lynx","Mirage","Nimbus","Orbit","Pulse","Quantum","Raptor","Strix","Titan","Ultra","Vortex","Wraith","Xeno","Zenith","Aero","Bolt","Comet","Dusk","Echo","Flux","Ghost","Hawk","Iris","Jade","Karma","Luna","Monarch","Onyx","Prism","Rogue","Sable","Tempest","Umbra","Vega","Wolf","Zephyr","Apex","Bison","Cobra","Delta","Fury","Gale","Hyper","Inferno","Kestrel","Lancer","Nomad","Omega","Phantom","Rally","Saber","Talon","Viper","Warden"]
B = ["GT","RS","S","X","Sport","Turbo","Coupe","4x4","LX","Classic","R","V8","Line","One","Prime","Max","Pro","Cross","Elite","Edge","Evo","GTS","Spyder","Street","Track"]
random.seed(11); out = list(base); seen = set(used_dff); n = 0
SKIP = re.compile(r'balon|trailer|bagbox|tug|train|tram|freight|plane', re.I)
for i in sorted(their):
    p = their[i]
    if i in used_ids or i < 612: continue
    typ = p[3].lower(); dff = p[1].lower()
    if typ not in ('car', 'bike', 'quad', 'mtruck', 'heli') or SKIP.search(dff) or dff in seen: continue
    seen.add(dff)
    while True:
        nm = f"Nova {random.choice(A)} {random.choice(B)}"
        if nm not in used_names: used_names.add(nm); break
    spd = hand.get(p[4].upper(), 0)
    out.append(f"{i}\t\t{nm}\t{spd}\t\t"); n += 1
open('full_plan.tsv', 'w').write('\n'.join(out) + '\n')
print('extra cars', n, 'total', len(out))
