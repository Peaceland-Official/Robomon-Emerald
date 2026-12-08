#!/usr/bin/env python3
"""Every evolution destination has two valid, distinct immediate moves."""
from pathlib import Path
import re

data = Path('src/data/pokemon')
targets = set(re.findall(r', (SPECIES_\w+)\}', (data/'evolution.h').read_text()))
configured = dict((species,(a,b)) for species,a,b in re.findall(r'\[(SPECIES_\w+)\] = \{(MOVE_\w+), (MOVE_\w+)\}', (data/'evolution_moves.h').read_text()))
moves = set(re.findall(r'^#define (MOVE_\w+)\s+\d+', Path('include/constants/moves.h').read_text(), re.M))
assert targets == configured.keys(), (targets-configured.keys(), configured.keys()-targets)
for species, (a,b) in configured.items():
    assert a != b and a in moves and b in moves and 'MOVE_NONE' not in (a,b), species
assert configured['SPECIES_WATERCLAW'] == ('MOVE_WATER_PULSE','MOVE_MUDDY_WATER')
assert configured['SPECIES_FIRECLAW'] == ('MOVE_FLAME_WHEEL','MOVE_FLAMETHROWER')
assert configured['SPECIES_BEAST_PROWER'] == ('MOVE_FURY_CUTTER','MOVE_SIGNAL_BEAM')
print(f'PASS: all {len(configured)} evolution destinations have two valid moves.')
