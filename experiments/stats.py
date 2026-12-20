"""Statistical analysis of the raw results (all numbers come from the CSV files).

Hypotheses (performance, per dataset size and concurrency level)
  H0: mean latency of configuration X equals that of the baseline (mu_X = mu_none)
  H1: they differ (two-sided, alpha = 0.05).
Runs use identical traffic per run index, so runs are PAIRED across configs.
Reported: paired t-test, Wilcoxon signed-rank test, Cohen's d_z, and a 95%
bootstrap confidence interval of the mean difference.

Security outcomes are deterministic per attack, so they are reported as exact
counts, with Wilson 95% intervals for rates and an exact McNemar test (binomial
on discordant attacks) against the baseline. With only ~13 attacks the power of
these tests is low; say so in the report.

    python -m experiments.stats
"""
import math, os
import numpy as np
import pandas as pd
from scipy import stats

R = "results"
ORDER = ["none", "rbac", "validation", "combined"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def paired_stats(a, b, n_boot=5000, seed=1):
    """a, b: equal-length arrays (paired). Returns dict for difference b - a."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    out = dict(n=len(d), mean_diff=d.mean(), sd_diff=d.std(ddof=1) if len(d) > 1 else float("nan"))
    if len(d) > 1 and d.std(ddof=1) > 0:
        t = stats.ttest_rel(b, a)
        out.update(t_stat=t.statistic, t_p=t.pvalue, cohen_dz=d.mean() / d.std(ddof=1))
        try:
            out["wilcoxon_p"] = stats.wilcoxon(b, a).pvalue
        except ValueError:
            out["wilcoxon_p"] = float("nan")
        rng = np.random.default_rng(seed)
        boots = rng.choice(d, (n_boot, len(d)), replace=True).mean(axis=1)
        out["ci95_lo"], out["ci95_hi"] = np.percentile(boots, [2.5, 97.5])
    return out


def performance(b):
    rows = []
    for (size, conc), g in b.groupby(["orders", "concurrency"]):
        piv = {m: g.pivot(index="run", columns="config", values=m)
               for m in ("mean_ms", "p95_ms", "throughput_rps")}
        for metric, p in piv.items():
            for cfg in ORDER[1:]:
                if cfg in p and "none" in p:
                    r = paired_stats(p["none"].values, p[cfg].values)
                    pct = 100 * r["mean_diff"] / p["none"].values.mean()
                    rows.append(dict(orders=size, concurrency=conc, metric=metric,
                                     config=cfg, baseline="none", pct_change=pct, **r))
    return pd.DataFrame(rows)


def security(att, ben):
    rows = []
    last = att[att.repeat == att.repeat.max()]       # outcomes are deterministic
    base = last[last.config == "none"].set_index("attack_id")["success"]
    for cfg in ORDER:
        s = last[last.config == cfg].set_index("attack_id")["success"]
        k, n = int(s.sum()), len(s)
        lo, hi = wilson(k, n)
        row = dict(config=cfg, attacks_successful=k, attacks_total=n,
                   success_pct=100 * k / n, wilson_lo=100 * lo, wilson_hi=100 * hi)
        if cfg != "none":
            b_only = int(((base == 1) & (s == 0)).sum())   # blocked by cfg, not by baseline
            c_only = int(((base == 0) & (s == 1)).sum())
            row.update(blocked_vs_baseline=b_only, worse_than_baseline=c_only)
            if b_only + c_only:
                row["mcnemar_exact_p"] = stats.binomtest(b_only, b_only + c_only, 0.5).pvalue
        bsub = ben[ben.config == cfg]
        kk, nn = int(bsub.rejected.sum() / bsub.repeat.nunique()), bsub.request_id.nunique()
        l2, h2 = wilson(kk, nn)
        row.update(false_positives=kk, benign_total=nn, fp_pct=100 * kk / nn,
                   fp_wilson_lo=100 * l2, fp_wilson_hi=100 * h2)
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    if os.path.exists(f"{R}/benchmark_raw.csv"):
        performance(pd.read_csv(f"{R}/benchmark_raw.csv")).round(4).to_csv(
            f"{R}/stats_performance.csv", index=False)
    if os.path.exists(f"{R}/attacks_raw.csv") and os.path.exists(f"{R}/benign_raw.csv"):
        security(pd.read_csv(f"{R}/attacks_raw.csv"), pd.read_csv(f"{R}/benign_raw.csv")).round(4).to_csv(
            f"{R}/stats_security.csv", index=False)
    print("stats written to", R)


if __name__ == "__main__":
    main()
