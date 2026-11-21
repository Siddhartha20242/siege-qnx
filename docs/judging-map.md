# Where each kind of judging question is answered

I could not find the official judging criteria for this contest, so this map uses the usual five questions: is it new, is it technically sound, does it matter, is it well presented, does it use QNX properly. Check the contest page for the real list. The last column says how strong the evidence is, not how good the project is.

| Question | Answer in the repository | Evidence strength |
|---|---|---|
| **Is it new?** A tool that tests isolation settings by attacking a QNX pipeline and reporting failed-run rates with intervals | [`../README.md`](../README.md), [`patterns.md`](patterns.md) | Medium. Chaos testing exists elsewhere; the QNX-specific, measured, per-setting comparison is the new part |
| **Surprising finding?** A 0.4%-CPU flood of a shared server broke the pipeline 15/15; CPU isolation and budgets did not help | [`trace-evidence.md`](trace-evidence.md), [`mechanism-control.md`](mechanism-control.md) | Medium. QEMU, one pipeline |
| **Three fixes for it** priority, security policy, per-client limit; and a negative result on threads | [`server-limit.md`](server-limit.md), [`threads.md`](threads.md), [`security-policy.md`](security-policy.md) | Medium. Some predictions were written after a first run and are marked |
| **Technically sound?** Predictions written before runs, every miss reported, Wilson intervals, bad runs counted as failures, a discarded run kept and explained | [`report.md`](report.md), [`threads.md`](threads.md), [`code-review.md`](code-review.md) | Medium to strong for method; weak for hardware |
| **Works on a second target?** x86-64 15-run replication matched the aarch64 pattern | [`pc.md`](pc.md) | Medium. Also QEMU, under uneven host load |
| **Does it matter?** Who uses it and what they get | [`impact.md`](impact.md), [`for-teams.md`](for-teams.md) | Weak to medium. No outside user yet |
| **Can someone else run it?** `./siege show` needs nothing; the codelab covers the build | [`first-run-test.md`](first-run-test.md), [`codelab-qnx-on-apple-silicon.md`](codelab-qnx-on-apple-silicon.md) | Weak until a tester reports back |
| **Is it presented clearly?** README, headline figure, docs index, test report | [`../README.md`](../README.md), [`headline.svg`](headline.svg) | Video not recorded yet |
| **Real QNX use?** Message passing, resource manager, security policy, `SCHED_SPORADIC`, `TraceEvent`, custom boot image | [`why-qnx.md`](why-qnx.md), [`trace-marks.md`](trace-marks.md) | Strong on breadth |

## The gaps that matter most (not closable by me)
1. No run on real hardware.
2. No outside tester.
3. No video.
4. One reference pipeline and one detector design.
