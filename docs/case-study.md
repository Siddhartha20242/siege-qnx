# Case study: finding what protects a QNX pipeline

A single-page write-up of the design, the problems along the way, and the results. Each result links to the page that holds the data.

## The question
A camera, detector and controller pipeline shares one QNX 8.0 machine with other software. The pipeline must meet a 20 ms deadline. When a neighbour misbehaves, which setting protects it?

## Design
- **Pipeline:** a synthetic camera sends frames to a small neural-network detector over QNX message passing, and a controller measures each frame against the deadline ([`architecture.svg`](architecture.svg)).
- **Attackers:** fourteen kinds of misbehaving process, such as CPU hogs, message floods, a held lock, memory, descriptor, timer and kernel-call storms, crash loops, name squatting and forged messages.
- **Defences ("profiles"):** a higher pipeline priority, its own CPU, a `SCHED_SPORADIC` CPU budget, QNX security policies, a supervisor with an owner check, and a per-client limit inside the server.
- **Method:** expected outcomes are written into the config before a run, runs are repeated, failure rates carry confidence intervals, and a run that cannot be parsed counts as a failure.

## Results
| Finding | Data |
|---|---|
| A priority-30 flood of the shared detector broke the pipeline in 15 of 15 runs while using about 0.4% of the CPU | [`trace-evidence.md`](trace-evidence.md) |
| Own CPU and CPU budgets did not fix it (15/15 each); higher pipeline priority did (1/15) | [`report.md`](report.md) |
| A security policy denying the connection fixed it (0/10) | [`security-policy.md`](security-policy.md) |
| More server threads did not fix it | [`threads.md`](threads.md) |
| A per-client limit inside the server fixed it (0/15), and fades as the limit is raised | [`server-limit.md`](server-limit.md) |
| Name squatting after a restart broke every scheduling setting; an owner check fixed it | [`name-squatting.md`](name-squatting.md) |
| The x86-64 build matched the aarch64 pattern | [`pc.md`](pc.md) |

## Problems along the way
- **QNX's build tools only run on x86 Linux or Windows.** On an Apple Silicon Mac that meant an Ubuntu VM with Rosetta, written up as a [codelab](codelab-qnx-on-apple-silicon.md).
- **The emulator is sensitive to the Mac's load.** The same scenario failed 1 of 20 runs idle and 9 of 20 saturated, so the harness now records host load per scenario.
- **My own measurements were wrong more than once.** One thread experiment had to be discarded because a spare thread exited the whole detector; the bad data is kept and explained in [`threads.md`](threads.md). An AI reviewer found over-claims in the write-ups, which were corrected ([`code-review.md`](code-review.md)).
- **Some predictions were written after a first result**, and those are marked as not blind.

## What this does not show
Everything is QEMU, one reference pipeline, one detector design. Nobody outside the project has run it end to end. Passing runs show an attack was survived in those runs, not that a setup is free from interference. The limits are listed in full in the [README](../README.md#limitations).
