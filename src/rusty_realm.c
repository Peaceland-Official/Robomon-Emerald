#include "global.h"
#include "constants/layouts.h"
#include "pokedex.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "rusty_realm.h"

bool8 IsRustyRealmLayout(u16 layout)
{
    return layout == LAYOUT_RUSTY_REALM
        || layout == LAYOUT_RUSTY_SHOP
        || layout == LAYOUT_RUSTY_CASTLE
        || layout == LAYOUT_RUSTY_THRONE
        || layout == LAYOUT_RUSTY_PRISON;
}

void UpdateRustyRealmMawForms(bool8 inRustyRealm)
{
    u16 source = inRustyRealm ? SPECIES_LIVING_MAW : SPECIES_MAW;
    u16 target = inRustyRealm ? SPECIES_MAW : SPECIES_LIVING_MAW;
    bool8 changed = FALSE;
    u8 slot, box;

    for (slot = 0; slot < PARTY_SIZE; slot++)
    {
        struct Pokemon *mon = &gPlayerParty[slot];

        if (GetMonData(mon, MON_DATA_SPECIES_OR_EGG) != source)
            continue;
        SetMonData(mon, MON_DATA_SPECIES, &target);
        CalculateMonStats(mon);
        changed = TRUE;
    }

    for (box = 0; box < TOTAL_BOXES_COUNT; box++)
    {
        for (slot = 0; slot < IN_BOX_COUNT; slot++)
        {
            struct BoxPokemon *mon = GetBoxedMonPtr(box, slot);

            if (GetBoxMonData(mon, MON_DATA_SPECIES_OR_EGG) != source)
                continue;
            SetBoxMonData(mon, MON_DATA_SPECIES, &target);
            changed = TRUE;
        }
    }

    if (changed)
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(target), FLAG_SET_CAUGHT);
}
