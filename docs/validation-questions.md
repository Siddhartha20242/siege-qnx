# Questions for someone who integrates software on a real-time OS

Five minutes, by message or call. Honest "no" answers are as useful as "yes". Siege is a tool that attacks a real-time pipeline with misbehaving neighbour processes and reports which isolation setting protects it ([README](../README.md)).

1. When you put software of different importance on one machine, how do you check today that the less important software cannot make the important one miss a deadline?
2. Who asks you for that evidence (a reviewer, an assessor, a customer), and what form do they want it in?
3. Have you been surprised by an isolation setting that did not do what you expected? What was it?
4. Would a repeatable attack test with failure rates, run in your CI, replace something you do now, add to it, or be ignored? Why?
5. What would stop you using it (setup cost, QNX licence, trust in emulator timing, no hardware)?
6. If it ran on your own target, what is the first neighbour you would attack?
7. May I quote your answers (anonymously or by name)?

Record who answered, their role (not employer unless they agree), the date and the answers in `docs/validation-log.md`, including the unhelpful ones.
