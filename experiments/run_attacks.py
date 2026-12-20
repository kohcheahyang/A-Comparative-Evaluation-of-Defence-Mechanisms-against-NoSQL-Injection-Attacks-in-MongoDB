"""Run the attack suite and the benign (false-positive) suite for all configs.

    python -m experiments.run_attacks --repeats 3

Outputs: results/attacks_raw.csv, results/benign_raw.csv, results/attacks_summary.csv
Requires: MongoDB running, data seeded, server running on 127.0.0.1:5000.
"""
import argparse, csv, os, platform, sys, datetime
from app import config as C
from app.db import root_db
from scripts.seed import reset_data
from .attacks import ATTACKS
from .benign import BENIGN, run_one
from . import envinfo
import pandas as pd

OUT = "results"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--users", type=int, default=200)
    ap.add_argument("--orders", type=int, default=20000)
    ap.add_argument("--products", type=int, default=2000)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    db = root_db()
    rows, brows = [], []
    for cfg in C.CONFIGS:
        for rep in range(1, a.repeats + 1):
            for aid, cat, desc, fn, destructive in ATTACKS:
                if destructive:   # restore a clean dataset before destructive tests
                    reset_data(db, a.users, a.orders, a.products)
                ok, by, status, ms = fn(cfg)
                rows.append(dict(config=cfg, repeat=rep, attack_id=aid, category=cat,
                                 description=desc, success=int(ok),
                                 blocked_by=by or "", http_status=status,
                                 elapsed_ms=round(ms, 2)))
                print(f"[{cfg:10s}] r{rep} {aid} success={ok} blocked_by={by} status={status}")
            reset_data(db, a.users, a.orders, a.products)
            for item in BENIGN:
                rej, by, status, ms = run_one(cfg, item)
                brows.append(dict(config=cfg, repeat=rep, request_id=item[0], kind=item[1],
                                  rejected=int(rej), blocked_by=by or "",
                                  http_status=status, elapsed_ms=round(ms, 2)))
    att = pd.DataFrame(rows); ben = pd.DataFrame(brows)
    att.to_csv(f"{OUT}/attacks_raw.csv", index=False)
    ben.to_csv(f"{OUT}/benign_raw.csv", index=False)
    summ = (att.groupby(["config", "category"])["success"].mean().mul(100)
            .round(1).rename("attack_success_pct").reset_index())
    summ_all = att.groupby("config")["success"].mean().mul(100).round(1)
    fp = ben.groupby("config")["rejected"].mean().mul(100).round(1)
    summ.to_csv(f"{OUT}/attacks_summary.csv", index=False)
    pd.DataFrame({"attack_success_pct": summ_all, "false_positive_pct": fp}) \
        .reset_index().to_csv(f"{OUT}/overall_security_summary.csv", index=False)
    envinfo.write(f"{OUT}/environment.txt", db.client.server_info()["version"])
    print("\nWritten to", OUT)


if __name__ == "__main__":
    main()
