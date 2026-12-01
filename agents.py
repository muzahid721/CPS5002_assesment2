from pathfinding import bfs, dijkstra

DIRS4 = [(0, 1), (0, -1), (1, 0), (-1, 0)]


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Agent:
    def __init__(self, name, label, x, y, colour, health=100):
        self.name = name
        self.label = label
        self.x = x
        self.y = y
        self.colour = colour
        self.health = health
        self.max_health = health
        self.cooldown = 0  # steps until this agent can attack again

    @property
    def pos(self):
        return (self.x, self.y)

    @property
    def alive(self):
        return self.health > 0

    def tick(self):
        if self.cooldown > 0:
            self.cooldown -= 1


class John(Agent):
    """Survivor. FSM: ESCAPE / FLEE / REST.

    Energy is a real decision factor: moving costs terrain cost (1 road, 3 mud),
    when energy runs low John stops and rests (if the T-1000 is far enough away),
    and while fleeing at low energy he avoids mud.
    """
    REST_GAIN = 2        # energy gained per step spent resting
    REST_BELOW_FRAC = 0.2   # start resting when energy drops below 20% of max ...
    REST_UNTIL_FRAC = 0.5   # ... and keep resting until it is back to 50% (hysteresis)
    FLEE_ENTER = 5       # distance to T-1000 that triggers FLEE
    FLEE_EXIT = 8        # hysteresis: FLEE is kept until T-1000 is further than this

    def __init__(self, x, y, max_energy=60):
        super().__init__("John Connor", "J", x, y, "dodger blue")
        self.state = "ESCAPE"
        self.max_energy = max_energy
        self.energy = max_energy
        self.distance_moved = 0
        self.rest_steps = 0
        self.mud_steps = 0

    def apply_move(self, target, env):
        """Execute a move and pay its energy cost. Staying still recovers energy."""
        if target is None or target == self.pos:
            self.energy = min(self.max_energy, self.energy + self.REST_GAIN)
            self.rest_steps += 1
            return
        c = env.cost(target[0], target[1])
        if self.energy < c:
            # exhausted: cannot enter the cell, rests instead
            self.energy = min(self.max_energy, self.energy + self.REST_GAIN)
            self.rest_steps += 1
            return
        self.energy -= c
        self.x, self.y = target
        self.distance_moved += 1
        if c > 1:
            self.mud_steps += 1

    def decide(self, env, t1000, t800, blocked=()):
        """Return the cell John wants to move to (None = stay)."""
        dist = manhattan(self.pos, t1000.pos)
        threshold = self.FLEE_EXIT if self.state == "FLEE" else self.FLEE_ENTER
        occupied = set(blocked)

        if dist <= threshold:
            self.state = "FLEE"
            return self._flee(env, t1000, occupied)

        # safe from immediate danger: rest if tired (with hysteresis), otherwise run for the goal
        rest_below = self.REST_BELOW_FRAC * self.max_energy
        rest_until = self.REST_UNTIL_FRAC * self.max_energy
        if self.energy < rest_below or (self.state == "REST" and self.energy < rest_until):
            self.state = "REST"
            return None

        self.state = "ESCAPE"
        path = dijkstra(env, self.pos, env.safe_zone, blocked=occupied)  # walk round other agents
        if path and path[0] not in occupied:
            return path[0]
        return None

    def _flee(self, env, t1000, occupied):
        tired = self.energy < 0.4 * self.max_energy
        best, best_score = None, -999
        for dx, dy in [(0, 0)] + DIRS4:
            cell = (self.x + dx, self.y + dy)
            if not env.is_walkable(*cell) or cell in occupied:
                continue
            c = env.cost(*cell)
            if (dx, dy) != (0, 0) and self.energy < c:
                continue  # cannot afford this move
            d_threat = manhattan(cell, t1000.pos)
            d_goal = manhattan(cell, env.safe_zone)
            score = 2 * d_threat - 0.4 * d_goal
            if tired:
                score -= 1.5 * (c - 1)   # energy-aware: avoid mud when low on energy
            if (dx, dy) == (0, 0):
                score -= 3               # standing still next to a threat is a poor choice
            if score > best_score:
                best, best_score = cell, score
        return best


class T800(Agent):
    """Guardian. FSM: FOLLOW / GUARD / INTERCEPT / PROTECT.

    PROTECT: when the T-1000 is close to John the T-800 moves to the cell next to John
    that lies on the shortest path towards the threat (positions itself between them).
    A damaged T-800 stops intercepting far from John and only protects.
    """
    LOW_HEALTH = 30

    def __init__(self, x, y):
        super().__init__("T-800", "T8", x, y, "forest green")
        self.state = "FOLLOW"
        self.first_intervention = None

    def decide(self, env, john, t1000, blocked=()):
        if not self.alive:
            self.state = "DOWN"
            return None
        occupied = set(blocked)
        d_t = manhattan(self.pos, t1000.pos)
        d_j = manhattan(self.pos, john.pos)
        d_threat_john = manhattan(john.pos, t1000.pos)
        weak = self.health <= self.LOW_HEALTH

        if d_threat_john <= 7:
            self.state = "PROTECT"
            line = bfs(env, john.pos, t1000.pos)
            if not line or len(line) < 2:
                return None
            goal = line[0]  # cell adjacent to John, towards the threat
            if goal == self.pos:
                return None
            if d_t <= 1 and not weak:
                return None  # already adjacent to the T-1000: stand and fight
        elif d_t <= 8 and not weak:
            self.state, goal = "INTERCEPT", t1000.pos
        elif d_j > 2:
            self.state, goal = "FOLLOW", john.pos
        else:
            self.state = "GUARD"
            return None

        path = bfs(env, self.pos, goal, blocked=occupied)
        if path and path[0] not in occupied:
            return path[0]
        return None


class T1000(Agent):
    """Adversary. Utility-based choice between ATTACK / PURSUE / AMBUSH / RETREAT.

    Each state gets a score from the T-1000's perception (distance to John, distance of
    John to the safe zone, who is closer to the safe zone, own health, T-800 distance)
    and the highest score wins. Each state has a *different* goal:
        ATTACK  - go to John's current cell
        PURSUE  - cut John off: go to a cell a few steps ahead on John's own route
        AMBUSH  - wait at the safe zone
        RETREAT - move away from the T-800 when damaged
    strategy="chase" disables utility selection (always ATTACK) and is used as the baseline.

    T-1000 ignores mud on purpose (liquid metal), which makes it faster than John off-road.
    """
    LOOKAHEAD = 4

    def __init__(self, x, y, strategy="utility"):
        super().__init__("T-1000", "T1", x, y, "firebrick")
        self.state = "PURSUE"
        self.strategy = strategy
        self.scores = {}

    def evaluate(self, env, john, t800):
        d_john = manhattan(self.pos, john.pos)
        john_to_safe = manhattan(john.pos, env.safe_zone)
        me_to_safe = manhattan(self.pos, env.safe_zone)
        d_t800 = manhattan(self.pos, t800.pos) if t800.alive else 99

        scores = {
            "ATTACK": 12 - d_john,
            "PURSUE": 5.0,
            "AMBUSH": 0.5 * (john_to_safe - me_to_safe) + 2.0,
            "RETREAT": -99.0,
        }
        if self.health < 75 and d_t800 <= 6:
            scores["RETREAT"] = (100 - self.health) / 10 + (7 - d_t800)
        return scores

    def decide(self, env, john, t800, blocked=()):
        occupied = set(blocked)
        if self.strategy == "chase":
            self.scores = {}
            self.state = "ATTACK"
        else:
            self.scores = self.evaluate(env, john, t800)
            self.state = max(self.scores, key=self.scores.get)  # first max wins ties

        if self.state == "RETREAT":
            return self._retreat(env, t800, occupied)

        if self.state == "ATTACK":
            goal = john.pos
        elif self.state == "AMBUSH":
            goal = env.safe_zone
        else:  # PURSUE: intercept ahead of John on his route
            route = dijkstra(env, john.pos, env.safe_zone)
            goal = route[min(self.LOOKAHEAD, len(route)) - 1] if route else john.pos

        if goal == john.pos and manhattan(self.pos, john.pos) == 1:
            return None  # adjacent: stay and strike
        if goal == self.pos:
            return None

        best, best_key = None, None
        for dx, dy in DIRS4:
            cell = (self.x + dx, self.y + dy)
            if not env.is_walkable(*cell) or cell in occupied or cell == john.pos:
                continue
            path = bfs(env, cell, goal)
            if path is None:
                continue
            key = (len(path), max(abs(cell[0] - goal[0]), abs(cell[1] - goal[1])))
            if best_key is None or key < best_key:
                best, best_key = cell, key
        return best

    def _retreat(self, env, t800, occupied):
        best, best_d = None, manhattan(self.pos, t800.pos)
        for dx, dy in DIRS4:
            cell = (self.x + dx, self.y + dy)
            if not env.is_walkable(*cell) or cell in occupied:
                continue
            d = manhattan(cell, t800.pos)
            if d > best_d:
                best, best_d = cell, d
        return best
