# Methodology specification (basis for Section III of the report)

## 1. Design and rationale
Quantitative, experimental, comparative; a controlled between-configuration design in which only the
defence configuration changes. The structure (control vs treatment, stated hypotheses, repeated runs,
paired significance testing at alpha = 0.05, CPU monitoring, bootstrap) follows the controlled
experimental approach of Ajasa et al. (Future Internet 2025), adapted from SQL/Docker to
NoSQL/MongoDB. Attack categories follow OWASP WSTG and Ron et al. (operator, array/type and
server-side JavaScript injection); the closest prior experiment on MongoDB web apps is Matholia and
Adedayo (ISDFS 2025). Read these papers fully and state precisely how this study differs.

## 2. Hypotheses
- **H1 (security):** the combined configuration has a lower attack success rate than the baseline.
- **H2 (usability):** the combined configuration's false-positive rate is not zero (strict validation
  over-blocks); it is measured, not assumed.
- **H3 (performance):** H0: mean latency (and throughput) of each defended configuration equals the
  baseline; H1: they differ (two-sided, alpha = 0.05), per dataset size and concurrency level.

## 3. Variables
| Type | Variable |
|---|---|
| Independent | defence configuration (none, rbac, validation, combined); dataset size; client concurrency |
| Dependent | attack success rate (per category), false-positive rate, mean latency, p95 latency, throughput, CPU %, memory (RSS) |
| Controlled | application code, data (fixed seed), MongoDB version, hardware, traffic mix, request count |

## 4. Threats to validity and controls
| Threat | Control |
|---|---|
| Order / warm-up / thermal drift | warm-up per configuration; configuration order randomised (seeded) in every run |
| Different traffic per configuration | identical seeded traffic per run index; runs are paired across configurations |
| Too few observations | >= 10 independent runs per cell; report mean, SD, 95% bootstrap CI |
| Cherry-picked payloads | payload classes taken from OWASP/Ron et al.; additional evaluation on a public labelled dataset |
| Over-fitting the validator to our attacks | benign set includes awkward legitimate inputs; dataset evaluation reports false positives |
| Resource measurement | psutil sampling of machine CPU and, when visible, mongod/app RSS; state when not visible |
| Reproducibility | fixed seeds, pinned library versions, environment files, raw CSVs, README commands |
| Ethics / safety | local, loopback-only, synthetic data; no real systems targeted |

## 5. Procedure
1. `docker compose up -d`; `python -m scripts.seed`; start the server; run unit tests.
2. Security: `python -m experiments.run_attacks --repeats 3` (13 attacks x 4 configs, benign set).
3. Optional dataset evaluation: `python -m experiments.dataset_eval ...` (public dataset).
4. Performance: `python -m experiments.run_benchmark --runs 10 ...` (randomised order, CPU/memory sampled).
5. Analysis: `python -m experiments.stats` then `python -m experiments.make_plots`.
6. Evidence: screenshots of every step; raw CSV and environment files committed.

## 6. Analysis plan
- Security: exact counts k/n with Wilson 95% intervals; exact McNemar test against the baseline
  (low power with ~13 attacks; report it as descriptive, not as proof).
- Performance: paired t-test, Wilcoxon signed-rank test, Cohen's d_z, 95% bootstrap CI of the mean
  difference and percentage change versus baseline. Report effect sizes, not only p-values.
- Do not compare absolute numbers with other studies on different hardware.

## 7. Known limitations (state them)
Single machine; synthetic data; plaintext lab passwords; configuration switched by request header;
strict allow-list over-blocks; attack set is finite; memory/CPU of mongod not visible on some Docker
setups; no claim of novelty beyond the evaluated combination.
