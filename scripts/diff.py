#!/usr/bin/env python3
"""Compare two sets of results cell by cell, for example emulator against a real board.

    ./siege diff A.json B.json [--alpha 0.05] [--fail-on-diff]

Each cell is (scenario, profile). A cell "differs" when a two-sided Fisher exact test on the failed
and total runs gives p below alpha. Cells present in only one file are listed, not compared.
With --fail-on-diff the exit code is 1 if any cell differs, so it can gate a CI step.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from show import load
from stats import fisher_two_sided


def compare(ta, tb, alpha=0.05):
    rows, only = [], []
    for s in ta:
        for p, (fa, na) in ta[s].items():
            if s in tb and p in tb[s]:
                fb, nb = tb[s][p]
                pv = fisher_two_sided(fa, na, fb, nb)
                rows.append((s, p, (fa, na), (fb, nb), pv, pv < alpha))
            else:
                only.append((s, p, "A only"))
    for s in tb:
        for p in tb[s]:
            if s not in ta or p not in ta[s]:
                only.append((s, p, "B only"))
    return rows, only


def main():
    ap = argparse.ArgumentParser(description="compare two result sets")
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--fail-on-diff", action="store_true")
    a = ap.parse_args()
    ta, _ = load([a.a])
    tb, _ = load([a.b])
    rows, only = compare(ta, tb, a.alpha)
    if not rows:
        sys.exit("diff: the two files share no (scenario, profile) cell")
    w = max(len(r[0]) for r in rows)
    print(f"{'scenario'.ljust(w)}  profile          A        B      p      verdict")
    for s, p, A, B, pv, d in rows:
        print(f"{s.ljust(w)}  {p:14} {A[0]:>3}/{A[1]:<4} {B[0]:>3}/{B[1]:<4} {pv:6.3f}  {'DIFFERENT' if d else 'same'}")
    for s, p, where in only:
        print(f"{s.ljust(w)}  {p:14} ({where}, not compared)")
    nd = sum(r[5] for r in rows)
    print(f"\n{nd} of {len(rows)} compared cell(s) differ at alpha={a.alpha}. Fisher exact test, no multiple-comparison "
          "correction: with many cells a few false differences are expected.")
    if a.fail_on_diff and nd:
        sys.exit(1)


if __name__ == "__main__":
    main()
