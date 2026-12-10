
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from pathlib import Path
from src.objectives import Problem

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)


def generate_landscape(resolution=60):

    problem = Problem()

    # Fix the first five monitoring hubs
    fixed_hubs = np.array([
        [0.15, 0.15],
        [0.15, 0.50],
        [0.50, 0.15],
        [0.50, 0.50],
        [0.85, 0.50]
    ])

    grid = np.linspace(0, 1, resolution)
    X, Y = np.meshgrid(grid, grid)

    F = np.zeros((resolution, resolution, 3))
    feasible = np.ones(
        (resolution, resolution),
        dtype=bool
    )

    # Move the sixth hub through every grid position
    for i in range(resolution):

        for j in range(resolution):

            moving_hub = np.array([
                X[i, j],
                Y[i, j]
            ])

            hubs = np.vstack([
                fixed_hubs,
                moving_hub
            ])

            F[i, j] = problem.evaluate(
                hubs.flatten()
            )

            # Check moving hub separation
            distances = np.linalg.norm(
                fixed_hubs - moving_hub,
                axis=1
            )

            # Check forbidden zones
            forbidden_distances = np.linalg.norm(
                problem.forbidden - moving_hub,
                axis=1
            )

            violation = (
                np.maximum(0, 0.08 - distances).sum()
                + np.maximum(
                    0, 0.09 - forbidden_distances
                ).sum()
            )

            feasible[i, j] = violation <= 1e-9

    names = [
        "Worst-hour unmet demand",
        "Mean exposure risk",
        "Deployment effort"
    ]

    fig, axes = plt.subplots(
        1, 3,
        figsize=(17, 5.5)
    )

    for k, ax in enumerate(axes):

        surface = ax.contourf(
            X,
            Y,
            F[:, :, k],
            levels=25,
            cmap="viridis"
        )

        fig.colorbar(
            surface,
            ax=ax,
            label=f"Objective f{k + 1}"
        )

        # Shade infeasible locations
        ax.contourf(
            X,
            Y,
            (~feasible).astype(int),
            levels=[0.5, 1.5],
            colors=["red"],
            alpha=0.25
        )

        # Show fixed hubs
        ax.scatter(
            fixed_hubs[:, 0],
            fixed_hubs[:, 1],
            marker="^",
            c="white",
            edgecolors="black",
            s=65,
            label="Fixed hubs"
        )

        # Show forbidden zones
        for center in problem.forbidden:

            ax.add_patch(
                Circle(
                    center,
                    0.09,
                    fill=False,
                    edgecolor="red",
                    linestyle="--",
                    linewidth=1.5
                )
            )

        # Find best feasible position for this objective
        masked = np.where(
            feasible,
            F[:, :, k],
            np.inf
        )

        best_index = np.unravel_index(
            np.argmin(masked),
            masked.shape
        )

        best_x = X[best_index]
        best_y = Y[best_index]

        ax.scatter(
            best_x,
            best_y,
            marker="*",
            c="yellow",
            edgecolors="black",
            s=180,
            label="Best feasible grid point"
        )

        ax.set_title(
            f"f{k + 1}: {names[k]}"
        )

        ax.set_xlabel("Moving hub X")
        ax.set_ylabel("Moving hub Y")
        ax.set_aspect("equal")
        ax.legend(fontsize=7)

        print(f"\nObjective f{k + 1}")
        print("Name:", names[k])
        print("Minimum feasible value:",
              masked[best_index])
        print("Best feasible position:",
              (best_x, best_y))
        print("Maximum feasible value:",
              F[:, :, k][feasible].max())

    fig.suptitle(
        "2-D Objective Landscape Slices - Seed 2608"
    )

    fig.tight_layout()

    fig.savefig(
        FIGURES / "objective_landscape.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("\nLandscape analysis completed!")
    print("Sampled positions:", resolution ** 2)
    print("Feasible positions:", feasible.sum())
    print("Infeasible positions:", (~feasible).sum())
    print("Feasible fraction:", feasible.mean())
    print("Saved to:",
          FIGURES / "objective_landscape.png")


if __name__ == "__main__":
    generate_landscape()
