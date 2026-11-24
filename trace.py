import random
from environment import Environment
from agents import John, T800, T1000
from pathfinding import bfs

random.seed(7)
env = Environment(20)

def free():
    while True:
        x, y = random.randrange(20), random.randrange(20)
        if env.is_walkable(x, y) and (x, y) != env.safe_zone:
            return x, y

john = John(*free()); t800 = T800(*free()); t1000 = T1000(*free())
while abs(john.x - t1000.x) + abs(john.y - t1000.y) < 8:
    t1000.x, t1000.y = free()

for step in range(1, 61):
    t = john.decide(env, t1000, t800)
    if t: john.x, john.y = t
    t = t800.decide(env, john, t1000)
    if t: t800.x, t800.y = t
    t = t1000.decide(env, john, t800)
    if t:
        t1000.x, t1000.y = t
    print(step, "J", (john.x, john.y), john.state, "T8", (t800.x, t800.y), t800.state, "T1", (t1000.x, t1000.y))