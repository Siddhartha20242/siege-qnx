#!/usr/bin/env python3
"""Predict, from a description of your system, which attacks will break it. Reads and runs nothing.

    ./siege lint system.json        predict for your system (see examples/lint/system.json)
    ./siege lint --check-matrix     compare the rules with the measured main matrix

The rules are the findings in docs/patterns.md written as code. They were written AFTER the
measurements, so agreement with the measured matrix is a consistency check, not independent proof.
A prediction outside the ranges that were measured is marked "unmeasured".
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CPU_LIKE = {"cpu_hog", "ai_neighbour", "mem_bw", "kernel_storm"}
HOLDS = {"flood", "crash_loop", "fd_exhaust", "timer_storm", "mem_hog"}
MEASURED_PRIOS = {5, 10, 20, 30}
EVIDENCE = {"cpu_hog": "patterns.md#1", "ai_neighbour": "more-attackers.md", "mem_bw": "more-attackers.md",
            "kernel_storm": "more-attackers.md", "workflood": "patterns.md#2", "lock_holder": "patterns.md#6",
            "kill": "patterns.md#5", "name_squat": "name-squatting.md", "flood": "report.md",
            "crash_loop": "report.md", "fd_exhaust": "report.md", "timer_storm": "report.md", "mem_hog": "report.md"}


def effective_prio(system):
    p = system.get("pipeline_prio", 10)
    if "prio" in system.get("hardening", []):
        p = max([p] + [n.get("prio", 0) + 10 for n in system.get("neighbours", [])])
    return p


def predict(system, n):
    """Return (verdict, reason, measured_range) for one neighbour. verdict: breaks | holds | unmeasured."""
    h = set(system.get("hardening", []))
    P, kind, ap = effective_prio(system), n["kind"], n.get("prio", 10)
    measured = ap in MEASURED_PRIOS
    if kind in CPU_LIKE:
        if ap < P:
            return "holds", f"attacker priority {ap} is below the pipeline's {P}", measured
        if h & {"isolate", "budget"}:
            return "holds", "own CPU or a CPU budget contains CPU contention", measured
        if "policy-ceiling" in h and ap >= system.get("pipeline_prio", 10):
            return "holds", "a policy ceiling keeps the attacker below the pipeline", measured
        return "breaks", f"attacker priority {ap} is at or above the pipeline's {P} and nothing contains it", measured
    if kind == "workflood":
        if not system.get("shared_server", True):
            return "holds", "the pipeline has no shared server for the flood to use", measured
        if "client-limit" in h or "policy-connect" in h:
            return "holds", "a per-client limit or a policy denying the connection stops the flood", measured
        if ap > P:
            return "breaks", "the shared server works for a higher-priority client; own CPU and CPU budgets do not stop it", measured
        return "holds", "attacker is not above the pipeline", False
    if kind == "lock_holder":
        if system.get("mutex", "default") == "plain":
            return "breaks", "a plain mutex does not inherit priority", True
        return "holds", "an inheriting or default mutex bounds the inversion", True
    if kind == "kill":
        return ("holds", "a supervisor restarts the stage", True) if system.get("supervisor") else \
               ("breaks", "no supervisor: nothing replaces the killed stage", True)
    if kind == "name_squat":
        if not n.get("after_restart", True):
            return "holds", "squatting while the real owner is alive does nothing", True
        if system.get("owner_check") or "policy-names" in h:
            return "holds", "an owner check or a policy denying name registration", True
        return "breaks", "after a restart the attacker can take the name and no scheduling setting helps", True
    if kind in HOLDS:
        return "holds", "measured: did not break the pipeline in these runs", measured
    return "unmeasured", f"no rule for kind '{kind}'", False


def lint(system):
    out = []
    for n in system.get("neighbours", []):
        v, why, meas = predict(system, n)
        if not meas and v != "unmeasured":
            v = "unmeasured"
            why += " (outside the priorities that were measured: 5, 10, 20, 30)"
        out.append((n, v, why))
    return out


# scenario in the main matrix -> neighbour; profile -> hardening. Pipeline priority is 10 in the matrix.
MATRIX = {
    "cpu hog   @prio 10": {"kind": "cpu_hog", "prio": 10}, "cpu hog   @prio 20": {"kind": "cpu_hog", "prio": 20},
    "flood     @prio 10": {"kind": "flood", "prio": 10}, "flood     @prio 20": {"kind": "flood", "prio": 20},
    "workflood @prio 30": {"kind": "workflood", "prio": 30}, "mem hog   @prio 10": {"kind": "mem_hog", "prio": 10},
    "fd exhaust@prio 10": {"kind": "fd_exhaust", "prio": 10}, "crash loop@prio 10": {"kind": "crash_loop", "prio": 10},
    "crash loop@prio 20": {"kind": "crash_loop", "prio": 20}, "AI neighbour@prio 10": {"kind": "ai_neighbour", "prio": 10},
    "AI neighbour@prio 20": {"kind": "ai_neighbour", "prio": 20}, "memory bandwidth @prio 20": {"kind": "mem_bw", "prio": 20},
    "memory bandwidth @prio 10": {"kind": "mem_bw", "prio": 10}, "timer storm @prio 20": {"kind": "timer_storm", "prio": 20},
    "kernel-call storm @prio 20": {"kind": "kernel_storm", "prio": 20},
    "kill detector, no supervisor": ({"kind": "kill"}, {"supervisor": False}),
    "kill detector, supervised": ({"kind": "kill"}, {"supervisor": True}),
    "priority inversion (plain mutex)": ({"kind": "lock_holder"}, {"mutex": "plain"}),
    "priority inversion (inheriting mutex)": ({"kind": "lock_holder"}, {"mutex": "inheriting"}),
    "priority inversion (default mutex)": ({"kind": "lock_holder"}, {"mutex": "default"}),
    "name squat, detector alive": ({"kind": "name_squat", "after_restart": False}, {"supervisor": True}),
    "name squat, race after restart": ({"kind": "name_squat", "after_restart": True}, {"supervisor": True}),
    "name squat, race after restart (owner check)": ({"kind": "name_squat", "after_restart": True}, {"supervisor": True, "owner_check": True}),
}
PROFILES = {"none": [], "prio": ["prio"], "isolate": ["isolate"], "budget": ["budget"]}


def check_matrix():
    from show import load, main_files
    table, _ = load(main_files())
    agree, rows = 0, []
    for sc, spec in MATRIX.items():
        n, extra = spec if isinstance(spec, tuple) else (spec, {})
        for prof, hard in PROFILES.items():
            if sc not in table or prof not in table[sc]:
                continue
            f, tot = table[sc][prof]
            observed = "breaks" if f / tot > 0.2 else "holds"
            system = {"pipeline_prio": 10, "shared_server": True, "hardening": hard, "neighbours": [n], **extra}
            pred = predict(system, n)[0]
            ok = pred == observed
            agree += ok
            rows.append((sc, prof, pred, f"{f}/{tot}", observed, ok))
    return agree, rows


def main():
    ap = argparse.ArgumentParser(description="predict which attacks break a described system")
    ap.add_argument("system", nargs="?")
    ap.add_argument("--check-matrix", action="store_true")
    a = ap.parse_args()
    if a.check_matrix:
        agree, rows = check_matrix()
        for r in rows:
            if not r[5]:
                print(f"MISMATCH  {r[0]:42} {r[1]:8} predicted {r[2]}, measured {r[3]} ({r[4]})")
        print(f"{agree} of {len(rows)} measured cells match the rules. The rules were written after these "
              "measurements, so this is a consistency check, not independent evidence.")
        return
    if not a.system:
        sys.exit("lint: give a system description (see examples/lint/system.json) or --check-matrix")
    try:
        system = json.load(open(a.system))
    except (OSError, ValueError) as e:
        sys.exit(f"lint: cannot read {a.system} as JSON ({e})")
    if not system.get("neighbours"):
        sys.exit("lint: the system description has no \"neighbours\" to check (see examples/lint/system.json)")
    for n, v, why in lint(system):
        print(f"{v.upper():10} {n['kind']} @prio {n.get('prio', '-')}: {why}  [{EVIDENCE.get(n['kind'], '-')}]")
    print("\nA prediction is a rule from QEMU measurements on one reference pipeline. Test the real system with ./siege test.")


if __name__ == "__main__":
    main()
