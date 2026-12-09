#include "global.h"
#include "graphics.h"
#include "mail.h"
#include "palette.h"
#include "pokemon_icon.h"
#include "sprite.h"
#include "constants/pokemon_icon.h"

#define INVALID_ICON_SPECIES SPECIES_OLD_UNOWN_J
#define MON_ICON_VALID_PALETTES 4

struct MonIconSpriteTemplate
{
    const struct OamData *oam;
    const u8 *image;
    const union AnimCmd *const *anims;
    const union AffineAnimCmd *const *affineAnims;
    void (*callback)(struct Sprite *);
    u16 paletteTag;
};

static u8 CreateMonIconSprite(struct MonIconSpriteTemplate *, s16, s16, u8);
static void FreeAndDestroyMonIconSprite_(struct Sprite *sprite);

// CreateSprite retains Sprite::template and Sprite::images after returning.
// Party/box icons used stack-local versions, which become dangling pointers.
// One stable pair per sprite slot also avoids overwriting live icons.
static EWRAM_DATA struct SpriteTemplate sMonIconLiveTemplates[MAX_SPRITES];
static EWRAM_DATA struct SpriteFrameImage sMonIconLiveImages[MAX_SPRITES];

const u8 *const gMonIconTable[] =
{
    [SPECIES_NONE] = gMonIcon_Bulbasaur,
    [SPECIES_BULBASAUR] = gMonIcon_QuestionMark,
    [SPECIES_IVYSAUR] = gMonIcon_QuestionMark,
    [SPECIES_VENUSAUR] = gMonIcon_QuestionMark,
    [SPECIES_CHARMANDER] = gMonIcon_QuestionMark,
    [SPECIES_CHARMELEON] = gMonIcon_QuestionMark,
    [SPECIES_CHARIZARD] = gMonIcon_QuestionMark,
    [SPECIES_SQUIRTLE] = gMonIcon_QuestionMark,
    [SPECIES_WARTORTLE] = gMonIcon_QuestionMark,
    [SPECIES_BLASTOISE] = gMonIcon_QuestionMark,
    [SPECIES_CATERPIE] = gMonIcon_QuestionMark,
    [SPECIES_METAPOD] = gMonIcon_QuestionMark,
    [SPECIES_BUTTERFREE] = gMonIcon_QuestionMark,
    [SPECIES_WEEDLE] = gMonIcon_QuestionMark,
    [SPECIES_KAKUNA] = gMonIcon_QuestionMark,
    [SPECIES_BEEDRILL] = gMonIcon_QuestionMark,
    [SPECIES_PIDGEY] = gMonIcon_QuestionMark,
    [SPECIES_PIDGEOTTO] = gMonIcon_QuestionMark,
    [SPECIES_PIDGEOT] = gMonIcon_QuestionMark,
    [SPECIES_RATTATA] = gMonIcon_QuestionMark,
    [SPECIES_RATICATE] = gMonIcon_QuestionMark,
    [SPECIES_SPEAROW] = gMonIcon_QuestionMark,
    [SPECIES_FEAROW] = gMonIcon_QuestionMark,
    [SPECIES_EKANS] = gMonIcon_QuestionMark,
    [SPECIES_ARBOK] = gMonIcon_QuestionMark,
    [SPECIES_PIKACHU] = gMonIcon_QuestionMark,
    [SPECIES_RAICHU] = gMonIcon_QuestionMark,
    [SPECIES_SANDSHREW] = gMonIcon_QuestionMark,
    [SPECIES_SANDSLASH] = gMonIcon_QuestionMark,
    [SPECIES_NIDORAN_F] = gMonIcon_QuestionMark,
    [SPECIES_NIDORINA] = gMonIcon_QuestionMark,
    [SPECIES_NIDOQUEEN] = gMonIcon_QuestionMark,
    [SPECIES_NIDORAN_M] = gMonIcon_QuestionMark,
    [SPECIES_NIDORINO] = gMonIcon_QuestionMark,
    [SPECIES_NIDOKING] = gMonIcon_QuestionMark,
    [SPECIES_CLEFAIRY] = gMonIcon_QuestionMark,
    [SPECIES_CLEFABLE] = gMonIcon_QuestionMark,
    [SPECIES_VULPIX] = gMonIcon_QuestionMark,
    [SPECIES_NINETALES] = gMonIcon_QuestionMark,
    [SPECIES_JIGGLYPUFF] = gMonIcon_QuestionMark,
    [SPECIES_WIGGLYTUFF] = gMonIcon_QuestionMark,
    [SPECIES_ZUBAT] = gMonIcon_QuestionMark,
    [SPECIES_GOLBAT] = gMonIcon_QuestionMark,
    [SPECIES_ODDISH] = gMonIcon_QuestionMark,
    [SPECIES_GLOOM] = gMonIcon_QuestionMark,
    [SPECIES_VILEPLUME] = gMonIcon_QuestionMark,
    [SPECIES_PARAS] = gMonIcon_QuestionMark,
    [SPECIES_PARASECT] = gMonIcon_QuestionMark,
    [SPECIES_VENONAT] = gMonIcon_QuestionMark,
    [SPECIES_VENOMOTH] = gMonIcon_QuestionMark,
    [SPECIES_DIGLETT] = gMonIcon_QuestionMark,
    [SPECIES_DUGTRIO] = gMonIcon_QuestionMark,
    [SPECIES_MEOWTH] = gMonIcon_QuestionMark,
    [SPECIES_PERSIAN] = gMonIcon_QuestionMark,
    [SPECIES_PSYDUCK] = gMonIcon_QuestionMark,
    [SPECIES_GOLDUCK] = gMonIcon_QuestionMark,
    [SPECIES_MANKEY] = gMonIcon_QuestionMark,
    [SPECIES_PRIMEAPE] = gMonIcon_QuestionMark,
    [SPECIES_GROWLITHE] = gMonIcon_QuestionMark,
    [SPECIES_ARCANINE] = gMonIcon_QuestionMark,
    [SPECIES_POLIWAG] = gMonIcon_QuestionMark,
    [SPECIES_POLIWHIRL] = gMonIcon_QuestionMark,
    [SPECIES_POLIWRATH] = gMonIcon_QuestionMark,
    [SPECIES_ABRA] = gMonIcon_QuestionMark,
    [SPECIES_KADABRA] = gMonIcon_QuestionMark,
    [SPECIES_ALAKAZAM] = gMonIcon_QuestionMark,
    [SPECIES_MACHOP] = gMonIcon_QuestionMark,
    [SPECIES_MACHOKE] = gMonIcon_QuestionMark,
    [SPECIES_MACHAMP] = gMonIcon_QuestionMark,
    [SPECIES_BELLSPROUT] = gMonIcon_QuestionMark,
    [SPECIES_WEEPINBELL] = gMonIcon_QuestionMark,
    [SPECIES_VICTREEBEL] = gMonIcon_QuestionMark,
    [SPECIES_TENTACOOL] = gMonIcon_QuestionMark,
    [SPECIES_TENTACRUEL] = gMonIcon_QuestionMark,
    [SPECIES_GEODUDE] = gMonIcon_QuestionMark,
    [SPECIES_GRAVELER] = gMonIcon_QuestionMark,
    [SPECIES_GOLEM] = gMonIcon_QuestionMark,
    [SPECIES_PONYTA] = gMonIcon_QuestionMark,
    [SPECIES_RAPIDASH] = gMonIcon_QuestionMark,
    [SPECIES_SLOWPOKE] = gMonIcon_QuestionMark,
    [SPECIES_SLOWBRO] = gMonIcon_QuestionMark,
    [SPECIES_MAGNEMITE] = gMonIcon_QuestionMark,
    [SPECIES_MAGNETON] = gMonIcon_QuestionMark,
    [SPECIES_FARFETCHD] = gMonIcon_QuestionMark,
    [SPECIES_DODUO] = gMonIcon_QuestionMark,
    [SPECIES_DODRIO] = gMonIcon_QuestionMark,
    [SPECIES_SEEL] = gMonIcon_QuestionMark,
    [SPECIES_DEWGONG] = gMonIcon_QuestionMark,
    [SPECIES_GRIMER] = gMonIcon_QuestionMark,
    [SPECIES_MUK] = gMonIcon_QuestionMark,
    [SPECIES_SHELLDER] = gMonIcon_QuestionMark,
    [SPECIES_CLOYSTER] = gMonIcon_QuestionMark,
    [SPECIES_GASTLY] = gMonIcon_QuestionMark,
    [SPECIES_HAUNTER] = gMonIcon_QuestionMark,
    [SPECIES_GENGAR] = gMonIcon_QuestionMark,
    [SPECIES_ONIX] = gMonIcon_QuestionMark,
    [SPECIES_DROWZEE] = gMonIcon_QuestionMark,
    [SPECIES_HYPNO] = gMonIcon_QuestionMark,
    [SPECIES_KRABBY] = gMonIcon_QuestionMark,
    [SPECIES_KINGLER] = gMonIcon_QuestionMark,
    [SPECIES_VOLTORB] = gMonIcon_QuestionMark,
    [SPECIES_ELECTRODE] = gMonIcon_QuestionMark,
    [SPECIES_EXEGGCUTE] = gMonIcon_QuestionMark,
    [SPECIES_EXEGGUTOR] = gMonIcon_QuestionMark,
    [SPECIES_CUBONE] = gMonIcon_QuestionMark,
    [SPECIES_MAROWAK] = gMonIcon_QuestionMark,
    [SPECIES_HITMONLEE] = gMonIcon_QuestionMark,
    [SPECIES_HITMONCHAN] = gMonIcon_QuestionMark,
    [SPECIES_LICKITUNG] = gMonIcon_QuestionMark,
    [SPECIES_KOFFING] = gMonIcon_QuestionMark,
    [SPECIES_WEEZING] = gMonIcon_QuestionMark,
    [SPECIES_RHYHORN] = gMonIcon_QuestionMark,
    [SPECIES_RHYDON] = gMonIcon_QuestionMark,
    [SPECIES_CHANSEY] = gMonIcon_QuestionMark,
    [SPECIES_TANGELA] = gMonIcon_QuestionMark,
    [SPECIES_KANGASKHAN] = gMonIcon_QuestionMark,
    [SPECIES_HORSEA] = gMonIcon_QuestionMark,
    [SPECIES_SEADRA] = gMonIcon_QuestionMark,
    [SPECIES_GOLDEEN] = gMonIcon_QuestionMark,
    [SPECIES_SEAKING] = gMonIcon_QuestionMark,
    [SPECIES_STARYU] = gMonIcon_QuestionMark,
    [SPECIES_STARMIE] = gMonIcon_QuestionMark,
    [SPECIES_MR_MIME] = gMonIcon_QuestionMark,
    [SPECIES_SCYTHER] = gMonIcon_QuestionMark,
    [SPECIES_JYNX] = gMonIcon_QuestionMark,
    [SPECIES_ELECTABUZZ] = gMonIcon_QuestionMark,
    [SPECIES_MAGMAR] = gMonIcon_QuestionMark,
    [SPECIES_PINSIR] = gMonIcon_QuestionMark,
    [SPECIES_TAUROS] = gMonIcon_QuestionMark,
    [SPECIES_MAGIKARP] = gMonIcon_QuestionMark,
    [SPECIES_GYARADOS] = gMonIcon_QuestionMark,
    [SPECIES_LAPRAS] = gMonIcon_QuestionMark,
    [SPECIES_DITTO] = gMonIcon_QuestionMark,
    [SPECIES_EEVEE] = gMonIcon_QuestionMark,
    [SPECIES_VAPOREON] = gMonIcon_QuestionMark,
    [SPECIES_JOLTEON] = gMonIcon_QuestionMark,
    [SPECIES_FLAREON] = gMonIcon_QuestionMark,
    [SPECIES_PORYGON] = gMonIcon_QuestionMark,
    [SPECIES_OMANYTE] = gMonIcon_QuestionMark,
    [SPECIES_OMASTAR] = gMonIcon_QuestionMark,
    [SPECIES_KABUTO] = gMonIcon_QuestionMark,
    [SPECIES_KABUTOPS] = gMonIcon_QuestionMark,
    [SPECIES_AERODACTYL] = gMonIcon_QuestionMark,
    [SPECIES_SNORLAX] = gMonIcon_QuestionMark,
    [SPECIES_ARTICUNO] = gMonIcon_QuestionMark,
    [SPECIES_ZAPDOS] = gMonIcon_QuestionMark,
    [SPECIES_MOLTRES] = gMonIcon_QuestionMark,
    [SPECIES_DRATINI] = gMonIcon_QuestionMark,
    [SPECIES_DRAGONAIR] = gMonIcon_QuestionMark,
    [SPECIES_DRAGONITE] = gMonIcon_QuestionMark,
    [SPECIES_MEWTWO] = gMonIcon_QuestionMark,
    [SPECIES_MEW] = gMonIcon_QuestionMark,
    [SPECIES_CHIKORITA] = gMonIcon_QuestionMark,
    [SPECIES_BAYLEEF] = gMonIcon_QuestionMark,
    [SPECIES_MEGANIUM] = gMonIcon_QuestionMark,
    [SPECIES_CYNDAQUIL] = gMonIcon_QuestionMark,
    [SPECIES_QUILAVA] = gMonIcon_QuestionMark,
    [SPECIES_TYPHLOSION] = gMonIcon_QuestionMark,
    [SPECIES_TOTODILE] = gMonIcon_QuestionMark,
    [SPECIES_CROCONAW] = gMonIcon_QuestionMark,
    [SPECIES_FERALIGATR] = gMonIcon_QuestionMark,
    [SPECIES_SENTRET] = gMonIcon_QuestionMark,
    [SPECIES_FURRET] = gMonIcon_QuestionMark,
    [SPECIES_HOOTHOOT] = gMonIcon_QuestionMark,
    [SPECIES_NOCTOWL] = gMonIcon_QuestionMark,
    [SPECIES_LEDYBA] = gMonIcon_QuestionMark,
    [SPECIES_LEDIAN] = gMonIcon_QuestionMark,
    [SPECIES_SPINARAK] = gMonIcon_QuestionMark,
    [SPECIES_ARIADOS] = gMonIcon_QuestionMark,
    [SPECIES_CROBAT] = gMonIcon_QuestionMark,
    [SPECIES_CHINCHOU] = gMonIcon_QuestionMark,
    [SPECIES_LANTURN] = gMonIcon_QuestionMark,
    [SPECIES_PICHU] = gMonIcon_QuestionMark,
    [SPECIES_CLEFFA] = gMonIcon_QuestionMark,
    [SPECIES_IGGLYBUFF] = gMonIcon_QuestionMark,
    [SPECIES_TOGEPI] = gMonIcon_QuestionMark,
    [SPECIES_TOGETIC] = gMonIcon_QuestionMark,
    [SPECIES_NATU] = gMonIcon_QuestionMark,
    [SPECIES_XATU] = gMonIcon_QuestionMark,
    [SPECIES_MAREEP] = gMonIcon_QuestionMark,
    [SPECIES_FLAAFFY] = gMonIcon_QuestionMark,
    [SPECIES_AMPHAROS] = gMonIcon_QuestionMark,
    [SPECIES_BELLOSSOM] = gMonIcon_QuestionMark,
    [SPECIES_MARILL] = gMonIcon_QuestionMark,
    [SPECIES_AZUMARILL] = gMonIcon_QuestionMark,
    [SPECIES_SUDOWOODO] = gMonIcon_QuestionMark,
    [SPECIES_POLITOED] = gMonIcon_QuestionMark,
    [SPECIES_HOPPIP] = gMonIcon_QuestionMark,
    [SPECIES_SKIPLOOM] = gMonIcon_QuestionMark,
    [SPECIES_JUMPLUFF] = gMonIcon_QuestionMark,
    [SPECIES_AIPOM] = gMonIcon_QuestionMark,
    [SPECIES_SUNKERN] = gMonIcon_QuestionMark,
    [SPECIES_SUNFLORA] = gMonIcon_QuestionMark,
    [SPECIES_YANMA] = gMonIcon_QuestionMark,
    [SPECIES_WOOPER] = gMonIcon_QuestionMark,
    [SPECIES_QUAGSIRE] = gMonIcon_QuestionMark,
    [SPECIES_ESPEON] = gMonIcon_QuestionMark,
    [SPECIES_UMBREON] = gMonIcon_QuestionMark,
    [SPECIES_MURKROW] = gMonIcon_QuestionMark,
    [SPECIES_SLOWKING] = gMonIcon_QuestionMark,
    [SPECIES_MISDREAVUS] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN] = gMonIcon_QuestionMark,
    [SPECIES_WOBBUFFET] = gMonIcon_QuestionMark,
    [SPECIES_GIRAFARIG] = gMonIcon_QuestionMark,
    [SPECIES_PINECO] = gMonIcon_QuestionMark,
    [SPECIES_FORRETRESS] = gMonIcon_QuestionMark,
    [SPECIES_DUNSPARCE] = gMonIcon_QuestionMark,
    [SPECIES_GLIGAR] = gMonIcon_QuestionMark,
    [SPECIES_STEELIX] = gMonIcon_QuestionMark,
    [SPECIES_SNUBBULL] = gMonIcon_QuestionMark,
    [SPECIES_GRANBULL] = gMonIcon_QuestionMark,
    [SPECIES_QWILFISH] = gMonIcon_QuestionMark,
    [SPECIES_SCIZOR] = gMonIcon_QuestionMark,
    [SPECIES_SHUCKLE] = gMonIcon_QuestionMark,
    [SPECIES_HERACROSS] = gMonIcon_QuestionMark,
    [SPECIES_SNEASEL] = gMonIcon_QuestionMark,
    [SPECIES_TEDDIURSA] = gMonIcon_QuestionMark,
    [SPECIES_URSARING] = gMonIcon_QuestionMark,
    [SPECIES_SLUGMA] = gMonIcon_QuestionMark,
    [SPECIES_MAGCARGO] = gMonIcon_QuestionMark,
    [SPECIES_SWINUB] = gMonIcon_QuestionMark,
    [SPECIES_PILOSWINE] = gMonIcon_QuestionMark,
    [SPECIES_CORSOLA] = gMonIcon_QuestionMark,
    [SPECIES_REMORAID] = gMonIcon_QuestionMark,
    [SPECIES_OCTILLERY] = gMonIcon_QuestionMark,
    [SPECIES_DELIBIRD] = gMonIcon_QuestionMark,
    [SPECIES_MANTINE] = gMonIcon_QuestionMark,
    [SPECIES_SKARMORY] = gMonIcon_QuestionMark,
    [SPECIES_HOUNDOUR] = gMonIcon_QuestionMark,
    [SPECIES_HOUNDOOM] = gMonIcon_QuestionMark,
    [SPECIES_KINGDRA] = gMonIcon_QuestionMark,
    [SPECIES_PHANPY] = gMonIcon_QuestionMark,
    [SPECIES_DONPHAN] = gMonIcon_QuestionMark,
    [SPECIES_PORYGON2] = gMonIcon_QuestionMark,
    [SPECIES_STANTLER] = gMonIcon_QuestionMark,
    [SPECIES_SMEARGLE] = gMonIcon_QuestionMark,
    [SPECIES_TYROGUE] = gMonIcon_QuestionMark,
    [SPECIES_HITMONTOP] = gMonIcon_QuestionMark,
    [SPECIES_SMOOCHUM] = gMonIcon_QuestionMark,
    [SPECIES_ELEKID] = gMonIcon_QuestionMark,
    [SPECIES_MAGBY] = gMonIcon_QuestionMark,
    [SPECIES_MILTANK] = gMonIcon_QuestionMark,
    [SPECIES_BLISSEY] = gMonIcon_QuestionMark,
    [SPECIES_RAIKOU] = gMonIcon_QuestionMark,
    [SPECIES_ENTEI] = gMonIcon_QuestionMark,
    [SPECIES_SUICUNE] = gMonIcon_QuestionMark,
    [SPECIES_LARVITAR] = gMonIcon_QuestionMark,
    [SPECIES_PUPITAR] = gMonIcon_QuestionMark,
    [SPECIES_TYRANITAR] = gMonIcon_QuestionMark,
    [SPECIES_LUGIA] = gMonIcon_QuestionMark,
    [SPECIES_HO_OH] = gMonIcon_QuestionMark,
    [SPECIES_CELEBI] = gMonIcon_QuestionMark,
    [SPECIES_OLD_UNOWN_B] = gMonIcon_StarterWatchereeOfficialNormal,
    [SPECIES_OLD_UNOWN_C] = gMonIcon_TheController,
    [SPECIES_OLD_UNOWN_D] = gMonIcon_Civillian,
    [SPECIES_PROWER] = gMonIcon_Prower,
    [SPECIES_BEAST_PROWER] = gMonIcon_BeastPrower,
    [SPECIES_JULIET] = gMonIcon_Juliet,
    [SPECIES_JULITHRA] = gMonIcon_Julithra,
    [SPECIES_CHANCELLOR] = gMonIcon_Chancellor,
    [SPECIES_SHADOW] = gMonIcon_Shadow,
    [SPECIES_LEO] = gMonIcon_Leo,
    [SPECIES_LEON] = gMonIcon_Leon,
    [SPECIES_LEGHOST] = gMonIcon_Leghost,
    [SPECIES_BOTHANIE] = gMonIcon_Bothanie,
    [SPECIES_BOQUEEN] = gMonIcon_Boqueen,
    [SPECIES_BOGHOST] = gMonIcon_Boghost,
    [SPECIES_SPRIT] = gMonIcon_Sprit,
    [SPECIES_NOBLE_SPRIT] = gMonIcon_NobleSprit,
    [SPECIES_KING_SPRIT] = gMonIcon_KingSprit,
    [SPECIES_BABY_CIVILLIAN] = gMonIcon_BabyCivillian,
    [SPECIES_BABY_TRICKY] = gMonIcon_BabyTricky,
    [SPECIES_TRICKY] = gMonIcon_Tricky,
    [SPECIES_CHIBI_KID] = gMonIcon_ChibiKid,
    [SPECIES_CHIBI_MAN] = gMonIcon_ChibiMan,
    [SPECIES_SPOILED_CHIBI_KID] = gMonIcon_SpoiledChibiKid,
    [SPECIES_CHIBI_KING] = gMonIcon_ChibiKing,
    [SPECIES_TREECKO] = gMonIcon_Treecko,
    [SPECIES_GROVYLE] = gMonIcon_QuestionMark,
    [SPECIES_EREE] = gMonIcon_StarterEreeEvolutionNormal,
    [SPECIES_SCEPTILE] = gMonIcon_QuestionMark,
    [SPECIES_FIRE_EREE] = gMonIcon_StarterFireEreeNormal,
    [SPECIES_CHIBIBUILD] = gMonIcon_ChibiBuild,
    [SPECIES_CHIBISOCK] = gMonIcon_ChibiSock,
    [SPECIES_CHIBIKING_BUILDING] = gMonIcon_ChibiKingBuilding,
    [SPECIES_MUDKIP] = gMonIcon_QuestionMark,
    [SPECIES_MARSHTOMP] = gMonIcon_QuestionMark,
    [SPECIES_SWAMPERT] = gMonIcon_QuestionMark,
    [SPECIES_RITTY] = gMonIcon_StarterRittyNormal,
    [SPECIES_LILY] = gMonIcon_Lily,
    [SPECIES_ZIGZAGOON] = gMonIcon_Zigzagoon,
    [SPECIES_LINOONE] = gMonIcon_QuestionMark,
    [SPECIES_BOB] = gMonIcon_StarterBobNormal,
    [SPECIES_MAD_SCIENTIST] = gMonIcon_MadScientist,
    [SPECIES_DONUT_KID] = gMonIcon_DonutKid,
    [SPECIES_DONUT_MAN] = gMonIcon_DonutMan,
    [SPECIES_DONUT_POLICE] = gMonIcon_DonutPolice,
    [SPECIES_PIZZA_STUDENT] = gMonIcon_PizzaStudent,
    [SPECIES_LOTAD] = gMonIcon_QuestionMark,
    [SPECIES_PIZZA_JUDGE] = gMonIcon_PizzaJudge,
    [SPECIES_CRIME_STEAK] = gMonIcon_CrimeSteak,
    [SPECIES_CRIMINAL_STEAK] = gMonIcon_CriminalSteak,
    [SPECIES_TIGERCLAW] = gMonIcon_StarterTigerclawNormal,
    [SPECIES_COSMICCLAW] = gMonIcon_Cosmicclaw,
    [ROBOMON_ART_COSMICCLAW] = gMonIcon_CosmicClawShiny,
    [SPECIES_BILLY] = gMonIcon_Billy,
    [SPECIES_NINJASK] = gMonIcon_QuestionMark,
    [SPECIES_FIRECLAW] = gMonIcon_StarterFireclawNormal,
    [SPECIES_SHEDINJA] = gMonIcon_QuestionMark,
    [SPECIES_LIGHTNINGCLAW] = gMonIcon_StarterLightningclawNormal,
    [SPECIES_TAILLOW] = gMonIcon_QuestionMark,
    [SPECIES_WATERCLAW] = gMonIcon_StarterWaterclawNormal,
    [SPECIES_SWELLOW] = gMonIcon_QuestionMark,
    [SPECIES_RIARK] = gMonIcon_StarterRiarkNormal,
    [SPECIES_SHROOMISH] = gMonIcon_QuestionMark,
    [SPECIES_RIGHT] = gMonIcon_StarterRightNormal,
    [SPECIES_BRELOOM] = gMonIcon_QuestionMark,
    [SPECIES_SPINDA] = gMonIcon_QuestionMark,
    [SPECIES_WINGULL] = gMonIcon_QuestionMark,
    [SPECIES_PELIPPER] = gMonIcon_QuestionMark,
    [SPECIES_SURSKIT] = gMonIcon_QuestionMark,
    [SPECIES_MASQUERAIN] = gMonIcon_QuestionMark,
    [SPECIES_WAILMER] = gMonIcon_QuestionMark,
    [SPECIES_WAILORD] = gMonIcon_QuestionMark,
    [SPECIES_SKITTY] = gMonIcon_QuestionMark,
    [SPECIES_DELCATTY] = gMonIcon_QuestionMark,
    [SPECIES_KECLEON] = gMonIcon_QuestionMark,
    [SPECIES_BALTOY] = gMonIcon_QuestionMark,
    [SPECIES_CLAYDOL] = gMonIcon_QuestionMark,
    [SPECIES_NOSEPASS] = gMonIcon_QuestionMark,
    [SPECIES_TORKOAL] = gMonIcon_QuestionMark,
    [SPECIES_SABLEYE] = gMonIcon_QuestionMark,
    [SPECIES_BARBOACH] = gMonIcon_QuestionMark,
    [SPECIES_WHISCASH] = gMonIcon_QuestionMark,
    [SPECIES_LUVDISC] = gMonIcon_QuestionMark,
    [SPECIES_CORPHISH] = gMonIcon_QuestionMark,
    [SPECIES_CRAWDAUNT] = gMonIcon_QuestionMark,
    [SPECIES_FEEBAS] = gMonIcon_QuestionMark,
    [SPECIES_MILOTIC] = gMonIcon_QuestionMark,
    [SPECIES_CARVANHA] = gMonIcon_QuestionMark,
    [SPECIES_SHARPEDO] = gMonIcon_QuestionMark,
    [SPECIES_TRAPINCH] = gMonIcon_QuestionMark,
    [SPECIES_VIBRAVA] = gMonIcon_QuestionMark,
    [SPECIES_FLYGON] = gMonIcon_QuestionMark,
    [SPECIES_MAKUHITA] = gMonIcon_QuestionMark,
    [SPECIES_HARIYAMA] = gMonIcon_QuestionMark,
    [SPECIES_ELECTRIKE] = gMonIcon_QuestionMark,
    [SPECIES_MANECTRIC] = gMonIcon_QuestionMark,
    [SPECIES_NUMEL] = gMonIcon_QuestionMark,
    [SPECIES_CAMERUPT] = gMonIcon_QuestionMark,
    [SPECIES_SPHEAL] = gMonIcon_QuestionMark,
    [SPECIES_SEALEO] = gMonIcon_QuestionMark,
    [SPECIES_WALREIN] = gMonIcon_QuestionMark,
    [SPECIES_CACNEA] = gMonIcon_QuestionMark,
    [SPECIES_CACTURNE] = gMonIcon_QuestionMark,
    [SPECIES_SNORUNT] = gMonIcon_QuestionMark,
    [SPECIES_GLALIE] = gMonIcon_QuestionMark,
    [SPECIES_LUNATONE] = gMonIcon_QuestionMark,
    [SPECIES_SOLROCK] = gMonIcon_QuestionMark,
    [SPECIES_AZURILL] = gMonIcon_QuestionMark,
    [SPECIES_SPOINK] = gMonIcon_QuestionMark,
    [SPECIES_GRUMPIG] = gMonIcon_QuestionMark,
    [SPECIES_PLUSLE] = gMonIcon_QuestionMark,
    [SPECIES_MINUN] = gMonIcon_QuestionMark,
    [SPECIES_MAWILE] = gMonIcon_QuestionMark,
    [SPECIES_MEDITITE] = gMonIcon_QuestionMark,
    [SPECIES_MEDICHAM] = gMonIcon_QuestionMark,
    [SPECIES_SWABLU] = gMonIcon_QuestionMark,
    [SPECIES_ALTARIA] = gMonIcon_QuestionMark,
    [SPECIES_WYNAUT] = gMonIcon_QuestionMark,
    [SPECIES_DUSKULL] = gMonIcon_QuestionMark,
    [SPECIES_DUSCLOPS] = gMonIcon_QuestionMark,
    [SPECIES_ROSELIA] = gMonIcon_QuestionMark,
    [SPECIES_SLAKOTH] = gMonIcon_QuestionMark,
    [SPECIES_VIGOROTH] = gMonIcon_QuestionMark,
    [SPECIES_BORILLA] = gMonIcon_StarterBorillaNormal,
    [SPECIES_SLAKING] = gMonIcon_QuestionMark,
    [SPECIES_GULPIN] = gMonIcon_QuestionMark,
    [SPECIES_SWALOT] = gMonIcon_QuestionMark,
    [SPECIES_TROPIUS] = gMonIcon_QuestionMark,
    [SPECIES_WHISMUR] = gMonIcon_QuestionMark,
    [SPECIES_LOUDRED] = gMonIcon_QuestionMark,
    [SPECIES_EXPLOUD] = gMonIcon_QuestionMark,
    [SPECIES_CLAMPERL] = gMonIcon_QuestionMark,
    [SPECIES_HUNTAIL] = gMonIcon_QuestionMark,
    [SPECIES_GOREBYSS] = gMonIcon_QuestionMark,
    [SPECIES_ABSOL] = gMonIcon_QuestionMark,
    [SPECIES_SHUPPET] = gMonIcon_QuestionMark,
    [SPECIES_BANETTE] = gMonIcon_QuestionMark,
    [SPECIES_SEVIPER] = gMonIcon_QuestionMark,
    [SPECIES_ZANGOOSE] = gMonIcon_QuestionMark,
    [SPECIES_RELICANTH] = gMonIcon_QuestionMark,
    [SPECIES_ARON] = gMonIcon_Aron,
    [SPECIES_LAIRON] = gMonIcon_QuestionMark,
    [SPECIES_AGGRON] = gMonIcon_QuestionMark,
    [SPECIES_CASTFORM] = gMonIcon_QuestionMark,
    [SPECIES_VOLBEAT] = gMonIcon_QuestionMark,
    [SPECIES_ILLUMISE] = gMonIcon_QuestionMark,
    [SPECIES_LILEEP] = gMonIcon_QuestionMark,
    [SPECIES_CRADILY] = gMonIcon_QuestionMark,
    [SPECIES_ANORITH] = gMonIcon_QuestionMark,
    [SPECIES_ARMALDO] = gMonIcon_QuestionMark,
    [SPECIES_RALTS] = gMonIcon_QuestionMark,
    [SPECIES_KIRLIA] = gMonIcon_QuestionMark,
    [SPECIES_GARDEVOIR] = gMonIcon_QuestionMark,
    [SPECIES_BAGON] = gMonIcon_QuestionMark,
    [SPECIES_SHELGON] = gMonIcon_QuestionMark,
    [SPECIES_SALAMENCE] = gMonIcon_QuestionMark,
    [SPECIES_BELDUM] = gMonIcon_QuestionMark,
    [SPECIES_METANG] = gMonIcon_QuestionMark,
    [SPECIES_METAGROSS] = gMonIcon_QuestionMark,
    [SPECIES_REGIROCK] = gMonIcon_QuestionMark,
    [SPECIES_REGICE] = gMonIcon_QuestionMark,
    [SPECIES_REGISTEEL] = gMonIcon_QuestionMark,
    [SPECIES_KYOGRE] = gMonIcon_QuestionMark,
    [SPECIES_GROUDON] = gMonIcon_QuestionMark,
    [SPECIES_RAYQUAZA] = gMonIcon_QuestionMark,
    [SPECIES_LATIAS] = gMonIcon_QuestionMark,
    [SPECIES_LATIOS] = gMonIcon_QuestionMark,
    [SPECIES_JIRACHI] = gMonIcon_QuestionMark,
    [SPECIES_DEOXYS] = gMonIcon_QuestionMark,
    [SPECIES_CHIMECHO] = gMonIcon_QuestionMark,
    [SPECIES_EGG] = gMonIcon_Egg,
    [SPECIES_UNOWN_B] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_C] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_D] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_E] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_F] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_G] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_H] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_I] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_J] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_K] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_L] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_M] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_N] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_O] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_P] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_Q] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_R] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_S] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_T] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_U] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_V] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_W] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_X] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_Y] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_Z] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_EMARK] = gMonIcon_QuestionMark,
    [SPECIES_UNOWN_QMARK] = gMonIcon_QuestionMark,
    [ROBOMON_ART_ARON] = gMonIcon_StarterAronShiny,
    [ROBOMON_ART_BILLY] = gMonIcon_StarterBillyShiny,
    [ROBOMON_ART_TIGERCLAW] = gMonIcon_StarterTigerclawShiny,
    [ROBOMON_ART_FIRECLAW] = gMonIcon_StarterFireclawShiny,
    [ROBOMON_ART_LIGHTNINGCLAW] = gMonIcon_StarterLightningclawShiny,
    [ROBOMON_ART_WATERCLAW] = gMonIcon_StarterWaterclawShiny,
    [ROBOMON_ART_ZIGZAGOON] = gMonIcon_StarterZigzagoonShiny,
    [ROBOMON_ART_BOB] = gMonIcon_StarterBobShiny,
    [ROBOMON_ART_BORILLA] = gMonIcon_StarterBorillaShiny,
    [ROBOMON_ART_TREECKO] = gMonIcon_StarterTreeckoShiny,
    [ROBOMON_ART_EREE_EVOLUTION] = gMonIcon_StarterEreeEvolutionShiny,
    [ROBOMON_ART_WATCHEREE_OFFICIAL] = gMonIcon_StarterWatchereeOfficialShiny,
    [ROBOMON_ART_FIRE_EREE] = gMonIcon_StarterFireEreeShiny,
    [ROBOMON_ART_RITTY] = gMonIcon_StarterRittyShiny,
    [ROBOMON_ART_RIARK] = gMonIcon_StarterRiarkShiny,
    [ROBOMON_ART_RIGHT] = gMonIcon_StarterRightShiny,
    [SPECIES_EVIL_PRINCESS] = gMonIcon_EvilPrincessNormal,
    [SPECIES_EVIL_QUEEN] = gMonIcon_EvilQueenNormal,
    [ROBOMON_ART_EVIL_PRINCESS] = gMonIcon_EvilPrincessShiny,
    [ROBOMON_ART_EVIL_QUEEN] = gMonIcon_EvilQueenShiny,
    [SPECIES_BONE_GUARD] = gMonIcon_BoneGuard,
    [SPECIES_BONE_WARDEN] = gMonIcon_BoneWarden,
    [SPECIES_BONE_KING] = gMonIcon_BoneKing,
    [SPECIES_UNDERSNAKE] = gMonIcon_Undersnake,
    [SPECIES_UNDERQUEEN] = gMonIcon_Underqueen,
    [SPECIES_MAW] = gMonIcon_Maw,
    [SPECIES_LIVING_MAW] = gMonIcon_LivingMaw,
    [SPECIES_SACRED_MAW] = gMonIcon_SacredMaw,
    [SPECIES_LIGHT_MAW] = gMonIcon_LightMaw,
    [SPECIES_SHADOW_MAW] = gMonIcon_ShadowMaw,
    [SPECIES_GHOSTIE] = gMonIcon_Ghostie,
    [SPECIES_GHOSTKING] = gMonIcon_GhostKing,
    [SPECIES_WALKER] = gMonIcon_Walker,
    [SPECIES_CRAWLER] = gMonIcon_Crawler,
    [SPECIES_HUNTER] = gMonIcon_Hunter,
    [SPECIES_PINCER] = gMonIcon_Pincer,
    [SPECIES_FLYER] = gMonIcon_Flyer,
    [SPECIES_AIR_BITER] = gMonIcon_AirBiter,
    [SPECIES_CORRUPTED_SKELETON] = gMonIcon_CorruptedSkeleton,
    [SPECIES_CORRUPTED_ONE] = gMonIcon_CorruptedOne,
    [SPECIES_SAGE] = gMonIcon_Sage,
    [SPECIES_SAGECLAW] = gMonIcon_SageClaw,
    [SPECIES_SAGE_REALM] = gMonIcon_SageRealm,
    [SPECIES_SANDS_OF_TIME] = gMonIcon_SandsOfTime,
    [SPECIES_FORCE_LIGHT] = gMonIcon_ForceLight,
    [SPECIES_FORCE_DARKNESS] = gMonIcon_ForceDarkness,
    [SPECIES_FORCE_NATURE] = gMonIcon_ForceNature,
    [SPECIES_FORCE_TECHNOLOGY] = gMonIcon_ForceTechnology,
    [SPECIES_FORCE_CHAOS] = gMonIcon_ForceChaos,
    [SPECIES_FORCE_PEACE] = gMonIcon_ForcePeace,
    [SPECIES_FORCE_CREATION] = gMonIcon_ForceCreation,
    [SPECIES_FORCE_DESTRUCTION] = gMonIcon_ForceDestruction,
    [SPECIES_FORCE_LIFE] = gMonIcon_ForceLife,
    [SPECIES_FORCE_DEATH] = gMonIcon_ForceDeath,
    [SPECIES_GALACTIC_LIGHT] = gMonIcon_GalacticLight,
    [SPECIES_GALACTIC_DARKNESS] = gMonIcon_GalacticDarkness,
    [SPECIES_GALACTIC_NATURE] = gMonIcon_GalacticNature,
    [SPECIES_GALACTIC_TECHNOLOGY] = gMonIcon_GalacticTechnology,
    [SPECIES_GALACTIC_CHAOS] = gMonIcon_GalacticChaos,
    [SPECIES_GALACTIC_PEACE] = gMonIcon_GalacticPeace,
    [SPECIES_GALACTIC_CREATION] = gMonIcon_GalacticCreation,
    [SPECIES_GALACTIC_DESTRUCTION] = gMonIcon_GalacticDestruction,
    [SPECIES_GALACTIC_LIFE] = gMonIcon_GalacticLife,
    [SPECIES_GALACTIC_DEATH] = gMonIcon_GalacticDeath,
    [SPECIES_PROWSTAFF] = gMonIcon_Prowstaff,
    [SPECIES_LEGENDARY_MACHINE] = gMonIcon_LegendaryMachine,
};

const u8 gMonIconPaletteIndices[] =
{
    [SPECIES_NONE] = 0,
    [SPECIES_OLD_UNOWN_B] = 1,
    [SPECIES_OLD_UNOWN_C] = 2, // Match Zigzagoon's fixed icon palette used by THE CONTROLLER icon
    [SPECIES_CIVILLIAN] = 3,
    [SPECIES_CHIBI_KID] = 3,
    [SPECIES_CHIBI_MAN] = 3,
    [SPECIES_SPOILED_CHIBI_KID] = 3,
    [SPECIES_CHIBI_KING] = 3,
    [SPECIES_CHIBIBUILD] = 3,
    [SPECIES_CHIBISOCK] = 3,
    [SPECIES_CHIBIKING_BUILDING] = 3,
    [SPECIES_RITTY] = 2,
    [SPECIES_DONUT_KID] = 3,
    [SPECIES_DONUT_MAN] = 3,
    [SPECIES_DONUT_POLICE] = 3,
    [SPECIES_PIZZA_STUDENT] = 3,
    [SPECIES_PIZZA_JUDGE] = 3,
    [SPECIES_CRIME_STEAK] = 3,
    [SPECIES_CRIMINAL_STEAK] = 3,
    [SPECIES_COSMICCLAW] = 3,
    [ROBOMON_ART_COSMICCLAW] = 3,
    [SPECIES_LILY] = 3,
    [SPECIES_MAD_SCIENTIST] = 3,
    [SPECIES_TIGERCLAW] = 0,
    [SPECIES_BILLY] = 3,
    [SPECIES_TRICKY] = 3,
    [SPECIES_BABY_TRICKY] = 3,
    [SPECIES_BABY_CIVILLIAN] = 3,
    [SPECIES_PROWER] = 2,
    [SPECIES_BEAST_PROWER] = 2,
    [SPECIES_JULIET] = 1,
    [SPECIES_JULITHRA] = 2,
    [SPECIES_CHANCELLOR] = 0,
    [SPECIES_SHADOW] = 2,
    [SPECIES_OLD_UNOWN_K] = 0,
    [SPECIES_OLD_UNOWN_L] = 0,
    [SPECIES_OLD_UNOWN_M] = 0,
    [SPECIES_OLD_UNOWN_N] = 0,
    [SPECIES_OLD_UNOWN_O] = 0,
    [SPECIES_OLD_UNOWN_P] = 0,
    [SPECIES_OLD_UNOWN_Q] = 0,
    [SPECIES_OLD_UNOWN_R] = 0,
    [SPECIES_OLD_UNOWN_S] = 0,
    [SPECIES_TREECKO] = 1,
    [SPECIES_ZIGZAGOON] = 2,
    [SPECIES_ARON] = 2,
    [SPECIES_EGG] = 1,
    [SPECIES_UNOWN_QMARK] = 0,
    [ROBOMON_ART_ARON] = 0,
    [ROBOMON_ART_BILLY] = 0,
    [ROBOMON_ART_TIGERCLAW] = 0,
    [SPECIES_FIRECLAW] = 1,
    [ROBOMON_ART_FIRECLAW] = 0,
    [SPECIES_LIGHTNINGCLAW] = 0,
    [ROBOMON_ART_LIGHTNINGCLAW] = 0,
    [SPECIES_WATERCLAW] = 0,
    [ROBOMON_ART_WATERCLAW] = 0,
    [ROBOMON_ART_ZIGZAGOON] = 2,
    [SPECIES_BOB] = 0,
    [ROBOMON_ART_BOB] = 1,
    [SPECIES_BORILLA] = 0,
    [ROBOMON_ART_BORILLA] = 1,
    [ROBOMON_ART_TREECKO] = 1,
    [SPECIES_EREE] = 1,
    [ROBOMON_ART_EREE_EVOLUTION] = 0,
    [ROBOMON_ART_WATCHEREE_OFFICIAL] = 0,
    [SPECIES_FIRE_EREE] = 3,
    [ROBOMON_ART_FIRE_EREE] = 0,
    [ROBOMON_ART_RITTY] = 0,
    [SPECIES_RIARK] = 1,
    [ROBOMON_ART_RIARK] = 0,
    [SPECIES_RIGHT] = 1,
    [ROBOMON_ART_RIGHT] = 0,
    [SPECIES_EVIL_PRINCESS] = 2,
    [ROBOMON_ART_EVIL_PRINCESS] = 3,
    [SPECIES_EVIL_QUEEN] = 2,
    [ROBOMON_ART_EVIL_QUEEN] = 3,
    [SPECIES_BONE_GUARD] = 2,
    [SPECIES_BONE_WARDEN] = 0,
    [SPECIES_BONE_KING] = 0,
    [SPECIES_UNDERSNAKE] = 3,
    [SPECIES_UNDERQUEEN] = 3,
    [SPECIES_MAW] = 3,
    [SPECIES_LIVING_MAW] = 0,
    [SPECIES_SACRED_MAW] = 3,
    [SPECIES_LIGHT_MAW] = 3,
    [SPECIES_SHADOW_MAW] = 3,
    [SPECIES_GHOSTIE] = 3,
    [SPECIES_GHOSTKING] = 3,
    [SPECIES_WALKER] = 3,
    [SPECIES_CRAWLER] = 3,
    [SPECIES_HUNTER] = 3,
    [SPECIES_PINCER] = 3,
    [SPECIES_FLYER] = 3,
    [SPECIES_AIR_BITER] = 3,
    [SPECIES_CORRUPTED_SKELETON] = 3,
    [SPECIES_CORRUPTED_ONE] = 3,
    [SPECIES_SAGE] = 0,
    [SPECIES_SAGECLAW] = 1,
    [SPECIES_SAGE_REALM] = 0,
    [SPECIES_SANDS_OF_TIME] = 0,
    [SPECIES_FORCE_LIGHT] = 1,
    [SPECIES_FORCE_DARKNESS] = 2,
    [SPECIES_FORCE_NATURE] = 1,
    [SPECIES_FORCE_TECHNOLOGY] = 1,
    [SPECIES_FORCE_CHAOS] = 1,
    [SPECIES_FORCE_PEACE] = 0,
    [SPECIES_FORCE_CREATION] = 0,
    [SPECIES_FORCE_DESTRUCTION] = 2,
    [SPECIES_FORCE_LIFE] = 1,
    [SPECIES_FORCE_DEATH] = 0,
    [SPECIES_GALACTIC_LIGHT] = 2,
    [SPECIES_GALACTIC_DARKNESS] = 2,
    [SPECIES_GALACTIC_NATURE] = 1,
    [SPECIES_GALACTIC_TECHNOLOGY] = 1,
    [SPECIES_GALACTIC_CHAOS] = 1,
    [SPECIES_GALACTIC_PEACE] = 0,
    [SPECIES_GALACTIC_CREATION] = 0,
    [SPECIES_GALACTIC_DESTRUCTION] = 2,
    [SPECIES_GALACTIC_LIFE] = 1,
    [SPECIES_GALACTIC_DEATH] = 0,
    [SPECIES_PROWSTAFF] = 2,
    [SPECIES_LEGENDARY_MACHINE] = 1,
};

const struct SpritePalette gMonIconPaletteTable[] =
{
    { gMonIconPalettes[0], POKE_ICON_BASE_PAL_TAG + 0 },
    { gMonIconPalettes[1], POKE_ICON_BASE_PAL_TAG + 1 },
    { gMonIconPalettes[2], POKE_ICON_BASE_PAL_TAG + 2 },
    { gMonIconPalettes[3], POKE_ICON_BASE_PAL_TAG + 3 },
};

static const struct OamData sMonIconOamData =
{
    .y = 0,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(32x32),
    .x = 0,
    .size = SPRITE_SIZE(32x32),
    .tileNum = 0,
    .priority = 1,
    .paletteNum = 0,
};

// fastest to slowest

static const union AnimCmd sAnim_0[] =
{
    ANIMCMD_FRAME(0, 6),
    ANIMCMD_FRAME(1, 6),
    ANIMCMD_JUMP(0),
};

static const union AnimCmd sAnim_1[] =
{
    ANIMCMD_FRAME(0, 8),
    ANIMCMD_FRAME(1, 8),
    ANIMCMD_JUMP(0),
};

static const union AnimCmd sAnim_2[] =
{
    ANIMCMD_FRAME(0, 14),
    ANIMCMD_FRAME(1, 14),
    ANIMCMD_JUMP(0),
};

static const union AnimCmd sAnim_3[] =
{
    ANIMCMD_FRAME(0, 22),
    ANIMCMD_FRAME(1, 22),
    ANIMCMD_JUMP(0),
};

static const union AnimCmd sAnim_4[] =
{
    ANIMCMD_FRAME(0, 29),
    ANIMCMD_FRAME(0, 29), // frame 0 is repeated
    ANIMCMD_JUMP(0),
};

static const union AnimCmd *const sMonIconAnims[] =
{
    sAnim_0,
    sAnim_1,
    sAnim_2,
    sAnim_3,
    sAnim_4,
};

static const union AffineAnimCmd sAffineAnim_0[] =
{
    AFFINEANIMCMD_FRAME(0, 0, 0, 10),
    AFFINEANIMCMD_END,
};

static const union AffineAnimCmd sAffineAnim_1[] =
{
    AFFINEANIMCMD_FRAME(-2, -2, 0, 122),
    AFFINEANIMCMD_END,
};

static const union AffineAnimCmd *const sMonIconAffineAnims[] =
{
    sAffineAnim_0,
    sAffineAnim_1,
};

static const u16 sSpriteImageSizes[3][4] =
{
    [ST_OAM_SQUARE] =
    {
        [SPRITE_SIZE(8x8)]   =  8 * 8  / 2,
        [SPRITE_SIZE(16x16)] = 16 * 16 / 2,
        [SPRITE_SIZE(32x32)] = 32 * 32 / 2,
        [SPRITE_SIZE(64x64)] = 64 * 64 / 2,
    },
    [ST_OAM_H_RECTANGLE] =
    {
        [SPRITE_SIZE(16x8)]  = 16 * 8  / 2,
        [SPRITE_SIZE(32x8)]  = 32 * 8  / 2,
        [SPRITE_SIZE(32x16)] = 32 * 16 / 2,
        [SPRITE_SIZE(64x32)] = 64 * 32 / 2,
    },
    [ST_OAM_V_RECTANGLE] =
    {
        [SPRITE_SIZE(8x16)]  =  8 * 16 / 2,
        [SPRITE_SIZE(8x32)]  =  8 * 32 / 2,
        [SPRITE_SIZE(16x32)] = 16 * 32 / 2,
        [SPRITE_SIZE(32x64)] = 32 * 64 / 2,
    },
};

u8 CreateMonIcon(u16 species, void (*callback)(struct Sprite *), s16 x, s16 y, u8 subpriority, u32 personality, bool32 handleDeoxys)
{
    u8 spriteId;
    u16 iconSpecies = GetIconSpecies(species, personality);
    struct MonIconSpriteTemplate iconTemplate =
    {
        .oam = &sMonIconOamData,
        .image = GetMonIconPtr(species, personality, handleDeoxys),
        .anims = sMonIconAnims,
        .affineAnims = sMonIconAffineAnims,
        .callback = callback,
        .paletteTag = POKE_ICON_BASE_PAL_TAG + gMonIconPaletteIndices[iconSpecies],
    };

    spriteId = CreateMonIconSprite(&iconTemplate, x, y, subpriority);

    if (spriteId != MAX_SPRITES)
        UpdateMonIconFrame(&gSprites[spriteId]);

    return spriteId;
}

u8 CreateMonIconNoPersonality(u16 species, void (*callback)(struct Sprite *), s16 x, s16 y, u8 subpriority, bool32 handleDeoxys)
{
    u8 spriteId;
    u16 iconSpecies = species > NUM_SPECIES ? INVALID_ICON_SPECIES : species;
    struct MonIconSpriteTemplate iconTemplate =
    {
        .oam = &sMonIconOamData,
        .image = NULL,
        .anims = sMonIconAnims,
        .affineAnims = sMonIconAffineAnims,
        .callback = callback,
        .paletteTag = POKE_ICON_BASE_PAL_TAG + gMonIconPaletteIndices[iconSpecies],
    };

    iconTemplate.image = GetMonIconTiles(iconSpecies, handleDeoxys);
    spriteId = CreateMonIconSprite(&iconTemplate, x, y, subpriority);

    if (spriteId != MAX_SPRITES)
        UpdateMonIconFrame(&gSprites[spriteId]);

    return spriteId;
}

u16 GetIconSpecies(u16 species, u32 personality)
{
    u16 result;

    if (species == SPECIES_UNOWN)
    {
        u16 letter = GetUnownLetterByPersonality(personality);
        if (letter == 0)
            letter = SPECIES_UNOWN;
        else
            letter += (SPECIES_UNOWN_B - 1);
        result = letter;
    }
    else
    {
        if (species > NUM_SPECIES && (species >= ARRAY_COUNT(gMonIconTable) || gMonIconTable[species] == NULL))
            result = INVALID_ICON_SPECIES;
        else
            result = species;
    }

    return result;
}

u16 GetUnownLetterByPersonality(u32 personality)
{
    if (!personality)
        return 0;
    else
        return GET_UNOWN_LETTER(personality);
}

u16 GetIconSpeciesNoPersonality(u16 species)
{
    u16 value;

    if (MailSpeciesToSpecies(species, &value) == SPECIES_UNOWN)
    {
        if (value == 0)
            value += SPECIES_UNOWN;
        else
            value += (SPECIES_UNOWN_B - 1);
        return value;
    }
    else
    {
        if (species > NUM_SPECIES && (species >= ARRAY_COUNT(gMonIconTable) || gMonIconTable[species] == NULL))
            species = INVALID_ICON_SPECIES;
        return GetIconSpecies(species, 0);
    }
}

const u8 *GetMonIconPtr(u16 species, u32 personality, bool32 handleDeoxys)
{
    return GetMonIconTiles(GetIconSpecies(species, personality), handleDeoxys);
}

void FreeAndDestroyMonIconSprite(struct Sprite *sprite)
{
    FreeAndDestroyMonIconSprite_(sprite);
}

void LoadMonIconPalettes(void)
{
    u8 i;
    for (i = 0; i < MON_ICON_VALID_PALETTES; i++)
        LoadSpritePalette(&gMonIconPaletteTable[i]);
}

// unused
void SafeLoadMonIconPalette(u16 species)
{
    u8 palIndex;
    if (species > NUM_SPECIES)
        species = INVALID_ICON_SPECIES;
    palIndex = gMonIconPaletteIndices[species];
    if (IndexOfSpritePaletteTag(gMonIconPaletteTable[palIndex].tag) == 0xFF)
        LoadSpritePalette(&gMonIconPaletteTable[palIndex]);
}

void LoadMonIconPalette(u16 species)
{
    u8 palIndex = gMonIconPaletteIndices[species];
    if (IndexOfSpritePaletteTag(gMonIconPaletteTable[palIndex].tag) == 0xFF)
        LoadSpritePalette(&gMonIconPaletteTable[palIndex]);
}

void FreeMonIconPalettes(void)
{
    u8 i;
    for (i = 0; i < MON_ICON_VALID_PALETTES; i++)
        FreeSpritePaletteByTag(gMonIconPaletteTable[i].tag);
}

// unused
void SafeFreeMonIconPalette(u16 species)
{
    u8 palIndex;
    if (species > NUM_SPECIES)
        species = INVALID_ICON_SPECIES;
    palIndex = gMonIconPaletteIndices[species];
    FreeSpritePaletteByTag(gMonIconPaletteTable[palIndex].tag);
}

void FreeMonIconPalette(u16 species)
{
    u8 palIndex;
    palIndex = gMonIconPaletteIndices[species];
    FreeSpritePaletteByTag(gMonIconPaletteTable[palIndex].tag);
}

void SpriteCB_MonIcon(struct Sprite *sprite)
{
    UpdateMonIconFrame(sprite);
}

const u8 *GetMonIconTiles(u16 species, bool32 handleDeoxys)
{
    const u8 *iconSprite = gMonIconTable[species];
    if (species == SPECIES_DEOXYS && handleDeoxys == TRUE)
    {
        iconSprite = (const u8 *)(0x400 + (u32)iconSprite); // use the specific Deoxys form icon (Speed in this case)
    }
    return iconSprite;
}

void TryLoadAllMonIconPalettesAtOffset(u16 offset)
{
    s32 i;
    if (offset <= BG_PLTT_ID(16 - MON_ICON_VALID_PALETTES))
    {
        for (i = 0; i < (int)MON_ICON_VALID_PALETTES; i++)
        {
            LoadPalette(gMonIconPaletteTable[i].data, offset, PLTT_SIZE_4BPP);
            offset += 16;
        }
    }
}

u8 GetValidMonIconPalIndex(u16 species)
{
    if (species > NUM_SPECIES)
        species = INVALID_ICON_SPECIES;
    return gMonIconPaletteIndices[species];
}

u8 GetMonIconPaletteIndexFromSpecies(u16 species)
{
    return gMonIconPaletteIndices[species];
}

const u16 *GetValidMonIconPalettePtr(u16 species)
{
    if (species > NUM_SPECIES)
        species = INVALID_ICON_SPECIES;
    return gMonIconPaletteTable[gMonIconPaletteIndices[species]].data;
}

u8 UpdateMonIconFrame(struct Sprite *sprite)
{
    u8 result = 0;

    if (sprite->animDelayCounter == 0)
    {
        s16 frame = sprite->anims[sprite->animNum][sprite->animCmdIndex].frame.imageValue;

        switch (frame)
        {
        case -1:
            break;
        case -2:
            sprite->animCmdIndex = 0;
            break;
        default:
            RequestSpriteCopy(
                // pointer arithmetic is needed to get the correct pointer to perform the sprite copy on.
                // because sprite->images is a struct def, it has to be casted to (u8 *) before any
                // arithmetic can be performed.
                (u8 *)sprite->images + (sSpriteImageSizes[sprite->oam.shape][sprite->oam.size] * frame),
                (u8 *)(OBJ_VRAM0 + sprite->oam.tileNum * TILE_SIZE_4BPP),
                sSpriteImageSizes[sprite->oam.shape][sprite->oam.size]);
            sprite->animDelayCounter = sprite->anims[sprite->animNum][sprite->animCmdIndex].frame.duration & 0xFF;
            sprite->animCmdIndex++;
            result = sprite->animCmdIndex;
            break;
        }
    }
    else
    {
        sprite->animDelayCounter--;
    }
    return result;
}

static u8 CreateMonIconSprite(struct MonIconSpriteTemplate *iconTemplate, s16 x, s16 y, u8 subpriority)
{
    u8 spriteId;
    struct SpriteTemplate *spriteTemplate;

    // CreateSprite selects the first free slot; reserve its persistent
    // template/image in that same slot before constructing the sprite.
    for (spriteId = 0; spriteId < MAX_SPRITES; spriteId++)
    {
        if (!gSprites[spriteId].inUse)
            break;
    }
    if (spriteId == MAX_SPRITES)
        return MAX_SPRITES;

    // A missing icon palette would wrap 0xFF into OAM palette 15,
    // displaying the wrong colours in party/box screens. Load only the
    // existing approved palette, and fail safely if OBJ palettes are full.
    if (IndexOfSpritePaletteTag(iconTemplate->paletteTag) == 0xFF)
    {
        u16 paletteIndex = iconTemplate->paletteTag - POKE_ICON_BASE_PAL_TAG;
        if (paletteIndex >= MON_ICON_VALID_PALETTES)
            return MAX_SPRITES;
        LoadSpritePalette(&gMonIconPaletteTable[paletteIndex]);
        if (IndexOfSpritePaletteTag(iconTemplate->paletteTag) == 0xFF)
            return MAX_SPRITES;
    }

    sMonIconLiveImages[spriteId].data = NULL;
    sMonIconLiveImages[spriteId].size = sSpriteImageSizes[iconTemplate->oam->shape][iconTemplate->oam->size];
    spriteTemplate = &sMonIconLiveTemplates[spriteId];
    spriteTemplate->tileTag = TAG_NONE;
    spriteTemplate->paletteTag = iconTemplate->paletteTag;
    spriteTemplate->oam = iconTemplate->oam;
    spriteTemplate->anims = iconTemplate->anims;
    spriteTemplate->images = &sMonIconLiveImages[spriteId];
    spriteTemplate->affineAnims = iconTemplate->affineAnims;
    spriteTemplate->callback = iconTemplate->callback;

    spriteId = CreateSprite(spriteTemplate, x, y, subpriority);
    if (spriteId == MAX_SPRITES)
        return MAX_SPRITES;

    gSprites[spriteId].animPaused = TRUE;
    gSprites[spriteId].animBeginning = FALSE;
    gSprites[spriteId].images = (const struct SpriteFrameImage *)iconTemplate->image;
    return spriteId;
}

static void FreeAndDestroyMonIconSprite_(struct Sprite *sprite)
{
    struct SpriteFrameImage image = { NULL, sSpriteImageSizes[sprite->oam.shape][sprite->oam.size] };
    sprite->images = &image;
    DestroySprite(sprite);
}

void SetPartyHPBarSprite(struct Sprite *sprite, u8 animNum)
{
    sprite->animNum = animNum;
    sprite->animDelayCounter = 0;
    sprite->animCmdIndex = 0;
}
