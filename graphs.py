"""Creates the report figures from the experiment CSVs.

Run  py batch.py --compare  first, then  py graphs.py
Outputs (PNG, 200 dpi) go into the figures/ folder.
"""
import csv
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.makedirs("figures", exist_ok=True)
COLOURS = {"escaped": "#2a9d8f", "eliminated": "#e63946", "t1000_destroyed": "#457b9d", "time_limit": "#adb5bd"}
RESULTS = ["escaped", "eliminated", "t1000_destroyed", "time_limit"]


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def stacked_outcomes(rows, title, fname, labels=None):
    labels = labels or [r["config"] for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    left = [0] * len(rows)
    for res in RESULTS:
        vals = [int(r[res]) for r in rows]
        ax.barh(labels, vals, left=left, color=COLOURS[res], label=res.replace("_", " "))
        for i, v in enumerate(vals):
            if v >= 4:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", color="white", fontsize=9)
        left = [l + v for l, v in zip(left, vals)]
    ax.invert_yaxis()
    ax.set_xlabel("Number of runs (100 seeds)")
    ax.set_title(title)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=4, frameon=False)
    fig.tight_layout()
    fig.savefig(f"figures/{fname}", dpi=200)
    plt.close(fig)


def main():
    comp = read("comparison_results.csv")

    # Figure 1: chase baseline vs utility T-1000 (same seeds, same energy)
    stacked_outcomes([comp[0], comp[1]], "T-1000 strategy: chase baseline vs utility (energy 60)",
                     "fig_strategy_comparison.png", ["Chase baseline", "Utility T-1000"])

    # Figure 2: energy sweep with the utility T-1000
    sweep = comp[1:]
    stacked_outcomes(sweep, "Effect of John's maximum energy (utility T-1000)",
                     "fig_energy_sweep.png", [r["config"].split(", ")[1] for r in sweep])

    # Figure 3: mean John health / T-1000 health, chase vs utility
    fig, ax = plt.subplots(figsize=(6, 4))
    names = ["Chase", "Utility"]
    jh = [float(comp[0]["mean_john_health"]), float(comp[1]["mean_john_health"])]
    th = [float(comp[0]["mean_t1000_health"]), float(comp[1]["mean_t1000_health"])]
    x = range(2)
    ax.bar([i - 0.2 for i in x], jh, 0.4, label="John", color="#2a9d8f")
    ax.bar([i + 0.2 for i in x], th, 0.4, label="T-1000", color="#e63946")
    ax.set_xticks(list(x)); ax.set_xticklabels(names)
    ax.set_ylabel("Mean final health"); ax.set_ylim(0, 100)
    ax.set_title("Mean final health by T-1000 strategy")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig("figures/fig_health.png", dpi=200); plt.close(fig)

    # Figure 4: distribution of run length for the default batch
    runs = read("batch_results.csv")
    fig, ax = plt.subplots(figsize=(7, 4))
    for res in ["escaped", "eliminated", "t1000_destroyed"]:
        steps = [int(r["steps"]) for r in runs if r["result"] == res]
        if steps:
            ax.hist(steps, bins=range(0, 130, 10), alpha=0.7, color=COLOURS[res],
                    label=f"{res.replace('_', ' ')} (n={len(steps)})")
    ax.set_xlabel("Steps until the run ended"); ax.set_ylabel("Runs")
    ax.set_title("Run length by outcome (utility T-1000, energy 60)")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig("figures/fig_run_length.png", dpi=200); plt.close(fig)

    # Figure 5: T-1000 state usage over one logged run (needs decision_log.csv from main.py / simulation)
    if os.path.exists("decision_log.csv"):
        log = read("decision_log.csv")
        if log and "t1000_state" in log[0]:
            states = [r["t1000_state"] for r in log]
            order = ["PURSUE", "ATTACK", "AMBUSH", "RETREAT"]
            fig, ax = plt.subplots(figsize=(8, 2.8))
            ax.step(range(1, len(states) + 1), [order.index(s) if s in order else 0 for s in states], where="mid")
            ax.set_yticks(range(len(order))); ax.set_yticklabels(order)
            ax.set_xlabel("Step"); ax.set_title("T-1000 state over time (decision_log.csv)")
            fig.tight_layout(); fig.savefig("figures/fig_t1000_states.png", dpi=200); plt.close(fig)

    print("Saved figures:", ", ".join(sorted(os.listdir("figures"))))


if __name__ == "__main__":
    main()
