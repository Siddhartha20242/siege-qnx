"""Small statistics helpers shared by advise.py and diff.py (standard library only)."""
from math import comb


def fisher_two_sided(a, n1, b, n2):
    """Two-sided Fisher exact p-value for a failures of n1 runs versus b failures of n2 runs."""
    total_fail, total = a + b, n1 + n2
    if n1 == 0 or n2 == 0:
        return 1.0

    def pmf(x):
        return comb(n1, x) * comb(n2, total_fail - x) / comb(total, total_fail)
    lo, hi = max(0, total_fail - n2), min(n1, total_fail)
    p_obs = pmf(a)
    return min(1.0, sum(pmf(x) for x in range(lo, hi + 1) if pmf(x) <= p_obs * (1 + 1e-9)))
