# Evidence checklist (teacher requirement: screenshots of ACTUAL execution)

Take each screenshot from your own run. File names are suggestions.
Results must match the report exactly. Fabricated/misleading evidence = zero marks.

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
- [ ] (optional) screen recording of the full run, link in README

Also keep: raw CSVs, the exact commit hash used, and the date/time of the run.
