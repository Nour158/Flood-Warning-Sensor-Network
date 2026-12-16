# Flood-Warning Sensor Network
## Technical Report — Team S1–08, Seed 2608

**Course:** Swarm Intelligence · College of Artificial Intelligence · AASTMT  
**R3 student:** Youssef Tamer Osman · **Registration number:** 231003511  
**Methods:** Random Search, MOPSO and MOGWO

## Abstract

This project optimizes the placement of six flood-warning monitoring hubs in a synthetic normalized environment. It combines 30 spatial observation points, 24-hour monitoring demand and a 40 × 40 risk raster. Three conflicting objectives are minimized: worst-hour unmet demand, mean exposure risk and normalized deployment effort. Random Search, Multi-Objective Particle Swarm Optimization (MOPSO) and Multi-Objective Grey Wolf Optimizer (MOGWO) were compared using five seeds and an equal budget of 3,000 evaluations per run. The submitted results contain 15 runs, feasible Pareto archives, hypervolume/convergence analysis, pairwise objective projections and risk-cap/demand-stress decisions.

## 1. Problem formulation

A solution is a 12-dimensional vector \(x=(x_1,y_1,\ldots,x_6,y_6)\in[0,1]^12\), representing six hub positions. For each observation node, coverage is computed from the distance to its nearest hub using a Gaussian decay with \(\sigma=0.12\). The objectives are:

- \(f_1\): the maximum across 24 hours of the normalized unmet-demand fraction; this protects the worst-served hour rather than optimizing an hourly average.
- \(f_2\): the mean interpolated exposure risk at the six hub positions, using bilinear interpolation on the risk raster.
- \(f_3\): the sum of Euclidean distances from the six hubs to the depot, normalized by \(6\sqrt 2\).

All objectives are minimized. Feasibility requires pairwise hub separation of at least 0.08 and distance of at least 0.09 from each forbidden-zone center, with total violation no greater than \(10^-9\). Only feasible non-dominated objective vectors are retained in the external archive; exact duplicate objective vectors are removed.

## 2. Experimental design

The synthetic instance uses team seed 2608: 30 nodes, a 24 × 30 demand matrix, a 40 × 40 risk raster, depot `(0.5, 0.5)` and forbidden centers `(0.25, 0.75)` and `(0.75, 0.25)`. Random Search evaluates 3,000 uniform candidates per run. MOPSO uses 30 particles and 99 updates with \(w=0.7\), \(c_1=c_2=1.5\), and velocity clipping at ±0.2. MOGWO uses 30 wolves and 99 updates, with its exploration coefficient decreasing from 2 to 0. Both swarm methods use the same initial 30 positions within each seed.

Each method was run with seeds 0–4, giving 15 runs and 45,000 total evaluations. Archive capacity was 100. Final 3-D hypervolume uses reference point `[1.1, 1.1, 1.1]`; convergence hypervolume is computed from cumulative feasible non-dominated history at checkpoints 300 through 3,000. Median and IQR are reported across five seeds.

## 3. Comparative results

| Method | Median HV (IQR) | Median archive size (IQR) | Feasible fraction (IQR) | Runtime seconds (IQR) |
|---|---:|---:|---:|---:|
| Random Search | 0.589046 (0.013606) | 38 (15) | 0.543667 (0.007333) | 1.138131 (0.305316) |
| MOPSO | 0.629948 (0.018090) | 69 (2) | 0.423667 (0.025333) | 1.373488 (0.348360) |
| MOGWO | 0.624952 (0.004135) | 79 (17) | 0.488667 (0.050333) | 1.203413 (0.246311) |

MOPSO produced the highest median final HV (0.629948) in this five-seed experiment. MOGWO produced the largest median archive (79) and the smallest HV IQR (0.004135). Random Search had the highest median feasible-evaluation fraction (0.543667) and the lowest median runtime (1.138131 s). These metrics describe different aspects of performance, so the results do not support declaring one algorithm best in every respect. Runtime is environment-dependent, and five seeds are a limited sample.

The median best-so-far HV convergence plot shows all methods improving as evaluations increase, with MOPSO finishing at the highest median HV in the submitted runs. The pairwise Pareto projections show the trade-offs among the three minimized objectives rather than a single scalar optimum.

## 4. Operating-point and demand-stress analysis

The official operating-point rule first filters for \(f_2\leq0.35\), then selects the smallest \(f_1\), breaking ties by \(f_3\). The notebook also evaluates a stricter risk cap of 0.25. For the median-HV representative run of each method, the original and +50% demand-stress decisions are:

| Method | Seed | Scenario | f1 | f2 | f3 | Constraint violation | Worst hour |
|---|---:|---|---:|---:|---:|---:|---:|
| RandomSearch | 1 | Original | 0.428602 | 0.251222 | 0.257029 | 0.0 | 4 |
| RandomSearch | 1 | Demand +50% | 0.428602 | 0.251222 | 0.257029 | 0.0 | 4 |
| MOPSO | 4 | Original | 0.433699 | 0.349321 | 0.195673 | 0.0 | 12 |
| MOPSO | 4 | Demand +50% | 0.436249 | 0.271896 | 0.191103 | 0.0 | 0 |
| MOGWO | 1 | Original | 0.459004 | 0.307408 | 0.187513 | 0.0 | 4 |
| MOGWO | 1 | Demand +50% | 0.459004 | 0.307408 | 0.187513 | 0.0 | 4 |

Demand stress multiplies only `D[8:12, 0:10]` by 1.5 and reevaluates the saved archive; hub positions and optimizer runs are not changed. The original demand matrix is copied before stress. For any fixed layout, `f2` and `f3` are independent of demand; a selected operating point can nevertheless change after re-selection because `f1` changes. All six representative decisions shown above satisfy the official risk cap and have zero constraint violation.

## 5. Rastrigin sanity check and reproducibility

The separate Rastrigin PSO sanity check uses 30 particles and 1,500 evaluations including initialization on the domain `[-5.12, 5.12]^2`. Known-point checks returned 0 at `(0,0)`, 2 at `(1,1)` and 40.5 at `(0.5,0.5)`. The recorded best-so-far value after 1,500 evaluations was **0.0003259456115**, close to the known global minimum 0; exact zero is not required.

The submission includes the executed R3 notebook, source modules, 29 regression tests, the seed-2608 `instance.npz`, run-level and summary CSVs, convergence and decision CSVs, saved archive arrays, and the generated figures. The notebook contains 20 executed code cells with saved outputs. A separate package audit confirmed 15 run rows, 150 convergence rows, 30 decision-stress rows, six representative decisions and 875 final archive points; each saved archive point was re-evaluated and found feasible with matching objective values. The regression suite passed 29/29 tests during package review.

## 6. Limitations and conclusion

The environment is synthetic and uses normalized simulation units. It is not calibrated against real flood, geographic or sensor measurements and should not be interpreted as an operational warning network. Five seeds provide reproducibility but limited statistical power; observed median differences are descriptive rather than proof of general superiority.

Within the specified simulation and evaluation budget, MOPSO achieved the highest median HV, MOGWO maintained the largest median archive and lowest HV IQR, and Random Search achieved the highest median feasible fraction with the lowest median runtime. The Pareto set and risk-cap decision rule make the trade-offs explicit and provide multiple feasible operating alternatives.

**Course references:** *Swarm Intelligence Final Project Team Assignments* (S1–08, seed 2608) and *Swarm Intelligence Project Support — Section Focused*.
