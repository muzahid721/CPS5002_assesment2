import tkinter as tk
import random
from environment import Environment
from agents import John, T800, T1000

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
            color = "grey" if env.grid[y][x] == 1 else "white"
            canvas.create_rectangle(x * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL, fill=color, outline="lightgrey")


    for a in agents:
        cx = a.x * CELL + CELL // 2
        cy = a.y * CELL + CELL // 2
        canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, fill=a.colour)
        canvas.create_text(cx, cy, text=a.label, fill="white")

def step():
    for a in agents:
        dx, dy = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
        a.move(dx, dy, env)
    draw()
    root.after(300, step)


step()
draw()
root.mainloop()


