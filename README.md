<div align="center">

# Flood-Warning Sensor Network

**Reproducible multi-objective swarm optimization for six flood-warning monitoring hubs**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Team](https://img.shields.io/badge/Team-S1--08-087E8B) ![Seed](https://img.shields.io/badge/Data%20seed-2608-087E8B) ![Status](https://img.shields.io/badge/Experiments-15%20runs-success)

AASTMT · College of Artificial Intelligence · Swarm Intelligence · Fall 2026–2027

</div>

## 1. Project overview

This project studies the placement of **six flood-warning monitoring hubs** in a normalized two-dimensional simulation. A layout must serve spatial observation demand that changes over 24 hours, avoid simulated flood-exposure hotspots and exclusion zones, and limit deployment effort from a central depot.

The project combines three data modalities:

- **Spatial demand:** 30 observation-node coordinates.
- **Temporal demand:** a 24-hour demand matrix for the 30 nodes.
- **Spatial risk:** a 40 × 40 flood-exposure raster.

All data are synthetic and generated deterministically with team seed **2608**. Values are normalized simulation units; this is an academic simulation, not an operational flood forecast or a validated real-world deployment plan.

## 2. Problem formulation

A candidate layout is a 12-dimensional vector containing six `(x, y)` hub positions:

\[
\mathbf{x}=(x_1,y_1,\ldots,x_6,y_6)\in[0,1]^{12}.
\]

All three objectives are minimized:

| Objective | Meaning | Interpretation |
|---|---|---|
| `f1` | Worst-hour unmet demand | Maximum normalized unmet-demand fraction over the 24 hours. |
| `f2` | Mean exposure risk | Mean risk at the six hub positions, using bilinear interpolation on the risk raster. |
| `f3` | Deployment effort | Sum of hub-to-depot distances normalized by `6√2`. |

The coverage strength of node `j` is based on its distance to the nearest hub, using the specified Gaussian coverage scale `σ = 0.12`.

### Feasibility constraints

- Hub coordinates are clipped to `[0, 1]`.
- Every pair of hubs must be at least `0.08` apart.
- Every hub must be at least `0.09` from either forbidden-zone center: `(0.25, 0.75)` and `(0.75, 0.25)`.
- A layout is feasible when total constraint violation is at most `1e-9`.
- Only feasible, non-dominated and non-duplicate objective vectors are retained in the external Pareto archive.

## 3. Algorithms and experimental protocol

The project compares three methods:

1. **Random Search:** uniformly samples candidate layouts as the baseline.
2. **MOPSO:** 30 particles, 99 updates, inertia `w = 0.7`, cognitive/social coefficients `c1 = c2 = 1.5`, and velocity clipping to `[-0.2, 0.2]`.
3. **MOGWO:** 30 wolves, 99 updates, three archive leaders and a linearly decreasing exploration coefficient from 2 to 0.

Each method receives **3,000 objective evaluations per run**. The five run seeds are `0, 1, 2, 3, 4`, giving 15 application runs and 45,000 total candidate evaluations. MOPSO and MOGWO receive identical initial positions within each seed. The external archive capacity is 100.

Final hypervolume (HV) uses reference point `[1.1, 1.1, 1.1]` and the final capped archive. The convergence plot uses cumulative feasible non-dominated history at evaluation checkpoints 300, 600, …, 3,000. Results are summarized using the median and interquartile range (IQR) across the five seeds.

The Rastrigin sanity check is a separate single-objective PSO run on `[-5.12, 5.12]^2`, with 30 particles and 1,500 evaluations including initialization. Its known global minimum is 0 at `(0, 0)`; reaching exactly zero is not required.

## 4. Repository contents

```text
Flood-Warning-Sensor-Network/
├── src/
│   ├── data_generator.py       # deterministic seed-2608 data generator
│   ├── landscape.py            # 2-D objective-landscape slices
│   ├── mogwo.py                # MOGWO implementation
│   ├── mopso.py                # MOPSO implementation
│   ├── objectives.py           # three objective functions
│   ├── rastrigin.py            # Rastrigin function and PSO sanity check
│   ├── utils.py                # constraints, Pareto archive and leader selection
│   └── visualization.py        # dataset visualizations
├── tests/                      # shared regression and objective tests
├── docs/                       # integration notes and contribution records
│   └── assets/                 # README preview images
├── figures/                    # generated figures
├── results/                    # exported CSV and NPZ results
├── instance.npz                # generated dataset and team seed
├── R3_Complete_Experiments_and_Decision_Analysis.ipynb
├── requirements.txt
├── README.md
└── Technical_Report.pdf
```

The R3 Random Search baseline, experiment orchestration, hypervolume analysis, convergence calculations, Pareto projections, risk-cap selection and demand-stress analysis are implemented in the **R3 notebook**. They are not separate `experiments.py`, `random_search.py` or `decision_analysis.py` modules in this repository.

## 5. Setup and run instructions (Windows / PowerShell)

Use Python **3.12.x**. From the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the regression tests:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

Expected test result for the submitted version: **29 passed**.

### Run the R3 experiment notebook

1. Open `R3_Complete_Experiments_and_Decision_Analysis.ipynb` in VS Code.
2. Select the `.venv` Python 3.12 interpreter as the notebook kernel.
3. Run the notebook from top to bottom using **Run All**.
4. Save the notebook after execution so its real cell outputs remain embedded in the `.ipynb` file.

The notebook expects the repository root as its working project and uses the existing `instance.npz` and Rastrigin outputs. If the dataset is missing, regenerate it with:

```powershell
.\.venv\Scripts\python.exe -m src.data_generator
```

If the Rastrigin surface/history outputs are missing, generate them once with:

```powershell
.\.venv\Scripts\python.exe .\src\rastrigin.py
```

Running the full notebook regenerates the R3 CSV/NPZ outputs and R3 figures. Do not change the official team seed, constraints, run seeds or evaluation budgets for the main comparison.

## 6. Generated outputs

### Results

| File | Contents |
|---|---|
| `results/r3_run_level.csv` | One row per method and seed, with metrics and serialized archive data. |
| `results/r3_summary_median_iqr.csv` | Median, Q1, Q3 and IQR for each method/metric. |
| `results/r3_convergence_hv.csv` | 150 per-seed cumulative-HV checkpoints. |
| `results/r3_decision_stress.csv` | Original and +50% demand-stress decisions for all 15 runs. |
| `results/r3_representative_decisions.csv` | Original/stressed decisions for each method's median-HV representative run. |
| `results/r3_archives.npz` | Final positions and objective arrays for all 15 runs. |
| `results/rastrigin_pso_history.csv` | Rastrigin PSO best-so-far history. |

### Figures

- `figures/flood_risk_map.png`
- `figures/hourly_demand.png`
- `figures/total_hourly_demand.png`
- `figures/objective_landscape.png`
- `figures/rastrigin_surface.png`
- `figures/r3_rastrigin_review.png`
- `figures/r3_hypervolume_convergence.png`
- `figures/r3_pairwise_pareto_projections.png`
- `figures/r3_selected_hub_layouts.png`

## 7. Observed experiment summary

The submitted five-seed results report the following medians (IQRs):

| Method | Final HV | Archive size | Feasible fraction | Runtime (s) |
|---|---:|---:|---:|---:|
| Random Search | 0.589046 (0.013606) | 38 (15) | 0.543667 (0.007333) | 1.138131 (0.305316) |
| MOPSO | **0.629948 (0.018090)** | 69 (2) | 0.423667 (0.025333) | 1.373488 (0.348360) |
| MOGWO | 0.624952 (0.004135) | 79 (17) | 0.488667 (0.050333) | 1.203413 (0.246311) |

MOPSO has the highest median HV in these five runs; MOGWO has the largest median archive and the smallest HV IQR; Random Search has the highest median feasible-evaluation fraction and the lowest median runtime. These are descriptive results for this simulation and seed set, not proof that one method is universally best.

The operating-point rule uses the official risk cap `f2 ≤ 0.35`, then minimizes `f1` and breaks ties using `f3`. The demand-stress test multiplies only `D[8:12, 0:10]` by 1.5 and reevaluates the saved archive without rerunning optimization. The notebook also compares a stricter risk cap of 0.25.

## 8. Team responsibilities

| Role | Member | Main responsibility |
|---|---|---|
| R1 | Nour — 231003800 | Data generation, visualizations, objective formulation and MOPSO. |
| R2 | Hana — 231010389 | MOGWO, feasibility, Pareto dominance, crowding distance and shared archive utilities. |
| R3 | Youssef Tamer Osman — 231003511 | Random Search, Rastrigin sanity check, experiments, metrics, hypervolume, convergence, Pareto plots, decision and demand-stress analysis. |

Each student must understand the complete project and be able to explain their own contribution and perform a small live modification during the individual discussion.

## 9. Academic and simulation limitations

The environment is synthetic, uses normalized units and does not incorporate real geographic, hydrological or sensor measurements. Runtime depends on the machine and Python environment. Five seeds provide a reproducible comparison but a limited sample; small median differences should not be interpreted as statistical proof of general superiority. The model is intended for the course simulation only.

## 10. Submission files

The package includes this README, the executed R3 notebook, source modules, tests, `instance.npz`, `requirements.txt`, the generated `results/` and `figures/` directories, `Technical_Report.pdf`, and the R1/R3 contribution records under `docs/`. The existing R2 contribution file is retained as an unapproved draft. Hana should review and replace it with her own final contribution statement if the instructor requires a record from every team member.
