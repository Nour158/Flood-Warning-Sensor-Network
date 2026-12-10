# Individual Contribution Record

**Student:** Nour

**Registration number:** 231003800

**Team:** S1–08

**Role:** R1 — Data Generation, Objective Formulation and MOPSO

**Project:** Flood-Warning Sensor Network

**Dataset seed:** 2608

## Individual Contribution

My contribution included implementing the reproducible multimodal dataset generator, generating spatial and temporal visualizations, and implementing the three mathematical objective functions: worst-hour unmet demand, mean flood exposure risk using bilinear interpolation, and normalized deployment effort.

I developed a two-dimensional landscape analysis by evaluating 3,600 candidate positions, identifying 3,067 feasible positions and demonstrating conflicting objective preferences.

I implemented Multi-Objective Particle Swarm Optimization with feasibility-first personal-best selection, Pareto archive leadership, velocity clipping, shared initialization support and complete evaluation history.

I developed 24 automated tests covering mathematical correctness, feasibility, Pareto dominance, reproducibility and evaluation budgets. All tests passed. An independent seed-0 validation run completed exactly 3,000 evaluations, producing 81 feasible non-dominated solutions with zero maximum archive violation.

My implementation was structured for integration with the team's shared utilities and comparative experiment framework.