"""GUI simulation.   python main.py [seed] [--strategy utility|chase] [--energy N]

Uses the same Simulation engine as batch.py and trace.py, so what you see here is exactly
what the experiments measure. The decision log is written to decision_log.csv at the end.
"""
import argparse
import tkinter as tk

from simulation import Simulation

CELL = 30
DELAY_MS = 300


def main():
    p = argparse.ArgumentParser()
    p.add_argument("seed", nargs="?", type=int, default=7)
    p.add_argument("--strategy", default="utility", choices=["utility", "chase"])
    p.add_argument("--energy", type=int, default=60)
    args = p.parse_args()

    sim = Simulation(seed=args.seed, john_energy=args.energy,
                     t1000_strategy=args.strategy, verbose=True)
    env = sim.env

    root = tk.Tk()
    root.title(f"Terminator Simulation (seed {args.seed}, T-1000 strategy: {args.strategy})")
    canvas = tk.Canvas(root, width=env.size * CELL, height=env.size * CELL)
    canvas.pack()
    status = tk.Label(root, text="", font=("Consolas", 10), anchor="w")
    status.pack(fill="x")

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
                canvas.create_rectangle(x * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL,
                                        fill=color, outline="lightgrey")
        for a in sim.agents:
            cx, cy = a.x * CELL + CELL // 2, a.y * CELL + CELL // 2
            canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12,
                               fill=a.colour if a.alive else "black")
            canvas.create_text(cx, cy, text=a.label, fill="white")
            canvas.create_text(cx, cy + 20, text=str(a.health), fill="black")
        j = sim.john
        status.config(text=f"step {sim.step_count} | John {j.state} energy {j.energy}/{j.max_energy} | "
                           f"T-800 {sim.t800.state} | T-1000 {sim.t1000.state}")

    def tick():
        sim.step()
        draw()
        if sim.result:
            sim.write_log("decision_log.csv")
            status.config(text=f"RESULT: {sim.result} after {sim.step_count} steps")
            root.after(3000, root.destroy)
        else:
            root.after(DELAY_MS, tick)

    draw()
    root.after(DELAY_MS, tick)
    root.mainloop()


if __name__ == "__main__":
    main()
