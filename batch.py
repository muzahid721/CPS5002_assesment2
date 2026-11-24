import random, csv
from environment import Environment
from agents import John, T800, T1000
from pathfinding import bfs


def run(seed, max_steps=5000):
    random.seed(seed)
    env = Environment(20)

    def free():
        while True:
            x, y = random.randrange(20), random.randrange(20)
            if env.is_walkable(x, y) and (x, y) != env.safe_zone:
                return x, y

    john = John(*free())
    t800 = T800(*free())
    t1000 = T1000(*free())
    while abs(john.x - t1000.x) + abs(john.y - t1000.y) < 8:
        t1000.x, t1000.y = free()

    hits = 0
    for step in range(1, max_steps + 1):
        if john.health <= 0:
            return seed, "eliminated", step, hits, john.health, t1000.health
        if t1000.health <= 0:
            return seed, "t1000_destroyed", step, hits, john.health, t1000.health
        if (john.x, john.y) == env.safe_zone:
            return seed, "escaped", step, hits, john.health, t1000.health

        target = john.decide(env, t1000, t800)
        if target:
            john.x, john.y = target

        target = t800.decide(env, john, t1000)
        if target:
            t800.x, t800.y = target
        if abs(t800.x - t1000.x) + abs(t800.y - t1000.y) == 1:
            t1000.health -= 25

        path = bfs(env, (t1000.x, t1000.y), (john.x, john.y))
        if path and len(path) > 1 and path[0] != (t800.x, t800.y):
            t1000.x, t1000.y = path[0]

        if abs(t1000.x - john.x) + abs(t1000.y - john.y) == 1:
            john.health -= 20
            hits += 1

    return seed, "time_limit", max_steps, hits, john.health, t1000.health


if __name__ == "__main__":
    rows = [run(s) for s in range(1, 101)]
    with open("batch_results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "result", "steps", "hits_on_john", "john_health", "t1000_health"])
        w.writerows(rows)
    for r in ["escaped", "eliminated", "t1000_destroyed", "time_limit"]:
        print(r, sum(1 for x in rows if x[1] == r))