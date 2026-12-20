# A Comparative Evaluation of Defence Mechanisms against NoSQL Injection Attacks in MongoDB

Code, data-generation scripts and experiment scripts for the SEG2102 Database Management Systems final assessment (Sunway University, September 2026 session).

The project compares four defence configurations against NoSQL injection attacks on MongoDB, measuring **security effectiveness** (attack success rate, false-positive rate) and **cost** (latency, throughput, CPU and memory) under identical, seeded conditions.

> **Safety notice.** The demo shop in `app/` is *deliberately vulnerable*. It binds to `127.0.0.1` only and uses laboratory credentials. Run it only on your own machine for this study. Never expose it to a network, and never test systems you do not own.

---

## Table of contents

1. [Overview](#1-overview)
2. [Defence configurations](#2-defence-configurations)
3. [Attacks and test data](#3-attacks-and-test-data)
4. [Metrics and analysis](#4-metrics-and-analysis)
5. [Repository structure](#5-repository-structure)
6. [Requirements](#6-requirements)
7. [Quick start](#7-quick-start)
8. [Reproducing the experiments](#8-reproducing-the-experiments)
9. [Output files](#9-output-files)
10. [Evidence of execution](#10-evidence-of-execution)
11. [Results](#11-results)
12. [Reproducibility notes](#12-reproducibility-notes)
13. [Known limitations](#13-known-limitations)
14. [Troubleshooting](#14-troubleshooting)
15. [Team](#15-team)
16. [References](#16-references)
17. [License](#17-license)

---

## 1. Overview

**Problem.** When an application places user-supplied values directly into MongoDB queries, an attacker can submit query operators (for example `$ne`, `$gt`, `$regex`) or JavaScript fragments instead of plain values. This can bypass authentication, disclose data and destroy records. Much prior work focuses on *detecting* such queries; the security benefit and performance cost of *preventive* controls (input validation and least-privilege role-based access control) in MongoDB are less quantified.

**Objectives.**

1. Build a deliberately vulnerable MongoDB application and an injection attack suite.
2. Compare the attack success rate and false-positive rate of four defence configurations.
3. Measure the latency, throughput and resource overhead of each configuration.

**Study design.** Quantitative, experimental and comparative. Application code, data, server and workload are identical in every run; only the defence configuration changes.

## 2. Defence configurations

| Configuration | MongoDB account used by the app | Input validation | Role in the study |
|---|---|---|---|
| `none` | `root` (over-privileged) | No | Baseline |
| `rbac` | Least-privilege roles | No | Reference |
| `validation` | `root` | Yes (scalar-only allow-list) | Reference |
| `combined` | Least-privilege roles | Yes | Evaluated combination |

- **Least-privilege roles** (`scripts/seed.py`): the customer account may `find` on users, products and orders and `insert`/`update` on orders, but has no `remove` privilege and no access to payments. A read-only report account is used for administrator sessions.
- **Validation layer** (`app/validation.py`): accepts only scalar values; rejects objects, arrays and null; checks strings against an allow-list pattern and a length limit. It is intentionally strict, so some legitimate input (for example an apostrophe) is rejected; this is measured as the false-positive rate.
- The configuration is selected per request with the header `X-Defence-Config` so that all four run on the same code, data and server process. This is an experimental device, not a deployment pattern.

## 3. Attacks and test data

**Attack suite (13 attacks, `experiments/attacks.py`).**

| ID | Category | Technique | Success criterion |
|---|---|---|---|
| A1–A4 | Authentication bypass | `$ne`, `$gt`, `$regex` in login fields | Login succeeds without valid credentials |
| B1–B3 | Data disclosure | `$ne`, `$regex`, `$in` on the order owner | Orders of other users are returned |
| C1–C3 | JavaScript injection | Tautologies and a quote-character error probe in a `$where` string | Filter subverted or database error disclosed |
| D1–D2 | Data destruction | Operator in the delete filter | Records of others deleted (verified in the database with the root account) |
| E1 | Privilege escalation | Authentication bypass as admin, then read admin-only payments | Admin-only data returned |

**Legitimate requests (28, `experiments/benign.py`).** Eight logins, eight order searches, eight product searches, and four awkward but valid inputs (apostrophe, accented name, ampersand, 80-character name). A request counts as a false positive when it does not return HTTP 200.

**Synthetic data (`scripts/seed.py`, fixed seed 42).**

| Collection | Content | Size |
|---|---|---|
| `users` | username, plaintext lab password, role | 200 (1 admin, 199 customers) |
| `orders` | owner, status, amount | 10,000 / 50,000 / 100,000 |
| `products` | name, price | 2,000 |
| `payments` | owner, last four card digits | 49 |

**Optional public dataset.** `experiments/dataset_eval.py` can evaluate the validator on a labelled MongoDB injection dataset that you download yourself (for example the dataset of Rameshwar et al., *Data in Brief*, 2024). Nothing is bundled.

## 4. Metrics and analysis

| Metric | Unit | Goal |
|---|---|---|
| Attack success rate (per category) | % | Minimise |
| False-positive rate | % | Minimise |
| Mean latency, p95 latency | ms | Minimise |
| Throughput | requests/s | Maximise |
| Machine CPU, process memory (when visible) | %, MB | Minimise |

**Performance protocol.** Seeded traffic (40 % order search, 40 % product search, 20 % login), identical for every configuration at a given run index; warm-up before each configuration; the order of configurations is randomised (seeded) in every run; at least 10 runs per cell.

**Statistics (`experiments/stats.py`).** Paired t-test, Wilcoxon signed-rank test, Cohen's *d_z* and a 95 % bootstrap confidence interval of the mean difference for performance. Exact counts with Wilson 95 % intervals and an exact McNemar test against the baseline for security outcomes (low power with 13 attacks; treated as descriptive). Full specification: [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## 5. Repository structure

```
.
├── app/                    Vulnerable demo shop, DB handles, validation layer
│   ├── server.py           Flask app (login, order/product search, delete, admin report)
│   ├── validation.py       Input validation layer
│   ├── db.py               Connections per privilege level
│   └── config.py           Configuration names and lab credentials
├── scripts/
│   └── seed.py             Creates roles/users and (re)seeds the data
├── experiments/
│   ├── attacks.py          13 injection attacks
│   ├── benign.py           28 legitimate requests
│   ├── run_attacks.py      Security experiment + false-positive test
│   ├── run_benchmark.py    Performance experiment (randomised order, CPU/memory sampling)
│   ├── stats.py            Statistical analysis
│   ├── make_plots.py       Tables and figures from the raw CSV files
│   ├── dataset_eval.py     Optional public-dataset evaluation of the validator
│   ├── sysmon.py           CPU / memory sampler
│   ├── envinfo.py          Records hardware and library versions
│   └── client.py           HTTP client
├── tests/                  Unit tests (validation, statistics, dataset loader)
├── docs/
│   ├── METHODOLOGY.md      Hypotheses, variables, threats to validity, analysis plan
│   ├── LITERATURE_READING_LOG.md
│   └── EVIDENCE_CHECKLIST.md
├── results/                Raw and summary outputs (generated by running the experiments)
├── screenshots/            Evidence of actual execution
├── docker-compose.yml      MongoDB 7.0, authentication on, loopback only
├── requirements.txt        Pinned Python dependencies
└── README.md
```

## 6. Requirements

- Python 3.10 or newer (3.11 or 3.12 recommended)
- Docker Desktop (Windows/macOS) or Docker Engine (Linux), with **the Docker engine running**; on Windows, WSL2 must be enabled
- About 2 GB of free disk space
- Tested on: **TODO: OS, Python version, Docker version, MongoDB image version, CPU/RAM**

## 7. Quick start

Commands are for **Windows PowerShell**. On Linux/macOS use `source .venv/bin/activate` instead of `Activate.ps1` and put multi-line commands on one line or use `\`.

```powershell
# 1. Create and activate a virtual environment, install dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
python -m pip install -r requirements.txt

# 2. Start MongoDB (Docker Desktop must show "Engine running")
docker compose up -d
docker ps                              # nosqli-mongo should be "Up"

# 3. Create the least-privilege roles/users and seed the data
python -m scripts.seed --users 200 --orders 20000 --products 2000

# 4. Start the vulnerable demo app (keep this terminal open)
python -m waitress --listen=127.0.0.1:5000 --threads=32 app.server:app
```

In a **second terminal** (activate the virtual environment again):

```powershell
python -m pytest -q tests
Invoke-RestMethod http://127.0.0.1:5000/health     # should return ok = True
```

## 8. Reproducing the experiments

Run these in the second terminal, with MongoDB and the app running.

```powershell
# Smoke test first (a few minutes): confirms everything works end to end
python -m experiments.run_attacks --repeats 1
python -m experiments.run_benchmark --sizes 10000 --concurrency 1 --requests 100 --runs 2

# Security experiment: 13 attacks x 4 configurations x 3 repeats + 28 legitimate requests
python -m experiments.run_attacks --repeats 3

# Performance experiment (randomised configuration order, CPU/memory sampled)
python -m experiments.run_benchmark --sizes 10000 50000 100000 --concurrency 1 8 --requests 600 --runs 10

# (Optional) validator on a public labelled dataset you downloaded
python -m experiments.dataset_eval --csv data.csv --payload-col <column> --label-col <column> --malicious-values <values>

# Statistical analysis, then tables and figures (generated only from the raw CSV files)
python -m experiments.stats
python -m experiments.make_plots
```

> The full performance experiment issues many requests and can take a long time. Run the smoke test first.
>
> Re-running overwrites the previous output files. To keep an earlier run, copy `results/` elsewhere first. To start clean: `Remove-Item results\* -Recurse -Force -Exclude .gitkeep`.

## 9. Output files

All files are written to `results/` (figures in `results/figures/`).

| File | Produced by | Content |
|---|---|---|
| `attacks_raw.csv` | `run_attacks` | Every attack outcome (config, repeat, attack ID, success, blocked by, HTTP status, time) |
| `benign_raw.csv` | `run_attacks` | Result of every legitimate request |
| `attacks_summary.csv`, `overall_security_summary.csv` | `run_attacks` | Attack success and false-positive rates |
| `benchmark_raw.csv` | `run_benchmark` | Latency, p95, throughput, errors, CPU, memory per run |
| `environment.txt`, `environment_benchmark.txt` | experiments | Hardware, OS, library and MongoDB versions |
| `stats_security.csv`, `stats_performance.csv` | `stats` | Intervals, tests, effect sizes, confidence intervals |
| `table_*.csv` | `make_plots` | Summary tables used in the report |
| `figures/*.png` | `make_plots` | Figures used in the report |

## 10. Evidence of execution

Screenshots of the actual runs are stored in [`screenshots/`](screenshots/) and listed in [`docs/EVIDENCE_CHECKLIST.md`](docs/EVIDENCE_CHECKLIST.md): MongoDB and app running, seeding output, unit tests, attack and benchmark terminal output, summary tables, generated figures, and the environment file.

- Demo video (optional): **TODO: add link, or remove this line**
- Commit used for the reported results: **TODO: commit hash**
- Date and time of the reported run: **TODO**

All numbers in the report come from the files in `results/` and match the screenshots.

## 11. Results

**TODO:** fill in after running the experiments, using only values from `results/` (for example `stats_security.csv`, `table_benchmark_summary.csv`, `stats_performance.csv`). Link the corresponding figures from `results/figures/`.

| Configuration | Attacks succeeded (of 13) | False positives (of 28) | Mean latency change vs `none` |
|---|---|---|---|
| none | TODO | TODO | – |
| rbac | TODO | TODO | TODO |
| validation | TODO | TODO | TODO |
| combined | TODO | TODO | TODO |

The full analysis and discussion are in the project report: **TODO: link or file name**.

## 12. Reproducibility notes

- Fixed random seeds for data generation (42) and for workload generation (per run index); the configuration order in each performance run is randomised with a seed derived from the run.
- Library versions are pinned in `requirements.txt`; the MongoDB image is `mongo:7.0`.
- Hardware, OS and library versions of every run are recorded automatically in `results/environment*.txt`.
- Absolute latency and throughput depend on the machine; compare configurations **relatively** and do not compare absolute values with other studies.
- On Docker Desktop (Windows/macOS) the memory of the `mongod` process is usually not visible from the host, so only machine-wide CPU and memory may be reported; the report states which figures were available.

## 13. Known limitations

- Synthetic data, one machine, one MongoDB version, one application framework.
- Passwords are stored in plaintext in the *laboratory* data so that operator injection on the password field can be demonstrated; real systems hash credentials.
- The 13 attacks were designed by the authors and are not exhaustive; with so few attacks, statistical tests on security outcomes have low power.
- The strict allow-list validator over-blocks some legitimate input (measured as the false-positive rate).
- The defence configuration is switched per request through a header, solely for experimental control.
- Not evaluated: encryption, auditing, object-document mappers, distributed deployments, machine-learning detection.

## 14. Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| `failed to connect to the docker API ... dockerDesktopLinuxEngine` | Docker Desktop is not running. Start it and wait for "Engine running"; on Windows make sure WSL2 is enabled (`wsl --install`). |
| `ModuleNotFoundError` | The virtual environment is not activated, or dependencies are not installed. Activate it and run `python -m pip install -r requirements.txt`. |
| Dependency installation fails | Python version too new or too old. Use Python 3.11 or 3.12. |
| Seeding cannot connect or fails authentication | Check `docker ps`. If an old container volume exists: `docker compose down -v`, then `docker compose up -d` (this deletes the database data). |
| Experiments cannot reach the app | The server must be running in another terminal on `127.0.0.1:5000`; check `/health`. |
| Port 27017 or 5000 already in use | Stop the other service or change the port mapping. |

## 15. Team

| Name | Student ID | Main contribution |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

Contributions must reflect the actual work done (see the group contribution table in the report).

## 16. References

**TODO:** list the main sources used for the attack classes, the study design and the datasets, in the same IEEE format as the report. Examples to verify before listing: OWASP Web Security Testing Guide, "Testing for NoSQL Injection"; the controlled-experiment design of Ajasa et al. (*Future Internet*, 2025); the MongoDB injection dataset of Rameshwar et al. (*Data in Brief*, 2024).

## 17. License

Released under the MIT License (see `LICENSE`). Cite MongoDB, Flask, PyMongo and any dataset or paper you reuse.
