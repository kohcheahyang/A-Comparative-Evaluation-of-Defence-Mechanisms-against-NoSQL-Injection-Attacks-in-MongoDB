# Literature reading log (honest record of what was actually read)

"Full text" = body of the paper was read. "Abstract/metadata" = only the abstract,
publisher metadata or a search snippet was read; you must read the paper before
citing specific findings. Fill the last column yourself after reading.

| # | Paper (as in the team list) | Depth read here | Used for in the methodology | Your own summary |
|---|---|---|---|---|
| 1 | Evolving cyber security threats (UPCON 2024) | Not read | Weakly related; recommend replacing | |
| 2 | Dual-layered defence vs XSS (IC2E3 2023) | Not read | Only as a general "layered defence" idea; weak | |
| 3 | SQLi detection with ML (J. Cybersecur. Priv.) | Not read | SQL only; detection, overlaps others | |
| 4 | Ajasa, Chizari, Alam, Future Internet 2025 (Docker/SQLi/performance) | **Full text** | Experimental design: control vs treatment, H0/Ha, paired t-test (alpha=0.05), repeated runs (15-20), CPU measured with a monitor, bootstrap; limitation: convenience sampling; future work: memory | |
| 5 | Security mechanisms vs SQLi across DB models (ICIETDW 2024) | Not read | Possible background | |
| 6 | Honey in Depth (IoT deception) | Not read | Unrelated; recommend replacing | |
| 7 | Layered decision forest SQLi (INDIACom 2025) | Not read | "Layered" is an ML term; recommend replacing | |
| 8 | Rameshwar et al., MongoDB injection dataset, Data in Brief 2024 | Abstract/metadata | Labelled malicious/benign MongoDB commands -> `experiments/dataset_eval.py` (you must download and map columns) | |
| 9 | Praveen et al., CONIT 2022 | Abstract/snippet | Detection baseline in related work | |
| 10 | Gupta et al., ABAC in NoSQL, IEEE TETC 2023 | Abstract/metadata | Fine-grained access control beyond native roles; future work | |
| 11 | Shachi et al., survey SQL/NoSQL injection, IJCA 2021 | Not read | Background (publisher quality is weak) | |
| 12 | Maligazhdarova et al., SIST 2025 | Abstract/snippet | ML vs LLM detection, related work | |
| 13 | Mohamed et al., SLR authorization/access control, IJWIS 2024 | Abstract/metadata | Gap: coarse-grained RBAC in document stores | |
| 14 | Matholia & Adedayo, ISDFS 2025 | Abstract + partial text (third-party copy) | Closest to this study: simulated attacks on MongoDB web apps and evaluation of input validation, authentication and query sanitisation. Read the full paper from IEEE Xplore and state precisely how your work differs | |
| 15 | Ben Seghier & Kazar, YCSB benchmark, ICRAMI 2021 | Not read | Benchmarking background only (2021, not security) | |
| 16 | Dwivedi et al., ICISS 2023 (MongoDB threats and mitigations) | Abstract + reference list | Survey background | |
| 17 | Goel & ter Hofstede, IEEE Access 2021 | Not read | Privacy patterns; marginal | |
| 18 | Hu, NIST IR 8504, 2024 | Not read | Authoritative background on NoSQL access control | |
| 19 | Imam et al., NoInjection, ICCIT 2022 | Abstract only | Design-time prevention of unsafe queries; no public code found | |
| 20 | Sicari et al., Computer Networks 2022 | Abstract/metadata | Background on NoSQL security features | |

## Additional sources found while reading (verify before citing)
- OWASP Web Security Testing Guide, "Testing for NoSQL Injection" (v4.2): special characters
  trigger errors; `$where` accepts JavaScript -> attacks C1-C3 and the rationale for scalar-only input.
- Ron, Shulman-Peleg, Bronshtein, "No SQL, No Injection? Examining NoSQL Security"
  (arXiv 1506.04082; also IEEE Security & Privacy 2016): array/operator injection, OR injection,
  JavaScript injection; mitigation by casting parameters to the expected type -> basis of the validator.
  Older than five years: cite as foundational.

## Recommendations for the final 20
Replace #1, #6, #7 (and probably #2, #3, #15, #17) with papers on: NoSQL/MongoDB injection prevention,
least-privilege or privilege-escalation in MongoDB, and security-versus-performance evaluation.
