
import numpy as np
import pytest

from src.objectives import Problem
from src.mopso import run_mopso


TOL = 1e-9


# Temporary reference constraint function
def violation(x, problem):

    hubs = np.clip(x, 0, 1).reshape(6, 2)

    total = 0.0

    for i in range(6):
        for j in range(i + 1, 6):

            distance = np.linalg.norm(
                hubs[i] - hubs[j]
            )

            total += max(0, 0.08 - distance)

    for hub in hubs:
        for center in problem.forbidden:

            distance = np.linalg.norm(
                hub - center
            )

            total += max(0, 0.09 - distance)

    return total


# Pareto dominance
def dominates(a, b):

    return np.all(a <= b) and np.any(a < b)


# Crowding distance
def crowding_distance(F):

    n = len(F)

    distances = np.zeros(n)

    if n <= 2:
        distances[:] = np.inf
        return distances

    for m in range(F.shape[1]):

        order = np.argsort(
            F[:, m], kind="stable"
        )

        distances[order[0]] = np.inf
        distances[order[-1]] = np.inf

        span = F[order[-1], m] - F[order[0], m]

        if span == 0:
            continue

        for i in range(1, n - 1):

            distances[order[i]] += (
                F[order[i + 1], m]
                - F[order[i - 1], m]
            ) / span

    return distances


# Temporary reference archive
def update_archive(
    archive_X, archive_F,
    X, F, CV, capacity
):

    feasible = CV <= TOL

    all_X = np.vstack([
        archive_X,
        X[feasible]
    ])

    all_F = np.vstack([
        archive_F,
        F[feasible]
    ])

    if len(all_F) == 0:
        return all_X, all_F

    # Remove duplicate objective vectors
    _, indices = np.unique(
        all_F,
        axis=0,
        return_index=True
    )

    all_X = all_X[indices]
    all_F = all_F[indices]

    # Remove dominated solutions
    keep = np.ones(len(all_F), dtype=bool)

    for i in range(len(all_F)):

        dominated = (
            np.all(all_F <= all_F[i], axis=1)
            & np.any(all_F < all_F[i], axis=1)
        )

        if dominated.any():
            keep[i] = False

    all_X = all_X[keep]
    all_F = all_F[keep]

    # Limit archive size
    while len(all_F) > capacity:

        distances = crowding_distance(all_F)

        remove = np.argmin(distances)

        all_X = np.delete(all_X, remove, axis=0)
        all_F = np.delete(all_F, remove, axis=0)

    return all_X, all_F


# Temporary reference leader tournament
def select_leader(archive_X, archive_F, rng):

    distances = crowding_distance(archive_F)

    a, b = rng.integers(
        0, len(archive_X), size=2
    )

    if distances[a] > distances[b]:
        return archive_X[a]

    if distances[b] > distances[a]:
        return archive_X[b]

    return archive_X[a if rng.random() < 0.5 else b]


# Run optimizer once for shared tests
@pytest.fixture(scope="module")
def result():

    return run_mopso(
        Problem(),
        violation,
        update_archive,
        select_leader,
        seed=0
    )


def test_evaluation_budget(result):

    assert result["evaluations"] == 3000


def test_archive_capacity(result):

    assert 0 < result["archive_size"] <= 100


def test_archive_dimensions(result):

    assert result["positions"].shape[1] == 12
    assert result["objectives"].shape[1] == 3

    assert len(result["positions"]) == len(
        result["objectives"]
    )


def test_position_bounds(result):

    X = result["history_X"]

    assert np.isfinite(X).all()
    assert np.all(X >= 0)
    assert np.all(X <= 1)


def test_archive_feasibility(result):

    problem = Problem()

    for x in result["positions"]:

        assert violation(x, problem) <= TOL


def test_non_dominated_archive(result):

    F = result["objectives"]

    for i in range(len(F)):
        for j in range(len(F)):

            if i != j:
                assert not dominates(F[j], F[i])


def test_no_duplicate_objectives(result):

    F = result["objectives"]

    assert len(np.unique(F, axis=0)) == len(F)


def test_objective_correctness(result):

    problem = Problem()

    for x, f in zip(
        result["positions"],
        result["objectives"]
    ):

        assert np.allclose(
            problem.evaluate(x), f
        )


def test_complete_history(result):

    assert result["history_X"].shape == (3000, 12)
    assert result["history_F"].shape == (3000, 3)
    assert result["history_V"].shape == (3000,)


def test_feasible_fraction(result):

    expected = np.mean(
        result["history_V"] <= TOL
    )

    assert np.isclose(
        result["feasible_fraction"], expected
    )

    assert 0 <= expected <= 1


def test_reproducibility(result):

    repeated = run_mopso(
        Problem(),
        violation,
        update_archive,
        select_leader,
        seed=0
    )

    assert np.array_equal(
        result["positions"],
        repeated["positions"]
    )

    assert np.array_equal(
        result["objectives"],
        repeated["objectives"]
    )


def test_shared_initial_positions():

    initial = np.random.default_rng(1).random(
        (30, 12)
    )

    original = initial.copy()

    output = run_mopso(
        Problem(),
        violation,
        update_archive,
        select_leader,
        seed=1,
        initial_positions=initial
    )

    assert np.array_equal(
        output["history_X"][:30],
        original
    )

    assert np.array_equal(initial, original)


def test_no_feasible_leader_fallback():

    def always_infeasible(x, problem):
        return 1.0

    def forbidden_leader(*args):
        raise AssertionError(
            "Archive leader should not be called"
        )

    output = run_mopso(
        Problem(),
        always_infeasible,
        update_archive,
        forbidden_leader,
        seed=0
    )

    assert output["evaluations"] == 3000
    assert output["archive_size"] == 0
    assert output["feasible_fraction"] == 0


def test_runtime(result):

    assert result["runtime"] > 0


if __name__ == "__main__":

    problem = Problem()

    output = run_mopso(
        problem,
        violation,
        update_archive,
        select_leader,
        seed=0
    )

    F = output["objectives"]

    print("\nMOPSO RUN COMPLETED")
    print("-" * 40)

    print("Seed:", output["seed"])
    print("Evaluations:", output["evaluations"])
    print("Archive size:", output["archive_size"])
    print("Feasible fraction:", output["feasible_fraction"])
    print("Runtime:", output["runtime"], "seconds")

    if len(F):

        print("\nMinimum objective values:")
        print("f1:", F[:, 0].min())
        print("f2:", F[:, 1].min())
        print("f3:", F[:, 2].min())

        print("\nMaximum objective values:")
        print("f1:", F[:, 0].max())
        print("f2:", F[:, 1].max())
        print("f3:", F[:, 2].max())

        print("\nMaximum archive violation:")

        print(max(
            violation(x, problem)
            for x in output["positions"]
        ))
