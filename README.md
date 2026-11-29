CPS5002 Assessment 2 – Terminator AI Simulation
Overview
This project simulates an AI-based survival scenario inspired by Terminator 2.

Three autonomous agents operate in a 20×20 grid world:

John Connor (survivor)
T-800 (protector)
T-1000 (hunter)
The objective is for John to reach the safe zone while avoiding the T-1000. The T-800 attempts to protect John by intercepting the threat.

Features
Environment
20×20 grid world
Static obstacles
Safe zone
Mud terrain with increased movement cost
Pathfinding
Breadth-First Search (BFS)
Dijkstra Weighted Pathfinding
Agent Behaviours
John Connor
States:

ESCAPE
FLEE
Features:

Energy system
Terrain-aware movement
Hysteresis-based state switching
T-800
States:

FOLLOW
GUARD
INTERCEPT
Features:

Protects John
Intercepts the T-1000
Damages the T-1000 in combat
T-1000
States:

PURSUE
AMBUSH
ATTACK
Features:

Utility-based decision making
Strategic pursuit behaviour
Safe-zone ambush behaviour
Health System
John starts with 100 health
T-1000 starts with 100 health
T-1000 deals 20 damage to John
T-800 deals 25 damage to T-1000
Iterative Development
V1 – No Evasion
Initial implementation.

V2 – Stalemate Fix
Reduced repeated stalemate situations.

V3 – T-800 AI
Added protective behaviour.

V4 – Batch Testing
Implemented 100-run simulation testing.

V5 – T-1000 Pursuit Fix
Improved hunter path selection.

V6 – John Hysteresis
Reduced rapid state switching.

V7 – Energy and Terrain
Added energy costs and weighted movement.

V8 – Ambush AI
Added PURSUE, AMBUSH and ATTACK states.

V9 – Utility AI
Added utility-based action selection.

V10 – Strategy Comparison
Compared alternative AI strategies.

V11 – Decision Logging
Added CSV decision logging.

Running the GUI Simulation
python main.py
Running Batch Experiments
python batch.py
Results are saved to:

batch_results.csv
Decision Logging
Run:

python main.py
Decision logs are saved to:

decision_log.csv
Project Structure
CPS5002_assessment2
│
├── agents.py
├── environment.py
├── pathfinding.py
├── main.py
├── batch.py
├── trace.py
├── check.py
├── batch_results.csv
├── decision_log.csv
├── experiment_notes.txt
└── README.md
Author
Zahid Hossain

CPS5002 Artificial Intelligence 
St Mary's University