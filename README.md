# Harry Potter — Deterministic Search (A*)

A small AI search project: control multiple wizards on a grid to destroy all horcruxes and then let Harry kill Voldemort—without any wizard dying—using optimal plans (A*).

## What this repo contains
- `ex1.py` — your problem definition: actions, result, goal test, heuristic
- `check.py` — runner/wrappers and inputs (you run this)
- `search.py` — provided A* implementation
- `utils.py` — helper utilities

## Key mechanics
- Grid world with passable/impassable cells; Voldemort location
- Multi-wizard synchronous actions per turn: `move`, `destroy`, `wait`, `kill`
- Death Eaters follow a back-and-forth path; wizards can lose lives on collisions
- Goal: destroy **all** horcruxes, then **Harry** performs `kill`

## Run locally (Python 3.10)
```bash
python check.py
