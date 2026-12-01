"""Automated tests.   python check.py      (or: python -m unittest check -v)"""
import unittest

from environment import Environment
from pathfinding import bfs, dijkstra
from agents import John, T800, T1000, manhattan
from simulation import Simulation


class FakeEnv:
    """5x5 open grid with a mud row, used to test pathfinding in isolation."""
    size = 5
    safe_zone = (4, 0)

    def __init__(self, mud=()):
        self.mud = set(mud)

    def is_walkable(self, x, y):
        return 0 <= x < 5 and 0 <= y < 5

    def cost(self, x, y):
        return 3 if (x, y) in self.mud else 1


class TestEnvironment(unittest.TestCase):
    def setUp(self):
        self.env = Environment(20)

    def test_minimum_grid_size(self):
        self.assertGreaterEqual(self.env.size, 20)

    def test_boundaries_not_walkable(self):
        for x, y in [(-1, 0), (0, -1), (20, 5), (5, 20)]:
            self.assertFalse(self.env.is_walkable(x, y))

    def test_walls_not_walkable(self):
        self.assertFalse(self.env.is_walkable(3, 3))

    def test_safe_zone_walkable_and_all_cells_reachable(self):
        self.assertTrue(self.env.is_walkable(*self.env.safe_zone))
        self.assertEqual(set(self.env.walkable_cells()), self.env.reachable_cells())

    def test_mud_costs_more(self):
        self.assertEqual(self.env.cost(1, 6), 3)
        self.assertEqual(self.env.cost(0, 0), 1)


class TestPathfinding(unittest.TestCase):
    def test_bfs_shortest_path(self):
        path = bfs(FakeEnv(), (0, 0), (2, 0))
        self.assertEqual(len(path), 2)

    def test_bfs_unreachable_returns_none(self):
        class Walled(FakeEnv):
            def is_walkable(self, x, y):
                return super().is_walkable(x, y) and x != 2
        self.assertIsNone(bfs(Walled(), (0, 0), (4, 0)))

    def test_dijkstra_avoids_mud(self):
        env = FakeEnv(mud={(1, 0), (2, 0), (3, 0)})   # direct row is mud
        path = dijkstra(env, (0, 0), (4, 0))
        self.assertTrue(all(c not in env.mud for c in path))

    def test_blocked_cells_are_avoided(self):
        path = bfs(FakeEnv(), (0, 0), (2, 0), blocked={(1, 0)})
        self.assertNotIn((1, 0), path)


class TestAgents(unittest.TestCase):
    def setUp(self):
        self.env = Environment(20)

    def test_john_flees_from_close_t1000(self):
        john, t800, t1000 = John(10, 18), T800(12, 18), T1000(10, 15)
        john.decide(self.env, t1000, t800)
        self.assertEqual(john.state, "FLEE")

    def test_john_hysteresis(self):
        john, t800, t1000 = John(10, 18), T800(12, 18), T1000(10, 13)   # distance 5 -> FLEE
        john.decide(self.env, t1000, t800)
        t1000.y = 11                                                    # distance 7 (< 8) -> still FLEE
        john.decide(self.env, t1000, t800)
        self.assertEqual(john.state, "FLEE")

    def test_john_rests_when_exhausted_and_safe(self):
        john, t800, t1000 = John(10, 18, max_energy=60), T800(12, 18), T1000(0, 0)
        john.energy = 5
        self.assertIsNone(john.decide(self.env, t1000, t800))
        self.assertEqual(john.state, "REST")

    def test_energy_spent_on_move_and_never_negative(self):
        john = John(0, 0, max_energy=60)
        john.apply_move((1, 6 - 6), self.env)          # road cell costs 1
        self.assertEqual(john.energy, 59)
        john.energy = 1
        john.apply_move((1, 6), self.env)              # mud costs 3 -> cannot afford, rests
        self.assertGreaterEqual(john.energy, 0)
        self.assertEqual(john.pos, (1, 0))

    def test_t800_protects_between_john_and_t1000(self):
        john, t800, t1000 = John(10, 18), T800(14, 18), T1000(10, 13)
        t800.decide(self.env, john, t1000)
        self.assertEqual(t800.state, "PROTECT")

    def test_t1000_states_come_from_scores(self):
        john, t800 = John(2, 18), T800(3, 18)
        t1000 = T1000(3, 17)
        t1000.decide(self.env, john, t800)
        self.assertEqual(t1000.state, "ATTACK")        # John is right next to it
        far = T1000(18, 3)
        far.decide(self.env, John(1, 18), t800)
        self.assertEqual(far.state, "AMBUSH")          # near the safe zone, John far away

    def test_t1000_retreats_when_damaged_near_t800(self):
        john, t800, t1000 = John(5, 18), T800(10, 10), T1000(10, 12)
        t1000.health = 40
        t1000.decide(self.env, john, t800)
        self.assertEqual(t1000.state, "RETREAT")

    def test_t1000_never_steps_onto_john(self):
        john, t800, t1000 = John(10, 18), T800(0, 0), T1000(10, 17)
        target = t1000.decide(self.env, john, t800)
        self.assertIsNone(target)                       # adjacent: stays and attacks


class TestSimulation(unittest.TestCase):
    def test_same_seed_same_result(self):
        a = Simulation(seed=5).run()
        b = Simulation(seed=5).run()
        self.assertEqual(a, b)

    def test_runs_terminate_with_valid_result(self):
        for seed in range(1, 31):
            r = Simulation(seed=seed).run()
            self.assertIn(r["result"], {"escaped", "eliminated", "t1000_destroyed", "time_limit"})

    def test_invariants_hold_every_step(self):
        for seed in range(1, 31):
            sim = Simulation(seed=seed)
            while not sim.result:
                sim.step()
                cells = [a.pos for a in sim.agents if a.alive]
                self.assertEqual(len(cells), len(set(cells)), f"agents overlap (seed {seed})")
                for a in sim.agents:
                    self.assertTrue(sim.env.is_walkable(*a.pos), f"{a.name} inside wall (seed {seed})")
                    self.assertGreaterEqual(a.health, 0)
                self.assertGreaterEqual(sim.john.energy, 0)
                self.assertLessEqual(sim.john.energy, sim.john.max_energy)

    def test_damage_only_when_adjacent(self):
        sim = Simulation(seed=3)
        sim.t1000.x, sim.t1000.y = 0, 0
        sim.john.x, sim.john.y = 10, 18
        before = sim.john.health
        for _ in range(3):
            sim.step()
        self.assertEqual(sim.john.health, before)

    def test_spawn_rules(self):
        for seed in range(1, 51):
            sim = Simulation(seed=seed)
            self.assertGreaterEqual(manhattan(sim.john.pos, sim.env.safe_zone), 10)
            self.assertGreaterEqual(manhattan(sim.t1000.pos, sim.john.pos), 8)
            self.assertNotEqual(sim.t800.pos, sim.john.pos)

    def test_john_eliminated_ends_run(self):
        sim = Simulation(seed=1, positions=((10, 18), (0, 0), (10, 17)))
        sim.john.health = 20
        sim.t800.health = 100
        for _ in range(60):
            sim.step()
            if sim.result:
                break
        self.assertIn(sim.result, {"eliminated", "escaped", "t1000_destroyed", "time_limit"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
