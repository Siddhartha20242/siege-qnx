#!/usr/bin/env python3
"""Run every scenario in siege.json several times in one QNX boot.

    scripts/matrix.py [--config siege.json] [--profile prio] [--runs 4] [--json out.json]

Scenarios and profiles are data: add an entry to siege.json to test a new
attack or fault. A run "fails" when the controller reports RESULT FAIL (more
than the tolerated share of late or lost frames, a silence longer than the
recovery budget, or a pipeline that never recovered). Single runs are noisy
under emulation, so the failure rate is the number to look at.
"""
import argparse, hashlib, json, os, re, statistics, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qnxconsole import Console, SSHShell


def provenance():
    """Which code and which boot image produced these numbers (recorded in every result)."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    def git(*a):
        try:
            return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception:
            return ""
    img = os.path.join(root, "build", "siege.ifs")
    sha = ""
    if os.path.exists(img):
        sha = hashlib.sha256(open(img, "rb").read()).hexdigest()
    return dict(commit=git("rev-parse", "--short", "HEAD"), dirty=bool(git("status", "--porcelain")), image_sha256=sha)


here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--config", default=os.path.join(here, "..", "siege.json"))
ap.add_argument("--profile", default="none")
ap.add_argument("--runs", type=int)
ap.add_argument("--dur", type=int)
ap.add_argument("--deadline", type=int)
ap.add_argument("--tolerance", type=int, help="tolerated late frames, per mille")
ap.add_argument("--json", default="", help="write every run to this JSON file")
ap.add_argument("--reboot-every", type=int, default=10, metavar="N",
                help="in QEMU, boot a fresh guest every N scenarios (0 = never). One very long boot degraded in testing; see docs/more-attackers.md")
ap.add_argument("--only", action="append", default=[], help="substring filter on scenario labels (repeatable)")
ap.add_argument("--ssh", help="run on real hardware over ssh (user@host) instead of in QEMU; see docs/hardware.md")
ap.add_argument("--target-label", help="what to record as the target of these results; default 'hardware:<host>' with --ssh. Use e.g. 'emulator-x86_64' when the ssh target is a QEMU guest")
ap.add_argument("--remote-dir", default="/data/siege", help="where ./siege hw install put the programs")
ap.add_argument("--image", default=os.path.join(here, "..", "build", "siege.ifs"))
args = ap.parse_args()

cfg = json.load(open(args.config))
runs = args.runs or cfg.get("runs", 3)
dur = args.dur or cfg.get("duration_s", 5)
deadline = args.deadline or cfg.get("deadline_ms", 15)
tol = args.tolerance if args.tolerance is not None else cfg.get("tolerance_permille", 20)
recovery = cfg.get("recovery_ms", 500)
external = cfg.get("pipeline", {}).get("command")     # None = the built-in reference pipeline
profiles = cfg.get("profiles", [])
profile_env = {}
if isinstance(profiles, dict):                         # external pipelines define profiles as environment
    if args.profile not in profiles:
        sys.exit(f"profile '{args.profile}' is not defined in {args.config}: {', '.join(profiles)}")
    profile_env = profiles[args.profile]

FINAL = re.compile(r"FINAL .*?late=(\d+) lost=(\d+) stalls=(\d+) p50_us=(\d+) p99_us=(\d+) max_us=(\d+)"
                   r"(?: outages=(\d+) outage_frames=(\d+) max_gap_ms=(\d+) abandoned=(\d))?")


def command(sc):
    env = {"PROFILE": args.profile, "ATK": sc.get("attacker", ""), "ATK_PRIO": sc.get("prio", 10),
           "DEADLINE_MS": deadline, "TOL_PM": tol, "RECOVERY_MS": recovery}
    env.update(cfg.get("env", {}))        # settings for the whole config, e.g. DET_MODEL
    if args.ssh:
        env["IDLE_POLL"] = 0        # the idle-wake workaround is for QEMU only
    env.update(profile_env)
    env.update(sc.get("env", {}))
    parts = [f'{k}="{v}"' if k == "ATK" else f"{k}={v}" for k, v in env.items()]
    if external:
        return " ".join(parts) + f" harness.sh {dur} " + external.format(dur=dur)
    return " ".join(parts) + f" pipeline.sh {dur}"


results = []


def open_shell():
    """A target shell, warmed up. In QEMU this boots a guest."""
    shell = SSHShell(args.ssh, args.remote_dir) if args.ssh else Console(args.image)
    shell.__enter__()
    shell.run(("harness.sh 3 " + external.format(dur=3) if external else "pipeline.sh 3") + " >/dev/null", 60)   # warm up, discard
    return shell


c = open_shell()
since_boot = 0
PROV = provenance()
try:
    for sc in cfg["scenarios"]:
        if args.only and not any(o in sc["label"] for o in args.only):
            continue
        if args.reboot_every and not args.ssh and since_boot >= args.reboot_every:
            c.__exit__(None, None, None)
            c = open_shell()
            since_boot = 0
            print(f"(booted a fresh guest after {args.reboot_every} scenarios)", flush=True)
        since_boot += 1
        load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
        cores = os.cpu_count() or 1
        if not args.ssh and load1 > 0.7 * cores:
            print(f"WARNING: this machine's load average is {load1:.1f} on {cores} cores; QEMU timing is sensitive to host load, so results may be noisy (docs/fortress.md)", flush=True)
        res = []
        unparsed = []                # runs with no FINAL line: keep the end of their output so the cause can be found
        for run_i in range(runs):
            out = c.run(command(sc), dur * 8 + 30)
            m = FINAL.search(out)
            if not m:
                res.append(None)
                unparsed.append(dict(run=run_i, chars=len(out), tail=out[-800:]))
                continue
            late, lost, stalls, p50, p99, mx, outages, _of, gap, aband = m.groups()
            samples = [dict(t=int(a), late=int(b), lost=int(c_), p50=int(d), p99=int(e), max=int(f_)) for a, b, c_, d, e, f_ in
                       re.findall(r"SUMMARY t=(\d+) frames=\d+ late=(\d+) lost=(\d+) stalls=\d+ p50_us=(\d+) p99_us=(\d+) max_us=(\d+)", out)]
            mon = [dict(k=int(a), at_ms=int(b), p_fail=float(c_), pattern=d) for a, b, c_, d in
                   re.findall(r"MONITOR k=(\d+) at_ms=(\d+) p_fail=([\d.]+) pattern=(.+)", out)]
            ck = re.search(r"checked=(\d+) wrong=(\d+)", out)
            rs = re.search(r"death_to_ready_ms=(\d+)", out)
            og = re.search(r"OUTAGE ms=(\d+)", out)
            res.append(dict(fail="RESULT FAIL" in out, late=int(late), lost=int(lost), stalls=int(stalls),
                            p50=int(p50), p99=int(p99), max=int(mx),
                            outages=int(outages or 0), max_gap_ms=int(gap or 0), abandoned=int(aband or 0),
                            samples=samples, monitor=mon,
                            checked=int(ck.group(1)) if ck else 0, wrong=int(ck.group(2)) if ck else 0,
                            restart_ms=int(rs.group(1)) if rs else None,
                            outage_ms=int(og.group(1)) if og else None))
        ok = [r for r in res if r]
        results.append(dict(target=args.target_label or (("hardware:" + args.ssh) if args.ssh else "emulator"), profile=args.profile, scenario=sc["label"], atk=sc.get("attacker", ""),
                            atk_prio=sc.get("prio", 10), extra=sc.get("env", {}), host_load1=round(load1, 2), provenance=PROV, runs=res, **({"unparsed": unparsed} if unparsed else {})))
        print(f"{sc['label']:30} fail {sum(r['fail'] for r in ok) + len(unparsed)}/{len(res)}  "
              f"worst_max_ms={max((r['max'] for r in ok), default=0)/1000:.1f}  "
              f"median_p50_ms={statistics.median([r['p50'] for r in ok])/1000 if ok else 0:.1f}  "
              f"late_frames={sum(r['late'] for r in ok)}" + (f"  UNPARSED {len(unparsed)} (counted as failures; see 'unparsed' in the JSON for the raw output)" if unparsed else ""), flush=True)

finally:
    c.__exit__(None, None, None)

if args.json:
    json.dump(results, open(args.json, "w"), indent=1)
