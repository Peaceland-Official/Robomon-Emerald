#!/usr/bin/env python3
"""Check that every approved ROBOMON WORLD MAP node is reachable via D-pad.

Reads the actual navigation table compiled into the game. No simulated
connections from the design JSON are substituted for the playable routes.
"""
import json
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "src/field_region_map.c").read_text()
data = json.loads((ROOT / "data/robomon_world_map.json").read_text())
nodes = data["nodes"]
ids = [node["id"] for node in nodes]
assert len(ids) == len(set(ids)) == 10
enum_text = src.split("enum {", 2)[1].split("};", 1)[0]
names = re.findall(r"\bNODE_[A-Z_]+\b", enum_text)
names = [n for n in names if n != "NODE_COUNT"]
assert len(names) == len(ids), (names, ids)
table = src.split("static const s8 sNavigation[NODE_COUNT][4] = {", 1)[1].split("};", 1)[0]
rows = re.findall(r"^\s*\{([^}]+)\}\s*,?\s*//.*$", table, re.M)
assert len(rows) == len(names), f"Expected {len(names)} rows, found {len(rows)}"
directions = ["UP", "DOWN", "LEFT", "RIGHT"]
adj = {}
for name, row in zip(names, rows):
    targets = [token.strip() for token in row.split(",")]
    assert len(targets) == 4, (name, targets)
    assert all(t == "-1" or t in names for t in targets), (name, targets)
    adj[name] = [None if t == "-1" else t for t in targets]
assert names[0] == "NODE_ETTY", "Initial selector should be Etty"
for start in names:
    seen = {start}
    queue = deque([start])
    while queue:
        for target in adj[queue.popleft()]:
            if target is not None and target not in seen:
                seen.add(target)
                queue.append(target)
    assert seen == set(names), (
        f"Cursor trapped starting at {start}; cannot reach {sorted(set(names) - seen)}")
    print(f"{start}: all {len(names)} locations reachable")
print("PASS: all 10 WORLD MAP locations are reachable from every starting node.")
