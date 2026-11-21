# A server-side fix: a per-client CPU budget inside the detector

[`threads.md`](threads.md) and [`mechanism-control.md`](mechanism-control.md) point the same way: the flood works because the shared
server spends CPU on the attacker's behalf, and neither more threads nor removing the priority boost stops it. So the server
itself should refuse to do unlimited work for one client.

## What it is
`DET_LIMIT=n` (`pipeline/detector.c`, function `limit_allow`) gives each sender a token bucket of `n` detector passes per second
(burst `n/4`). The sender is identified by the pid QNX puts in `_msg_info` on every receive, which a client cannot forge. A camera
frame costs `passes` (3); a `MSG_WORK` request costs the passes it asks for (150 by default for `workflood`). A request that does not fit
is answered at once with `MsgError(EBUSY)` and no work is done. Senders beyond a 16-entry table share one bucket. No priority is
changed anywhere. It is off by default.

## Result (profile `none`, QNX 8.0 aarch64 in QEMU, 15 runs per row)
Config and predictions (written before the run): [`examples/limit/siege.json`](../examples/limit/siege.json); data:
[`examples/limit/results/`](../examples/limit/results/).

| `workflood` at priority 30 | Failed runs | Prediction |
|---|---|---|
| no limit (reference) | **15/15** | fail: matched |
| limit 1500 passes/s per client | **0/15** | pass: matched |
| limit 1500, flood from 3 separate processes | 1/15 | pass: matched |
| baseline with the limit on (no attacker) | 0/15 | pass: matched |

The camera needs about 90 passes a second, so it is never limited. With the limit, the same flood that broke 15 of 15 runs left the pipeline intact
(0 of 15), without changing any priority. This is a third fix, beside a higher pipeline priority (1 of 15) and a security policy that denies the
connection (0 of 10).

## Sensitivity (written after the first run, so not blind)
`workflood` at priority 30, profile `none`, 10 runs per row ([`sweep.json`](../examples/limit/sweep.json), [`limit-sweep.json`](../examples/limit/results/limit-sweep.json)). Predictions were written after the 1500 result.

| Limit per client | Failed runs | Longest silence (median) | Prediction |
|---|---|---|---|
| 500 passes/s | 0/10 | 23 ms | pass: matched |
| 1500 passes/s (first run, 15 runs) | 0/15 | 24 ms | pass |
| 5000 passes/s | 0/10 | 40 ms | pass: matched |
| 20000 passes/s | **2/10** | 150 ms | fail: **missed** (it failed in only 2 of 10) |
| 100000 passes/s | **10/10** | 483 ms | fail: matched |
| no limit (earlier run) | 15/15 | 502 ms | |

The protection fades smoothly as the limit rises instead of switching off at a threshold: nothing failed up to 5,000 passes a second, 2 of 10 failed at 20,000,
and everything failed at 100,000, which behaves like no limit. So the limit has to be set well below what the detector can compute per second (and
well above what a legitimate client needs: the camera needs about 90). The 20,000 miss is a degradation, not a break, and with 10 runs it is a coarse
reading. Host load was 2.5 to 4 during these rows.

## Limits
- **One limit value was chosen before the run (1500) and was a guess.** The sweep shows how sensitive the result is to it.
- **It works only where you can change the server.** It does not help for a service you cannot modify (for example a QNX manager), where priority or a security policy
  is the available fix.
- **Keyed by process id.** An attacker that starts many processes gets a bucket each; beyond 16 senders they share one. Three
  processes did not break it (1 of 15 failed), but I did not try dozens.
- The detector still receives and rejects every message, so a flood that is fast enough could still cost the server something; at these rates it did not.
- **The stored results do not record how many requests were rejected**, so the evidence is the change in outcome, not a rejection count.
- QEMU only; load average during the runs was about 3 (the recorded `host_load1`). One reference detector design.
