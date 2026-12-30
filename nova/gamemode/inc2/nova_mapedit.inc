// =====================================================================================
//  NOVA revc places (models 4079-4125): 2 war arenas, raceway, tuning garage, computer club
//  + Nova Hills casino door (PRIVATE casino inside)
//  + NOVA MAP EDITOR (admin): build / move / rotate / copy / delete objects from inside the game, saved in MySQL
// =====================================================================================
#define NRV_LOCS 5
new const Float:NRV_O[][5] = {
    {4079.0, 1500.0, -2900.0, 1700.0, 21.0},
    {4080.0, 1500.0, -2900.0, 1700.0, 21.0},
    {4081.0, 1500.0, -2900.0, 1700.0, 21.0},
    {4082.0, 1500.0, -2900.0, 1700.0, 21.0},
    {4083.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4084.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4085.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4086.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4087.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4088.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4089.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4090.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4091.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4092.0, 1500.0, -2650.0, 1700.0, 22.0},
    {4099.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4100.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4101.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4102.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4103.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4104.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4105.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4106.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4107.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4108.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4109.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4110.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4111.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4112.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4113.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4114.0, 1000.0, -2300.0, 1750.0, 23.0},
    {4093.0, 2300.0, -2300.0, 1600.0, 24.0},
    {4094.0, 2300.0, -2300.0, 1600.0, 24.0},
    {4095.0, 2300.0, -2300.0, 1600.0, 24.0},
    {4096.0, 2300.0, -2300.0, 1600.0, 24.0},
    {4097.0, 2300.0, -2300.0, 1600.0, 24.0},
    {4098.0, 2300.0, -2300.0, 1600.0, 24.0},
    {4115.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4116.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4117.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4118.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4119.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4120.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4121.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4122.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4123.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4124.0, 2400.0, -2300.0, 1600.0, 25.0},
    {4125.0, 2400.0, -2300.0, 1600.0, 25.0}
};
enum eNRV { nrvName[32], nrvInt, Float:nrvIx, Float:nrvIy, Float:nrvIz, Float:nrvDx, Float:nrvDy, Float:nrvDz, nrvDoor }
new const NRV_L[NRV_LOCS][eNRV] = {
    {"War Arena 2", 21, 1489.27, -2883.14, 1692.90, 0.00, 0.00, 0.00, 0},
    {"War Arena Sandstone", 22, 1497.17, -2655.01, 1694.20, 0.00, 0.00, 0.00, 0},
    {"Raceway (kart track)", 23, 975.95, -2382.31, 1751.00, 410.00, 2668.00, 11.98, 1},
    {"Tuning garage", 24, 2295.34, -2296.74, 1593.40, 360.00, 2668.00, 11.98, 1},
    {"Computer club", 25, 2400.13, -2314.47, 1598.80, 240.00, 2668.00, 11.98, 1}
};
new NRV_PIn[NRV_LOCS], NRV_POut[NRV_LOCS], NRV_CasIn, NRV_FromHills[MAX_PLAYERS];
new const Float:NRV_CAS[3] = {300.0, 2668.0, 11.98};

stock NRV_Build()
{
    for(new i = 0; i < sizeof NRV_O; i++) CreateDynamicObject(floatround(NRV_O[i][0]), NRV_O[i][1], NRV_O[i][2], NRV_O[i][3], 0.0, 0.0, 0.0, -1, floatround(NRV_O[i][4]), -1, 600.0, 600.0);
    for(new i = 0; i < NRV_LOCS; i++)
    {
        NRV_POut[i] = -1; NRV_PIn[i] = -1;
        if(!NRV_L[i][nrvDoor]) continue;
        NRV_PIn[i] = CreatePickup(19132, 23, NRV_L[i][nrvDx], NRV_L[i][nrvDy], NRV_L[i][nrvDz], 0);
        NRV_POut[i] = CreatePickup(19132, 23, NRV_L[i][nrvIx], NRV_L[i][nrvIy], NRV_L[i][nrvIz], -1);
        new t[96]; format(t, sizeof t, "{FFD25A}%s\n{FFFFFF}enter", NRV_L[i][nrvName]);
        CreateDynamic3DTextLabel(t, -1, NRV_L[i][nrvDx], NRV_L[i][nrvDy], NRV_L[i][nrvDz] + 0.8, 15.0);
        CreateDynamic3DTextLabel("{FFFFFF}Exit", -1, NRV_L[i][nrvIx], NRV_L[i][nrvIy], NRV_L[i][nrvIz] + 0.8, 10.0);
    }
    NRV_CasIn = CreatePickup(19132, 23, NRV_CAS[0], NRV_CAS[1], NRV_CAS[2], 0);
    CreateDynamic3DTextLabel("{FFD25A}NOVA CASINO\n{FFFFFF}enter", -1, NRV_CAS[0], NRV_CAS[1], NRV_CAS[2] + 0.8, 20.0);
    return 1;
}
stock NRV_Go(playerid, i)   // into a place (3 m away from the exit pickup)
{
    SetPlayerInteriorEx(playerid, NRV_L[i][nrvInt]); SetPlayerVirtualWorldEx(playerid, 0);
    SetPPos(playerid, NRV_L[i][nrvIx] + 3.0, NRV_L[i][nrvIy], NRV_L[i][nrvIz]);
    SetCameraBehindPlayer(playerid);
    return 1;
}
stock NRV_Pickup(playerid, pickupid)
{
    if(pickupid == NRV_CasIn)
    {
        NRV_FromHills[playerid] = 1;
        SetPPos(playerid, 2023.9000, 2000.4000, 1485.0000); SetPlayerFacingAngle(playerid, 90.0);
        SetPlayerInteriorEx(playerid, 0); SetPlayerVirtualWorldEx(playerid, 1); SetCameraBehindPlayer(playerid);
        return 1;
    }
    for(new i = 0; i < NRV_LOCS; i++)
    {
        if(NRV_PIn[i] != -1 && pickupid == NRV_PIn[i]) return NRV_Go(playerid, i), 1;
        if(NRV_POut[i] != -1 && pickupid == NRV_POut[i])
        {
            SetPlayerInteriorEx(playerid, 0); SetPlayerVirtualWorldEx(playerid, 0);
            SetPPos(playerid, NRV_L[i][nrvDx], NRV_L[i][nrvDy] - 3.0, NRV_L[i][nrvDz]); SetCameraBehindPlayer(playerid);
            return 1;
        }
    }
    return 0;
}
stock NRV_CasinoExit(playerid)   // the PRIVATE casino exit: back to Nova Hills if the player came from there
{
    if(!NRV_FromHills[playerid]) return 0;
    NRV_FromHills[playerid] = 0;
    SetPlayerInteriorEx(playerid, 0); SetPlayerVirtualWorldEx(playerid, 0);
    SetPPos(playerid, NRV_CAS[0], NRV_CAS[1] - 3.5, NRV_CAS[2]); SetPlayerFacingAngle(playerid, 180.0); SetCameraBehindPlayer(playerid);
    return 1;
}

// ---------------------------------------------------------------- MAP EDITOR
#define ME_MAX      800
#define ME_D_MAIN   32900
#define ME_D_MODEL  32901
#define ME_D_CAT    32902
#define ME_D_CTRL   32903
#define ME_D_LIST   32904
#define ME_D_TP     32905
#define ME_D_DEL    32906
#define ME_LEVEL    7
new ME_Obj[ME_MAX], ME_Db[ME_MAX], ME_Model[ME_MAX], ME_Int[ME_MAX], ME_Vw[ME_MAX], bool:ME_Used[ME_MAX];
new Float:ME_P[ME_MAX][6];
new ME_Sel[MAX_PLAYERS] = {-1, ...}, ME_StepI[MAX_PLAYERS] = {2, ...}, ME_RotI[MAX_PLAYERS] = {1, ...}, ME_ListIdx[MAX_PLAYERS][40];
new const Float:ME_STEPS[5] = {0.05, 0.25, 1.0, 5.0, 20.0};
new const Float:ME_ROTS[4] = {5.0, 15.0, 45.0, 90.0};
new const ME_CAT_ID[] = {3835, 3836, 3837, 3838, 3839, 3841, 3842, 3843, 3844, 3845, 3846, 4072, 4073, 4074, 4075, 4076, 4077, 4078, 3834, 3840, 1232, 1290, 1280, 615, 700, 3660, 970, 1215, 1256, 19121};
new const ME_CAT_NAME[][] = {"Nova casino v2", "Casino parking", "Wide road", "Park A", "Park B", "Villa Glass Cube", "Villa Mediterranean", "Villa Black Modern", "Villa Rooftop", "Villa Tropical", "Villa White Minimal",
    "Villa (revc 1)", "Villa (revc 2)", "Villa plot + boundary wall", "Villa gate", "Road piece 20 m", "Colony wall 20 m", "Colony arch NOVA HILLS", "Road piece 60 m", "LED screen",
    "Street lamp", "Street lamp 2", "Bench", "Tree", "Tree 2", "Long wall", "Fence", "Light bollard", "Stone bench", "Bollard light (new)"};

stock ME_Init()
{
    mysql_tquery(connects, "CREATE TABLE IF NOT EXISTS `nova_mapedit` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `model` INT NOT NULL, `x` FLOAT, `y` FLOAT, `z` FLOAT, `rx` FLOAT, `ry` FLOAT, `rz` FLOAT, `intr` INT DEFAULT 0, `vw` INT DEFAULT -1)", "", "");
    mysql_tquery(connects, "SELECT `id`,`model`,`x`,`y`,`z`,`rx`,`ry`,`rz`,`intr`,`vw` FROM `nova_mapedit`", "ME_OnLoad", "");
    return 1;
}
forward ME_OnLoad();
public ME_OnLoad()
{
    new rows = cache_get_row_count(), n = 0;
    for(new r = 0; r < rows && n < ME_MAX; r++, n++)
    {
        ME_Db[n] = cache_get_row_int(r, 0); ME_Model[n] = cache_get_row_int(r, 1);
        for(new k = 0; k < 6; k++) ME_P[n][k] = cache_get_row_float(r, 2 + k);
        ME_Int[n] = cache_get_row_int(r, 8); ME_Vw[n] = cache_get_row_int(r, 9);
        ME_Used[n] = true; ME_Spawn(n);
    }
    printf("[NOVA MAP EDITOR] %d objects loaded", n);
    return 1;
}
stock ME_Spawn(s)
{
    ME_Obj[s] = CreateDynamicObject(ME_Model[s], ME_P[s][0], ME_P[s][1], ME_P[s][2], ME_P[s][3], ME_P[s][4], ME_P[s][5], ME_Vw[s], ME_Int[s], -1, 500.0, 500.0);
    return 1;
}
stock ME_Save(s)
{
    new q[300];
    if(ME_Db[s] <= 0)
    {
        format(q, sizeof q, "INSERT INTO `nova_mapedit` (`model`,`x`,`y`,`z`,`rx`,`ry`,`rz`,`intr`,`vw`) VALUES (%d,%f,%f,%f,%f,%f,%f,%d,%d)", ME_Model[s], ME_P[s][0], ME_P[s][1], ME_P[s][2], ME_P[s][3], ME_P[s][4], ME_P[s][5], ME_Int[s], ME_Vw[s]);
        mysql_tquery(connects, q, "ME_OnIns", "d", s);
    }
    else
    {
        format(q, sizeof q, "UPDATE `nova_mapedit` SET `model`=%d,`x`=%f,`y`=%f,`z`=%f,`rx`=%f,`ry`=%f,`rz`=%f,`intr`=%d,`vw`=%d WHERE `id`=%d", ME_Model[s], ME_P[s][0], ME_P[s][1], ME_P[s][2], ME_P[s][3], ME_P[s][4], ME_P[s][5], ME_Int[s], ME_Vw[s], ME_Db[s]);
        mysql_tquery(connects, q, "", "");
    }
    return 1;
}
forward ME_OnIns(s);
public ME_OnIns(s) { ME_Db[s] = cache_insert_id(); return 1; }
stock ME_Free() { for(new s = 0; s < ME_MAX; s++) if(!ME_Used[s]) return s; return -1; }
stock ME_Create(playerid, model, Float:x, Float:y, Float:z, Float:rx = 0.0, Float:ry = 0.0, Float:rz = 0.0)
{
    new s = ME_Free();
    if(s == -1) return SendClientMessage(playerid, 0xFF6347FF, "[MAP EDITOR] Limit full (800 objects)."), -1;
    ME_Used[s] = true; ME_Db[s] = 0; ME_Model[s] = model;
    ME_P[s][0] = x; ME_P[s][1] = y; ME_P[s][2] = z; ME_P[s][3] = rx; ME_P[s][4] = ry; ME_P[s][5] = rz;
    ME_Int[s] = GetPlayerInterior(playerid); ME_Vw[s] = GetPlayerVirtualWorld(playerid); if(ME_Vw[s] == 0) ME_Vw[s] = -1;
    ME_Spawn(s); ME_Save(s); Streamer_Update(playerid);
    return s;
}
stock ME_Front(playerid, Float:d, &Float:x, &Float:y, &Float:z)
{
    new Float:a; GetPlayerPos(playerid, x, y, z); GetPlayerFacingAngle(playerid, a);
    x += d * floatsin(-a, degrees); y += d * floatcos(-a, degrees);
    return 1;
}
stock ME_Main(playerid)
{
    if(PI[playerid][pAdmin] < ME_LEVEL) return 1;
    new t[64]; format(t, sizeof t, "{FFD25A}NOVA MAP EDITOR {FFFFFF}(%d objects)", ME_Count());
    return SPD(playerid, ME_D_MAIN, DIALOG_STYLE_LIST, t,
        "{33AA33}+ {FFFFFF}New object (model ID)\n{33AA33}+ {FFFFFF}Object catalog (Nova)\n{FFD25A}> {FFFFFF}Select nearest object\n{FFD25A}> {FFFFFF}Select by tapping an object\n{FFD25A}> {FFFFFF}Objects near me (list)\n{66CCFF}> {FFFFFF}Teleport: new places\n{AAAAAA}> {FFFFFF}Export map to file (.pwn)",
        "Select", "Close");
}
stock ME_Count() { new c = 0; for(new s = 0; s < ME_MAX; s++) if(ME_Used[s]) c++; return c; }
stock ME_Ctrl(playerid)
{
    new s = ME_Sel[playerid];
    if(s < 0 || !ME_Used[s]) return ME_Main(playerid);
    new t[96], b[700];
    format(t, sizeof t, "{FFD25A}Object #%d {FFFFFF}model %d", s, ME_Model[s]);
    format(b, sizeof b, "{FFFFFF}X  +\t{AAAAAA}%.2f\n{FFFFFF}X  -\t\n{FFFFFF}Y  +\t{AAAAAA}%.2f\n{FFFFFF}Y  -\t\n{FFFFFF}Up\t{AAAAAA}%.2f\n{FFFFFF}Down\t\n{FFFFFF}Rotate  +\t{AAAAAA}%.0f\n{FFFFFF}Rotate  -\t\n{FFFFFF}Tilt X  +\t{AAAAAA}%.0f\n{FFFFFF}Tilt Y  +\t{AAAAAA}%.0f\n{FFD25A}Move step\t{FFFFFF}%.2f m\n{FFD25A}Rotate step\t{FFFFFF}%.0f\n{66CCFF}Drag editor (gizmo)\t\n{66CCFF}Bring to me\t\n{66CCFF}Go to object\t\n{33AA33}Copy\t\n{FF6347}Delete\t\n{AAAAAA}Back\t",
        ME_P[s][0], ME_P[s][1], ME_P[s][2], ME_P[s][5], ME_P[s][3], ME_P[s][4], ME_STEPS[ME_StepI[playerid]], ME_ROTS[ME_RotI[playerid]]);
    return SPD(playerid, ME_D_CTRL, DIALOG_STYLE_TABLIST, t, b, "OK", "Close");
}
stock ME_Apply(s)
{
    SetDynamicObjectPos(ME_Obj[s], ME_P[s][0], ME_P[s][1], ME_P[s][2]);
    SetDynamicObjectRot(ME_Obj[s], ME_P[s][3], ME_P[s][4], ME_P[s][5]);
    ME_Save(s); return 1;
}
stock ME_Delete(s)
{
    if(!ME_Used[s]) return 1;
    DestroyDynamicObject(ME_Obj[s]); ME_Used[s] = false;
    if(ME_Db[s] > 0) { new q[80]; format(q, sizeof q, "DELETE FROM `nova_mapedit` WHERE `id`=%d", ME_Db[s]); mysql_tquery(connects, q, "", ""); }
    for(new p = 0; p < MAX_PLAYERS; p++) if(ME_Sel[p] == s) ME_Sel[p] = -1;
    return 1;
}
stock ME_Dialog(playerid, dialogid, response, listitem, const inputtext[])
{
    if(PI[playerid][pAdmin] < ME_LEVEL) return 1;
    new Float:x, Float:y, Float:z;
    switch(dialogid)
    {
        case ME_D_MAIN:
        {
            if(!response) return 1;
            switch(listitem)
            {
                case 0: SPD(playerid, ME_D_MODEL, DIALOG_STYLE_INPUT, "{FFD25A}New object", "{FFFFFF}Enter the model ID (for example 3835, 1280, 19121):", "Create", "Back");
                case 1:
                {
                    new b[1500]; for(new i = 0; i < sizeof ME_CAT_ID; i++) format(b, sizeof b, "%s{AAAAAA}%d\t{FFFFFF}%s\n", b, ME_CAT_ID[i], ME_CAT_NAME[i]);
                    SPD(playerid, ME_D_CAT, DIALOG_STYLE_TABLIST, "{FFD25A}Object catalog", b, "Create", "Back");
                }
                case 2:
                {
                    new best = -1, Float:bd = 25.0; GetPlayerPos(playerid, x, y, z);
                    for(new s = 0; s < ME_MAX; s++) if(ME_Used[s]) { new Float:d = floatsqroot((ME_P[s][0]-x)*(ME_P[s][0]-x) + (ME_P[s][1]-y)*(ME_P[s][1]-y) + (ME_P[s][2]-z)*(ME_P[s][2]-z)); if(d < bd) { bd = d; best = s; } }
                    if(best == -1) { SendClientMessage(playerid, 0xFF6347FF, "[MAP EDITOR] No editor object within 25 m."); return ME_Main(playerid); }
                    ME_Sel[playerid] = best; return ME_Ctrl(playerid);
                }
                case 3: { SetPVarInt(playerid, "ME_Pick", 1); SelectObject(playerid); SendClientMessage(playerid, 0x33AA33FF, "[MAP EDITOR] Tap any editor object to select it."); }
                case 4:
                {
                    new b[1600], n = 0; GetPlayerPos(playerid, x, y, z);
                    for(new s = 0; s < ME_MAX && n < 40; s++) if(ME_Used[s] && IsPlayerInRangeOfPoint(playerid, 150.0, ME_P[s][0], ME_P[s][1], ME_P[s][2]))
                    { format(b, sizeof b, "%s#%d\t{AAAAAA}model %d\t%.0f m\n", b, s, ME_Model[s], GetPlayerDistanceFromPoint(playerid, ME_P[s][0], ME_P[s][1], ME_P[s][2])); ME_ListIdx[playerid][n++] = s; }
                    if(!n) { SendClientMessage(playerid, 0xFF6347FF, "[MAP EDITOR] No editor objects within 150 m."); return ME_Main(playerid); }
                    SPD(playerid, ME_D_LIST, DIALOG_STYLE_TABLIST, "{FFD25A}Objects near me", b, "Select", "Back");
                }
                case 5:
                {
                    new b[400] = "Nova Hills (casino + villas)\n"; for(new i = 0; i < NRV_LOCS; i++) format(b, sizeof b, "%s%s\n", b, NRV_L[i][nrvName]);
                    SPD(playerid, ME_D_TP, DIALOG_STYLE_LIST, "{66CCFF}Teleport", b, "Go", "Back");
                }
                case 6:
                {
                    new File:f = fopen("nova_map_export.pwn", io_write), l[200], c = 0;
                    if(!f) return SendClientMessage(playerid, 0xFF6347FF, "[MAP EDITOR] Cannot write scriptfiles/nova_map_export.pwn");
                    for(new s = 0; s < ME_MAX; s++) if(ME_Used[s]) { format(l, sizeof l, "CreateDynamicObject(%d, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %d, %d);\r\n", ME_Model[s], ME_P[s][0], ME_P[s][1], ME_P[s][2], ME_P[s][3], ME_P[s][4], ME_P[s][5], ME_Vw[s], ME_Int[s]); fwrite(f, l); c++; }
                    fclose(f); format(l, sizeof l, "[MAP EDITOR] %d objects exported to scriptfiles/nova_map_export.pwn", c); SendClientMessage(playerid, 0x33AA33FF, l);
                }
            }
            return 1;
        }
        case ME_D_MODEL:
        {
            if(!response) return ME_Main(playerid);
            new m = strval(inputtext);
            if(m < 300 || m > 20000) { SendClientMessage(playerid, 0xFF6347FF, "[MAP EDITOR] Wrong model ID."); return ME_Main(playerid); }
            ME_Front(playerid, 5.0, x, y, z); new s = ME_Create(playerid, m, x, y, z - 0.9);
            if(s != -1) { ME_Sel[playerid] = s; ME_Ctrl(playerid); }
            return 1;
        }
        case ME_D_CAT:
        {
            if(!response) return ME_Main(playerid);
            if(listitem < 0 || listitem >= sizeof ME_CAT_ID) return 1;
            new Float:d = (ME_CAT_ID[listitem] >= 3835 && ME_CAT_ID[listitem] <= 4078) ? 30.0 : 4.0;
            ME_Front(playerid, d, x, y, z); new s = ME_Create(playerid, ME_CAT_ID[listitem], x, y, z - 0.9);
            if(s != -1) { ME_Sel[playerid] = s; ME_Ctrl(playerid); }
            return 1;
        }
        case ME_D_LIST:
        {
            if(!response) return ME_Main(playerid);
            if(listitem < 0 || listitem >= 40) return 1;
            ME_Sel[playerid] = ME_ListIdx[playerid][listitem]; return ME_Ctrl(playerid);
        }
        case ME_D_TP:
        {
            if(!response) return ME_Main(playerid);
            if(listitem == 0) { SetPlayerInteriorEx(playerid, 0); SetPlayerVirtualWorldEx(playerid, 0); SetPPos(playerid, 40.0, 2645.0, 13.0); return 1; }
            if(listitem - 1 < NRV_LOCS) NRV_Go(playerid, listitem - 1);
            return 1;
        }
        case ME_D_DEL:
        {
            new s = ME_Sel[playerid];
            if(response && s >= 0) { ME_Delete(s); SendClientMessage(playerid, 0x33AA33FF, "[MAP EDITOR] Object deleted."); return ME_Main(playerid); }
            return ME_Ctrl(playerid);
        }
        case ME_D_CTRL:
        {
            new s = ME_Sel[playerid];
            if(!response || s < 0 || !ME_Used[s]) return 1;
            new Float:st = ME_STEPS[ME_StepI[playerid]], Float:rs = ME_ROTS[ME_RotI[playerid]];
            switch(listitem)
            {
                case 0: ME_P[s][0] += st;
                case 1: ME_P[s][0] -= st;
                case 2: ME_P[s][1] += st;
                case 3: ME_P[s][1] -= st;
                case 4: ME_P[s][2] += st;
                case 5: ME_P[s][2] -= st;
                case 6: ME_P[s][5] += rs;
                case 7: ME_P[s][5] -= rs;
                case 8: ME_P[s][3] += rs;
                case 9: ME_P[s][4] += rs;
                case 10: { ME_StepI[playerid] = (ME_StepI[playerid] + 1) % sizeof ME_STEPS; return ME_Ctrl(playerid); }
                case 11: { ME_RotI[playerid] = (ME_RotI[playerid] + 1) % sizeof ME_ROTS; return ME_Ctrl(playerid); }
                case 12: { SetPVarInt(playerid, "ME_Edit", s + 1); EditDynamicObject(playerid, ME_Obj[s]); SendClientMessage(playerid, 0x33AA33FF, "[MAP EDITOR] Drag the arrows, press SAVE when done."); return 1; }
                case 13: { ME_Front(playerid, 4.0, x, y, z); ME_P[s][0] = x; ME_P[s][1] = y; ME_P[s][2] = z - 0.9; }
                case 14: { SetPPos(playerid, ME_P[s][0] + 3.0, ME_P[s][1], ME_P[s][2] + 2.0); SetPlayerInteriorEx(playerid, ME_Int[s]); return ME_Ctrl(playerid); }
                case 15:
                {
                    new c = ME_Create(playerid, ME_Model[s], ME_P[s][0] + st, ME_P[s][1], ME_P[s][2], ME_P[s][3], ME_P[s][4], ME_P[s][5]);
                    if(c != -1) { ME_Int[c] = ME_Int[s]; ME_Vw[c] = ME_Vw[s]; ME_Sel[playerid] = c; ME_Save(c); }
                    return ME_Ctrl(playerid);
                }
                case 16: return SPD(playerid, ME_D_DEL, DIALOG_STYLE_MSGBOX, "{FF6347}Delete object", "{FFFFFF}Delete this object for ever?", "Delete", "Back");
                default: return ME_Main(playerid);
            }
            ME_Apply(s); return ME_Ctrl(playerid);
        }
    }
    return 1;
}
stock ME_OnEdit(playerid, objectid, response, Float:x, Float:y, Float:z, Float:rx, Float:ry, Float:rz)
{
    new s = GetPVarInt(playerid, "ME_Edit") - 1;
    if(s < 0 || !ME_Used[s] || ME_Obj[s] != objectid) return 0;
    if(response == EDIT_RESPONSE_FINAL)
    {
        ME_P[s][0] = x; ME_P[s][1] = y; ME_P[s][2] = z; ME_P[s][3] = rx; ME_P[s][4] = ry; ME_P[s][5] = rz;
        DeletePVar(playerid, "ME_Edit"); ME_Apply(s); ME_Ctrl(playerid);
    }
    else if(response == EDIT_RESPONSE_CANCEL)
    {
        DeletePVar(playerid, "ME_Edit"); ME_Apply(s); ME_Ctrl(playerid);
    }
    return 1;
}
stock ME_OnSelect(playerid, objectid)
{
    if(!GetPVarInt(playerid, "ME_Pick")) return 0;
    DeletePVar(playerid, "ME_Pick"); CancelEdit(playerid);
    for(new s = 0; s < ME_MAX; s++) if(ME_Used[s] && ME_Obj[s] == objectid) { ME_Sel[playerid] = s; ME_Ctrl(playerid); return 1; }
    SendClientMessage(playerid, 0xFF6347FF, "[MAP EDITOR] This is not an editor object (only objects made in the editor can be changed).");
    return 1;
}
cmd:mapedit(playerid)
{
    if(PI[playerid][pAdmin] < ME_LEVEL) return 1;
    return ME_Main(playerid);
}
