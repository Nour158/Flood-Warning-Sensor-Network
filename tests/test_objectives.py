
import numpy as np
from src.objectives import Problem

problem = Problem()


def test_objective_shape():

    v = np.random.default_rng(0).random(12)

    assert problem.evaluate(v).shape == (3,)


def test_objective_bounds():

    rng = np.random.default_rng(2608)

    for _ in range(100):

        v = rng.random(12)
        F = problem.evaluate(v)

        assert np.isfinite(F).all()
        assert np.all(F >= 0)
        assert np.all(F <= 1)


def test_zero_deployment_effort():

    v = np.tile(problem.depot, 6)

    assert np.isclose(problem.f3(v), 0)


def test_corner_deployment_effort():

    v = np.zeros(12)

    assert np.isclose(problem.f3(v), 0.5)


def test_exact_grid_risk():

    i, j = 10, 20

    point = np.array([
        problem.g[i],
        problem.g[j]
    ])

    v = np.tile(point, 6)

    assert np.isclose(
        problem.f2(v),
        problem.R[i, j]
    )


def test_bilinear_interpolation():

    i, j = 10, 20

    point = np.array([
        (problem.g[i] + problem.g[i + 1]) / 2,
        (problem.g[j] + problem.g[j + 1]) / 2
    ])

    expected = (
        problem.R[i, j]
        + problem.R[i + 1, j]
        + problem.R[i, j + 1]
        + problem.R[i + 1, j + 1]
    ) / 4

    assert np.isclose(
        problem.f2(np.tile(point, 6)),
        expected
    )


def test_full_coverage_at_node():

    v = np.tile(problem.nodes[0], 6)

    assert np.isclose(problem.coverage(v)[0], 1)


def test_worst_hour():

    v = np.random.default_rng(0).random(12)

    hourly = problem.hourly_unmet(v)

    assert np.isclose(problem.f1(v), hourly.max())
    assert problem.f1(v) >= hourly.mean()


def test_stress_demand():

    v = np.random.default_rng(0).random(12)

    stressed = problem.D.copy()
    stressed[8:12, 0:10] *= 1.5

    original_F = problem.evaluate(v)
    stressed_F = problem.evaluate(v, stressed)

    assert np.allclose(
        original_F[1:],
        stressed_F[1:]
    )


def test_reproducibility():

    v = np.random.default_rng(0).random(12)

    assert np.array_equal(
        problem.evaluate(v),
        problem.evaluate(v)
    )
