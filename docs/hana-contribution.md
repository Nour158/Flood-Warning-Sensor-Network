# Hana — Individual contribution, R2

**Team S1–08 | Flood-warning sensor network**

## Individual contribution

I was responsible for submitting the MOGWO and shared optimization utilities for our flood-warning sensor network. I uploaded the six R2 files to the `hana-r2` branch, opened pull request #1, and checked that the files appeared under `src`, `tests`, and `docs`. The R2 code checks minimum hub separation and exclusion-zone distances, applies feasibility-first Pareto dominance, and maintains a diverse archive using crowding distance. It also supplies the shared callbacks used by MOPSO. The MOGWO implementation uses three archive leaders and the team's objective evaluator, with 30 wolves and 3,000 evaluations per run. The accompanying tests cover feasibility, archive behavior, and reproducibility. In my live demonstration, reducing the exclusion radius from 0.09 to 0.04 removes a 0.04 violation for a hub located 0.05 from the zone center.
