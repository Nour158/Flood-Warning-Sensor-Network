
import numpy as np
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator

ROOT = Path(__file__).resolve().parents[1]

SIGMA = 0.12
N_HUBS = 6
DIMENSIONS = 12


class Problem:

    def __init__(self, instance_path=None):

        if instance_path is None:
            instance_path = ROOT / "instance.npz"

        with np.load(instance_path) as data:
            self.nodes = data["nodes"]
            self.D = data["D"]
            self.g = data["g"]
            self.R = data["R"]
            self.depot = data["depot"]
            self.forbidden = data["forbidden"]

        self.sigma = SIGMA
        self.n_hubs = N_HUBS
        self.dimensions = DIMENSIONS

        self.risk_interpolator = RegularGridInterpolator(
            (self.g, self.g),
            self.R,
            method="linear",
            bounds_error=True
        )

    def get_positions(self, v):

        v = np.asarray(v, dtype=float)

        if v.size != self.dimensions:
            raise ValueError("A solution must contain 12 coordinates.")

        if not np.isfinite(v).all():
            raise ValueError("Coordinates must be finite.")

        return np.clip(v, 0.0, 1.0).reshape(6, 2)

    def coverage(self, v):

        hubs = self.get_positions(v)

        distances = np.linalg.norm(
            hubs[:, None, :] - self.nodes[None, :, :],
            axis=2
        )

        nearest_distances = distances.min(axis=0)

        coverage = np.exp(
            -(nearest_distances ** 2)
            / (2 * self.sigma ** 2)
        )

        return coverage

    def hourly_unmet(self, v, demand=None):

        if demand is None:
            demand = self.D

        demand = np.asarray(demand, dtype=float)

        if demand.shape != self.D.shape:
            raise ValueError("Demand must have shape (24, 30).")

        if not np.isfinite(demand).all() or np.any(demand < 0):
            raise ValueError("Demand must be finite and nonnegative.")

        coverage = self.coverage(v)

        unmet_demand = demand @ (1.0 - coverage)
        total_demand = demand.sum(axis=1)

        hourly_loss = np.divide(
            unmet_demand,
            total_demand,
            out=np.zeros_like(unmet_demand),
            where=total_demand > 0
        )

        return hourly_loss

    def f1(self, v, demand=None):

        return float(
            np.max(self.hourly_unmet(v, demand))
        )

    def f2(self, v):

        hubs = self.get_positions(v)

        risks = self.risk_interpolator(hubs)

        return float(np.mean(risks))

    def f3(self, v):

        hubs = self.get_positions(v)

        distances = np.linalg.norm(
            hubs - self.depot,
            axis=1
        )

        return float(
            distances.sum() / (self.n_hubs * np.sqrt(2))
        )

    def evaluate(self, v, demand=None):

        return np.array([
            self.f1(v, demand),
            self.f2(v),
            self.f3(v)
        ])


if __name__ == "__main__":

    problem = Problem()

    example = np.array([
        0.15, 0.15,
        0.15, 0.50,
        0.50, 0.15,
        0.50, 0.50,
        0.85, 0.50,
        0.85, 0.85
    ])

    F = problem.evaluate(example)

    print("Objective evaluation successful!")
    print("Decision vector:", example)
    print("f1 - Worst-hour unmet demand:", F[0])
    print("f2 - Mean exposure risk:", F[1])
    print("f3 - Deployment effort:", F[2])

    hourly_loss = problem.hourly_unmet(example)

    print("Worst coverage hour:", np.argmax(hourly_loss))
    print("Average hourly unmet demand:", hourly_loss.mean())
    print("Maximum hourly unmet demand:", hourly_loss.max())
