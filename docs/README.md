# Documentation

Where to start depends on what you want. **If you read only two:** [`trace-evidence.md`](trace-evidence.md) (why a tiny attacker breaks the pipeline) and [`report.html`](report.html) (every result).

**To understand what Siege found**

| Document | What it is |
|---|---|
| [`report.html`](report.html) / [`report.md`](report.md) | The results: every attack against every hardening profile, with a per-run drill-down, charts, and an evidence table by interference channel |
| [`patterns.md`](patterns.md) | Each finding as a named pattern: symptom, cause, how Siege shows it, what fixes it and what does not |
| [`more-attackers.md`](more-attackers.md) | Memory-bandwidth, timer-storm and kernel-call attackers and what they did and did not show |
| [`name-squatting.md`](name-squatting.md) | A process that takes the detector's service name after a restart, why no CPU setting helps, and the owner check that does |
| [`threads.md`](threads.md) | Do more server threads stop the flood? No: two flooding clients still failed every run with 3 threads. Includes a run I had to discard because of my own bug |
| [`server-limit.md`](server-limit.md) | A per-client CPU budget inside the detector: the flood failed 0 of 15 runs with it and 15 of 15 without, and the sweep shows where it stops working |
| [`lint.md`](lint.md) | `./siege lint`: predict from a system description which attacks will break it, and how well the rules match the measurements (91 of 92, with the one miss kept) |
| [`for-qnx-reviewers.md`](for-qnx-reviewers.md) | Where the QNX-specific code is, and the friction points and findings I would pass on to the QNX team |
| [`teach-this.md`](teach-this.md) | A 60 to 90 minute teaching lab for a course: predict, read the data, explain the surprise, with discussion questions and a short answer key |
| [`case-study.md`](case-study.md) | One page: the question, the design, the results with links to their data, the problems along the way, and what it does not show |
| [`advise-and-diff.md`](advise-and-diff.md) | `./siege advise` (which setting fixed each attack, with significance) and `./siege diff` (emulator against a board, cell by cell) |
| [`impact.md`](impact.md) | Who would use Siege, what it changes in practice, and what I am not claiming |
| [`judging-map.md`](judging-map.md) | Where each kind of judging question is answered, with how strong the evidence is and the gaps I cannot close |
| [`market-case.md`](market-case.md) | Who needs this, the decision it supports, the gap it fills, why QNX, with sources and a list of what the case does not have |
| [`validation-questions.md`](validation-questions.md) | Seven questions to ask a real integrator, to replace my argument with evidence |
| [`why-qnx.md`](why-qnx.md) | Which findings depend on how QNX works and which would hold on any fixed-priority scheduler, with the history behind priority inversion |
| [`adas-isolation.md`](adas-isolation.md) | The same pipeline configured as a 30 Hz front-camera driver-assistance stack sharing a machine with lower-criticality software, and how the findings map to freedom-from-interference vocabulary |
| [`security-policy.md`](security-policy.md) | QNX security policies (connect denial, priority ceiling, name-attach denial) against the scheduling profiles, with the predictions made before the runs |
| [`mechanism-control.md`](mechanism-control.md) | The control experiment that removes the priority boost, with its validity check, and what it does and does not show |
| [`forged-messages.md`](forged-messages.md) | Malformed and forged messages: what the pipeline checks, what it does not, and the test results |
| [`real-images.md`](real-images.md) | The detector on real photographs instead of synthetic noise: where it is right and where it breaks |
| [`fortress.md`](fortress.md) | One configuration with every defence at once against all 26 scenarios: a clean replication, an earlier worse run, and the open question about why |
| [`inband-attribution.md`](inband-attribution.md) | The controller asks QNX who used the CPU when it sees a stall (`/proc`, `DCMD_PROC_INFO`) and logs it with `slog2` |
| [`trace-marks.md`](trace-marks.md) | The controller's own events written into the QNX kernel trace with `TraceEvent`, and who held the CPU before each stall |
| [`testing-your-program.md`](testing-your-program.md) | How to attack your own real-time program with Siege: the config, the output it must print, and two worked examples |
| [`docker.md`](docker.md) | The tools container, the experimental builder image, what the CI workflow checks, and why there is no Kubernetes |
| [`code-review.md`](code-review.md) | A read of the C programs by a separate AI reviewer: what was found, what was fixed, what was left and why, and what it means for the published numbers |
| [`integrator-checklist.md`](integrator-checklist.md) | Ten questions to ask when mixing software of different importance on one QNX machine, each tied to a Siege scenario and what we measured |
| [`for-teams.md`](for-teams.md) | How a team integrating mixed-criticality software on QNX would use Siege: the loop, which mechanism for which symptom, what to hand a reviewer, and where it stops |
| [`first-run-test.md`](first-run-test.md) | A ten-minute checklist for a first-time user, and what to send back |
| [`test-report.html`](test-report.html) / [`test-report.md`](test-report.md) | The same evidence as a safety-style test record: numbered test cases, pass criteria, traceability, limits, sign-off. Evidence, not certification |

**Experiments and negative results** (not needed to follow the main story)

| Document | What it is |
|---|---|
| [`predictor.md`](predictor.md), [`predictor-online.md`](predictor-online.md) | The from-scratch learned monitor: offline results held out by attacker, then scored on 500 fresh runs on QNX, where it did not beat a plain rule |
| [`search.md`](search.md) | `./siege search`: random attack combinations shrunk to minimal failing cases, and what it found |
| [`confidence-gate.md`](confidence-gate.md) | The detector's score-band gate: strong on the object it was calibrated on, flags everything when the object changes, and a margin signal that failed |

**To set it up and run it**

| Document | What it is |
|---|---|
| [`codelab-qnx-on-apple-silicon.md`](codelab-qnx-on-apple-silicon.md) | A codelab: QNX 8.0 on an Apple Silicon Mac for $0, from nothing to a booted image |
| [`../README.md`](../README.md) | The project overview, quick start, and how to test your own program |
| [`pc.md`](pc.md) | The x86-64 build: an image from `mkqnximage`, Siege installed over ssh, results, and what is untested for a real PC |
| [`hardware.md`](hardware.md) | Running Siege on a real QNX board, and how to share the result |
| [`mechanism-proof.md`](mechanism-proof.md) | The `workflood` mechanism observed directly: the detector's priority while it serves a higher-priority flood |
| [`landscape.md`](landscape.md) | The safe region: pipeline priority against attacker priority |
| [`trace-evidence.md`](trace-evidence.md) | A kernel trace of the flood: who actually used the CPU |

**Raw data and pictures**

* [`results/`](results/): every measured run as JSON
* [`architecture.svg`](architecture.svg), [`live-dashboard.gif`](live-dashboard.gif) (a real recorded run)
* [`../examples/`](../examples/): a second program (`ticker`), the trained-network
  validation (`cnn`), a CI example, and the configs and raw results behind the security-policy, `fortress`, control, forged-message, sender-check and x86-64 runs
