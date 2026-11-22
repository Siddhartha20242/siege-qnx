# For QNX reviewers: where to look, and what building this taught me

## Where the QNX-specific work is
| Area | Files | Page |
|---|---|---|
| Message passing and the detector server | `pipeline/detector.c` (`name_attach`, `MsgReceive`, `MsgReply`, `MsgError`, `_msg_info.pid`) | [`server-limit.md`](server-limit.md) |
| Resource manager publishing live status | `/dev/siege` (`resmgr_attach`, `iofunc`) | [`../README.md`](../README.md) |
| Security policy as a defence | `tools/gen_secpol.py`, `secpolcompile`, `secpolpush`, `on -T` | [`security-policy.md`](security-policy.md) |
| CPU budgets | `SCHED_SPORADIC` | [`patterns.md`](patterns.md) |
| Kernel trace | `TraceEvent` marks from the controller | [`trace-marks.md`](trace-marks.md) |
| In-band CPU attribution | `/proc`, `devctl(DCMD_PROC_INFO)` in `pipeline/controller.c` | [`inband-attribution.md`](inband-attribution.md) |
| System log | `slog2_register`, `slog2f`, read with `slog2info` | [`inband-attribution.md`](inband-attribution.md) |
| Boot image | `image/ram.build` (`mkifs`, RAM-only) | [`../README.md`](../README.md) |
| Two targets | aarch64le and x86-64, both in QEMU | [`pc.md`](pc.md) |

## QNX facilities used, and ones I did not use
Used: message passing and `_msg_info`, resource manager (`resmgr_attach`, `iofunc`), security policy (`secpolcompile`, `secpolpush`, `on -T`), `SCHED_SPORADIC`, priority-inheriting mutexes, `ThreadCtl` run masks, `TraceEvent` and `tracelogger`, `/proc` with `devctl`, `slog2`, a custom `mkifs` boot image, two architectures.
Not used: pulses and timer events (I used `TimerTimeout` and `clock_nanosleep`), persistent publish/subscribe, graphics, networking stacks. They are not part of what Siege tests, and adding them would be decoration.

## Three files, with the lines to read
| File | Lines | What is there |
|---|---|---|
| [`pipeline/detector.c`](../pipeline/detector.c) | 148-149 | `MsgReceive(att->chid, &f, sizeof f, &info)`: every request arrives with a `_msg_info` |
| | 159, 169, 189, 201, 207 | `MsgError(...)` replies: malformed (`EBADMSG`), wrong sender (`EPERM`), over the per-client limit (`EBUSY`), bad request (`EINVAL`) |
| | 101-120 | `limit_allow`: the per-client token bucket keyed by `info.pid` |
| | 275 | `name_attach` publishes the detector's service name |
| [`tools/gen_secpol.py`](../tools/gen_secpol.py) | `policy()` at 39 | builds the security-policy source (connect denial, priority ceiling, name denial); `scripts/build.sh` compiles it with `secpolcompile -m` |
| [`image/ram.build`](../image/ram.build) | whole file | the `mkifs` buildfile for the RAM-only boot image: kernel, startup script, tools, the programs |

Line numbers are for the current commit and drift as the file changes.

## What I would tell the QNX team (only things I hit or measured)
- **Host tooling is x86-only.** On an Apple Silicon Mac that meant a Linux VM with Rosetta. It is written up in the [codelab](codelab-qnx-on-apple-silicon.md).
- **Adaptive partitioning is not available in QNX 8.0**, so `SCHED_SPORADIC` budgets were the CPU limit I could use.
- **A shared server running at its client's priority is easy to overlook.** A flood of expensive requests broke the pipeline while using about 0.4% of the CPU, and CPU isolation and budgets did not help. This is designed behaviour; the gap is that nothing in the configuration says so.
- **A security-policy priority ceiling had to sit strictly below the pipeline's priority.** An attacker allowed up to equal priority already broke it.
- **A strict policy can break a defender's own owner check.** See [`name-squatting.md`](name-squatting.md).

## What I have not done
No hardware run, and nobody at QNX has seen this. All timing is from QEMU.

## The codelab in the QNX codelabs format
[`../codelab/qnx-8-apple-silicon-qemu.md`](../codelab/qnx-8-apple-silicon-qemu.md) is the Apple Silicon codelab with the metadata block that the public [qnx/codelabs](https://github.com/qnx/codelabs) repository uses (`id`, `categories`, `tags`, `platforms`, `status`). It is generated from the main codelab by `tools/make_claat_codelab.py`, is marked `draft`, has no per-step `Duration:` lines, and has not been rendered with `claat` or submitted there.

## Provenance in result files
Every result written by `scripts/matrix.py` from now on carries a `provenance` block: the short git commit, whether the working tree had uncommitted changes, and the SHA-256 of the boot image (`build/siege.ifs`) that ran. Older files in `docs/results/` predate this and do not have it, so their image cannot be identified after the fact. Together with `host_load1` this lets a reader tell which code and which image produced a number.
