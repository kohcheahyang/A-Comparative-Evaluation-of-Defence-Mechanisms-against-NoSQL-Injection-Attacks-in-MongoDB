# Evidence checklist (screenshots of ACTUAL execution)

The following evidence consists of screenshots captured from actual system execution. Each screenshot documents the corresponding execution process, test results, attack simulations, benchmark results, and generated figures.

- [ ] 01_mongo_running.png      `docker ps` + MongoDB version
- [ ] 02_seed_output.png        output of `python -m scripts.seed`
- [ ] 03_server_running.png     waitress server started
- [ ] 04_unit_tests.png         `pytest` output
- [ ] 05_attacks_run.png        terminal output of `run_attacks` (all four configs)
- [ ] 06_attack_summary.png     `results/overall_security_summary.csv`
- [ ] 07_benign_fp.png          false-positive results
- [ ] 08_benchmark_run.png      terminal output of `run_benchmark`
- [ ] 09_benchmark_summary.png  `results/table_benchmark_summary.csv`
- [ ] 10_figures.png            the generated figures
- [ ] 11_environment.png        `results/environment.txt` (+ CPU/RAM of your machine)

Also keep: raw CSVs, the exact commit hash used, and the date/time of the run.
