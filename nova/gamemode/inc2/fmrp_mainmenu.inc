/*
	fmrp_mainmenu.inc  -  "PLAYER MENU" tile screen (Character, Family, Animations, Promo Code,
	Report, Transport, Navigator, Inventory, Donate, Settings)
	Pawn 3.2.3664 / SA-MP 0.3.7+  (ASCII only on purpose)

	STEPS
		1) Put this file in pawno/include and add after #include <a_samp>:
	       // connect your own systems FIRST (examples, use what your gamemode has):
	       //#define MM_Hook_Inventory(%0)  callcmd::inv(%0,"")        // ZCMD
	       //#define MM_Hook_Family(%0)     PC_EmulateCommand(%0,"/family") // Pawn.CMD
	       //#define MM_Hook_Report(%0)     ShowPlayerDialog(%0,YOUR_REPORT_DIALOG,DIALOG_STYLE_INPUT,"Report","Describe the problem:","Send","Cancel")
	       #include <fmrp_mainmenu>

	2) Command (use the style your gamemode already has):
	       CMD:mm(playerid, params[]) { return MM_Show(playerid); }
	   or in OnPlayerCommandText:
	       if(!strcmp(cmdtext, "/mm", true)) return MM_Show(playerid);
	   (The HUD menu button of your client may already send a command - give that command this body.)

	3) Callbacks (add the first line inside the callbacks you already have):
	       public OnPlayerClickPlayerTextDraw(playerid, PlayerText:playertextid)
	       {   if(MM_OnClickPlayerTD(playerid, playertextid)) return 1;   ...your code... }
	       public OnPlayerClickTextDraw(playerid, Text:clickedid)
	       {   if(clickedid == INVALID_TEXT_DRAW) MM_OnEsc(playerid);     ...your code... }
	       public OnPlayerDisconnect(playerid, reason)
	       {   MM_OnDisconnect(playerid);   ...your code... }

		4) Merge the provided texture patch into the client cache's files/texdb/mobile/ directory.
		   It registers mobile:fmrp_menu_tile, mobile:fmrp_menu_close, and the ten menu icons.
		   The PNGs are WHITE on purpose: the colour of every tile is set from Pawn (TextDrawColor).
		   Until the texture patch is installed in the client, uncomment  //#define MM_ICON_FALLBACK  to test the menu
		   with plain dark tiles.

	Screen note: textdraws are 640x448 stretched to the phone screen, so square sprites look wide.
	MM_XSCALE fixes that: 0.75 = 16:9 phones, 0.62 = 20:9 phones.
*/
#if defined _fmrp_mainmenu_included
	#endinput
#endif
#define _fmrp_mainmenu_included

#include <a_samp>

#define MM_TXD        "mobile"      // TXD name (same TXD as the other FMRP menu icons)
#define MM_ITEMS      11
#define MM_COLS       6
#define MM_ORG_ITEMS  6
#define MM_XSCALE     0.62
#define MM_SCREEN_DIM 0x07111FE8
#define MM_TILE_BG    0x18263BEF
#define MM_TEXT_MAIN  0xF2F5FFFF
//#define MM_ICON_FALLBACK

// ---------------- hooks: define BEFORE the include to connect your systems ----------------
#if !defined MM_Hook_Character
	#define MM_Hook_Character(%0)  SendClientMessage(%0,-1,"Character: connect MM_Hook_Character (e.g. your /stats).")
#endif
#if !defined MM_Hook_Family
	#define MM_Hook_Family(%0)     SendClientMessage(%0,-1,"Family: connect MM_Hook_Family (family.pwn menu).")
#endif
#if !defined MM_Hook_Animations
	#define MM_Hook_Animations(%0) SendClientMessage(%0,-1,"Animations: connect MM_Hook_Animations (your /anim list).")
#endif
#if !defined MM_Hook_Promo
	#define MM_Hook_Promo(%0)      SendClientMessage(%0,-1,"Promo code: connect MM_Hook_Promo (new_promo.pwn dialog).")
#endif
#if !defined MM_Hook_Report
	#define MM_Hook_Report(%0)     SendClientMessage(%0,-1,"Report: connect MM_Hook_Report (your /report).")
#endif
#if !defined MM_Hook_Transport
	#define MM_Hook_Transport(%0)  SendClientMessage(%0,-1,"Transport: connect MM_Hook_Transport (your vehicles menu).")
#endif
#if !defined MM_Hook_Navigator
	#define MM_Hook_Navigator(%0)  SendClientMessage(%0,-1,"Navigator: connect MM_Hook_Navigator (your GPS menu).")
#endif
#if !defined MM_Hook_Inventory
	#define MM_Hook_Inventory(%0)  SendClientMessage(%0,-1,"Inventory: connect MM_Hook_Inventory (inventory.inc).")
#endif
#if !defined MM_Hook_Donate
	#define MM_Hook_Donate(%0)     SendClientMessage(%0,-1,"Donate: connect MM_Hook_Donate (your donate menu).")
#endif
#if !defined MM_Hook_Settings
	#define MM_Hook_Settings(%0)   SendClientMessage(%0,-1,"Settings: connect MM_Hook_Settings (your settings dialog).")
#endif
#if !defined MM_Hook_Organization
	#define MM_Hook_Organization(%0) SendClientMessage(%0,-1,"Organization menu: connect MM_Hook_Organization.")
#endif
#if !defined MM_Hook_OrgAction
	#define MM_Hook_OrgAction(%0,%1) SendClientMessage(%0,-1,"Organization option selected.")
#endif

// ---------------- data ----------------
enum
{
	MM_ACT_CHARACTER, MM_ACT_FAMILY, MM_ACT_ANIMATIONS, MM_ACT_PROMO, MM_ACT_REPORT,
	MM_ACT_ORGANIZATION, MM_ACT_TRANSPORT, MM_ACT_NAVIGATOR, MM_ACT_INVENTORY, MM_ACT_DONATE, MM_ACT_SETTINGS
}
enum E_MM_ITEM { mm_Title[16], mm_Sub[28], mm_Color, mm_Sprite[24] }
enum E_MM_ORG_ITEM { mmo_Title[24], mmo_Color, mmo_Sprite[24] }
// order = action id
new MM_Items[MM_ITEMS][E_MM_ITEM] =
{
    {"CHARACTER", "Your character statistics", 0xC5B96FFF, "fmrp_menu_character"},
    {"FAMILY",    "",                          0x79A85EFF, "fmrp_menu_family"},
    {"ANIMATIONS","",                          0xC77968FF, "fmrp_menu_animations"},
    {"PROMO CODE","",                          0x7098C5FF, "fmrp_menu_promo"},
    {"REPORT",    "Ask the admins",            0xC8CBD2FF, "fmrp_menu_report"},
    {"ORGANIZATION", "",                       0xB77CFFFF, "fmrp_menu_settings"},
    {"TRANSPORT", "",                          0xC28A5FFF, "fmrp_menu_transport"},
    {"NAVIGATOR", "",                          0x6EA9A3FF, "fmrp_menu_navigator"},
    {"INVENTORY", "Store your items here",     0xAD7959FF, "fmrp_menu_inventory"},
    {"DONATE",    "",                          0xA5BA5FFF, "fmrp_menu_donate"},
    {"SETTINGS",  "",                          0x777FB9FF, "fmrp_menu_settings"}
};

new MM_OrgItems[MM_ORG_ITEMS][E_MM_ORG_ITEM] =
{
    {"OVERVIEW",             0x8FD3FFFF, "fmrp_menu_settings"},
    {"MEMBERS",              0xA9E6C1FF, "fmrp_menu_family"},
    {"RANKS & PERMISSIONS",  0xFFD27DFF, "fmrp_menu_settings"},
    {"VEHICLES",             0x8DB8FFFF, "fmrp_menu_transport"},
    {"WAREHOUSE",            0xFF9E9EFF, "fmrp_menu_inventory"},
    {"SETTINGS",             0xC5A7FFFF, "fmrp_menu_settings"}
};

new bool:MM_Open[MAX_PLAYERS];
new PlayerText:MM_Dim[MAX_PLAYERS];
new PlayerText:MM_Title[MAX_PLAYERS];
new PlayerText:MM_Close[MAX_PLAYERS];
new PlayerText:MM_Frame[MAX_PLAYERS][MM_ITEMS];
new PlayerText:MM_Name[MAX_PLAYERS][MM_ITEMS];
new PlayerText:MM_Desc[MAX_PLAYERS][MM_ITEMS];
new PlayerText:MM_Icon[MAX_PLAYERS][MM_ITEMS];
new bool:MM_HasDesc[MAX_PLAYERS][MM_ITEMS];
new bool:MM_OrgOpen[MAX_PLAYERS];
new PlayerText:MM_OrgDim[MAX_PLAYERS];
new PlayerText:MM_OrgTitle[MAX_PLAYERS];
new PlayerText:MM_OrgSubtitle[MAX_PLAYERS];
new PlayerText:MM_OrgClose[MAX_PLAYERS];
new PlayerText:MM_OrgFrame[MAX_PLAYERS][MM_ORG_ITEMS];
new PlayerText:MM_OrgName[MAX_PLAYERS][MM_ORG_ITEMS];
new PlayerText:MM_OrgIcon[MAX_PLAYERS][MM_ORG_ITEMS];

// ---------------- hide ----------------
stock MM_Hide(playerid)
{
	if(!MM_Open[playerid]) return 0;
	MM_Open[playerid] = false;
	PlayerTextDrawDestroy(playerid, MM_Dim[playerid]);
	PlayerTextDrawDestroy(playerid, MM_Title[playerid]);
	PlayerTextDrawDestroy(playerid, MM_Close[playerid]);
	for(new i = 0; i < MM_ITEMS; i++)
	{
		PlayerTextDrawDestroy(playerid, MM_Frame[playerid][i]);
		PlayerTextDrawDestroy(playerid, MM_Name[playerid][i]);
		PlayerTextDrawDestroy(playerid, MM_Icon[playerid][i]);
			if(MM_HasDesc[playerid][i]) PlayerTextDrawDestroy(playerid, MM_Desc[playerid][i]);
	}
	CancelSelectTextDraw(playerid);
	return 1;
}

// ---------------- actions ----------------
stock MM_OrgHide(playerid)
{
	if(!MM_OrgOpen[playerid]) return 0;
	MM_OrgOpen[playerid] = false;
	PlayerTextDrawDestroy(playerid, MM_OrgDim[playerid]);
	PlayerTextDrawDestroy(playerid, MM_OrgTitle[playerid]);
	PlayerTextDrawDestroy(playerid, MM_OrgSubtitle[playerid]);
	PlayerTextDrawDestroy(playerid, MM_OrgClose[playerid]);
	for(new i = 0; i < MM_ORG_ITEMS; i++)
	{
		PlayerTextDrawDestroy(playerid, MM_OrgFrame[playerid][i]);
		PlayerTextDrawDestroy(playerid, MM_OrgName[playerid][i]);
		PlayerTextDrawDestroy(playerid, MM_OrgIcon[playerid][i]);
	}
	CancelSelectTextDraw(playerid);
	return 1;
}

stock MM_DoAction(playerid, action)
{
	switch(action)
	{
		case MM_ACT_CHARACTER:  MM_Hook_Character(playerid);
		case MM_ACT_FAMILY:     MM_Hook_Family(playerid);
		case MM_ACT_ANIMATIONS: MM_Hook_Animations(playerid);
		case MM_ACT_PROMO:      MM_Hook_Promo(playerid);
		case MM_ACT_REPORT:     MM_Hook_Report(playerid);
		case MM_ACT_ORGANIZATION: MM_Hook_Organization(playerid);
		case MM_ACT_TRANSPORT:  MM_Hook_Transport(playerid);
		case MM_ACT_NAVIGATOR:  MM_Hook_Navigator(playerid);
		case MM_ACT_INVENTORY:  MM_Hook_Inventory(playerid);
		case MM_ACT_DONATE:     MM_Hook_Donate(playerid);
		case MM_ACT_SETTINGS:   MM_Hook_Settings(playerid);
	}
	return 1;
}

// ---------------- show ----------------
stock MM_Show(playerid)
{
	new sprite[32], Float:x, Float:y, Float:iw, PlayerText:td, col, i;
	if(MM_OrgOpen[playerid]) MM_OrgHide(playerid);
	if(MM_Open[playerid]) MM_Hide(playerid);
	MM_Open[playerid] = true;
	iw = 52.0 * MM_XSCALE;

	// dark overlay over the whole screen
	td = CreatePlayerTextDraw(playerid, 0.0, 0.0, "LD_SPAC:white");
	PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, 640.0, 448.0); PlayerTextDrawColor(playerid, td, MM_SCREEN_DIM);
	MM_Dim[playerid] = td;

	// title
	td = CreatePlayerTextDraw(playerid, 50.0, 16.0, "PLAYER MENU");
	PlayerTextDrawFont(playerid, td, 1); PlayerTextDrawLetterSize(playerid, td, 0.62, 2.4); PlayerTextDrawColor(playerid, td, MM_TEXT_MAIN);
	PlayerTextDrawSetShadow(playerid, td, 0); PlayerTextDrawSetOutline(playerid, td, 0);
	MM_Title[playerid] = td;

	// close button (round, white)
	#if defined MM_ICON_FALLBACK
		format(sprite, sizeof(sprite), "LD_SPAC:white");
	#else
		format(sprite, sizeof(sprite), "%s:fmrp_menu_close", MM_TXD);
	#endif
	td = CreatePlayerTextDraw(playerid, 560.0, 16.0, sprite);
	PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, 34.0 * MM_XSCALE, 34.0); PlayerTextDrawColor(playerid, td, 0xD0D4DDFF);
	PlayerTextDrawBackgroundColor(playerid, td, 0); PlayerTextDrawSetSelectable(playerid, td, 1);
	MM_Close[playerid] = td;

	// tiles
	for(i = 0; i < MM_ITEMS; i++)
	{
		if(i < MM_COLS) x = 32.0 + float(i) * 96.0;
		else x = 84.0 + float(i - MM_COLS) * 96.0;
		y = 66.0 + float(i / MM_COLS) * 160.0;
		col = MM_Items[i][mm_Color];

		#if defined MM_ICON_FALLBACK
			format(sprite, sizeof(sprite), "LD_SPAC:white");
			td = CreatePlayerTextDraw(playerid, x, y, sprite);
			PlayerTextDrawColor(playerid, td, MM_TILE_BG);
		#else
			format(sprite, sizeof(sprite), "%s:fmrp_menu_tile", MM_TXD);
			td = CreatePlayerTextDraw(playerid, x, y, sprite);
			PlayerTextDrawColor(playerid, td, MM_TILE_BG);
		#endif
		PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, 88.0, 150.0);
		PlayerTextDrawBackgroundColor(playerid, td, 0); PlayerTextDrawSetSelectable(playerid, td, 1);
		MM_Frame[playerid][i] = td;

		td = CreatePlayerTextDraw(playerid, x + 7.0, y + 9.0, MM_Items[i][mm_Title]);
		PlayerTextDrawFont(playerid, td, 1); PlayerTextDrawLetterSize(playerid, td, 0.18, 0.95); PlayerTextDrawColor(playerid, td, col);
		PlayerTextDrawSetShadow(playerid, td, 0); PlayerTextDrawSetOutline(playerid, td, 0);
		MM_Name[playerid][i] = td;

		if(MM_Items[i][mm_Sub][0] != 0)
		{
			td = CreatePlayerTextDraw(playerid, x + 7.0, y + 27.0, MM_Items[i][mm_Sub]);
			PlayerTextDrawFont(playerid, td, 1); PlayerTextDrawLetterSize(playerid, td, 0.15, 0.75); PlayerTextDrawColor(playerid, td, 0xC5CAD4EE);
			PlayerTextDrawTextSize(playerid, td, x + 81.0, 0.0);
				PlayerTextDrawSetShadow(playerid, td, 0); PlayerTextDrawSetOutline(playerid, td, 0);
				MM_Desc[playerid][i] = td;
				MM_HasDesc[playerid][i] = true;
			}
			else MM_HasDesc[playerid][i] = false;

		#if defined MM_ICON_FALLBACK
			format(sprite, sizeof(sprite), "LD_SPAC:white");
			td = CreatePlayerTextDraw(playerid, x + 81.0 - iw, y + 90.0, sprite);
			PlayerTextDrawColor(playerid, td, (col & 0xFFFFFF00) | 0xAA);
		#else
			format(sprite, sizeof(sprite), "%s:%s", MM_TXD, MM_Items[i][mm_Sprite]);
			td = CreatePlayerTextDraw(playerid, x + 81.0 - iw, y + 90.0, sprite);
			PlayerTextDrawColor(playerid, td, col);
		#endif
		PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, iw, 52.0); PlayerTextDrawBackgroundColor(playerid, td, 0);
		MM_Icon[playerid][i] = td;
	}

	PlayerTextDrawShow(playerid, MM_Dim[playerid]);
	PlayerTextDrawShow(playerid, MM_Title[playerid]);
	PlayerTextDrawShow(playerid, MM_Close[playerid]);
	for(i = 0; i < MM_ITEMS; i++)
	{
		PlayerTextDrawShow(playerid, MM_Frame[playerid][i]);
		PlayerTextDrawShow(playerid, MM_Name[playerid][i]);
		if(MM_HasDesc[playerid][i]) PlayerTextDrawShow(playerid, MM_Desc[playerid][i]);
		PlayerTextDrawShow(playerid, MM_Icon[playerid][i]);
	}
	SelectTextDraw(playerid, 0x778A9B55);
	return 1;
}

stock MM_ShowOrgStructure(playerid)
{
	new sprite[32], Float:x, Float:y, Float:iw = 52.0 * MM_XSCALE, PlayerText:td, col;
	if(MM_Open[playerid]) MM_Hide(playerid);
	if(MM_OrgOpen[playerid]) MM_OrgHide(playerid);
	MM_OrgOpen[playerid] = true;

	td = CreatePlayerTextDraw(playerid, 0.0, 0.0, "LD_SPAC:white");
	PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, 640.0, 448.0); PlayerTextDrawColor(playerid, td, MM_SCREEN_DIM);
	MM_OrgDim[playerid] = td;

	td = CreatePlayerTextDraw(playerid, 50.0, 12.0, "ORGANIZATION STRUCTURE");
	PlayerTextDrawFont(playerid, td, 1); PlayerTextDrawLetterSize(playerid, td, 0.48, 1.9); PlayerTextDrawColor(playerid, td, MM_TEXT_MAIN);
	PlayerTextDrawSetShadow(playerid, td, 0); PlayerTextDrawSetOutline(playerid, td, 0);
	MM_OrgTitle[playerid] = td;

	td = CreatePlayerTextDraw(playerid, 50.0, 43.0, "Organization management");
	PlayerTextDrawFont(playerid, td, 1); PlayerTextDrawLetterSize(playerid, td, 0.19, 0.9); PlayerTextDrawColor(playerid, td, 0xC5CAD4EE);
	PlayerTextDrawSetShadow(playerid, td, 0); PlayerTextDrawSetOutline(playerid, td, 0);
	MM_OrgSubtitle[playerid] = td;

	#if defined MM_ICON_FALLBACK
		format(sprite, sizeof(sprite), "LD_SPAC:white");
	#else
		format(sprite, sizeof(sprite), "%s:fmrp_menu_close", MM_TXD);
	#endif
	td = CreatePlayerTextDraw(playerid, 560.0, 16.0, sprite);
	PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, 34.0 * MM_XSCALE, 34.0); PlayerTextDrawColor(playerid, td, 0xD0D4DDFF);
	PlayerTextDrawBackgroundColor(playerid, td, 0); PlayerTextDrawSetSelectable(playerid, td, 1);
	MM_OrgClose[playerid] = td;

	for(new i = 0; i < MM_ORG_ITEMS; i++)
	{
            // Keep every card inside the 640x448 textdraw canvas on mobile.
            x = 35.0 + float(i % 3) * 195.0;
            y = 76.0 + float(i / 3) * 150.0;
		col = MM_OrgItems[i][mmo_Color];

		#if defined MM_ICON_FALLBACK
			format(sprite, sizeof(sprite), "LD_SPAC:white");
			td = CreatePlayerTextDraw(playerid, x, y, sprite);
			PlayerTextDrawColor(playerid, td, MM_TILE_BG);
		#else
			format(sprite, sizeof(sprite), "%s:fmrp_menu_tile", MM_TXD);
			td = CreatePlayerTextDraw(playerid, x, y, sprite);
			PlayerTextDrawColor(playerid, td, MM_TILE_BG);
		#endif
            PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, 175.0, 128.0);
		PlayerTextDrawBackgroundColor(playerid, td, 0); PlayerTextDrawSetSelectable(playerid, td, 1);
		MM_OrgFrame[playerid][i] = td;

            td = CreatePlayerTextDraw(playerid, x + 10.0, y + 10.0, MM_OrgItems[i][mmo_Title]);
            PlayerTextDrawFont(playerid, td, 1); PlayerTextDrawLetterSize(playerid, td, 0.18, 0.9); PlayerTextDrawColor(playerid, td, col);
            PlayerTextDrawTextSize(playerid, td, 165.0, 28.0);
		PlayerTextDrawSetShadow(playerid, td, 0); PlayerTextDrawSetOutline(playerid, td, 0);
		MM_OrgName[playerid][i] = td;

		#if defined MM_ICON_FALLBACK
			format(sprite, sizeof(sprite), "LD_SPAC:white");
		#else
			format(sprite, sizeof(sprite), "%s:%s", MM_TXD, MM_OrgItems[i][mmo_Sprite]);
		#endif
            td = CreatePlayerTextDraw(playerid, x + 61.0, y + 56.0, sprite);
            PlayerTextDrawFont(playerid, td, 4); PlayerTextDrawTextSize(playerid, td, iw, 48.0); PlayerTextDrawColor(playerid, td, col);
            PlayerTextDrawBackgroundColor(playerid, td, 0); PlayerTextDrawSetSelectable(playerid, td, 1);
		MM_OrgIcon[playerid][i] = td;
	}

	PlayerTextDrawShow(playerid, MM_OrgDim[playerid]);
	PlayerTextDrawShow(playerid, MM_OrgTitle[playerid]);
	PlayerTextDrawShow(playerid, MM_OrgSubtitle[playerid]);
	PlayerTextDrawShow(playerid, MM_OrgClose[playerid]);
	for(new i = 0; i < MM_ORG_ITEMS; i++)
	{
		PlayerTextDrawShow(playerid, MM_OrgFrame[playerid][i]);
		PlayerTextDrawShow(playerid, MM_OrgName[playerid][i]);
		PlayerTextDrawShow(playerid, MM_OrgIcon[playerid][i]);
	}
	SelectTextDraw(playerid, 0x778A9B55);
	return 1;
}

// ---------------- callbacks ----------------
stock MM_OnClickPlayerTD(playerid, PlayerText:playertextid)
{
	if(MM_OrgOpen[playerid])
	{
		if(playertextid == MM_OrgClose[playerid])
		{
			MM_OrgHide(playerid);
			return MM_Show(playerid);
		}
		for(new j = 0; j < MM_ORG_ITEMS; j++)
		{
                if(playertextid == MM_OrgFrame[playerid][j] ||
                   playertextid == MM_OrgName[playerid][j] ||
                   playertextid == MM_OrgIcon[playerid][j])
			{
				MM_OrgHide(playerid);
				MM_Hook_OrgAction(playerid, j);
				return 1;
			}
		}
		return 0;
	}
	if(!MM_Open[playerid]) return 0;
	if(playertextid == MM_Close[playerid]) { MM_Hide(playerid); return 1; }
	for(new i = 0; i < MM_ITEMS; i++)
	{
                if(playertextid == MM_Frame[playerid][i] ||
                   playertextid == MM_Name[playerid][i] ||
                   playertextid == MM_Icon[playerid][i])
		{
			MM_Hide(playerid);
			MM_DoAction(playerid, i);
			return 1;
		}
	}
	return 0;
}

stock MM_OnEsc(playerid)
{
	if(MM_OrgOpen[playerid]) return MM_OrgHide(playerid);
	if(!MM_Open[playerid]) return 0;
	MM_Hide(playerid);
	return 1;
}

stock MM_OnDisconnect(playerid)
{
	MM_Open[playerid] = false;
	MM_OrgOpen[playerid] = false;
	return 1;
}
