
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEAM_SEED = 2608


def generate_data():
    # Reproducible random generator
    rng = np.random.default_rng(TEAM_SEED)

    # 30 observation points
    nodes = rng.uniform(0.05, 0.95, (30, 2))
    base = rng.uniform(0.5, 1.5, 30)

    # Hourly monitoring demand
    peak = rng.integers(0, 24, 30)
    t = np.arange(24)[:, None]

    dt = np.minimum(abs(t - peak), 24 - abs(t - peak))

    D = base[None, :] * (0.25 + np.exp(-dt**2 / 18))

    # Flood-risk raster
    hot = rng.uniform(0.15, 0.85, (4, 2))
    g = np.linspace(0, 1, 40)

    X, Y = np.meshgrid(g, g, indexing="ij")
    xy = np.stack([X, Y], axis=-1)

    bumps = np.exp(
        -np.sum(
            (xy[:, :, None, :] - hot)**2,
            axis=-1
        ) / (2 * 0.10**2)
    ).max(axis=2)

    R = 0.6 * bumps + 0.2 * (
        np.sin(6 * np.pi * X)**2
        + np.sin(6 * np.pi * Y)**2
    )

    # Base and forbidden zones
    depot = np.array([0.5, 0.5])

    forbidden = np.array([
        [0.25, 0.75],
        [0.75, 0.25]
    ])

    # Save the generated instance
    output = ROOT / "instance.npz"

    np.savez(
        output,
        nodes=nodes,
        D=D,
        g=g,
        R=R,
        depot=depot,
        forbidden=forbidden,
        seed=TEAM_SEED
    )

    print("Dataset generated successfully!")
    print("Team seed:", TEAM_SEED)
    print("Observation points:", nodes.shape)
    print("Hourly demand:", D.shape)
    print("Risk raster:", R.shape)
    print("Risk minimum:", R.min())
    print("Risk maximum:", R.max())
    print("Base:", depot)
    print("Forbidden centers:", forbidden)
    print("Saved to:", output)


if __name__ == "__main__":
    generate_data()
