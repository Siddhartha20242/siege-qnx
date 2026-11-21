# `./siege advise` and `./siege diff`

Two commands that read saved results and run nothing, so they work with Python alone.

## `./siege advise`
For every attack that broke the pipeline with no hardening, it lists the settings that fixed it. A setting counts as a fix only when at most 20% of its runs failed **and** the drop from the baseline is significant (two-sided Fisher exact test, alpha 0.05). Cells that cannot be told apart from the baseline are listed as such, not as fixes.

    ./siege advise                    # the main measured matrix
    ./siege advise my-results.json    # your own runs

On the main matrix it reports, for example, that `workflood @prio 30` was fixed by `prio` (1/15, p=2e-7) while `isolate` and `budget` were not distinguishable from no hardening (15/15 each), and that the lock-inversion, name-squat and unsupervised-kill scenarios were fixed by none of the profiles tested (those need a different mechanism: an inheriting mutex, an owner check, a supervisor).

## `./siege diff A.json B.json`
Compares two result sets cell by cell. Its intended use is the step the project has not done yet: running the same matrix on a real board and asking whether it matches the emulator. `--fail-on-diff` exits 1 if any cell differs, so it can gate a CI step.

    ./siege diff docs/results/full-none.json my-board-none.json --fail-on-diff

## Limits
- Both tools are only as good as the run counts: with 5 runs per cell, close cells cannot be separated.
- `diff` does no multiple-comparison correction, so across many cells a few false differences are expected.
- Neither tool knows what a scenario means; they compare failed-run counts.
- Tested on synthetic files in `tests/test_tools.py` and on the main matrix. `diff` has not yet compared emulator with hardware, because there is no hardware run.
