# Teaching lab: why did the pipeline fail? (60 to 90 minutes)

A lab for a real-time systems or operating-systems course. Students predict, read measured data, then explain a result that surprises them. Part 1 needs Python 3 only. Part 2 needs QNX SDP 8.0 and is optional.

**Learning goals:** fixed-priority scheduling, priority inversion, why a shared server changes who "owns" the CPU time, and how to read failure rates from repeated runs.

## Part 1: predict, then look (30 minutes, no QNX)
1. Hand out this setup: a camera-to-detector-to-controller pipeline at priority 10 with a 20 ms deadline. A neighbour at priority 30 sends the shared detector expensive requests and uses under 1% of the CPU itself.
2. **Predict on paper** for each defence whether the pipeline fails: (a) nothing, (b) pipeline raised above the neighbour, (c) pipeline on its own CPU, (d) the neighbour demoted after a CPU budget. Collect the guesses.
3. Run `./siege show` and find the `workflood @prio 30` row. Students compare with their guesses.
4. Run `./siege advise` to see which settings made a statistically significant difference.
5. Discuss: why did own-CPU and CPU budget not help? (Answer in [`trace-evidence.md`](trace-evidence.md) and [`mechanism-control.md`](mechanism-control.md).)

## Part 2: change the system (30 minutes, no QNX)
1. Copy `examples/lint/system.json`, change the neighbours and hardening, and run `./siege lint your.json`.
2. Ask: which change makes `lint` flip from BREAKS to HOLDS? Then check the reason against [`patterns.md`](patterns.md).
3. Ask: where does `lint` say "unmeasured"? Why is refusing to guess better than guessing?

## Part 3: with QNX (optional, 30 minutes plus the build)
Follow the [codelab](codelab-qnx-on-apple-silicon.md) to get an image, then `./siege live`, pick `workflood @prio 30`, press Run, and watch it turn red. Re-run under the `prio` profile.

## Discussion questions
- A passing run did not prove safety. What does 0 of 15 failed runs actually let you say? (See the Wilson interval in [`report.md`](report.md).)
- Two results ([`threads.md`](threads.md)): more server threads did not fix the flood. What does that say about "serial service" as the cause?
- The per-client limit ([`server-limit.md`](server-limit.md)) worked at 1500 and failed at 100,000. How would you choose a limit for a real system?
- `lint` agrees with 91 of 92 measured cells. Why is that weaker evidence than it sounds? (The rules were written after the data.)

## Answer key (short)
- The flood works because the server does the work on the neighbour's behalf, so isolating the neighbour's own CPU does not reach it. A higher pipeline priority or denying the connection does.
- Own CPU and CPU budget address CPU contention, not a shared server.
- Limits: QEMU timing, one reference pipeline, a synthetic camera. Real hardware may differ.

Feedback from a class would be valuable: open an issue with what confused your students.
