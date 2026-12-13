# Submission Package Audit

## Verified in the uploaded project copy

- The R3 notebook contains 47 cells, including 20 code cells; all 20 have execution counts and none has a stored error output.
- The R3 notebook has saved outputs for its experiment and export sections.
- The regression suite passes: **29 passed**.
- The result files contain 15 run-level rows, 150 convergence rows, 30 original/stressed decision rows and 6 representative-decision rows.
- The NPZ archive contains position/objective arrays for all 15 method/seed runs.
- All **875** saved archive points were independently re-evaluated using the project objective evaluator. Their objective values matched the saved values and all had constraint violation no greater than 1e-9.
- All six representative decisions satisfy the official risk cap and have zero constraint violation.
- The instance file records seed 2608 and the expected shapes: nodes (30, 2), demand (24, 30), risk raster (40, 40), grid axis (40,).
- The submission package keeps the source, tests, notebook, dataset, results, figures and documentation.

## Package changes

- Rewrote the README to match the files and execution workflow that actually exist.
- Pinned the Python dependencies to the versions recorded in the supplied environment and added `ipykernel` for notebook execution.
- Expanded `.gitignore` without excluding `results/`, `figures/` or `instance.npz`.
- Added the R3 individual contribution record (under 150 words).
- Retained the existing R2 contribution file as an unapproved draft rather than presenting it as a verified final personal statement. Hana should review and approve her own contribution record if required.
- Added the technical report as PDF and editable Markdown source (within the five-page limit).
- Updated the notebook checklist and contribution section without changing code cells or their saved outputs.
- Excluded `.git/`, `.venv/`, `.pytest_cache/` and Python cache files from the submission ZIP.

## Important Git handoff note

The uploaded archive contained a Git repository on branch `youssef-r3`, ahead of `origin/youssef-r3` by four commits, with pre-existing uncommitted modifications to shared R1/R2 source, tests and documentation. These shared files were preserved as supplied and were not edited during this packaging pass. The course submission ZIP omits Git metadata. Before pushing to the shared remote, the team should review the local Git diff and decide which shared-file changes belong in the R3 branch.

## Remaining student-owned checks

- Read and approve the R3 contribution statement; it must reflect the student's own work and be explainable in the individual discussion.
- Obtain the R2 student's own final contribution statement if the course requires a separate record from every team member.
- Open the final ZIP on the student's Windows machine, select the `.venv` kernel and confirm the notebook can be opened. The submitted notebook outputs are preserved; a full rerun is not required just to inspect the package.
- Confirm the course submission portal accepts the ZIP size and the included PDF/Notebook formats.
