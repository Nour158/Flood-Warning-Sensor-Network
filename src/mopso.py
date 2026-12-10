
import numpy as np
from time import perf_counter

from src.objectives import Problem


POPULATION = 30
ITERATIONS = 99
DIMENSIONS = 12

W = 0.7
C1 = 1.5
C2 = 1.5

VMAX = 0.2
ARCHIVE_CAPACITY = 100
TOL = 1e-9


def run_mopso(
    problem,
    violation,
    update_archive,
    select_leader,
    seed=0,
    initial_positions=None
):

    start = perf_counter()

    rng = np.random.default_rng(seed)

    # Initialize particle positions
    if initial_positions is None:
        X = rng.uniform(
            0, 1,
            (POPULATION, DIMENSIONS)
        )
    else:
        X = np.asarray(
            initial_positions,
            dtype=float
        ).copy()

    if X.shape != (POPULATION, DIMENSIONS):
        raise ValueError(
            "Initial positions must have shape (30, 12)"
        )

    if not np.isfinite(X).all():
        raise ValueError("Positions must be finite.")

    X = np.clip(X, 0, 1)

    # Initialize velocities
    V = np.zeros_like(X)

    # Store evaluation history
    history_X = []
    history_F = []
    history_V = []

    evaluations = 0

    # Evaluate every particle
    def evaluate_population(positions):

        nonlocal evaluations

        F = np.array([
            problem.evaluate(x)
            for x in positions
        ])

        CV = np.array([
            violation(x, problem)
            for x in positions
        ])

        evaluations += len(positions)

        history_X.extend(positions.copy())
        history_F.extend(F.copy())
        history_V.extend(CV.copy())

        return F, CV

    F, CV = evaluate_population(X)

    # Initialize personal bests
    P = X.copy()
    PF = F.copy()
    PCV = CV.copy()

    # Initialize Pareto archive
    archive_X = np.empty((0, DIMENSIONS))
    archive_F = np.empty((0, 3))

    archive_X, archive_F = update_archive(
        archive_X,
        archive_F,
        X,
        F,
        CV,
        ARCHIVE_CAPACITY
    )

    # Best least-violation candidate
    fallback_index = np.argmin(CV)
    fallback = X[fallback_index].copy()
    fallback_cv = CV[fallback_index]

    # Feasibility-first comparison
    def prefer_candidate(f_new, cv_new, f_old, cv_old):

        new_feasible = cv_new <= TOL
        old_feasible = cv_old <= TOL

        if new_feasible and not old_feasible:
            return True

        if old_feasible and not new_feasible:
            return False

        if not new_feasible and not old_feasible:

            if cv_new < cv_old:
                return True

            if cv_new > cv_old:
                return False

            return rng.random() < 0.5

        new_dominates = (
            np.all(f_new <= f_old)
            and np.any(f_new < f_old)
        )

        old_dominates = (
            np.all(f_old <= f_new)
            and np.any(f_old < f_new)
        )

        if new_dominates:
            return True

        if old_dominates:
            return False

        # Random choice for non-dominated alternatives
        return rng.random() < 0.5

    # Main optimization loop
    for iteration in range(ITERATIONS):

        leaders = np.empty_like(X)

        for i in range(POPULATION):

            if len(archive_X) > 0:

                leaders[i] = select_leader(
                    archive_X,
                    archive_F,
                    rng
                )

            else:
                leaders[i] = fallback

        # Random cognitive and social coefficients
        r1 = rng.random(X.shape)
        r2 = rng.random(X.shape)

        # Velocity update
        V = (
            W * V
            + C1 * r1 * (P - X)
            + C2 * r2 * (leaders - X)
        )

        V = np.clip(V, -VMAX, VMAX)

        # Position update
        X = np.clip(X + V, 0, 1)

        # Evaluate updated particles
        F, CV = evaluate_population(X)

        # Update least-violation fallback
        best_index = np.argmin(CV)

        if CV[best_index] < fallback_cv:

            fallback_cv = CV[best_index]
            fallback = X[best_index].copy()

        # Update personal bests
        for i in range(POPULATION):

            if prefer_candidate(
                F[i],
                CV[i],
                PF[i],
                PCV[i]
            ):

                P[i] = X[i].copy()
                PF[i] = F[i].copy()
                PCV[i] = CV[i]

        # Update feasible Pareto archive
        archive_X, archive_F = update_archive(
            archive_X,
            archive_F,
            X,
            F,
            CV,
            ARCHIVE_CAPACITY
        )

    # Convert history to arrays
    history_X = np.asarray(history_X)
    history_F = np.asarray(history_F)
    history_V = np.asarray(history_V)

    runtime = perf_counter() - start

    # Verify evaluation budget
    assert evaluations == 3000

    return {
        "algorithm": "MOPSO",
        "seed": seed,
        "positions": archive_X,
        "objectives": archive_F,
        "evaluations": evaluations,
        "archive_size": len(archive_F),
        "feasible_fraction": float(
            np.mean(history_V <= TOL)
        ),
        "runtime": runtime,
        "history_X": history_X,
        "history_F": history_F,
        "history_V": history_V
    }
