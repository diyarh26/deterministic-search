# Harry Potter — Deterministic Search (A*)

This project is a Python implementation of a search problem in the Harry Potter world.  
The goal is to control wizards on a grid to destroy all horcruxes, and finally let Harry kill Voldemort — without any wizard dying.

## Features
- Grid world with passable/impassable cells
- Actions: move, destroy, wait, kill
- Multi-agent synchronous actions (all wizards act each turn)
- Death Eaters with back-and-forth movement
- A* search algorithm with heuristic

## Project Structure
- ex1.py — your implementation (actions, result, goal test, heuristic)
- check.py — runs the problem with given inputs
- search.py — provided A* search implementation
- utils.py — helper functions

## Requirements
- Python 3.10+
- No external libraries (standard library only)

## How to Run
```bash
python check.py
