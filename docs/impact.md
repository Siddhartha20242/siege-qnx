# Who this helps, and how far it goes

Siege is a tool for one job: finding out which QNX isolation setting protects a real-time program from a misbehaving neighbour, with numbers instead of opinion.

## Who would use it
| Person | What they get | Where it is documented |
|---|---|---|
| An integrator putting software of different importance on one QNX machine (a camera stage next to analytics, for example) | A repeatable test, a table of which setting fixed which failure, and a build gate when the answer changes | [`for-teams.md`](for-teams.md), [`integrator-checklist.md`](integrator-checklist.md) |
| A developer who cannot change a program | `siegewrap` runs it unchanged under attack | [`testing-your-program.md`](testing-your-program.md) |
| Someone learning QNX security policy or scheduling | Worked, measured examples with every miss reported | [`security-policy.md`](security-policy.md), [`patterns.md`](patterns.md) |
| Someone on an Apple Silicon Mac with no budget | A codelab for QNX 8.0 at $0 | [`codelab-qnx-on-apple-silicon.md`](codelab-qnx-on-apple-silicon.md) |
| A reviewer who needs written evidence | Numbered test cases with pass criteria and limits | [`test-report.html`](test-report.html), [`adas-isolation.md`](adas-isolation.md) |

## What it changes in practice
- A team learns before shipping that CPU isolation and CPU budgets did not stop a shared-server flood, while a priority change, a security policy and a per-client limit did. That finding is measured here, in QEMU, on one reference pipeline.
- The cost of finding it drops from "write your own attackers and harness" to editing one config file.
- A declared expectation turns a one-off experiment into a regression test.

## What I am not claiming
- No market size, user count or adoption figure. Nobody outside the project has run it end to end yet.
- It produces evidence for a review. It does not certify anything and is not a safety argument.
- All timing is from QEMU. Hardware results would be kept separate ([`hardware.md`](hardware.md)).

## How it could grow (not done)
- Run the same matrix on a real board and compare with the emulator.
- Add attackers for more QNX services, and more reference pipelines than the one camera pipeline.
- Run the attack gate in a team's CI on a self-hosted runner.
