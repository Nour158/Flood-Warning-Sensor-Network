"""Shared feasibility, Pareto archive, and leader selection for six hubs."""

from itertools import combinations

import numpy as np


MIN_SEPARATION = 0.08
EXCLUSION_RADIUS = 0.09
FEASIBILITY_TOLERANCE = 1e-9
FORBIDDEN_CENTERS = ((0.25, 0.75), (0.75, 0.25))
PAIR_LEFT, PAIR_RIGHT = np.array(list(combinations(range(6), 2))).T


def constraint_violation(position, forbidden=FORBIDDEN_CENTERS, *,
                         exclusion_radius=EXCLUSION_RADIUS):
    """Return total distance shortfall for a layout clipped to [0, 1]."""
    hubs = np.asarray(position, dtype=float)
    if hubs.shape not in ((12,), (6, 2)) or not np.isfinite(hubs).all():
        raise ValueError("Expected six finite (x, y) positions")
    hubs = np.clip(hubs.reshape(6, 2), 0.0, 1.0)
    separations = np.linalg.norm(hubs[PAIR_LEFT] - hubs[PAIR_RIGHT], axis=1)
    center_distances = np.linalg.norm(hubs[:, None] - np.asarray(forbidden), axis=2)
    separation_shortfall = np.maximum(MIN_SEPARATION - separations, 0).sum()
    exclusion_shortfall = np.maximum(exclusion_radius - center_distances, 0).sum()
    return float(separation_shortfall + exclusion_shortfall)


def is_feasible(violation):
    return violation <= FEASIBILITY_TOLERANCE


def dominates(objectives, violation, other_objectives, other_violation):
    """Return whether the first candidate strictly wins by feasibility or Pareto."""
    feasible = is_feasible(violation)
    other_feasible = is_feasible(other_violation)
    if feasible != other_feasible:
        return feasible
    if not feasible:
        return violation < other_violation
    objectives = np.asarray(objectives)
    return bool(np.all(objectives <= other_objectives)
                and np.any(objectives < other_objectives))


def crowding_distance(objectives):
    """Sum normalized neighbor gaps, skipping objectives with no variation."""
    objectives = np.asarray(objectives, dtype=float).reshape(-1, 3)
    distances = np.zeros(len(objectives))
    for column in objectives.T:
        order = np.argsort(column, kind="stable")
        if len(order) == 0:
            break
        values = column[order]
        span = values[-1] - values[0]
        if span == 0:
            continue
        distances[order[[0, -1]]] = np.inf
        distances[order[1:-1]] += (values[2:] - values[:-2]) / span
    return distances


class ParetoArchive:
    """Capped feasible archive with a separate least-violation fallback."""

    def __init__(self, rng, capacity=100):
        # Up to six distinct points can be extremes across three objectives.
        if capacity < 6:
            raise ValueError("Capacity must be at least six to preserve extremes")
        self.rng = rng
        self.capacity = capacity
        self._positions = np.empty((0, 12))
        self._objectives = np.empty((0, 3))
        self._fallback = None
        self._fallback_violation = np.inf

    @property
    def positions(self):
        return self._positions.copy()

    @property
    def objectives(self):
        return self._objectives.copy()

    def add(self, position, objectives, violation):
        position = np.asarray(position, dtype=float).reshape(12)
        objectives = np.asarray(objectives, dtype=float).reshape(3)
        if not is_feasible(violation):
            if violation < self._fallback_violation:
                self._fallback = position.copy()
                self._fallback_violation = violation
            return

        # Weak dominance here also removes exact duplicate objective vectors.
        if np.any(np.all(self._objectives <= objectives, axis=1)):
            return
        keep = ~np.all(objectives <= self._objectives, axis=1)
        self._positions = np.vstack((self._positions[keep], position))
        self._objectives = np.vstack((self._objectives[keep], objectives))

        if len(self._positions) > self.capacity:
            distances = crowding_distance(self._objectives)
            remove = self.rng.choice(np.flatnonzero(distances == distances.min()))
            self._positions = np.delete(self._positions, remove, axis=0)
            self._objectives = np.delete(self._objectives, remove, axis=0)

    def select_leaders(self, count=1):
        """Run two-candidate tournaments, drawing distinct winners when possible."""
        size = len(self._positions)
        if size == 0:
            if self._fallback is None:
                raise ValueError("Evaluate at least one candidate before selecting leaders")
            return np.repeat(self._fallback[None, :], count, axis=0)

        distances = crowding_distance(self._objectives)
        available = np.arange(size)
        leaders = []
        for _ in range(count):
            contestants = self.rng.choice(available, size=min(2, len(available)),
                                          replace=False)
            scores = distances[contestants]
            winner = self.rng.choice(contestants[scores == scores.max()])
            leaders.append(winner)
            if size >= count:
                available = available[available != winner]
        return self._positions[leaders].copy()


def violation(position, problem):
    """Feasibility callback for the team's Problem and MOPSO."""
    return constraint_violation(position, problem.forbidden)


def update_archive(archive_X, archive_F, X, F, CV, capacity, *, rng=None):
    """Update a feasible archive using the team's array-based callback API."""
    archive = ParetoArchive(np.random.default_rng(0) if rng is None else rng, capacity)
    # Existing rows are already feasible, distinct, and non-dominated.
    archive._positions = np.asarray(archive_X, dtype=float).reshape(-1, 12)
    archive._objectives = np.asarray(archive_F, dtype=float).reshape(-1, 3)
    for position, objectives, cv in zip(X, F, CV, strict=True):
        archive.add(position, objectives, cv)
    return archive.positions, archive.objectives


def select_leader(archive_X, archive_F, rng):
    """Choose one leader with the team's MOPSO callback API."""
    archive = ParetoArchive(rng)
    archive._positions = np.asarray(archive_X, dtype=float).reshape(-1, 12)
    archive._objectives = np.asarray(archive_F, dtype=float).reshape(-1, 3)
    return archive.select_leaders(1)[0]
