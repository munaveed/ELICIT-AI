"""Paired exact signed-rank test (Wilcoxon) that is valid with ties, plus helpers.

The test conditions on the observed ranks and enumerates all 2^n sign patterns (by dynamic
programming over the doubled ranks), so it stays exact when differences are tied or when some
apps show no difference (those are dropped). With n differences the smallest possible two-sided
p is 2 / 2^n."""
from math import sqrt

from scipy.stats import rankdata


def signed_rank_exact(diffs):
    """Exact two-sided paired signed-rank test on a list of differences (zeros are dropped).

    Returns n, W+, W-, W, the p-value and the smallest p that n differences can give.
    """
    d = [x for x in diffs if abs(x) > 1e-12]
    n = len(d)
    if n == 0:
        return {"n": 0, "w_plus": 0.0, "w_minus": 0.0, "w": 0.0, "p": 1.0, "min_p": 1.0}
    ranks2 = [int(round(2 * r)) for r in rankdata([abs(x) for x in d], method="average")]
    total = sum(ranks2)
    counts = {0: 1}
    for r in ranks2:
        # Counting sign patterns: counts[s] = number of ways to reach rank sum s. Each rank is either added or not.
        new = dict(counts)
        for s, c in counts.items():
            new[s + r] = new.get(s + r, 0) + c
        counts = new
    t_plus = sum(r for r, x in zip(ranks2, d) if x > 0)
    dev = abs(t_plus - total / 2)
    extreme = sum(c for s, c in counts.items() if abs(s - total / 2) >= dev - 1e-9)
    return {"n": n, "w_plus": t_plus / 2, "w_minus": (total - t_plus) / 2,
            "w": min(t_plus, total - t_plus) / 2, "p": extreme / 2 ** n, "min_p": 2 / 2 ** n}


def median(xs):
    """Median of a list of numbers."""
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def stdev(xs):
    """Sample standard deviation (n - 1); 0 for fewer than two values."""
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    return sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def bootstrap_mean_ci(diffs, n_boot=10000, seed=1):
    """95% percentile bootstrap interval for the mean of the paired differences (resampling apps; seed fixed)."""
    import random
    if not diffs:
        return (0.0, 0.0)
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return (means[int(0.025 * n_boot)], means[int(0.975 * n_boot) - 1])


def compare(d_vals, other_vals, higher_is_better):
    """d_vals, other_vals: {app: value}. Difference = D minus other."""
    apps = sorted(set(d_vals) & set(other_vals))
    diffs = [d_vals[a] - other_vals[a] for a in apps]
    better = [x > 1e-12 if higher_is_better else x < -1e-12 for x in diffs]
    worse = [x < -1e-12 if higher_is_better else x > 1e-12 for x in diffs]
    test = signed_rank_exact(diffs)
    wp, wm = test["w_plus"], test["w_minus"]
    # Matched-pairs rank-biserial correlation: (W+ - W-) / (W+ + W-), from -1 to +1; sign is D minus the other condition.
    rb = (wp - wm) / (wp + wm) if (wp + wm) > 0 else 0.0
    lo, hi = bootstrap_mean_ci(diffs)
    return {"rank_biserial": rb, "ci_low": lo, "ci_high": hi,
            "n_apps": len(apps), "median_diff": median(diffs) if diffs else 0.0, "mean_diff": sum(diffs) / len(diffs) if diffs else 0.0,
            "d_better": sum(better), "ties": len(apps) - sum(better) - sum(worse), "d_worse": sum(worse), **test}


def cohens_kappa(a, b):
    """Agreement between two lists of labels, corrected for chance."""
    n = len(a)
    if n == 0:
        return float("nan")
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def wilson_ci(k, n, z=1.96):
    """95% Wilson confidence interval for a proportion k/n (better than the plain formula for small n)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))
