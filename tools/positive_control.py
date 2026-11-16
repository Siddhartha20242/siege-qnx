#!/usr/bin/env python3
"""A positive control for the zero-ability result: an operation that needs an ability must be refused. Writes docs/results/positive-control.json.

    python3 tools/positive_control.py        # boots the image in QEMU

Asks for priority 100 (above the unprivileged limit of 63) from a shell of each security type: it must work for the open-policy
type and be refused ("Operation not permitted") for the zero-ability detector type. Without this, a zero-ability type that runs the
pipeline could mean either "the pipeline needs nothing" or "the policy is not enforced".
"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "scripts"))
from qnxconsole import Console

res = {}
with Console(os.path.join(here, "..", "build", "siege.ifs")) as c:
    c.run("pipeline.sh 3 >/dev/null", 60)
    for pol in ("open", "minimal", "bare"):
        out = c.run(f"secpolpush /proc/boot/secpol-{pol}.bin; on -T det_t ksh -c 'on -p 100r sleep 4 & sleep 1; pidin -f anp | grep -c \" 100r\"; wait' 2>&1", 30)
        lines = [l.strip() for l in out.splitlines() if l.strip() and not l.startswith("#") and "END" not in l and "secpol" not in l]
        res[pol] = dict(output=lines[:4], refused=any("not permitted" in l for l in lines), raised=any(l == "1" for l in lines))
        print(pol, res[pol], flush=True)
json.dump(res, open(os.path.join(here, "..", "docs", "results", "positive-control.json"), "w"), indent=1)
