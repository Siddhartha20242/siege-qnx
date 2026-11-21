# Who used the CPU, asked of QNX in-band

A stall used to be explained after the fact, by capturing a kernel trace ([`trace-marks.md`](trace-marks.md)). With `SIEGE_ATTR=1` the controller asks QNX itself, at the moment it sees a stall, which processes have been running, and with `SIEGE_SLOG=1` it writes the answer to the QNX system log.

## How it works (`pipeline/controller.c`, `read_cpu`, `attr_report`)
1. It walks `/proc`, and for each process opens `/proc/<pid>/as` and calls `devctl(fd, DCMD_PROC_INFO, ...)`, which returns the process's user and system running time in nanoseconds.
2. It reads the process name from `/proc/<pid>/exefile`.
3. It compares with the snapshot taken a moment earlier and prints the top three as a share of one CPU: an `ATTR` line on stdout and, with `SIEGE_SLOG=1`, a `slog2f` record in the buffer set `siege` (read it with `slog2info`).
4. It is best effort and capped at 20 reports per run, so a failure or a cost here cannot disturb the measurement much. I did not measure its overhead.

## Result
Raw output: [`results/attr-sample.txt`](results/attr-sample.txt). One run of `workflood` at priority 30 with no hardening, QNX 8.0 aarch64 in QEMU with 2 CPUs. Every report named the detector at about 100% of one CPU, with the idle and kernel time (`procnto`) next to it, over windows of about 105 ms:

    ATTR stall 13 1383 window_ms=106 top: detector=100% idle+kernel=98% controller=2%

`slog2info` showed the same lines with kernel timestamps. A clean baseline run with the same flags printed no `ATTR` lines and passed. This agrees with the separately captured kernel trace, where the detector, not the attacker, held about one of two CPUs.

## Limits
- One run per condition. The attacker never reached the top three, so this shows the detector's share, not the attacker's.
- Running time is read from the process manager at the moment of the call, so the shares are approximate. `idle+kernel` is `procnto`, which includes the idle threads.
- My first version compared against a snapshot up to a second old, so its windows were too long (about 2 s). I fixed it by refreshing the baseline at each report; the saved output is from the fixed version.
- It needs `/proc` access. A security policy that denies it would make the report silent; I did not test that.
