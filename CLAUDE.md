# CLAUDE-NOVA - kaam karne ke rules (Nova Mobile RP)

Owner: Daksh (Hinglish mein jawab do, chhota aur seedha). Game: Nova Mobile, SA-MP/CRMP mobile RP, server 188.127.241.74:3150, gamemode fmrp.

## Kaam kaise milta hai
- Owner files `inbox/` folder mein daalta hai (ya release asset) aur issue/comment mein `@claude` likh ke batata hai kya karna hai.
- Owner DOWNLOAD LINK bhi de sakta hai: `curl -L --fail --retry 3 -A "Mozilla/5.0" -o file "<link>"` se khud download karo (resume ke liye `-C -`).
  Google Drive: `https://drive.google.com/uc?export=download&id=<ID>` (bade file pe `&confirm=t`), Dropbox: link ke end mein `dl=1`, MediaFire: page se direct link nikaalo.
  Download ke baad `file` se check karo ki HTML page to nahi aaya (link expire/galat). Zip/rar/7z ko `7z x` se kholo. Downloaded files ko commit mat karo, `work/` mein rakho.
  Kisi aur ke game ki file ho to owner se poochho ki use karne ki permission hai.
- Kaam khatam hone pe: output zip ko GitHub release mein daalo (`gh release create auto-<issue>-<n> dist/* --notes ...`), aur issue pe chhota comment: kya bana, kaise daalna hai, kya test karna hai.
- Kuch naya game mein daalne se pehle PREVIEW image banao (jpg) aur release mein daalo. Owner "ok/add kr" bole tab final.

## Kabhi nahi
- Secrets (MySQL password, tokens, keys) kabhi print/commit mat karo. `nova/gamemode/fmrp.pwn` mein password `__MYSQL_PASS__` hi rehna chahiye; build script secret se bharta hai.
- Purane skins/cars/objects ki ID replace mat karo. Hamesha nayi free ID.
- Doosre commercial games (Grand Mobile, Black Russia, Live Russia, Rockstar/reVC code) ke assets ya code copy mat karo. PRIVATE (owner ke dost ka game, `private-studio-src` release) ke assets allowed hain.
- Play Store ke liye: asli logon, brands, copyright characters (Batman, Marvel, Ninja Turtles, Mortal Kombat, celebrities) wale skins/logo mat daalo, list bana ke owner ko batao.
- Release `the-builder` repo ka V.2 kabhi mat chhuna.

## Gamemode
- Source: `nova/gamemode/fmrp.pwn` + `nova/gamemode/inc2/`. Build: `bash nova/build_amx.sh` -> `dist/fmrp.amx` (24-26 warnings normal, 0 errors zaroori).
- Badlav se pehle backup: `cp nova/gamemode/fmrp.pwn dist/fmrp_before_<kaam>.pwn` (commit mat karna).
- Change ke baad source commit karo taaki agla kaam latest pe ho.

## ID ranges (taken - inse bacho)
- Skins: 0-311 SA, 13200-13246 es_ skins, 13300-13314 faction uniforms, 13320-13504 PRIVATE skins (13329 khaali). Agli free skin ID: 13505 (13699 tak free).
- Cars: 3300-3824 custom (3382-3596 shop, 3597-3621 faction). 15083+ purane PRIVATE pack.
- City objects (nova.img): 3825-3848. Agla free object: 3849.
- Gamemode skin list: `ESkinList` + `IsCustomSkin` (fmrp.pwn ke top pe). Naye skin range ke liye `IsCustomSkin` badhao.

## Skins add karna (dff + txd)
- Client `texdb/skins.img` padhta hai (APK change nahi chahiye). Naye skin: `<name>.dff` + `<name>.txd` (naam max 20 char, unique, prefix `nv_`).
- TXD: `tools/rwtools.py` ka `write_txd(tex, 512, budget=1MB)` (8888, sab phones pe chalta hai). `tools/build_custom_skins.py` reference hai.
- `nova/base/peds.ide` mein peds section ke `end` se pehle line jodo:
  `ID, name, name, CIVMALE|CIVFEMALE, STAT_PLAYER, man|woman, 1000, 0, null, 9, 9, PED_TYPE_SPC, 0, 0`
- Output zip: `files/texdb/skins.img` (PURANA skins.img owner se release `nova-skins-184` se lo aur usme jodo, replace nahi) + `files/data/peds.ide` + ID list txt + naya fmrp.amx.
- PRIVATE se skins: `skinpack.py` + `.github/workflows/skinpack.yml` dekho.

## Cars
- `convert.py` + `cars_plan.tsv` (PRIVATE se). Real brand naam/logo hatao (Nova naam).

## City / map objects
- Blender (`pip install bpy`) se model, baked vertex light, `tools/pdgeo.py` se dff + COL3. `tools/city_pack_reference.py` dikhata hai nova.img + texdb nova + ENDLESS_OBJECTS.IDE kaise bante hain (`nova/base/ENDLESS_OBJECTS.IDE`).

## Credits kam
- Kam tool calls, chhote preview renders, poll mat karo bina zaroorat.
