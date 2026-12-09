#!/usr/bin/env python3
'''Validate that current and future ROBOMON types have a safe bonus pool.'''
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
constants = root / 'include/constants'
pkmn_data = root / 'src/data/pokemon'
def declarations(path, pattern):
    return set(re.findall(pattern, path.read_text(), re.MULTILINE))

types = declarations(constants / 'pokemon.h', r'^#define (TYPE_\w+)\s+\d+') - {'TYPE_NONE'}
moves = declarations(constants / 'moves.h', r'^#define (MOVE_\w+)\s+\d+') - {'MOVE_NONE'}
source = (pkmn_data / 'robomon_bonus_moves.h').read_text()
entries = re.findall(r'\{(\d+), (MOVE_\w+)\}', source)
type_pools = dict(re.findall(r'\[(TYPE_\w+)\]\s*=\s*\{(.*?)\n    \}', source, re.DOTALL))
assert type_pools.keys() == types, (types - type_pools.keys(), type_pools.keys() - types)
assert {move for _, move in entries} <= moves
assert all(1 <= int(level) <= 100 for level, _ in entries)
for type_name, body in type_pools.items():
    pool = re.findall(r'\{(\d+), (MOVE_\w+)\}', body)
    assert len(pool) == len({move for _, move in pool}) == 9, type_name
    assert [int(level) for level, _ in pool] == sorted(int(level) for level, _ in pool), type_name
print(f'Validated {len(type_pools)} type pools and {len(entries)} move entries.')
