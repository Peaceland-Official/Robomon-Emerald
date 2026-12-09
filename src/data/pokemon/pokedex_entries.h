static const u8 sStarterEvolutionDescription0[] = _("Its raised branches sway in the wind.");
static const u8 sStarterEvolutionDescription1[] = _("Its charred trunk shelters\nflames that burn in both branches.");
static const u8 sStarterEvolutionDescription2[] = _("Bob bounces on its hoop feet\nand waves at passing friends.");
static const u8 sStarterEvolutionDescription3[] = _("Its broad claws let it move heavy\nobjects with surprising care.");
static const u8 sStarterEvolutionDescription4[] = _("Its crown flares up as it readies\na strike with its fiery claws.");
static const u8 sStarterEvolutionDescription5[] = _("Its lightning-shaped hands channel\nelectricity to its claws.");
static const u8 sStarterEvolutionDescription6[] = _("Its soft outline ripples like water\nwhen it moves.");
static const u8 sStarterEvolutionDescription7[] = _("It keeps a low stance as its long\nbody curls around corners.");
static const u8 sStarterEvolutionDescription8[] = _("Its curling tail and closed-eye smile\nare easy to recognize.");
static const u8 sStarterEvolutionDescription9[] = _("It hides a toothy grin beneath\nits broad leafy crown.");

static const u8 sDexText_BoneGuard[] = _("Patrols the prison.\nPadded arms absorb hits.");

static const u8 sDexText_BoneWarden[] = _("Its shield takes hits.\nIts blade clears rubble.");

static const u8 sDexText_BoneKing[] = _("Its crown receives\nthe prison alarms.");

static const u8 sDexText_Undersnake[] = _("Senses rocky paths\nwith its bone arms.");

static const u8 sDexText_Underqueen[] = _("Guides residents home\nin dark tunnels.");

static const u8 sDexText_Maw[] = _("A rusted resident of the\nrealm beyond PeaceLand.");

static const u8 sDexText_LivingMaw[] = _("Maw outside the Rusty\nRealm, free of rust.");

static const u8 sDexText_SacredMaw[] = _("Its eye guides lost\nrobots through the rust.");

static const u8 sDexText_LightMaw[] = _("It lights the paths\nfor newly arrived robots.");

static const u8 sDexText_ShadowMaw[] = _("Its bright eyes watch\nover the darkest paths.");

static const u8 sDexText_Ghostie[] = _("A shy resident that\ndrifts near the castle.");

static const u8 sDexText_GhostKing[] = _("It once seized the\nrealm from its guardian.");

static const u8 sDexText_LegendaryMachine[] = _("The legendary guardian\nof the Rusty Realm.");

static const u8 sDexText_DesertSage[] = _("It rolls across the dunes,\nriding the smallest gusts.");
static const u8 sDexText_DesertSageClaw[] = _("Its branching claws dig in\nwhen a sandstorm sweeps past.");
static const u8 sDexText_DesertSageRealm[] = _("It keeps its balance even\nin the strongest desert winds.");
static const u8 sDexText_DesertSandsOfTime[] = _("The living sand of the Eternal\nDesert. The dunes restore it.");
static const u8 sDexText_ForceLight[] = _("A force of light.\nIt wields a spear.");
static const u8 sDexText_ForceDarkness[] = _("A force of shadow.\nIt bends darkness.");
static const u8 sDexText_ForceNature[] = _("A force of nature.\nIt wields a staff.");
static const u8 sDexText_ForceTechnology[] = _("Its circuits pulse\nwith bright light.");
static const u8 sDexText_ForceChaos[] = _("A force of chaos.\nIts power surges.");
static const u8 sDexText_ForcePeace[] = _("A force of peace.\nIt moves calmly.");
static const u8 sDexText_ForceCreation[] = _("It carries a globe\nof bright power.");
static const u8 sDexText_ForceDestruction[] = _("Its orb crackles\nwith raw power.");
static const u8 sDexText_ForceLife[] = _("This force gives\nlife room to grow.");
static const u8 sDexText_ForceDeath[] = _("It takes a skeletal\nGalactic form.");

static const u8 sDexText_Prowstaff[] = _("A Dark and Psychic robot.");

const struct PokedexEntry gPokedexEntries[NATIONAL_DEX_PROWSTAFF + 1] =
{
    [NATIONAL_DEX_NONE ... NATIONAL_DEX_COUNT] =
    {
        .categoryName = _("UNKNOWN"),
        .height = 0,
        .weight = 0,
        .description = gDummyPokedexText,
        .pokemonScale = 256,
        .pokemonOffset = 0,
        .trainerScale = 256,
        .trainerOffset = 0,
    },

    [NATIONAL_DEX_TREECKO] =
    {
        .categoryName = _("WOOD GECKO"),
        .height = 5,
        .weight = 50,
        .description = gTreeckoPokedexText,
        .pokemonScale = 541,
        .pokemonOffset = 19,
        .trainerScale = 256,
        .trainerOffset = 0,
    },

    [NATIONAL_DEX_ZIGZAGOON] =
    {
        .categoryName = _("TINYRACCOON"),
        .height = 4,
        .weight = 175,
        .description = gZigzagoonPokedexText,
        .pokemonScale = 560,
        .pokemonOffset = 22,
        .trainerScale = 256,
        .trainerOffset = 0,
    },

    [NATIONAL_DEX_ARON] =
    {
        .categoryName = _("IRON ARMOR"),
        .height = 4,
        .weight = 600,
        .description = gAronPokedexText,
        .pokemonScale = 419,
        .pokemonOffset = 23,
        .trainerScale = 256,
        .trainerOffset = 0,
    },

    [NATIONAL_DEX_EREE] =
    {
        .categoryName = _("BRANCH"),
        .description = sStarterEvolutionDescription0,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_FIRE_EREE] =
    {
        .categoryName = _("EMBER TREE"),
        .description = sStarterEvolutionDescription1,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_BOB] =
    {
        .categoryName = _("HOOP"),
        .description = sStarterEvolutionDescription2,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_BORILLA] =
    {
        .categoryName = _("HEAVY CLAW"),
        .description = sStarterEvolutionDescription3,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_FIRECLAW] =
    {
        .categoryName = _("FIRE CLAW"),
        .description = sStarterEvolutionDescription4,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_LIGHTNINGCLAW] =
    {
        .categoryName = _("BOLT CLAW"),
        .description = sStarterEvolutionDescription5,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_WATERCLAW] =
    {
        .categoryName = _("WAVE CLAW"),
        .description = sStarterEvolutionDescription6,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_RIARK] =
    {
        .categoryName = _("CAT"),
        .description = sStarterEvolutionDescription7,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_RIGHT] =
    {
        .categoryName = _("CAT"),
        .description = sStarterEvolutionDescription8,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_OLD_UNOWN_B] =
    {
        .categoryName = _("TREE"),
        .description = sStarterEvolutionDescription9,
        .pokemonScale = 256,
        .trainerScale = 256,
    },
    [NATIONAL_DEX_EVIL_PRINCESS] =
    {
        .categoryName = _("ROBOT"), .description = gDummyPokedexText,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_EVIL_QUEEN] =
    {
        .categoryName = _("ROBOT"), .description = gDummyPokedexText,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_BONE_GUARD] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_BoneGuard,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_BONE_WARDEN] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_BoneWarden,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_BONE_KING] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_BoneKing,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_UNDERSNAKE] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_Undersnake,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_UNDERQUEEN] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_Underqueen,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_MAW] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_Maw,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_LIVING_MAW] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_LivingMaw,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_SACRED_MAW] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_SacredMaw,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_LIGHT_MAW] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_LightMaw,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_SHADOW_MAW] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_ShadowMaw,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_GHOSTIE] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_Ghostie,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_GHOSTKING] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_GhostKing,
        .pokemonScale = 256, .trainerScale = 256,
    },
    [NATIONAL_DEX_WALKER] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_CRAWLER] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_HUNTER] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_PINCER] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FLYER] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_AIR_BITER] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_CORRUPTED_SKELETON] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_CORRUPTED_ONE] = { .categoryName = _("CORRUPTED"), .height = 10, .weight = 100, .description = gDummyPokedexText, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_SAGE] = { .categoryName = _("DRIFTER"), .height = 10, .weight = 100, .description = sDexText_DesertSage, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_SAGECLAW] = { .categoryName = _("DUNE CLAW"), .height = 10, .weight = 100, .description = sDexText_DesertSageClaw, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_SAGE_REALM] = { .categoryName = _("SAND ORBIT"), .height = 10, .weight = 100, .description = sDexText_DesertSageRealm, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_SANDS_OF_TIME] = { .categoryName = _("LIVING SAND"), .height = 10, .weight = 100, .description = sDexText_DesertSandsOfTime, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_LIGHT] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceLight, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_DARKNESS] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceDarkness, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_NATURE] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceNature, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_TECHNOLOGY] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceTechnology, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_CHAOS] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceChaos, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_PEACE] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForcePeace, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_CREATION] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceCreation, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_DESTRUCTION] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceDestruction, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_LIFE] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceLife, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_PROWSTAFF] = { .categoryName = _("ROBOT"), .height = 15, .weight = 760, .description = sDexText_Prowstaff, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_FORCE_DEATH] = { .categoryName = _("FORCE"), .height = 18, .weight = 100, .description = sDexText_ForceDeath, .pokemonScale = 256, .trainerScale = 256 },
    [NATIONAL_DEX_LEGENDARY_MACHINE] =
    {
        .categoryName = _("ROBOT"), .description = sDexText_LegendaryMachine,
        .pokemonScale = 256, .trainerScale = 256,
    },
};
