# More server threads: do they stop the flood?

The headline failure is `workflood` at priority 30 against a single-threaded detector. One candidate cause is **serial service**:
one thread works through the requests one at a time. If so, more receive threads should help. `DET_THREADS=n`
(`pipeline/detector.c`) makes the detector receive on one channel with `n` threads. `ATK_N` sets how many threads the flooder
uses (`workflood` defaults to 2). Config and predictions: [`examples/threads/siege.json`](../examples/threads/siege.json). Profile
`none`, 15 runs per row, QNX 8.0 aarch64 in QEMU with 2 CPUs.

## Run 1 was invalid (my bug)
The first run's baseline with 2 detector threads failed 13 of 15 against a predicted pass. A spare receive thread exited the whole
detector after 5 idle seconds. I fixed it (the process now exits only when no thread has received anything for 5 s) and kept the
data as a record ([`run1-idle-exit-bug.json`](../examples/threads/results/run1-idle-exit-bug.json)). Run 2 below is the fixed program.

## Result (run 2, fixed)

| Flood clients | Detector threads | Failed runs | Shape | Prediction |
|---|---|---|---|---|
| none (baseline) | 2 | 0/15 | normal | pass: matched |
| 1 | 1 | 1/15 (repeat: 2/15) | normal | fail: **missed** |
| 1 | 2 | 0/15 | normal | pass: matched |
| 2 | 1 | **15/15** | gaps of about 520 ms (median) | fail: matched (written after run 1) |
| 2 | 2 | **15/15** | silent in 7 of 15, longest gap about 1.9 s (median) | fail: matched |
| 2 | 3 | **15/15** | silent in 9 of 15, longest gap about 1.3 s (median) | fail: matched (written after run 1) |

Rows 2 (repeat), 4 and 6 had their predictions written after run 1, so they are not blind.

## What it shows, and what it does not
- **More server threads did not fix it, and the silent runs got more common (0 of 15 with one thread, 7 and 9 of 15 with two and three).** With two flooding clients the flood
  fills every receive thread, and with 2 CPUs the pipeline's own threads, at priority 10, cannot get CPU. So serial service by a *single* thread is
  **not necessary** for the failure.
- **One flooding client barely hurt the pipeline** (3 failed runs in 30, in two repeats). Between a flooder's reply and its next send the
  queued camera frame is received. I believe the failure needs at least two flooders, so a priority-30 request is always waiting, but I have not isolated this.
- **Put with the earlier control** ([`mechanism-control.md`](mechanism-control.md): removing the priority boost did not remove the failure either),
  the flood works by making the *server* spend CPU on the attacker's behalf. That explains why a dedicated CPU for the pipeline did not help (the work runs inside the detector, on the pipeline's own CPU) and why
  priority did (it preempts the flood and jumps the queue). It points at limiting the work done per client, which is the next experiment ([`server-limit.md`](server-limit.md)).

## Limits
- QEMU, one detector design, 2 CPUs. A machine with more CPUs than flooding threads could behave differently; I did not test it.
- **Host load was not controlled.** The one-minute load average recorded during these rows ranged from 3.5 to 11.6, partly from other work on the Mac (and the row with the highest load, 1 flood thread / 1 detector thread, still mostly passed). Load changes QEMU timing, so
  treat 15/15 versus 0/15 as solid and the 1/15 and 2/15 cells as noise-level.
- The three rows with predictions written after run 1 are consistent with a story I formed from run 1, so they confirm it less strongly than blind predictions would.
