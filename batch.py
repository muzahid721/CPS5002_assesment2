"""Batch experiments.

python batch.py                    -> 100 seeds, default config, writes batch_results.csv
python batch.py --compare          -> also compares configurations on the SAME 100 seeds,
                                      writes comparison_results.csv
python batch.py --strategy chase   -> baseline T-1000 (always chases John)
python batch.py --energy 30        -> John with 30 max energy
"""
import argparse
import csv
from statistics import mean

from simulation import Simulation

RUN_FIELDS = [
    "seed", "result", "steps", "john_health", "t800_health", "t1000_health",
    "john_energy_end", "hits_on_john", "hits_on_t800", "hits_on_t1000",
    "first_contact_step", "t800_intervention_step",
    "john_distance", "john_rest_steps", "john_mud_steps",
]
RESULTS = ["escaped", "eliminated", "t1000_destroyed", "time_limit"]


def run_seeds(seeds, strategy="utility", energy=60):
    return [Simulation(seed=s, john_energy=energy, t1000_strategy=strategy).run() for s in seeds]


def summarise(rows):
    out = {r: sum(1 for x in rows if x["result"] == r) for r in RESULTS}
    out["runs"] = len(rows)
    out["mean_steps"] = round(mean(x["steps"] for x in rows), 1)
    out["mean_john_health"] = round(mean(x["john_health"] for x in rows), 1)
    out["mean_t1000_health"] = round(mean(x["t1000_health"] for x in rows), 1)
    out["mean_rest_steps"] = round(mean(x["john_rest_steps"] for x in rows), 1)
    out["mean_hits_on_john"] = round(mean(x["hits_on_john"] for x in rows), 2)
    return out


def write_rows(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RUN_FIELDS)
        w.writeheader()
        w.writerows(rows)


def compare(seeds):
    configs = [
        ("chase baseline, energy 60", "chase", 60),
        ("utility T-1000, energy 60", "utility", 60),
        ("utility T-1000, energy 45", "utility", 45),
        ("utility T-1000, energy 30", "utility", 30),
        ("utility T-1000, energy 20", "utility", 20),
    ]
    table = []
    for name, strat, energy in configs:
        s = summarise(run_seeds(seeds, strat, energy))
        s = {"config": name, **s}
        table.append(s)
    fields = ["config", "runs"] + RESULTS + [
        "mean_steps", "mean_john_health", "mean_t1000_health", "mean_rest_steps", "mean_hits_on_john"]
    with open("comparison_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(table)
    print(f"{'config':<28}" + "".join(f"{f[:10]:>12}" for f in fields[1:]))
    for t in table:
        print(f"{t['config']:<28}" + "".join(f"{t[f]:>12}" for f in fields[1:]))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--strategy", default="utility", choices=["utility", "chase"])
    p.add_argument("--energy", type=int, default=60)
    p.add_argument("--runs", type=int, default=100)
    p.add_argument("--compare", action="store_true")
    args = p.parse_args()

    seeds = range(1, args.runs + 1)
    rows = run_seeds(seeds, args.strategy, args.energy)
    write_rows("batch_results.csv", rows)
    print(f"{args.runs} runs, strategy={args.strategy}, energy={args.energy}")
    for r in RESULTS:
        print(r, sum(1 for x in rows if x["result"] == r))
    if args.compare:
        print()
        compare(seeds)
