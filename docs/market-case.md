# The case: who needs this, what decision it supports, and why QNX

## The problem, specifically
Vehicle architectures are moving from many separate computers toward fewer, larger ones ([QNX automotive brief](https://qnx.software/content/dam/qnx-xwalk/pdf/industry-briefs/qnx-automotive-solutions-short.pdf), [BlackBerry blog on mixed criticality](https://blogs.blackberry.com/en/2022/09/why-mixed-criticality-is-the-future-of-automotive-architectures)). Software of different importance then shares one machine. A [CentOS automotive page](https://sig.centos.org/automotive/features-and-concepts/con_mixed-criticality) describes the older answer as physical separation and says consolidation needs software isolation instead. ISO 26262 explicitly addresses interference between components of different safety levels, and allows software partitioning as one way to handle it ([QNX whitepaper on ISO 26262 isolation](https://blackberry.qnx.com/content/dam/qnx/whitepapers/2013/qnx_ISO26262_isolation.pdf)).

The same shape appears in other markets QNX sells into. QNX markets a safety-certified OS for automotive, medical and industrial use, with certifications to ISO 26262, IEC 61508 and IEC 62304 ([QNX certifications](https://www.qnx.com/company/certifications.html), [QNX OS for Safety](https://www.qnx.com/products/certified_os/safe-kernel.html)). Those are the vendor's statements; I did not check them against TÜV's register.

## The decision Siege supports
An integrator has a camera-to-controller chain and wants to add lower-priority software (logging, analytics, a display) to the same QNX machine. The decision: **which isolation setting do we ship, and what evidence do we hand the reviewer that it holds?**

## The gap
A certified OS provides the mechanisms: partitioning, fixed priorities, security policy, budgets. It does not tell an integrator whether *their* configuration of those mechanisms keeps *their* deadline. The measured example in this repository is the whole point: giving the pipeline its own CPU and a CPU budget fixed CPU contention but did nothing against a flood of a shared server (15 of 15 runs still failed), while a priority change, a security policy and a per-client limit fixed it. A team that picked the first two because they sound right would have shipped the failure.

## Why a real-time foundation, and why QNX in particular
- **The mechanisms under test are QNX's own.** Priority-ordered message passing with the server running at the client's priority, `SCHED_SPORADIC` budgets, kernel-enforced security policy and the kernel trace are what Siege compares ([`why-qnx.md`](why-qnx.md)). The flood result exists *because* of how QNX schedules message passing.
- **Determinism is what makes the question testable.** On a fixed-priority real-time kernel a failed deadline has a mechanism you can trace to a cause (the trace shows the detector, not the attacker, using the CPU: [`trace-evidence.md`](trace-evidence.md)).
- **What I did not test:** another operating system. I make no claim that QNX performs better than Linux or any other system. The claim is narrower: on QNX these are the settings that mattered, and you can measure them.

## How it would be used
1. During integration, describe the pipeline in one config, attack it per setting, record expectations.
2. In CI, `./siege ci` fails the build when a declared outcome changes.
3. For review, [`test-report.html`](test-report.html) turns the same runs into numbered test cases with limits. It is evidence for a review, not certification, and it is not a safety argument.

## What this case does not have
- No customer interviews. I do not know that any integrator wants this. [`validation-questions.md`](validation-questions.md) holds the questions I would ask.
- No market size or adoption figure, and I will not invent one.
- No hardware run and no other pipeline; all timing is QEMU.
- The vendor sources above are marketing and standards summaries. They show the problem is recognised, not that this tool is needed.
