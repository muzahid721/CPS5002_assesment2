"""Single simulation engine shared by main.py (GUI), batch.py (experiments) and trace.py.

One step follows the order required by the brief:
perceive/decide -> act (move) -> resolve interactions (combat) -> update state -> check termination.
Everything random uses a private random.Random(seed), so a run is fully reproducible.
"""
import csv
import random

from environment import Environment
from agents import John, T800, T1000, manhattan

CONFIG = {
    "john_damage_taken": 20,      # T-1000 hit on John
    "t800_damage_taken": 15,      # T-1000 hit on T-800
    "t1000_damage_taken": 25,     # T-800 hit on T-1000
    "t1000_hit_chance": 0.75,
    "t800_hit_chance": 0.85,
    "t1000_cooldown": 1,          # steps between T-1000 attacks
    "t800_cooldown": 0,
    "min_john_to_safe": 10,       # spawn rule: John starts at least this far from the safe zone
    "min_t1000_to_john": 8,       # spawn rule: T-1000 starts at least this far from John
    "contact_distance": 5,        # T-1000 within this distance of John counts as first contact
    "t1000_sprint_every": 3,      # T-1000 gets an extra move every N steps (it is faster than John)
}

LOG_FIELDS = [
    "step", "john_pos", "t800_pos", "t1000_pos", "distance_t1000_john",
    "john_state", "t800_state", "t1000_state",
    "john_health", "t800_health", "t1000_health", "john_energy",
    "t1000_scores", "event",
]


class Simulation:
    def __init__(self, seed=1, john_energy=60, t1000_strategy="utility",
                 max_steps=500, verbose=False, positions=None):
        self.seed = seed
        self.rng = random.Random(seed)
        self.max_steps = max_steps
        self.verbose = verbose
        self.env = Environment(20)
        self.step_count = 0
        self.result = None
        self.log = []

        if positions:  # fixed start positions (used by the GUI default scenario and tests)
            jp, tp, kp = positions
        else:
            jp, tp, kp = self._spawn()
        self.john = John(*jp, max_energy=john_energy)
        self.t800 = T800(*tp)
        self.t1000 = T1000(*kp, strategy=t1000_strategy)
        self.agents = [self.john, self.t800, self.t1000]

        self.metrics = {
            "hits_on_john": 0, "hits_on_t800": 0, "hits_on_t1000": 0,
            "first_contact_step": None, "t800_intervention_step": None,
            "damage_to_john": 0, "damage_to_t1000": 0, "damage_to_t800": 0,
        }

    # ---------- set-up ----------
    def _spawn(self):
        env = self.env
        reach = sorted(env.reachable_cells())          # sorted -> deterministic for a given seed
        far_from_goal = [c for c in reach if manhattan(c, env.safe_zone) >= CONFIG["min_john_to_safe"]]
        john = self.rng.choice(far_from_goal)

        near_john = [c for c in reach if 2 <= manhattan(c, john) <= 4]
        t800 = self.rng.choice(near_john)

        far_from_john = [c for c in reach
                         if manhattan(c, john) >= CONFIG["min_t1000_to_john"] and c not in (john, t800)]
        t1000 = self.rng.choice(far_from_john)
        return john, t800, t1000

    # ---------- helpers ----------
    def _occupied(self, me):
        return {a.pos for a in self.agents if a is not me and a.alive}

    def _attack(self, attacker, target, damage, chance, cooldown, key_hits, key_damage):
        """Adjacent attack with cooldown and hit probability. Returns event text or ''."""
        if attacker.cooldown > 0 or not target.alive:
            return ""
        if manhattan(attacker.pos, target.pos) != 1:
            return ""
        attacker.cooldown = cooldown
        if self.rng.random() < chance:
            target.health = max(0, target.health - damage)
            self.metrics[key_hits] += 1
            self.metrics[key_damage] += damage
            return f"{attacker.name} hit {target.name} (-{damage}, hp {target.health})"
        return f"{attacker.name} missed {target.name}"

    def _finish(self, result):
        self.result = result
        if self.verbose:
            print(f"Simulation ended at step {self.step_count}: {result}")

    # ---------- one step ----------
    def step(self):
        if self.result:
            return self.result
        self.step_count += 1
        john, t800, t1000, env = self.john, self.t800, self.t1000, self.env
        events = []
        old = (john.state, t800.state, t1000.state)

        for a in self.agents:
            a.tick()

        # 1. John perceives, decides, moves
        target = john.decide(env, t1000, t800, blocked=self._occupied(john))
        john.apply_move(target, env)
        if john.pos == env.safe_zone:
            self._record(events, old)
            self._finish("escaped")
            return self.result

        # 2. T-800 perceives, decides, moves, attacks
        if t800.alive:
            target = t800.decide(env, john, t1000, blocked=self._occupied(t800))
            if target:
                t800.x, t800.y = target
            ev = self._attack(t800, t1000, CONFIG["t1000_damage_taken"], CONFIG["t800_hit_chance"],
                              CONFIG["t800_cooldown"], "hits_on_t1000", "damage_to_t1000")
            if ev:
                events.append(ev)
                if self.metrics["t800_intervention_step"] is None:
                    self.metrics["t800_intervention_step"] = self.step_count
        if not t1000.alive:
            self._record(events, old)
            self._finish("t1000_destroyed")
            return self.result

        # 3. T-1000 perceives, decides, moves, attacks (John first, otherwise the T-800)
        moves = 2 if self.step_count % CONFIG["t1000_sprint_every"] == 0 else 1
        for _ in range(moves):
            target = t1000.decide(env, john, t800, blocked=self._occupied(t1000))
            if target:
                t1000.x, t1000.y = target
        ev = self._attack(t1000, john, CONFIG["john_damage_taken"], CONFIG["t1000_hit_chance"],
                          CONFIG["t1000_cooldown"], "hits_on_john", "damage_to_john")
        if not ev and t800.alive:
            ev = self._attack(t1000, t800, CONFIG["t800_damage_taken"], CONFIG["t1000_hit_chance"],
                              CONFIG["t1000_cooldown"], "hits_on_t800", "damage_to_t800")
        if ev:
            events.append(ev)

        # 4. bookkeeping and termination
        if (self.metrics["first_contact_step"] is None
                and manhattan(t1000.pos, john.pos) <= CONFIG["contact_distance"]):
            self.metrics["first_contact_step"] = self.step_count
        self._record(events, old)

        if not john.alive:
            self._finish("eliminated")
        elif self.step_count >= self.max_steps:
            self._finish("time_limit")
        return self.result

    def _record(self, events, old_states):
        john, t800, t1000 = self.john, self.t800, self.t1000
        new_states = (john.state, t800.state, t1000.state)
        for name, o, n in zip(("John", "T-800", "T-1000"), old_states, new_states):
            if o != n:
                events.append(f"{name}: {o} -> {n}")
        scores = ";".join(f"{k}={v:.1f}" for k, v in t1000.scores.items()) if t1000.scores else ""
        row = {
            "step": self.step_count,
            "john_pos": f"{john.x}:{john.y}", "t800_pos": f"{t800.x}:{t800.y}",
            "t1000_pos": f"{t1000.x}:{t1000.y}",
            "distance_t1000_john": manhattan(t1000.pos, john.pos),
            "john_state": john.state, "t800_state": t800.state, "t1000_state": t1000.state,
            "john_health": john.health, "t800_health": t800.health, "t1000_health": t1000.health,
            "john_energy": john.energy, "t1000_scores": scores, "event": " | ".join(events),
        }
        self.log.append(row)
        if self.verbose:
            print(f"step {row['step']:>3}: J{john.pos} {john.state:<6} e={john.energy:<2} | "
                  f"T8{t800.pos} {t800.state:<9} hp={t800.health:<3} | "
                  f"T1{t1000.pos} {t1000.state:<7} hp={t1000.health:<3} | d={row['distance_t1000_john']}"
                  + (f" | {row['event']}" if row["event"] else ""))

    # ---------- running / reporting ----------
    def run(self):
        while not self.result:
            self.step()
        return self.summary()

    def summary(self):
        m = self.metrics
        return {
            "seed": self.seed,
            "result": self.result or "running",
            "steps": self.step_count,
            "john_health": self.john.health,
            "t800_health": self.t800.health,
            "t1000_health": self.t1000.health,
            "john_energy_end": self.john.energy,
            "hits_on_john": m["hits_on_john"],
            "hits_on_t800": m["hits_on_t800"],
            "hits_on_t1000": m["hits_on_t1000"],
            "first_contact_step": m["first_contact_step"] if m["first_contact_step"] is not None else "",
            "t800_intervention_step": m["t800_intervention_step"] if m["t800_intervention_step"] is not None else "",
            "john_distance": self.john.distance_moved,
            "john_rest_steps": self.john.rest_steps,
            "john_mud_steps": self.john.mud_steps,
        }

    def write_log(self, path="decision_log.csv"):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            w.writeheader()
            w.writerows(self.log)
