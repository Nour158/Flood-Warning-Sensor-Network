<div align="center">

# 🌊 Flood-Warning Sensor Network

**Multi-objective swarm optimization for safer monitoring-hub placement**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white) ![Team](https://img.shields.io/badge/Team-S1--08-087E8B) ![Seed](https://img.shields.io/badge/Seed-2608-087E8B) ![Status](https://img.shields.io/badge/Status-In%20development-orange)

AASTMT · College of Artificial Intelligence · Swarm Intelligence · Fall 2026–2027

</div>

## Overview

This CPU-only simulation positions six flood-warning monitoring hubs to serve changing observation demand while minimizing simulated flood exposure and deployment effort. We compare Random Search, MOPSO and MOGWO using feasible Pareto archives rather than a weighted objective score.

| Monitoring hubs | Observation points | Hours | Risk raster |
|:---:|:---:|:---:|:---:|
| **6** | **30** | **24** | **40 × 40** |

## Dataset preview

![Flood risk map](docs/assets/flood-risk-map.png)

*Actual synthetic environment generated with team seed 2608. Dashed red circles are exclusion zones; no optimized hub locations are shown yet.*

![Hourly monitoring demand](docs/assets/hourly-demand.png)

*Demand varies across observation points and hours. All quantities are normalized simulation units, not real flood measurements.*

## Objectives and constraints

| Objective (minimize) | Meaning |
|---|---|
| f₁ — Worst-hour unmet demand | Protect the hardest hour; Gaussian coverage with σ = 0.12 |
| f₂ — Mean exposure risk | Bilinear interpolation of the flood-risk raster |
| f₃ — Deployment effort | Sum of distances to base divided by 6√2 |

Each candidate is a 12-dimensional vector representing six (x,y) positions. Coordinates are clipped to [0,1]. Minimum hub separation is 0.08; minimum distance from each forbidden center is 0.09. Forbidden centers are (0.25,0.75) and (0.75,0.25). Base is (0.5,0.5). Feasibility tolerance is 10⁻⁹. Feasible candidates outrank infeasible candidates; only feasible non-dominated solutions enter the archive.

## System workflow

```mermaid
flowchart TD
    A[Seed 2608: Generate data] --> B[Objectives and constraints]
    B --> C[Random Search]
    B --> D[MOPSO]
    B --> E[MOGWO]
    C --> F[Feasible Pareto archives]
    D --> F
    E --> F
    F --> G[Compare metrics across five seeds]
    F --> H[Select layout under risk cap]
    H --> I[Demand stress test]
    G --> J[Report and figures]
    I --> J
```

## Team responsibilities

| Member | Role | Ownership | Branch |
|---|---|---|---|
| Nour | R1 | Data, visualizations, objectives, landscape slice, MOPSO | `nour-r1` |
| Hana | R2 | Constraints, dominance, crowding distance, archive, MOGWO | `hana-r2` |
| Youssef | R3 | Random Search, Rastrigin, experiments, metrics, decision and stress analysis | `youssef-r3` |

Every member must understand the full project and prepare for the individual explanation, live modification and contribution discussion.

## Experimental protocol

| Setting | Value |
|---|---|
| Population | 30 |
| Swarm updates | 99 |
| Evaluations per run | 3,000 including initialization |
| Run seeds | 0, 1, 2, 3, 4 |
| Total application evaluations | 45,000 |
| Archive capacity | 100 |
| Hypervolume reference | [1.1, 1.1, 1.1] |
| MOPSO | w=0.7, c₁=c₂=1.5, velocity clipped to ±0.2 |
| MOGWO | a decreases linearly from 2 to 0 |

Use identical initial swarm positions for MOPSO and MOGWO within each seed. Count infeasible evaluations. Separately run the 2-D Rastrigin PSO sanity check with 30 particles and 1,500 evaluations. Report final archive size, HV, feasible fraction and runtime using medians and IQRs. Plot median best-so-far HV at checkpoints 300, 600, …, 3000 using cumulative feasible non-dominated history; final HV uses capped archives.

### Decision and stress test

Select a feasible archived layout with f₂ ≤ 0.35 and minimum f₁; break ties using f₃. If none qualifies, report this and choose minimum f₂; an empty feasible archive means no feasible decision. Multiply `D[8:12, 0:10]` by 1.5 and re-evaluate the original archive without rerunning optimization. Explain how exclusion zones affect otherwise attractive monitoring locations.

## Repository structure

```text
Flood-Warning-Sensor-Network/
├── src/
│   ├── data_generator.py
│   ├── visualization.py
│   ├── objectives.py
│   ├── mopso.py
│   ├── utils.py
│   ├── mogwo.py
│   ├── random_search.py
│   ├── rastrigin.py
│   ├── experiments.py
│   └── decision_analysis.py
├── docs/                 # Team prompts and README visuals
├── figures/              # Final experiment figures
├── results/              # Experiment outputs
├── tests/
├── instance.npz
├── requirements.txt
└── README.md
```

## Getting started (Windows / VS Code)

Open the repository folder in VS Code and run in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.data_generator
```

The current runnable command generates `instance.npz`. The optimizer and experiment modules are starter placeholders; a full experiment command will be documented after integration.

### Collaboration

Clone the shared private repository using its actual GitHub URL. Create your assigned branch with `git switch -c nour-r1` (replace the branch name for your role). Commit your changes, push with `git push -u origin nour-r1` and open a pull request into `main`. Coordinate the shared evaluator and archive interfaces before implementation.

## Progress and submission checklist

- [x] Generate seed-2608 dataset
- [x] README dataset previews
- [ ] Objective functions, constraints and landscape slice
- [ ] Shared Pareto archive and leader selection
- [ ] MOPSO, MOGWO and Random Search
- [ ] Rastrigin sanity check and surface
- [ ] Fifteen application runs and run-level CSV
- [ ] Convergence and three pairwise Pareto projections
- [ ] Selected hub layout, feasibility checks and stress analysis
- [ ] Reproducible notebook or scripts and final run instructions
- [ ] Report (maximum 5 pages)
- [ ] Individual contribution summaries (maximum 150 words each)

## Course references

- Swarm Intelligence Final Project Team Assignments (instructor workbook)
- Swarm Intelligence Project Support — Section Focused (instructor PDF)

*Academic simulation only. No operational flood-warning capability is claimed.*
