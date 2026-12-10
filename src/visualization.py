
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)


def visualize_data():

    with np.load(ROOT / "instance.npz") as data:
        nodes = data["nodes"]
        D = data["D"]
        R = data["R"]
        depot = data["depot"]
        forbidden = data["forbidden"]

    # Figure 1: Flood-risk map
    fig, ax = plt.subplots(figsize=(8, 7))

    risk_map = ax.imshow(
        R.T,
        origin="lower",
        extent=[0, 1, 0, 1],
        cmap="RdYlGn_r",
        vmin=0,
        vmax=1,
        interpolation="bilinear"
    )

    ax.scatter(
        nodes[:, 0],
        nodes[:, 1],
        c="navy",
        edgecolors="white",
        s=55,
        label="Observation points"
    )

    ax.scatter(
        depot[0],
        depot[1],
        c="black",
        marker="*",
        s=220,
        label="Deployment base"
    )

    for i, center in enumerate(forbidden):
        circle = Circle(
            center,
            radius=0.09,
            fill=False,
            edgecolor="red",
            linestyle="--",
            linewidth=2,
            label="Forbidden zone" if i == 0 else None
        )
        ax.add_patch(circle)

    fig.colorbar(risk_map, ax=ax, label="Flood exposure risk")

    ax.set_title("Flood-Warning Sensor Network — Risk Map")
    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(FIGURES / "flood_risk_map.png", dpi=150)
    plt.close(fig)

    # Figure 2: Hourly demand heatmap
    fig, ax = plt.subplots(figsize=(11, 6))

    heatmap = ax.imshow(
        D,
        aspect="auto",
        origin="lower",
        cmap="viridis"
    )

    fig.colorbar(heatmap, ax=ax, label="Monitoring demand")

    ax.set_title("Hourly Monitoring Demand — Seed 2608")
    ax.set_xlabel("Observation node index")
    ax.set_ylabel("Hour of day")
    ax.set_yticks(np.arange(0, 24, 2))
    ax.set_xticks(np.arange(0, 30, 2))

    fig.tight_layout()
    fig.savefig(FIGURES / "hourly_demand.png", dpi=150)
    plt.close(fig)

    # Figure 3: Total hourly demand
    total_demand = D.sum(axis=1)
    peak_hour = int(np.argmax(total_demand))

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        np.arange(24),
        total_demand,
        marker="o",
        color="teal",
        linewidth=2
    )

    ax.scatter(
        peak_hour,
        total_demand[peak_hour],
        color="red",
        s=100,
        label=f"Peak demand: hour {peak_hour}"
    )

    ax.set_title("Total Monitoring Demand Across 24 Hours")
    ax.set_xlabel("Hour")
    ax.set_ylabel("Total demand")
    ax.set_xticks(np.arange(24))
    ax.grid(alpha=0.25)
    ax.legend()

    fig.tight_layout()
    fig.savefig(FIGURES / "total_hourly_demand.png", dpi=150)
    plt.close(fig)

    print("All three figures generated successfully!")
    print("Peak demand hour:", peak_hour)
    print("Maximum total demand:", total_demand.max())
    print("Minimum total demand:", total_demand.min())
    print("Figures saved to:", FIGURES)


if __name__ == "__main__":
    visualize_data()
