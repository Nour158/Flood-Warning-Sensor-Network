"""Multi-objective Grey Wolf Optimizer for the flood-warning simulation."""

from dataclasses import dataclass
from time import perf_counter

import numpy as np

from .utils import FORBIDDEN_CENTERS, ParetoArchive, constraint_violation, is_feasible


@dataclass
class MOGWOResult:
    positions: np.ndarray
    objectives: np.ndarray
    objective_history: np.ndarray
    violation_history: np.ndarray
    seconds: float
    position_history: np.ndarray

    @property
    def evaluations(self):
        return len(self.violation_history)

    @property
    def feasible_fraction(self):
        return float(np.mean(is_feasible(self.violation_history)))


def mogwo(evaluate, initial_positions, *, seed, forbidden=FORBIDDEN_CENTERS):
    """Run 30 wolves for 99 updates. evaluate receives a flat 12-D layout.

    Supply the same initial positions to MOPSO for a fair comparison.
    History includes initialization and every update in evaluation order.
    """
    start = perf_counter()
    initial_positions = np.asarray(initial_positions, dtype=float)
    if initial_positions.shape != (30, 12) or not np.isfinite(initial_positions).all():
        raise ValueError("Expected 30 finite initial positions with 12 coordinates each")
    positions = np.clip(initial_positions, 0, 1)
    rng = np.random.default_rng(seed)
    archive = ParetoArchive(rng)
    position_history = np.empty((3000, 12))
    objectives = np.empty((3000, 3))
    violations = np.empty(3000)

    for generation in range(100):
        if generation:
            a = 2 * (99 - generation) / 98
            leaders = archive.select_leaders(3)[:, None, :]
            # Each leader and wolf uses independent vectors for A and C.
            a_vectors = a * (2 * rng.random((3, 30, 12)) - 1)
            c_vectors = 2 * rng.random((3, 30, 12))
            proposals = leaders - a_vectors * np.abs(c_vectors * leaders - positions)
            positions = np.clip(proposals.mean(axis=0), 0, 1)

        for index, position in enumerate(positions, start=30 * generation):
            scores = np.asarray(evaluate(position), dtype=float)
            if scores.shape != (3,) or not np.isfinite(scores).all():
                raise ValueError("evaluate must return three finite objectives")
            violation = constraint_violation(position, forbidden)
            position_history[index] = position
            objectives[index] = scores
            violations[index] = violation
            archive.add(position, scores, violation)

    return MOGWOResult(archive.positions, archive.objectives, objectives, violations,
                       perf_counter() - start, position_history)


def run_mogwo(problem, seed=0, initial_positions=None):
    """Run against the team's Problem and return the same keys as MOPSO."""
    if initial_positions is None:
        initial_positions = np.random.default_rng(seed).random((30, 12))
    result = mogwo(problem.evaluate, initial_positions, seed=seed,
                   forbidden=problem.forbidden)
    return {
        "algorithm": "MOGWO",
        "seed": seed,
        "positions": result.positions,
        "objectives": result.objectives,
        "evaluations": result.evaluations,
        "archive_size": len(result.objectives),
        "feasible_fraction": result.feasible_fraction,
        "runtime": result.seconds,
        "history_X": result.position_history,
        "history_F": result.objective_history,
        "history_V": result.violation_history,
    }
