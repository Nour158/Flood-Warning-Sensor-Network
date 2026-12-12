# R2 — Shared rules and MOGWO

## Integration

From the repository root, run `python -m unittest discover -s tests -v` with
NumPy installed. Use the same initial population for both swarm methods
within a run.

```python
import numpy as np
from src.mogwo import mogwo

initial = np.random.default_rng(run_seed).random((30, 12))
result = mogwo(evaluate, initial, seed=run_seed)
```

The evaluator receives a flat 12-coordinate NumPy array and returns the
three objectives in order: worst-hour unmet demand, mean exposure risk,
and deployment effort. Pass the instance's forbidden centers via the
optional `forbidden` keyword. `result.positions` and `result.objectives`
contain matching rows in the final archive. `objective_history` and
`violation_history` contain all 3,000 evaluations in order. Use them to
filter feasible evaluations and compute cumulative convergence at each
checkpoint. `seconds` includes evaluation and archive work.

For MOPSO or Random Search, create a `ParetoArchive(rng)` per run and call
`archive.add(position, objectives, violation)` with each clipped position
and its scores. MOPSO can retrieve a flat leader with
`archive.select_leaders(1)[0]` and compare personal bests using
`dominates(objectives, violation, old_objectives, old_violation)`. If
neither candidate dominates, apply the optimizer's random tie rule.

## Methods and contribution

Total constraint violation sums distance shortfalls for all pairs of hubs
and for every hub against both exclusion-zone centers. A layout is feasible
at a violation of at most 10⁻⁹. The shared archive retains up to 100 feasible
non-dominated objective vectors, removes duplicates, and uses normalized
crowding distance to retain diversity while preserving extremes.
MOGWO draws three leaders by crowding tournaments and averages their
position proposals for each wolf. The exploration coefficient decreases
from 2 to 0 over 99 updates. If the archive is empty, the least-violation
layout seen so far supplies the leader position. The implementation tracks
all evaluations, including infeasible ones, for fair comparison.

## Exclusion-zone example

One hub at (0.30, 0.75) is 0.05 from the first exclusion-zone center.
The required radius of 0.09 contributes 0.04 to total violation. Even if
placing a hub there improves coverage, its layout is ineligible for the
archive. For an isolated demonstration, the radius can be changed to
0.04 in the first unit test. That hub then contributes zero violation.
The main runs use 0.09.

## Integration with the team's current main branch

Use the shared callbacks with Nour's existing MOPSO. Supply the same initial
positions to both optimizers. Pass a seeded RNG to the MOPSO archive callback
so ties use reproducible random draws throughout the run.

```python
from functools import partial

import numpy as np
from src.mogwo import run_mogwo
from src.mopso import run_mopso
from src.objectives import Problem
from src.utils import select_leader, update_archive, violation

seed = 0
problem = Problem()
initial = np.random.default_rng(seed).random((30, 12))
update = partial(update_archive, rng=np.random.default_rng(seed))
pso = run_mopso(problem, violation, update, select_leader,
                seed=seed, initial_positions=initial)
wolves = run_mogwo(problem, seed=seed, initial_positions=initial)
```

Both return matching result keys, including `history_X`, `history_F`,
and `history_V`. The per-run archives are returned in `positions` and
`objectives`.
