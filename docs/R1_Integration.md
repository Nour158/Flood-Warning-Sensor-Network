# R1 Integration Guide

## Completed Modules

- `src/data_generator.py`
- `src/visualization.py`
- `src/objectives.py`
- `src/landscape.py`
- `src/mopso.py`
- `tests/test_objectives.py`
- `tests/test_mopso.py`
- `instance.npz`

## Objective Evaluator

```python
from src.objectives import Problem

problem = Problem()
F = problem.evaluate(x)
```

The decision vector contains 12 coordinates. The returned objective vector contains three minimized costs.

For demand stress testing:

```python
stressed = problem.D.copy()
stressed[8:12, 0:10] *= 1.5

F_stressed = problem.evaluate(x, stressed)
```

## MOPSO Interface

```python
from src.mopso import run_mopso

result = run_mopso(
    problem,
    violation,
    update_archive,
    select_leader,
    seed=0,
    initial_positions=initial_positions
)
```

## Required Shared Utility Interfaces

```python
violation(x, problem)

update_archive(
    archive_X, archive_F,
    X, F, CV, capacity
)

select_leader(
    archive_X, archive_F, rng
)
```

## Returned Results

- algorithm
- seed
- positions
- objectives
- evaluations
- archive_size
- feasible_fraction
- runtime
- history_X
- history_F
- history_V

## Validation Commands

```bash
python -m src.data_generator
python -m src.visualization
python -m src.objectives
python -m src.landscape
python -m pytest tests -v
```

## Independent Validation Results

| Metric | Result |
|---|---:|
| Tests passed | 24/24 |
| MOPSO seed | 0 |
| Evaluations | 3000 |
| Archive size | 81 |
| Feasible fraction | 0.400667 |
| Runtime (seconds) | 1.081794 |
| Maximum archive violation | 0.0 |

The reference utilities inside the MOPSO test file are intended for independent validation only. Official experiments must use the team's integrated shared utilities.

## Integration Requirements

R2 must provide compatible constraint, archive and leader-selection functions.

R3 must supply identical initial swarm positions to MOPSO and MOGWO for each run seed and use the returned evaluation history for convergence analysis.