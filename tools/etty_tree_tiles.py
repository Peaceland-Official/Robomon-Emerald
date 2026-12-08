"""Identify Etty's orphaned tree details without touching intact trees."""
METATILE_MASK = 0x03FF
GRASS = 0x001
TOP_FRINGES = {0x1CE, 0x1CF, 0x1C6, 0x1C7, 0x00E, 0x025, 0x01B}
BASES_WITH_FRINGE = set(range(0x1DC, 0x1E0))
CANOPIES = {0x1D4, 0x1D5, 0x1D6, 0x1D7, 0x1FC, 0x1FD}

def detached_tree_tiles(cells, width):
    for i, cell in enumerate(cells):
        tile = cell & METATILE_MASK
        if tile not in TOP_FRINGES and tile not in BASES_WITH_FRINGE:
            continue
        below = (cells[i + width] & METATILE_MASK) if i + width < len(cells) else None
        if below not in CANOPIES:
            yield i

def strip_detached_tree_tiles(cells, width):
    # Make decisions against the original grid, even if two tiles are adjacent.
    detached = list(detached_tree_tiles(cells, width))
    for i in detached:
        tile = cells[i] & METATILE_MASK
        # The matching no-fringe base is eight slots later and keeps the trunk.
        replacement = tile + 8 if tile in BASES_WITH_FRINGE else GRASS
        cells[i] = (cells[i] & ~METATILE_MASK) | replacement
    return detached
