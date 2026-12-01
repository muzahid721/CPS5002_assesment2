"""Step-by-step trace of a REAL simulation run (same engine as main.py and batch.py).

python trace.py                     -> seed 7, up to 60 steps
python trace.py 12 80               -> seed 12, up to 80 steps
python trace.py 7 60 --strategy chase
python trace.py 7 60 --out trace_seed7.txt   (also saves the trace, useful as report evidence)
"""
import argparse
import sys

from simulation import Simulation

p = argparse.ArgumentParser()
p.add_argument("seed", nargs="?", type=int, default=7)
p.add_argument("steps", nargs="?", type=int, default=60)
p.add_argument("--strategy", default="utility", choices=["utility", "chase"])
p.add_argument("--energy", type=int, default=60)
p.add_argument("--out")
args = p.parse_args()

sim = Simulation(seed=args.seed, john_energy=args.energy, t1000_strategy=args.strategy,
                 max_steps=args.steps, verbose=True)

if args.out:
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        sim.run()
    text = buf.getvalue()
    open(args.out, "w").write(text)
    sys.stdout.write(text)
else:
    sim.run()
