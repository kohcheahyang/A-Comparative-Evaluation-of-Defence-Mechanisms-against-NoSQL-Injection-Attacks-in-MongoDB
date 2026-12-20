"""Latency / throughput overhead of each defence configuration.

    python -m experiments.run_benchmark --sizes 10000 50000 100000 \
        --concurrency 1 8 32 --requests 600 --runs 5

For every dataset size the DB is re-seeded, then each config is measured with
identical legitimate traffic (40% order search, 40% product search, 20% login).
Output: results/benchmark_raw.csv
"""
import argparse, os, random, time, statistics
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from app import config as C
from app.db import root_db
from scripts.seed import reset_data
from .client import Client
from .sysmon import Sampler
from . import envinfo

OUT = "results"


def make_ops(n, n_users, n_products, rnd):
    ops = []
    for _ in range(n):
        x = rnd.random()
        u = rnd.randint(1, n_users - 1)
        if x < 0.4:
            ops.append(("orders", {"owner": f"user{u}"}))
        elif x < 0.8:
            ops.append(("products", {"name": f"product_{rnd.randint(0, n_products - 1)}"}))
        else:
            ops.append(("login", {"username": f"user{u}", "password": f"pw_user{u}"}))
    return ops


def worker(cfg, ops):
    c = Client(cfg)
    c.login("user1", "pw_user1")
    lat, err = [], 0
    for kind, body in ops:
        if kind == "login":
            r, ms = c.post("/login", body)
        elif kind == "orders":
            r, ms = c.post("/orders/search", body)
        else:
            r, ms = c.post("/products/search", body)
        lat.append(ms)
        if r.status_code != 200:
            err += 1
    return lat, err


def run_once(cfg, conc, n_req, n_users, n_products, seed, monitor=False):
    rnd = random.Random(seed)
    ops = make_ops(n_req, n_users, n_products, rnd)
    chunks = [ops[i::conc] for i in range(conc)]
    t0 = time.perf_counter()
    if monitor:
        with Sampler() as sm:
            with ThreadPoolExecutor(max_workers=conc) as ex:
                res = list(ex.map(lambda ch: worker(cfg, ch), chunks))
        res_usage = sm.summary()
    else:
        with ThreadPoolExecutor(max_workers=conc) as ex:
            res = list(ex.map(lambda ch: worker(cfg, ch), chunks))
        res_usage = {}
    wall = time.perf_counter() - t0
    lat = [x for r in res for x in r[0]]
    err = sum(r[1] for r in res)
    return dict(mean_ms=statistics.mean(lat), p95_ms=float(np.percentile(lat, 95)),
                throughput_rps=len(lat) / wall, errors=err, **res_usage)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=int, nargs="+", default=[10000, 50000, 100000])
    ap.add_argument("--concurrency", type=int, nargs="+", default=[1, 8])
    ap.add_argument("--requests", type=int, default=600)
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--users", type=int, default=200)
    ap.add_argument("--products", type=int, default=2000)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    db = root_db()
    rows = []
    for size in a.sizes:
        reset_data(db, a.users, size, a.products)
        for conc in a.concurrency:
            for cfg in C.CONFIGS:                      # warm-up for every config
                run_once(cfg, conc, a.warmup, a.users, a.products, seed=0)
            for run in range(1, a.runs + 1):
                # Randomised (seeded) configuration order in every run so that
                # drift in machine state cannot favour one configuration.
                order = list(C.CONFIGS)
                random.Random(f"{size}-{conc}-{run}").shuffle(order)
                for cfg in order:
                    m = run_once(cfg, conc, a.requests, a.users, a.products,
                                 seed=run, monitor=True)     # same traffic per run index
                    rows.append(dict(config=cfg, orders=size, concurrency=conc,
                                     run=run, order_pos=order.index(cfg) + 1, **m))
                    print(f"size={size} conc={conc} run={run} {cfg:10s} "
                          f"mean={m['mean_ms']:.2f}ms p95={m['p95_ms']:.2f}ms "
                          f"rps={m['throughput_rps']:.1f} cpu={m.get('cpu_mean_pct', float('nan')):.1f}% "
                          f"err={m['errors']}")
    pd.DataFrame(rows).to_csv(f"{OUT}/benchmark_raw.csv", index=False)
    envinfo.write(f"{OUT}/environment_benchmark.txt", db.client.server_info()["version"])
    print("Written", f"{OUT}/benchmark_raw.csv")


if __name__ == "__main__":
    main()
