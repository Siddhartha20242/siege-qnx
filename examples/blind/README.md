# Blind check of `./siege lint`

`lint`'s rules were written after the main measurements, so its 91 of 92 match is only a consistency check. This directory tests it on priorities that are not in the main matrix (9 and 15, pipeline at 10).

**Order of events:** the predictions (`predictions.json`) and the config (`siege.json`) were committed as `db0c942` before any run. The runs used that commit's code and boot image (see `provenance` in the result files).

| Scenario | Profile | Predicted | Measured failed runs | Match |
|---|---|---|---|---|
| cpu hog @15 | none | breaks | 10/10 | yes |
| cpu hog @15 | isolate | holds | 0/10 | yes |
| cpu hog @9 | none | holds | 0/10 | yes |
| workflood @15 | none | breaks | 10/10 | yes |
| workflood @9 | none | holds | 0/10 | yes |

5 of 5 predictions matched.

## Limits
- Five predictions, ten runs each, QEMU, one pipeline. It shows the rules hold between measured priorities; it does not show they hold anywhere else.
- Four of the five predictions follow from one rule ("an attacker above the pipeline breaks it, below does not"), so they are not five independent tests.
- The Mac was loaded: `host_load1` was 4.8 to 6.7 (the earlier main runs were quieter). The result is clear-cut despite that, but one outcome, cpu hog @9, had 4 late frames in the 10 runs without failing the run.
- `docs/results/frontier-active.txt` already holds 3-run data at priority 15 for a different attacker setup, so priority 15 was not wholly unseen.
- The `isolate` file records `dirty: true` because the results of the first run sat uncommitted in the tree when it started; the code was the same commit.
