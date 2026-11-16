#!/usr/bin/env python3
"""Measure the advisory safe state's silent-detector path on QNX. Writes docs/results/safe-silent.json.

    python3 tools/measure_silent.py

SAFE_SILENT=1 makes the controller enter the safe state when no detection arrives for 100 ms. Three cases, 8 runs each.
Written before the run: with the detector killed and nothing to restart it, every run should enter the safe state about 100 to 200 ms
after the last detection; with a supervisor that restarts it in a few milliseconds, no run should; and with no fault, none.
"""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "scripts"))
from qnxconsole import Console

cases = (("no fault", "SAFE_SILENT=1 "), ("detector killed, supervised restart", "SAFE_SILENT=1 SUPERVISE=1 KILL_AT=2 "),
         ("detector killed, no supervisor", "SAFE_SILENT=1 KILL_AT=2 "))
out = {}
with Console(os.path.join(here, "..", "build", "siege.ifs")) as c:
    c.run("pipeline.sh 3 >/dev/null", 60)
    for label, env in cases:
        rows = []
        for _ in range(8):
            text = c.run(f"{env}pipeline.sh 6", 90)
            m = re.search(r"SAFE_SILENT entries=(\d+) mean_ms_to_enter=(\d+)", text)
            e = re.search(r"SAFE enter reason=silent ms_since_last_detection=(\d+)", text)
            rows.append(dict(parsed=bool(m), entries=int(m.group(1)) if m else None, first_enter_ms=int(e.group(1)) if e else None,
                             verdict_pass="RESULT PASS" in text))
        out[label] = rows
        good = [r for r in rows if r["parsed"]]
        print(f"{label}: {len(good)}/8 parsed; runs that entered the safe state: {sum(1 for r in good if r['entries'])}; "
              f"ms after the last detection: {sorted(r['first_enter_ms'] for r in good if r['first_enter_ms'] is not None)}", flush=True)
json.dump(out, open(os.path.join(here, "..", "docs", "results", "safe-silent.json"), "w"), indent=1)
