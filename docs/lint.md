# `./siege lint`: predict before you measure

    ./siege lint examples/lint/system.json
    ./siege lint --check-matrix

You describe your system in a small JSON file: the pipeline's priority, whether a shared server serves its neighbours, the mutex type, whether there is a supervisor or an owner check, the hardening in use, and the neighbours you worry about. `lint` prints, for each neighbour, whether it predicts the pipeline **breaks**, **holds**, or the case is **unmeasured**, with the reason and a link to the measured finding. It runs nothing.

The example file predicts that a CPU hog at priority 20 is contained by giving the pipeline its own CPU, but that a priority-30 flood of the shared server still breaks it, and so do a plain mutex, an unsupervised kill and a name squat after a restart.

## How far to trust it
- **The rules are the findings in [`patterns.md`](patterns.md) written as code, and they were written after the measurements.** `--check-matrix` compares them with the main matrix: 91 of 92 measured cells match, but that is a consistency check, not independent evidence.
- **The one miss is kept.** The rules predict a priority-10 "AI neighbour" breaks a priority-10 pipeline with no hardening, like a CPU hog does. It measured 0 of 15. I did not tune the rule to hide this.
- A neighbour priority outside 5, 10, 20 and 30 is reported as unmeasured rather than guessed.
- A real test of the rules needs scenarios not used to write them. That has not been done.
- It does not replace `./siege test`. It only says what to test first.
