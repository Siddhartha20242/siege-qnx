# Contributing to Siege

Thanks for looking. The most useful contribution is a result or a confusion, not code.

## Easiest ways to help
1. **Try it and tell me where it hurt.** Follow [`docs/first-run-test.md`](docs/first-run-test.md) (it has a stopwatch sheet) and open an issue with the "I tried Siege" template.
2. **Run it on a real QNX board** and send results with the "hardware results" template. Keep hardware and emulator results separate ([`docs/hardware.md`](docs/hardware.md)). `./siege diff` compares two result files.
3. **Break a claim.** If a number in the docs does not match the raw JSON in `docs/results/` or `examples/*/results/`, open an issue with the cell.
4. **Add an attacker or a defence.** A scenario is data in `siege.json`: declare the expected outcome per profile *before* you run it, and report misses.

## Good first issues (not yet filed)
- Add a scenario for a service other than the detector (a resource manager under load).
- Run the thread or limit experiments under the `prio` profile.
- Add per-run rejection counts to the per-client limit results ([`docs/server-limit.md`](docs/server-limit.md) says they are not stored).
- Replace the hand-tuned `lint` rules with ones checked on scenarios not used to write them ([`docs/lint.md`](docs/lint.md)).
- Time the Apple Silicon codelab on a machine other than an M3 Pro.

## Ground rules
- Python 3 and the standard library only on the host side; C for QNX targets. No QNX binaries or images in the repository.
- Run `python3 -m unittest discover -s tests` and `./siege presubmit` before a pull request.
- Claims need data. A result that missed its prediction stays in; mark predictions written after a run as not blind.
- Be kind. See [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

Licence: MIT. By contributing you agree your work is under it.
