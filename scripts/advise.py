#!/usr/bin/env python3
"""Read saved results and say, for each attack that broke the pipeline, which setting fixed it.

    ./siege advise                 the main measured matrix
    ./siege advise FILE.json ...   result files written by ./siege test --json
    ./siege advise --baseline none --alpha 0.05

A scenario is "broken" when more than 20% of its baseline runs failed. A profile "fixes" it when
at most 20% of its runs failed AND the drop from the baseline is significant (two-sided Fisher
exact test, default alpha 0.05). Profiles with too few runs to show a difference are listed as
"not distinguishable", never as fixes. This reads results only; it does not run anything.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from show import load, main_files, LEGEND
from stats import fisher_two_sided

MAX_FAIL = 0.2


def advise(table, order, baseline="none", alpha=0.05):
    out = []
    for s in order:
        row = table[s]
        if baseline not in row:
            continue
        bf, bn = row[baseline]
        if bf / bn <= MAX_FAIL:
            continue
        fixes, partial, nofix, untested = [], [], [], []
        for p, (f, n) in row.items():
            if p == baseline:
                continue
            p_val = fisher_two_sided(bf, bn, f, n)
            if f / n <= MAX_FAIL and p_val < alpha:
                fixes.append((p, f, n, p_val))
            elif f / n < bf / bn and p_val < alpha:
                partial.append((p, f, n, p_val))
            else:
                nofix.append((p, f, n, p_val))
        out.append(dict(scenario=s, baseline=(bf, bn), fixes=sorted(fixes, key=lambda x: x[1] / x[2]),
                        partial=partial, nofix=nofix))
    return out


def render(items, baseline="none"):
    lines = []
    for it in items:
        bf, bn = it["baseline"]
        lines.append(f"{it['scenario']}  (baseline {bf}/{bn} failed)")
        if it["fixes"]:
            lines.append("  fixed by: " + ", ".join(f"{p} {f}/{n} (p={pv:.3g})" for p, f, n, pv in it["fixes"]))
        else:
            lines.append("  fixed by: nothing that was tested")
        if it["partial"]:
            lines.append("  helped but still failing: " + ", ".join(f"{p} {f}/{n}" for p, f, n, _ in it["partial"]))
        if it["nofix"]:
            lines.append("  not distinguishable from no hardening: " + ", ".join(f"{p} {f}/{n}" for p, f, n, _ in it["nofix"]))
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="say which setting fixed each attack that broke the pipeline")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--baseline", default="none")
    ap.add_argument("--alpha", type=float, default=0.05)
    a = ap.parse_args()
    table, order = load(a.files or main_files())
    if not table:
        sys.exit("advise: no scenario results found")
    items = advise(table, order, a.baseline, a.alpha)
    if not items:
        print(f"No scenario failed more than {int(MAX_FAIL*100)}% of runs under '{a.baseline}', so there is nothing to fix.")
        return
    print(f"{len(items)} attack(s) broke the pipeline under '{a.baseline}'. Settings that fixed each one:\n")
    print(render(items, a.baseline))
    print("Caveats: results come from the files you gave (QEMU unless they say otherwise). A fix here means\n"
          "'fewer runs failed in these runs', not 'cannot fail'. Small run counts cannot separate close cells.")


if __name__ == "__main__":
    main()
