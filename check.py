import random
from environment import Environment
from pathfinding import bfs

env = Environment(20)
reach = bfs(env, (0, 0), env.safe_zone)
print("path (0,0) -> safe zone:", reach is not None)
for y in range(20):
    for x in range(20):
        if env.is_walkable(x, y) and (x, y) != env.safe_zone:
            if not bfs(env, (x, y), env.safe_zone):
                print("unreachable cell:", (x, y))