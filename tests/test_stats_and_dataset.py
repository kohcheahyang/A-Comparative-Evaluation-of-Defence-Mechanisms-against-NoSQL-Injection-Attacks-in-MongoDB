import numpy as np, pandas as pd
from experiments.stats import wilson, paired_stats
from experiments.dataset_eval import evaluate


def test_wilson_bounds():
    lo, hi = wilson(0, 10)
    assert lo == 0 and 0 < hi < 0.4
    lo, hi = wilson(10, 10)
    assert hi == 1 and lo > 0.6


def test_paired_stats_detects_shift():
    a = np.array([10, 11, 10, 12, 11, 10, 11, 12.0])
    r = paired_stats(a, a + 1.0 + np.array([0, .1, -.1, .05, 0, .02, -.02, .03]))
    assert r["mean_diff"] > 0.9 and r["t_p"] < 0.001 and r["ci95_lo"] > 0.8


def test_dataset_eval_counts():
    df = pd.DataFrame({"q": ["' || '1'=='1", "x{$ne:1}", "product_5", "hello"],
                       "label": [1, 1, 0, 0]})
    _, res = evaluate(df, "q", "label", [1])
    assert res["blocked_malicious"] == 2 and res["benign_rejected"] == 0
    assert res["detection_rate"] == 1.0 and res["false_positive_rate"] == 0.0
