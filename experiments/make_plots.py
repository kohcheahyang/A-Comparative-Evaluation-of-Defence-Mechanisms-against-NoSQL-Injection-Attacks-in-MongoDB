"""Create figures + summary tables from the raw CSVs (no values are typed in)."""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R, F = "results", "results/figures"
ORDER = ["none", "rbac", "validation", "combined"]


def main():
    os.makedirs(F, exist_ok=True)
    if os.path.exists(f"{R}/attacks_raw.csv"):
        att = pd.read_csv(f"{R}/attacks_raw.csv")
        p = (att.pivot_table(index="category", columns="config", values="success",
                             aggfunc="mean")[ORDER] * 100)
        ax = p.plot(kind="bar", figsize=(6.5, 3.4))
        ax.set_ylabel("Attack success rate (%)"); ax.set_xlabel("Attack category")
        plt.xticks(rotation=25, ha="right"); plt.tight_layout()
        plt.savefig(f"{F}/fig_attack_success.png", dpi=300); plt.close()
        p.round(1).to_csv(f"{R}/table_attack_success_by_category.csv")
    if os.path.exists(f"{R}/benign_raw.csv"):
        ben = pd.read_csv(f"{R}/benign_raw.csv")
        fp = ben.groupby("config")["rejected"].mean().reindex(ORDER) * 100
        fp.round(1).to_csv(f"{R}/table_false_positive.csv")
    if os.path.exists(f"{R}/benchmark_raw.csv"):
        b = pd.read_csv(f"{R}/benchmark_raw.csv")
        g = b.groupby(["config", "orders", "concurrency"]).agg(
            mean_ms=("mean_ms", "mean"), mean_ms_sd=("mean_ms", "std"),
            p95_ms=("p95_ms", "mean"), p95_ms_sd=("p95_ms", "std"),
            rps=("throughput_rps", "mean"), rps_sd=("throughput_rps", "std"),
            errors=("errors", "sum"),
            cpu_mean_pct=("cpu_mean_pct", "mean"), cpu_peak_pct=("cpu_peak_pct", "max"),
            mongod_rss_mb=("mongod_rss_mean_mb", "mean"),
            app_rss_mb=("app_rss_mean_mb", "mean")).reset_index()
        g.round(2).to_csv(f"{R}/table_benchmark_summary.csv", index=False)
        for conc, sub in g.groupby("concurrency"):
            fig, ax = plt.subplots(figsize=(6.5, 3.2))
            for cfg in ORDER:
                s = sub[sub.config == cfg].sort_values("orders")
                ax.errorbar(s["orders"], s["mean_ms"], yerr=s["mean_ms_sd"], marker="o",
                            capsize=3, label=cfg)
            ax.set_xlabel("Number of orders in collection"); ax.set_ylabel("Mean latency (ms)")
            ax.legend(); fig.tight_layout()
            fig.savefig(f"{F}/fig_latency_conc{conc}.png", dpi=300); plt.close(fig)
            fig, ax = plt.subplots(figsize=(6.5, 3.2))
            for cfg in ORDER:
                s = sub[sub.config == cfg].sort_values("orders")
                ax.errorbar(s["orders"], s["rps"], yerr=s["rps_sd"], marker="s",
                            capsize=3, label=cfg)
            ax.set_xlabel("Number of orders in collection"); ax.set_ylabel("Throughput (req/s)")
            ax.legend(); fig.tight_layout()
            fig.savefig(f"{F}/fig_throughput_conc{conc}.png", dpi=300); plt.close(fig)
        for conc, sub in g.groupby("concurrency"):
            fig, ax = plt.subplots(figsize=(6.5, 3.2))
            for cfg in ORDER:
                s2 = sub[sub.config == cfg].sort_values("orders")
                ax.plot(s2["orders"], s2["cpu_mean_pct"], marker="^", label=cfg)
            ax.set_xlabel("Number of orders in collection")
            ax.set_ylabel("Mean machine CPU during run (%)")
            ax.legend(); fig.tight_layout()
            fig.savefig(f"{F}/fig_cpu_conc{conc}.png", dpi=300); plt.close(fig)
    print("Figures/tables written to", R)


if __name__ == "__main__":
    main()
