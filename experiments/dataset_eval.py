"""Evaluate the input-validation layer on a PUBLIC labelled injection dataset.

Intended for the MongoDB injection dataset of Rameshwar et al. (Data in Brief,
2024). Download it yourself and map its columns; nothing is bundled here.

    python -m experiments.dataset_eval --csv path/to.csv \
        --payload-col query --label-col label --malicious-values 1 malicious

Each payload is treated as a *string value* submitted to a search field and run
through validate_search(). A payload counts as 'blocked' when the validator
rejects it. This measures only the string-level validator, NOT full MongoDB
commands: say so in the report and describe the dataset mapping you used.
Output: results/dataset_eval.csv and a printed summary.
"""
import argparse
import pandas as pd
from app.validation import validate_search, ValidationError


def blocked(s):
    try:
        validate_search(str(s))
        return False
    except ValidationError:
        return True


def evaluate(df, payload_col, label_col, malicious_values):
    mal = {str(v).lower() for v in malicious_values}
    df = df.copy()
    df["is_malicious"] = df[label_col].astype(str).str.lower().isin(mal)
    df["blocked"] = df[payload_col].map(blocked)
    tp = int((df.is_malicious & df.blocked).sum())
    fn = int((df.is_malicious & ~df.blocked).sum())
    fp = int((~df.is_malicious & df.blocked).sum())
    tn = int((~df.is_malicious & ~df.blocked).sum())
    res = dict(malicious=tp + fn, benign=fp + tn, blocked_malicious=tp, missed_malicious=fn,
               benign_rejected=fp, benign_accepted=tn,
               detection_rate=tp / (tp + fn) if tp + fn else float("nan"),
               false_positive_rate=fp / (fp + tn) if fp + tn else float("nan"))
    return df, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--payload-col", required=True)
    ap.add_argument("--label-col", required=True)
    ap.add_argument("--malicious-values", nargs="+", required=True)
    ap.add_argument("--out", default="results/dataset_eval.csv")
    a = ap.parse_args()
    df, res = evaluate(pd.read_csv(a.csv), a.payload_col, a.label_col, a.malicious_values)
    df.to_csv(a.out, index=False)
    for k, v in res.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
