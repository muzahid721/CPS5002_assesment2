import tkinter as tk
import random
import csv
random.seed(42)
from environment import Environment
from agents import John, T800, T1000
from pathfinding import bfs


CELL = 30
MAX_STEPS = 5000
step_count = 0

log_file = open("decision_log.csv", "w", newline="")
log_writer = csv.writer(log_file)

log_writer.writerow([
    "step",
    "john_state",
    "t800_state",
    "t1000_state",
    "john_health",
    "t1000_health",
    "john_energy"
])

env = Environment(20)
agents = [John(1, 18), T800(2, 17), T1000(17, 6)]

root = tk.Tk()
root.title("Terminator Simulation")
canvas = tk.Canvas(root, width=env.size * CELL, height=env.size * CELL)
canvas.pack()


def draw():
    canvas.delete("all")
    for y in range(env.size):
        for x in range(env.size):
            if env.grid[y][x] == 1:
                color = "grey"
            elif (x, y) == env.safe_zone:
                color = "light green"
            elif (x, y) in env.mud:
                color = "tan"
            else:
                color = "white"
            canvas.create_rectangle(x * CELL, y * CELL, (x + 1) * CELL,
                                    (y + 1) * CELL, fill=color, outline="lightgrey")

    for a in agents:
        cx = a.x * CELL + CELL // 2
        cy = a.y * CELL + CELL // 2
        canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, fill=a.colour)
        canvas.create_text(cx, cy, text=a.label, fill="white")
        canvas.create_text(cx, cy + 20, text=str(a.health), fill="black")


def end_simulation(message):
    print(message)
    draw()
    root.after(2000, root.destroy)
    log_file.close()


def step():
    global step_count
    step_count += 1
    john, t800, t1000 = agents

    if step_count > MAX_STEPS:
        end_simulation(f"Time limit reached after {MAX_STEPS} steps. John survived.")
        return
    if john.health <= 0:
        end_simulation(f"John was eliminated at step {step_count}.")
        return
    if t1000.health <= 0:
        end_simulation(f"T-1000 eliminated at step {step_count}.")
        return
    if (john.x, john.y) == env.safe_zone:
        end_simulation(f"John reached the safe zone at step {step_count}.")
        return

    target = john.decide(env, t1000, t800)
    if target:
        john.apply_move(target, env)

    target = t800.decide(env, john, t1000)
    if target:
        t800.x, t800.y = target
    if abs(t800.x - t1000.x) + abs(t800.y - t1000.y) == 1:
        t1000.health -= 25
        print(f"T-800 hit T-1000! T-1000 health: {t1000.health}")

    target = t1000.decide(env, john, t800)
    if target:
        t1000.x, t1000.y = target

    distance = abs(t1000.x - john.x) + abs(t1000.y - john.y)
    if distance == 1:
        john.health -= 20
        print(f"T-1000 hit John! John health: {john.health}")

    print(
        f"step {step_count}: "
        f"John {john.state} | "
        f"T800 {t800.state} | "
        f"T1000 {t1000.state}"
    )

    log_writer.writerow([
        step_count,
        john.state,
        t800.state,
        t1000.state,
        john.health,
        t1000.health,
        john.energy
    ])
    
    draw()
    root.after(300, step)


step()
root.mainloop()