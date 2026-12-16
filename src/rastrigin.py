"""Rastrigin sanity check for the Flood-Warning Sensor Network project.

Assignment requirements implemented here:
- 2-D Rastrigin objective on [-5.12, 5.12]^2
- One single-objective PSO run
- 30 particles
- 1,500 objective evaluations INCLUDING the 30 initial evaluations
- Plot and save the Rastrigin surface

The assignment does not prescribe Rastrigin-PSO hyperparameters or a run seed.
For a reproducible run, this script uses seed 2608 and the team's PSO settings
(w=0.7, c1=c2=1.5). The velocity limit is scaled from the team's normalized
0.2 limit to this domain: 0.2 * (5.12 - (-5.12)) = 2.048. These are explicit
implementation choices, not additional instructor-mandated requirements.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


# ---------------------------------------------------------------------------
# Assignment settings
# ---------------------------------------------------------------------------
DIMENSIONS = 2
LOWER_BOUND = -5.12
UPPER_BOUND = 5.12
GLOBAL_MINIMUM = 0.0
GLOBAL_MINIMUM_POSITION = np.array([0.0, 0.0], dtype=float)

N_PARTICLES = 30
MAX_EVALUATIONS = 1_500  # Includes the initial population evaluations.
RUN_SEED = 2608

# Reproducible PSO settings (documented choices; see module docstring).
INERTIA_WEIGHT = 0.7
COGNITIVE_COEFFICIENT = 1.5
SOCIAL_COEFFICIENT = 1.5
VELOCITY_LIMIT = 0.2 * (UPPER_BOUND - LOWER_BOUND)  # 2.048

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = PROJECT_ROOT / "figures"
RESULTS_DIR = PROJECT_ROOT / "results"


@dataclass(frozen=True)
class RastriginPSOResult:
    """Summary and convergence history from one Rastrigin PSO run."""

    best_position: np.ndarray
    best_value: float
    evaluations: int
    seed: int
    evaluation_history: np.ndarray
    best_value_history: np.ndarray


def rastrigin(position: np.ndarray | list[float] | tuple[float, float]) -> float:
    """Evaluate the 2-D Rastrigin function for one (x, y) position.

    F(x, y) = 20 + x^2 + y^2 - 10[cos(2*pi*x) + cos(2*pi*y)]

    The global minimum is F(0, 0) = 0.
    """
    point = np.asarray(position, dtype=float)

    if point.shape != (DIMENSIONS,):
        raise ValueError(
            f"position must have shape ({DIMENSIONS},), got {point.shape}"
        )
    if not np.all(np.isfinite(point)):
        raise ValueError("position must contain only finite values")
    if np.any(point < LOWER_BOUND) or np.any(point > UPPER_BOUND):
        raise ValueError(
            f"position coordinates must be within [{LOWER_BOUND}, {UPPER_BOUND}]"
        )

    value = (
        20.0
        + np.sum(point**2)
        - 10.0 * np.sum(np.cos(2.0 * np.pi * point))
    )
    # Avoid returning a tiny negative value caused only by floating-point error
    # at the known global minimum.
    return float(max(value, 0.0))


def plot_rastrigin_surface(
    output_path: str | Path | None = None,
    resolution: int = 160,
    show: bool = True,
) -> Path:
    """Create and save a 3-D surface plot of the 2-D Rastrigin function."""
    if resolution < 20:
        raise ValueError("resolution must be at least 20")

    axis = np.linspace(LOWER_BOUND, UPPER_BOUND, resolution)
    x_grid, y_grid = np.meshgrid(axis, axis)
    z_grid = 20.0 + x_grid**2 + y_grid**2 - 10.0 * (
        np.cos(2.0 * np.pi * x_grid) + np.cos(2.0 * np.pi * y_grid)
    )

    if output_path is None:
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
        output = FIGURES_DIR / "rastrigin_surface.png"
    else:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

    figure = plt.figure(figsize=(10, 7))
    axis_3d = figure.add_subplot(111, projection="3d")
    surface = axis_3d.plot_surface(
        x_grid, y_grid, z_grid, cmap="viridis", linewidth=0, antialiased=True
    )
    axis_3d.scatter(
        [0.0], [0.0], [GLOBAL_MINIMUM], color="red", s=45,
        label="Global minimum (0, 0, 0)",
    )
    axis_3d.set_title("2-D Rastrigin Function")
    axis_3d.set_xlabel("x")
    axis_3d.set_ylabel("y")
    axis_3d.set_zlabel("F(x, y)")
    figure.colorbar(surface, ax=axis_3d, shrink=0.65, pad=0.1, label="F(x, y)")
    axis_3d.legend(loc="upper right")
    figure.tight_layout()
    figure.savefig(output, dpi=200, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close(figure)

    return output


def run_rastrigin_pso(
    seed: int = RUN_SEED,
    n_particles: int = N_PARTICLES,
    max_evaluations: int = MAX_EVALUATIONS,
    inertia_weight: float = INERTIA_WEIGHT,
    cognitive_coefficient: float = COGNITIVE_COEFFICIENT,
    social_coefficient: float = SOCIAL_COEFFICIENT,
    velocity_limit: float = VELOCITY_LIMIT,
) -> RastriginPSOResult:
    """Run one reproducible global-best PSO minimization of Rastrigin.

    Every objective call counts as one evaluation. The initial population is
    evaluated first and is included in max_evaluations.
    """
    if n_particles < 1:
        raise ValueError("n_particles must be at least 1")
    if max_evaluations < n_particles:
        raise ValueError(
            "max_evaluations must be at least n_particles so initialization fits"
        )
    if velocity_limit <= 0:
        raise ValueError("velocity_limit must be positive")

    rng = np.random.default_rng(seed)

    # Step 1: Initialize particle positions uniformly in the search space.
    positions = rng.uniform(
        LOWER_BOUND, UPPER_BOUND, size=(n_particles, DIMENSIONS)
    )

    # Step 2: Initialize velocities to zero, as in the team's PSO specification.
    velocities = np.zeros((n_particles, DIMENSIONS), dtype=float)

    # Step 3: Evaluate the initial population (these evaluations count).
    fitness = np.array([rastrigin(position) for position in positions])
    evaluations = n_particles

    # Each particle remembers its best position found so far.
    personal_best_positions = positions.copy()
    personal_best_values = fitness.copy()

    # Global best is the best personal best across the entire swarm.
    best_index = int(np.argmin(personal_best_values))
    global_best_position = personal_best_positions[best_index].copy()
    global_best_value = float(personal_best_values[best_index])

    evaluation_history = [evaluations]
    best_value_history = [global_best_value]

    # Each full swarm update evaluates up to n_particles new candidates.
    while evaluations < max_evaluations:
        remaining = max_evaluations - evaluations
        batch_size = min(n_particles, remaining)

        # Independent random vectors for every particle and coordinate.
        r1 = rng.random((n_particles, DIMENSIONS))
        r2 = rng.random((n_particles, DIMENSIONS))

        # Standard PSO velocity update: inertia + personal + social influence.
        velocities = (
            inertia_weight * velocities
            + cognitive_coefficient * r1 * (personal_best_positions - positions)
            + social_coefficient * r2 * (global_best_position - positions)
        )
        velocities = np.clip(velocities, -velocity_limit, velocity_limit)

        # Move particles and keep them inside the prescribed search bounds.
        positions = np.clip(positions + velocities, LOWER_BOUND, UPPER_BOUND)

        # Evaluate only the number of candidates allowed by the remaining budget.
        new_fitness = np.array(
            [rastrigin(positions[i]) for i in range(batch_size)], dtype=float
        )
        evaluations += batch_size

        # Update personal bests for the particles evaluated in this batch.
        improved_indices = np.flatnonzero(
            new_fitness < personal_best_values[:batch_size]
        )
        personal_best_positions[improved_indices] = positions[improved_indices]
        personal_best_values[improved_indices] = new_fitness[improved_indices]

        # Update the global best using all personal bests.
        best_index = int(np.argmin(personal_best_values))
        if personal_best_values[best_index] < global_best_value:
            global_best_value = float(personal_best_values[best_index])
            global_best_position = personal_best_positions[best_index].copy()

        evaluation_history.append(evaluations)
        best_value_history.append(global_best_value)

    return RastriginPSOResult(
        best_position=global_best_position,
        best_value=global_best_value,
        evaluations=evaluations,
        seed=seed,
        evaluation_history=np.asarray(evaluation_history, dtype=int),
        best_value_history=np.asarray(best_value_history, dtype=float),
    )


def save_convergence_history(
    result: RastriginPSOResult,
    output_path: str | Path | None = None,
) -> Path:
    """Save best-so-far Rastrigin values as a CSV file."""
    if output_path is None:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        output = RESULTS_DIR / "rastrigin_pso_history.csv"
    else:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

    history = np.column_stack(
        (result.evaluation_history, result.best_value_history)
    )
    np.savetxt(
        output,
        history,
        delimiter=",",
        header="evaluations,best_value",
        comments="",
        fmt=["%d", "%.12g"],
    )
    return output


def main() -> None:
    """Generate the required surface plot and execute the single PSO run."""
    print("Checking known Rastrigin values...")
    checks = {
        "F(0, 0)": rastrigin([0.0, 0.0]),
        "F(1, 1)": rastrigin([1.0, 1.0]),
        "F(0.5, 0.5)": rastrigin([0.5, 0.5]),
    }
    for label, value in checks.items():
        print(f"  {label} = {value:.6f}")

    surface_path = plot_rastrigin_surface(show=True)
    result = run_rastrigin_pso()
    history_path = save_convergence_history(result)

    print("\nRastrigin PSO result")
    print(f"  Seed: {result.seed}")
    print(f"  Particles: {N_PARTICLES}")
    print(f"  Objective evaluations: {result.evaluations}")
    print(f"  Best position: ({result.best_position[0]:.8f}, "
          f"{result.best_position[1]:.8f})")
    print(f"  Best objective value: {result.best_value:.12g}")
    print(f"  Known global minimum: {GLOBAL_MINIMUM:.1f} at (0, 0)")
    print(f"  Surface plot saved to: {surface_path}")
    print(f"  Convergence history saved to: {history_path}")


if __name__ == "__main__":
    main()
