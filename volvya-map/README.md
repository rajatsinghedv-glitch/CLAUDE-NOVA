# VOLVYA MOBILE - build 0.1

172 unique assets, 1618 models (with LOD, terrain, roads), 29225 placements. IDs 21000-22617. Map area 6 x 6 km.

## Folders

- `sa/` GTA SA / SA-MP / CRMP: `volvya.img` (DFF, TXD, COL), `maps/*.ide`, `maps/*.ipl`, `gta_dat_lines.txt`, `water_volvya.dat`
- `vc/` revc russ client: IDE/IPL in the VC layout, `col/`; for the IMG run `python3 build.py` (writes `build/vc/volvya.img`) or take the separate VC IMG zip, `gta_vc_dat_lines.txt`
- separate zip `VOLVYA_SOURCE`: high-poly and game OBJ, PNG textures with normal maps
- `generator/` Python source. `python3 build.py 21000` rebuilds everything from another first ID

## Install (test copy only)

1. Back up the test client.
2. Copy the IMG and the maps folder to the paths written in the dat lines file.
3. Append those lines to `gta.dat` (SA) or `GTA_VC.DAT` (revc). This is a full replacement map: remove the original map IDE/IPL lines, or both maps overlap.
4. SA needs a limit adjuster (Open Limit Adjuster / fastman92) for 1618 IDs and 29k placements. On Android clients that only read texdb, convert the three TXD files to texdb first.
5. If IDs 21000-22617 are taken, rebuild with another first ID.

## Interiors

z = 1000, x = -2800 + 120 per interior, y = 2800, interior IDs 1-8: police, bank, hospital, shop, flat, administration, showroom, station.

## Checked

- All DFF and TXD files loaded with the librw source inside the revc russ client.
- IDE, IPL, IMG and COL cross references, collision size limits, road clearance, building overlaps (`validate.py`).

## Not checked

- Never run inside a game. Streaming, FPS, lighting and walking on collision are untested.

## Progress inventory

| Category | Built and exported | Still open from the brief |
|---|---|---|
| Residential | 26 | underground parking, stairwell interiors |
| Houses | 14 | more variants per village |
| Commercial | 26 | indoor arcades, separate interiors for most shops |
| Government And Public | 20 | separate employment and passport offices, most interiors |
| Industrial | 13 | machinery inside halls |
| Transport | 12 | regional airport, tunnels, platform-level metro, rolling stock |
| Street | 27 | more variants |
| Landscape | 15 | 3D tree crowns, grass clumps |
| Infrastructure | 11 | interchanges, tunnel, crosswalk bridges at city scale |
| Interior | 8 | all remaining public and commercial interiors |
