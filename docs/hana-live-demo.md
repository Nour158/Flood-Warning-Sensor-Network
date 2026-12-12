# Hana R2 — Report text and live demo

## Report paragraph

The feasibility routine clips hub coordinates to [0, 1] and sums the
shortfalls below the minimum pairwise hub separation of 0.08 and the
minimum distance of 0.09 from either exclusion center. Layouts with total
violation at most 1e-9 are feasible. The shared archive keeps up to 100
feasible, non-dominated objective vectors, removes duplicates, and prunes
crowded entries while preserving extremes. MOGWO starts with 30 wolves
and uses crowding-distance tournaments to select three archive leaders.
Each wolf averages the coordinate proposals from those leaders, then clips
its updated position to [0, 1]. The exploration coefficient decreases
linearly from 2 to 0 over 99 updates. When the feasible archive is empty,
the least-violating evaluated layout supplies the leader position. Including
initialization, each run evaluates 3,000 layouts.

## Live demo in PowerShell

From the repository root, with NumPy installed, run:

```powershell
@'
from src.utils import constraint_violation, is_feasible

hubs = [
    [0.0, 0.0], [0.0, 1.0], [1.0, 0.0],
    [1.0, 1.0], [0.5, 0.5], [0.30, 0.75],
]
radius = 0.09
violation = constraint_violation(hubs, exclusion_radius=radius)
print(f"radius={radius:.2f} V={violation:.2f} feasible={is_feasible(violation)}")
'@ | python -
```

Change only `radius = 0.09` to `radius = 0.04` in the snippet and run it again.

| Radius | Total violation | Feasible |
| --- | --- | --- |
| 0.09 | 0.04 | False |
| 0.04 | 0.00 | True |

The sixth hub is 0.05 from the first exclusion center at (0.25, 0.75).
With radius 0.09 it contributes a shortfall of 0.04. With radius 0.04
no hub violates either zone and all six satisfy the separation constraint.
So the layout becomes eligible for Pareto comparison and can enter the
archive if its objectives are non-dominated. The main runs use 0.09.

## Discussion reminders

- One wolf represents a full layout of six hubs, expressed as 12 coordinates.
- All three objectives are minimized: worst-hour unmet demand, mean hazard
  exposure, and deployment effort from the base.
- MOPSO combines personal best and an archive leader. MOGWO follows three
  archive leaders. Uniform random search provides the comparison baseline.
- The risk cap of 0.35 is used when choosing from the archive. A layout
  also needs to satisfy the geometric constraints to enter the archive.
- The demand stress test reevaluates the same archived coordinates under
  increased demand, which can change the worst-hour unmet-demand objective.
