# CPS5002 Assessment 2 - Terminator AI Simulation

A multi-agent simulation on a 20x20 grid: **John Connor** tries to reach the safe zone, the **T-800** protects him, the **T-1000** hunts him.
All three scripts (`main.py`, `batch.py`, `trace.py`) use the same engine, `simulation.py`.

## Files
- `environment.py` - grid, walls, mud (cost 3), safe zone, reachability check
- `pathfinding.py` - BFS and Dijkstra (weighted), both can route around other agents
- `agents.py` - `John`, `T800`, `T1000` (state machines and utility scoring)
- `simulation.py` - simulation engine, combat, metrics, decision log
- `main.py` - tkinter GUI, `batch.py` - experiments, `trace.py` - step trace, `check.py` - unit tests

## Agents
- **John**: ESCAPE / FLEE / REST. Dijkstra route, hysteresis on FLEE, energy cost per move (mud = 3), rests when tired.
- **T-800**: FOLLOW / GUARD / INTERCEPT / PROTECT. Moves between John and the threat, has health and can be damaged.
- **T-1000**: utility scores choose ATTACK / PURSUE / AMBUSH / RETREAT, each with a different goal. `--strategy chase` is the baseline. It ignores mud and gets an extra move every 3rd step.

## Run
- `python main.py [seed]` - GUI, writes `decision_log.csv`
- `python batch.py [--compare] [--strategy chase] [--energy 30]` - 100 seeded runs, writes `batch_results.csv` and `comparison_results.csv`
- `python trace.py 7 60 --out trace_seed7.txt` - trace of a real run
- `python check.py` - unit tests

## Combat rules
T-1000 hits John for 20 and the T-800 for 15 (75% chance, cooldown 1). The T-800 hits the T-1000 for 25 (85% chance). Attacks need adjacency and no agent can enter another agent's cell.

## Author
Zahid Hossain - CPS5002 Artificial Intelligence, St Mary's University
