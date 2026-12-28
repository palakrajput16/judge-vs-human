"""Agreement metrics, written out so every number can be explained."""
import numpy as np

SCALE = (1, 2, 3, 4, 5)


def weighted_kappa(a, b, k=5):
    """Quadratic weighted kappa for two lists of integer scores 1..k."""
    obs = np.zeros((k, k))
    for x, y in zip(a, b):
        obs[x - 1, y - 1] += 1
    n = obs.sum()
    if n == 0:
        return float("nan")
    exp = np.outer(obs.sum(1), obs.sum(0)) / n
    i, j = np.indices((k, k))
    w = (i - j) ** 2
    denom = (w * exp).sum()
    return float("nan") if denom == 0 else float(1 - (w * obs).sum() / denom)


def alpha_ordinal(items, k=5):
    """Krippendorff's alpha, ordinal. items: list of score lists, one per answer."""
    co = np.zeros((k, k))
    for scores in items:
        m = len(scores)
        if m < 2:
            continue
        for i in range(m):
            for j in range(m):
                if i != j:
                    co[scores[i] - 1, scores[j] - 1] += 1 / (m - 1)
    nc = co.sum(1)
    n = nc.sum()
    if n <= 1:
        return float("nan")
    d = np.zeros((k, k))
    for c in range(k):
        for e in range(k):
            lo, hi = min(c, e), max(c, e)
            d[c, e] = (nc[lo:hi + 1].sum() - (nc[c] + nc[e]) / 2) ** 2
    expected = (np.outer(nc, nc) * d).sum() / (n - 1)
    return float("nan") if expected == 0 else float(1 - (co * d).sum() / expected)


def bootstrap_ci(rows, stat, group="qid", n=2000, seed=0):
    """95% interval, resampling questions (answers to one question are related)."""
    groups = {}
    for r in rows:
        groups.setdefault(r[group], []).append(r)
    keys = sorted(groups)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        pick = rng.integers(0, len(keys), len(keys))
        v = stat([r for i in pick for r in groups[keys[i]]])
        if not np.isnan(v):
            out.append(v)
    if not out:
        return (float("nan"), float("nan"))
    return tuple(float(x) for x in np.percentile(out, [2.5, 97.5]))
