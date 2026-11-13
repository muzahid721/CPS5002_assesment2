import tkinter as tk
import random
from environment import Environment
from agents import John, T800, T1000
from pathfinding import bfs


CELL = 30 #every cell size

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
            else:
                color = "white"
            canvas.create_rectangle(x * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL, fill=color, outline="lightgrey")


    for a in agents:
        cx = a.x * CELL + CELL // 2
        cy = a.y * CELL + CELL // 2
        canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, fill=a.colour)
        canvas.create_text(cx, cy, text=a.label, fill="white")

def step():
    john, t800, t1000 = agents

    if (john.x, john.y) == env.safe_zone:
        print("John reached the safe zone!")
        return

    path = bfs(env, (john.x, john.y), env.safe_zone)
    if path:
        john.x, john.y = path[0]

    for a in (t800, t1000):
        dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        a.move(dx, dy, env)

    draw()
    root.after(300, step)


step()
draw()
root.mainloop()


