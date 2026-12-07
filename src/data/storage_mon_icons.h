struct StorageMonIcon
{
    const u8 *tiles;
    u8 paletteIndex;
};

static const u8 sStorageIcon_BabyCivillian[] = INCGFX_U8("graphics/pokemon/baby_civillian/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_BabyTricky[] = INCGFX_U8("graphics/pokemon/baby_tricky/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Billy[] = INCGFX_U8("graphics/pokemon/billy/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Boghost[] = INCGFX_U8("graphics/pokemon/boghost/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Boqueen[] = INCGFX_U8("graphics/pokemon/boqueen/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Bothanie[] = INCGFX_U8("graphics/pokemon/bothanie/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_ChibiKid[] = INCGFX_U8("graphics/pokemon/chibi_kid/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_ChibiKing[] = INCGFX_U8("graphics/pokemon/chibi_king/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_ChibiMan[] = INCGFX_U8("graphics/pokemon/chibi_man/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_ChibiBuild[] = INCGFX_U8("graphics/pokemon/chibibuild/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_ChibiKingBuilding[] = INCGFX_U8("graphics/pokemon/chibiking_building/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_ChibiSock[] = INCGFX_U8("graphics/pokemon/chibisock/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Cosmicclaw[] = INCGFX_U8("graphics/pokemon/cosmicclaw/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_CrimeSteak[] = INCGFX_U8("graphics/pokemon/crime_steak/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_CriminalSteak[] = INCGFX_U8("graphics/pokemon/criminal_steak/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_DonutKid[] = INCGFX_U8("graphics/pokemon/donut_kid/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_DonutMan[] = INCGFX_U8("graphics/pokemon/donut_man/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_DonutPolice[] = INCGFX_U8("graphics/pokemon/donut_police/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_KingSprit[] = INCGFX_U8("graphics/pokemon/king_sprit/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Leghost[] = INCGFX_U8("graphics/pokemon/leghost/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Leo[] = INCGFX_U8("graphics/pokemon/leo/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Leon[] = INCGFX_U8("graphics/pokemon/leon/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Lily[] = INCGFX_U8("graphics/pokemon/lily/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_MadScientist[] = INCGFX_U8("graphics/pokemon/mad_scientist/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_NobleSprit[] = INCGFX_U8("graphics/pokemon/noble_sprit/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_PizzaJudge[] = INCGFX_U8("graphics/pokemon/pizza_judge/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_PizzaStudent[] = INCGFX_U8("graphics/pokemon/pizza_student/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Ritty[] = INCGFX_U8("graphics/pokemon/ritty/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_SpoiledChibiKid[] = INCGFX_U8("graphics/pokemon/spoiled_chibi_kid/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Sprit[] = INCGFX_U8("graphics/pokemon/sprit/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_TigerClaw[] = INCGFX_U8("graphics/pokemon/tigerclaw/storage_icon.png", ".4bpp");
static const u8 sStorageIcon_Tricky[] = INCGFX_U8("graphics/pokemon/tricky/storage_icon.png", ".4bpp");

static const struct StorageMonIcon sStorageMonIcons[] =
{
    [SPECIES_BABY_CIVILLIAN] = {sStorageIcon_BabyCivillian, 3},
    [SPECIES_BABY_TRICKY] = {sStorageIcon_BabyTricky, 3},
    [SPECIES_BILLY] = {sStorageIcon_Billy, 1},
    [SPECIES_BOGHOST] = {sStorageIcon_Boghost, 1},
    [SPECIES_BOQUEEN] = {sStorageIcon_Boqueen, 0},
    [SPECIES_BOTHANIE] = {sStorageIcon_Bothanie, 1},
    [SPECIES_CHIBI_KID] = {sStorageIcon_ChibiKid, 3},
    [SPECIES_CHIBI_KING] = {sStorageIcon_ChibiKing, 3},
    [SPECIES_CHIBI_MAN] = {sStorageIcon_ChibiMan, 3},
    [SPECIES_CHIBIBUILD] = {sStorageIcon_ChibiBuild, 0},
    [SPECIES_CHIBIKING_BUILDING] = {sStorageIcon_ChibiKingBuilding, 3},
    [SPECIES_CHIBISOCK] = {sStorageIcon_ChibiSock, 3},
    [SPECIES_COSMICCLAW] = {sStorageIcon_Cosmicclaw, 0},
    [SPECIES_CRIME_STEAK] = {sStorageIcon_CrimeSteak, 3},
    [SPECIES_CRIMINAL_STEAK] = {sStorageIcon_CriminalSteak, 3},
    [SPECIES_DONUT_KID] = {sStorageIcon_DonutKid, 0},
    [SPECIES_DONUT_MAN] = {sStorageIcon_DonutMan, 0},
    [SPECIES_DONUT_POLICE] = {sStorageIcon_DonutPolice, 3},
    [SPECIES_KING_SPRIT] = {sStorageIcon_KingSprit, 3},
    [SPECIES_LEGHOST] = {sStorageIcon_Leghost, 1},
    [SPECIES_LEO] = {sStorageIcon_Leo, 1},
    [SPECIES_LEON] = {sStorageIcon_Leon, 1},
    [SPECIES_LILY] = {sStorageIcon_Lily, 3},
    [SPECIES_MAD_SCIENTIST] = {sStorageIcon_MadScientist, 3},
    [SPECIES_NOBLE_SPRIT] = {sStorageIcon_NobleSprit, 3},
    [SPECIES_PIZZA_JUDGE] = {sStorageIcon_PizzaJudge, 3},
    [SPECIES_PIZZA_STUDENT] = {sStorageIcon_PizzaStudent, 3},
    [SPECIES_RITTY] = {sStorageIcon_Ritty, 2},
    [SPECIES_SPOILED_CHIBI_KID] = {sStorageIcon_SpoiledChibiKid, 3},
    [SPECIES_SPRIT] = {sStorageIcon_Sprit, 0},
    [SPECIES_TIGERCLAW] = {sStorageIcon_TigerClaw, 3},
    [SPECIES_TRICKY] = {sStorageIcon_Tricky, 3},
};
