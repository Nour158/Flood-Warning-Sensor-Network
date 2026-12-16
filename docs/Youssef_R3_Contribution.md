# Individual Contribution Record

**Student:** Youssef Tamer Osman  
**Registration number:** 231003511  
**Team:** S1–08 · **Team seed:** 2608  
**Role:** R3 — Experiments and Decision Analysis  
**Project:** Flood-Warning Sensor Network

## Individual contribution (under 150 words)

I completed the R3 experiment and decision-analysis workflow for Team S1–08. My work included the Random Search baseline and the Rastrigin PSO sanity-check workflow, including known-point checks and saved surface/convergence outputs. I orchestrated Random Search, MOPSO and MOGWO across seeds 0–4 with 3,000 evaluations per run and shared initial positions for the two swarm methods. I calculated final and cumulative hypervolume, convergence summaries, median/IQR comparisons and pairwise Pareto projections. I also implemented the risk-cap operating-point selection and +50% demand-stress analysis, exported the run-level archives and decision tables, and verified the saved outputs and feasibility checks.

## Evidence in the submitted package

- `R3_Complete_Experiments_and_Decision_Analysis.ipynb` — R3 experiment workflow, analysis, interpretation and executed outputs.
- `src/rastrigin.py`, `results/rastrigin_pso_history.csv`, `figures/rastrigin_surface.png` — Rastrigin sanity check.
- `results/r3_run_level.csv`, `results/r3_summary_median_iqr.csv`, `results/r3_convergence_hv.csv` — repeated-run metrics and convergence data.
- `results/r3_decision_stress.csv`, `results/r3_representative_decisions.csv` — operating-point and demand-stress outputs.
- `results/r3_archives.npz` — final archive positions and objective values for all runs.
- `figures/r3_*.png` — R3 visual evidence.

**Academic integrity note:** This record should be submitted only after the student has checked that every statement accurately reflects their personal work and can explain the listed methods and results during the individual discussion.
