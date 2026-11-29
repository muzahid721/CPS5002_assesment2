from pathfinding import bfs, dijkstra


class Agent:
    def __init__(self, name, label, x, y, colour, health=100):
        self.name = name
        self.label = label
        self.x = x
        self.y = y
        self.colour = colour
        self.health = health

    def move(self, dx, dy, env):
        new_x = self.x + dx
        new_y = self.y + dy
        if env.is_walkable(new_x, new_y):
            self.x = new_x
            self.y = new_y
            return True
        return False

        

class John(Agent):
    def __init__(self, x, y):
        super().__init__("John Connor", "J", x, y, "dodger blue")
        self.state = "ESCAPE"
        self.energy = 60

    def apply_move(self, target, env):
        c = env.cost(target[0], target[1])
        if target == (self.x, self.y):
            self.energy = min(60, self.energy + 1)
            return
        if self.energy < c:
            self.energy = min(60, self.energy + 2)  # exhausted, rests
            return
        self.energy -= c
        self.x, self.y = target

    def decide(self, env, t1000, t800):
        old_state = self.state
        dist = abs(self.x - t1000.x) + abs(self.y - t1000.y)
        target = None

        threshold = 8 if self.state == "FLEE" else 5
        if dist <= threshold:
            self.state = "FLEE"
            best_score = -999
            for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = self.x + dx, self.y + dy
                if not env.is_walkable(nx, ny):
                    continue
                if (nx, ny) in [(t1000.x, t1000.y), (t800.x, t800.y)]:
                    continue
                d_threat = abs(nx - t1000.x) + abs(ny - t1000.y)
                d_goal = abs(nx - env.safe_zone[0]) + abs(ny - env.safe_zone[1])
                score = 2 * d_threat - 0.4 * d_goal
                if score > best_score:
                    best_score = score
                    target = (nx, ny)
        else:
            self.state = "ESCAPE"
            path = dijkstra(env, (self.x, self.y), env.safe_zone)
            if path:
                target = path[0]

        if self.state != old_state:
            print(f"John: {old_state} -> {self.state} (T-1000 distance {dist})")
        return target

class T800(Agent):
    def __init__(self, x, y):
        super().__init__("T-800", "T8", x, y, "forest green")
        self.state = "FOLLOW"

    def decide(self, env, john, t1000):
        d_t = abs(self.x - t1000.x) + abs(self.y - t1000.y)
        d_j = abs(self.x - john.x) + abs(self.y - john.y)
        if d_t <= 8:
            self.state, goal = "INTERCEPT", (t1000.x, t1000.y)
        elif d_j > 2:
            self.state, goal = "FOLLOW", (john.x, john.y)
        else:
            self.state = "GUARD"
            return None
        path = bfs(env, (self.x, self.y), goal)
        return path[0] if path and len(path) > 1 else None

class T1000(Agent):
    def __init__(self, x, y):
        super().__init__("T-1000", "T1", x, y, "firebrick")
        self.state = "PURSUE"

    def decide(self, env, john, t800):

        dist_john = abs(self.x - john.x) + abs(self.y - john.y)

        dist_safe = (
            abs(john.x - env.safe_zone[0])
            + abs(john.y - env.safe_zone[1])
        )

        attack_score = 10 - dist_john
        ambush_score = 6 - dist_safe
        pursue_score = 5

        if attack_score >= ambush_score and attack_score >= pursue_score:
            self.state = "ATTACK"
            goal = (john.x, john.y)

        elif ambush_score >= pursue_score:
            self.state = "AMBUSH"
            goal = env.safe_zone

        else:
            self.state = "PURSUE"
            goal = (john.x, john.y)

        print(f"T1000 state: {self.state}")

        best, best_key = None, None

        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = self.x + dx, self.y + dy

            if not env.is_walkable(nx, ny):
                continue

            if (nx, ny) == (t800.x, t800.y):
                continue

            path = bfs(env, (nx, ny), goal)

            if path is None:
                continue

            key = (len(path), max(abs(nx - goal[0]), abs(ny - goal[1])))

            if best_key is None or key < best_key:
                best = (nx, ny)
                best_key = key

        return best