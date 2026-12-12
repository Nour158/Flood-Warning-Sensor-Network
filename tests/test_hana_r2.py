import unittest

import numpy as np

from src.mogwo import mogwo
from src.utils import (
    ParetoArchive, constraint_violation, crowding_distance, dominates, is_feasible,
)


class SharedRulesTest(unittest.TestCase):
    def test_violation(self):
        hubs = np.array([[0., 0.], [0., 1.], [1., 0.], [1., 1.],
                         [0.5, 0.5], [0.30, 0.75]])
        self.assertAlmostEqual(constraint_violation(hubs), 0.04)
        self.assertTrue(is_feasible(constraint_violation(hubs, exclusion_radius=0.04)))
        hubs[5] = [0.55, 0.5]
        self.assertAlmostEqual(constraint_violation(hubs), 0.03)
        hubs[5] = [0.58, 0.5]
        self.assertTrue(is_feasible(constraint_violation(hubs)))

    def test_feasibility_first(self):
        good = [0.1, 0.2, 0.3]
        bad = [0.2, 0.3, 0.4]
        self.assertTrue(dominates(bad, 0, good, 0.1))
        self.assertTrue(dominates(bad, 0.1, good, 0.2))
        self.assertTrue(dominates(good, 0, bad, 0))
        self.assertFalse(dominates(good, 0, good, 0))

    def test_crowding_skips_constant_objective(self):
        scores = [[0., 1., 2.], [0.5, 0.5, 2.], [1., 0., 2.]]
        np.testing.assert_equal(crowding_distance(scores), [np.inf, 2, np.inf])
        np.testing.assert_equal(crowding_distance([[1, 1, 1]]), [0.])

    def test_archive_fallback_deduplication_and_pruning(self):
        archive = ParetoArchive(np.random.default_rng(0))
        archive.add(np.zeros(12), [0, 0, 0], 1)
        archive.add(np.ones(12), [0, 0, 0], 0.1)
        self.assertEqual(len(archive.objectives), 0)
        np.testing.assert_equal(archive.select_leaders(3), np.ones((3, 12)))

        for index in range(121):
            value = index / 120
            archive.add(np.full(12, value), [value, 1 - value, 0.5], 0)
        archive.add(np.full(12, 0), [0, 1, 0.5], 0)
        archive.add(np.full(12, 0), [1, 1, 1], 0)
        self.assertEqual(len(archive.objectives), 100)
        self.assertEqual(len(np.unique(archive.objectives, axis=0)), 100)
        np.testing.assert_equal(archive.objectives[:, 0].min(), 0.)
        np.testing.assert_equal(archive.objectives[:, 0].max(), 1.)
        self.assertEqual(len(np.unique(archive.select_leaders(3), axis=0)), 3)


class MOGWOTest(unittest.TestCase):
    def test_budget_repeatability_and_feasible_output(self):
        initial = np.random.default_rng(2).random((30, 12))
        seen = []

        def evaluate(position):
            seen.append(position.copy())
            return (position.mean(), np.square(1 - position).mean(), position.std())

        result = mogwo(evaluate, initial, seed=2)
        self.assertEqual(len(seen), 3000)
        np.testing.assert_equal(seen[:30], initial)
        self.assertEqual(result.evaluations, 3000)
        self.assertGreater(len(result.positions), 0)
        self.assertTrue(np.all((np.asarray(seen) >= 0) & (np.asarray(seen) <= 1)))
        self.assertTrue(all(is_feasible(constraint_violation(p)) for p in result.positions))
        repeat = mogwo(evaluate, initial, seed=2)
        np.testing.assert_equal(result.objective_history, repeat.objective_history)
        np.testing.assert_equal(result.positions, repeat.positions)


if __name__ == "__main__":
    unittest.main()
