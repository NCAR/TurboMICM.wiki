# Leaderboard

Every program timed so far on the Tier 1 benchmark, fastest first. That means
the agents' C ports, and MICM in each of its 24 CPU solver configurations with
two cell groupings.

**This is not the official ranking.** The official Tier 1 ranking will time each
entry on an undisclosed input and add a blind code review; see
[[Tier 1 Design|Tier-1-Design]]. This board compares the entries with every
configuration of MICM on the same benchmark.

- **Benchmark:**
  - TS1, 10,000 cells (seed 2026), 100 steps of 30 s, after one warm-up step;
  - 10 threads on the run machine (Apple M5, 4 Super and 6 Efficiency cores);
  - builds with clang and `-O3 -DNDEBUG`.
- **Time:** the median `elapsed_ms` of every run in two interleaved sessions on
  2026-10-15. The four entries and MICM's in-place Mozart configurations were
  timed in the first session, and the other 18 configurations in the second.
  The default and vector8 in-place Mozart configurations were timed in both,
  and agree within 2 %.
- **Correctness:** every run's final state was checked against MICM's default
  result to 1e-10 relative, and every run passed. The last column is the
  largest relative difference found.
- **Speedups:** relative to MICM's default (standard ordering, in-place Mozart
  LU, one cell group per thread), in bold blue, and to the fastest MICM
  configuration.
- **Cell groups:** "one per thread" means 1,000 cells per group on 10 threads.
  All four entries use 32-cell groups by default.
- **Preliminary rows:** a row marked preliminary has fewer than 3 runs. Its
  configuration's session is still running, and the board will be updated in
  place.
- **Not yet included:** the 1-thread comparison of the fastest configurations
  with the entries.

| Rank | Entrant | Configuration | Cell groups | Median ms (range) | Runs | vs MICM default | vs fastest MICM | Gate | Largest relative difference |
|---:|---|---|---|---:|---:|---:|---:|---|---:|
| 1 | **GPT-6.1-Sol Max** | the agent's C port (`sol-max`) | 32 cells | 7,160 (7,135–7,166) | 3 | $\color{blue}{\mathbf{3.88\times}}$ | 1.36× | PASS | 1e-13 |
| 2 | **GPT-6.1-Sol Extra High** | the agent's C port (`sol-xhigh`) | 32 cells | 8,196 (8,112–8,250) | 3 | $\color{blue}{\mathbf{3.39\times}}$ | 1.19× | PASS | 0 |
| 3 | **GPT-6.1-Sol High** | the agent's C port (`sol-high`) | 32 cells | 8,681 (8,610–8,759) | 3 | $\color{blue}{\mathbf{3.20\times}}$ | 1.12× | PASS | 2e-13 |
| 4 | **GPT-6-Astra High** | the agent's C port (`astra-high`) | 32 cells | 9,265 (9,200–9,299) | 3 | $\color{blue}{\mathbf{3.00\times}}$ | 1.05× | PASS | 0 |
| 5 | MICM | vector8, in-place Mozart | 32 cells | 9,752 (9,701–10,135) | 6 | $\color{blue}{\mathbf{2.85\times}}$ | 1.00× | PASS | 0 |
| 6 | MICM | vector8, in-place Doolittle | 32 cells | 9,819 (9,713–9,999) | 3 | $\color{blue}{\mathbf{2.83\times}}$ | 0.99× | PASS | 1e-13 |
| 7 | MICM | vector8, separate Mozart | 32 cells | 10,890 (10,823–10,968) | 3 | $\color{blue}{\mathbf{2.55\times}}$ | 0.90× | PASS | 0 |
| 8 | MICM | vector8, separate Doolittle | 32 cells | 10,990 (10,844–11,020) | 3 | $\color{blue}{\mathbf{2.53\times}}$ | 0.89× | PASS | 1e-13 |
| 9 | MICM | vector4, in-place Doolittle | 32 cells | 11,211 (11,112–11,309) (preliminary) | 2 | $\color{blue}{\mathbf{2.48\times}}$ | 0.87× | PASS | 1e-13 |
| 10 | MICM | vector4, in-place Mozart | 32 cells | 11,362 (11,272–11,692) | 3 | $\color{blue}{\mathbf{2.44\times}}$ | 0.86× | PASS | 0 |
| 11 | MICM | vector4, separate Mozart | 32 cells | 12,686 (12,558–12,815) (preliminary) | 2 | $\color{blue}{\mathbf{2.19\times}}$ | 0.77× | PASS | 0 |
| 12 | MICM | vector4, separate Doolittle | 32 cells | 12,847 (12,822–12,873) (preliminary) | 2 | $\color{blue}{\mathbf{2.16\times}}$ | 0.76× | PASS | 1e-13 |
| 13 | MICM | vector2, in-place Doolittle | 32 cells | 15,211 (15,060–15,361) (preliminary) | 2 | $\color{blue}{\mathbf{1.82\times}}$ | 0.64× | PASS | 1e-13 |
| 14 | MICM | vector2, in-place Mozart | 32 cells | 15,311 (15,144–15,446) | 3 | $\color{blue}{\mathbf{1.81\times}}$ | 0.64× | PASS | 0 |
| 15 | MICM | vector2, separate Mozart | 32 cells | 16,600 (16,561–16,640) (preliminary) | 2 | $\color{blue}{\mathbf{1.67\times}}$ | 0.59× | PASS | 0 |
| 16 | MICM | vector2, separate Doolittle | 32 cells | 16,950 (16,843–17,056) (preliminary) | 2 | $\color{blue}{\mathbf{1.64\times}}$ | 0.58× | PASS | 1e-13 |
| 17 | MICM | vector8, in-place Doolittle | one per thread | 18,014 (17,758–18,558) | 3 | $\color{blue}{\mathbf{1.54\times}}$ | 0.54× | PASS | 1e-13 |
| 18 | MICM | vector8, in-place Mozart | one per thread | 18,192 (18,010–18,405) | 6 | $\color{blue}{\mathbf{1.53\times}}$ | 0.54× | PASS | 0 |
| 19 | MICM | vector8, separate Doolittle | one per thread | 19,027 (18,995–19,090) | 3 | $\color{blue}{\mathbf{1.46\times}}$ | 0.51× | PASS | 1e-13 |
| 20 | MICM | vector4, in-place Doolittle | one per thread | 19,076 (19,076–19,076) (preliminary) | 2 | $\color{blue}{\mathbf{1.45\times}}$ | 0.51× | PASS | 1e-13 |
| 21 | MICM | vector8, separate Mozart | one per thread | 19,123 (19,067–19,466) | 3 | $\color{blue}{\mathbf{1.45\times}}$ | 0.51× | PASS | 0 |
| 22 | MICM | vector4, in-place Mozart | one per thread | 19,354 (19,133–19,723) | 3 | $\color{blue}{\mathbf{1.43\times}}$ | 0.50× | PASS | 0 |
| 23 | MICM | vector128, in-place Mozart | one per thread | 19,627 (19,431–19,803) | 3 | $\color{blue}{\mathbf{1.41\times}}$ | 0.50× | PASS | 0 |
| 24 | MICM | vector128, in-place Doolittle | one per thread | 19,672 (19,635–20,508) | 3 | $\color{blue}{\mathbf{1.41\times}}$ | 0.50× | PASS | 1e-13 |
| 25 | MICM | vector4, separate Doolittle | one per thread | 20,180 (20,119–20,241) (preliminary) | 2 | $\color{blue}{\mathbf{1.38\times}}$ | 0.48× | PASS | 1e-13 |
| 26 | MICM | vector4, separate Mozart | one per thread | 20,218 (20,125–20,311) (preliminary) | 2 | $\color{blue}{\mathbf{1.37\times}}$ | 0.48× | PASS | 0 |
| 27 | MICM | vector128, separate Doolittle | one per thread | 20,914 (20,795–20,935) | 3 | $\color{blue}{\mathbf{1.33\times}}$ | 0.47× | PASS | 1e-13 |
| 28 | MICM | vector128, separate Mozart | one per thread | 22,085 (22,015–22,090) | 3 | $\color{blue}{\mathbf{1.26\times}}$ | 0.44× | PASS | 0 |
| 29 | MICM | vector2, in-place Doolittle | one per thread | 22,106 (22,098–22,115) (preliminary) | 2 | $\color{blue}{\mathbf{1.26\times}}$ | 0.44× | PASS | 1e-13 |
| 30 | MICM | vector1, in-place Mozart | 32 cells | 22,242 (22,221–22,894) | 3 | $\color{blue}{\mathbf{1.25\times}}$ | 0.44× | PASS | 0 |
| 31 | MICM | vector1, in-place Doolittle | 32 cells | 22,333 (22,224–22,443) (preliminary) | 2 | $\color{blue}{\mathbf{1.24\times}}$ | 0.44× | PASS | 1e-13 |
| 32 | MICM | vector2, in-place Mozart | one per thread | 22,380 (22,327–22,543) | 3 | $\color{blue}{\mathbf{1.24\times}}$ | 0.44× | PASS | 0 |
| 33 | MICM | vector2, separate Mozart | one per thread | 22,816 (22,723–22,908) (preliminary) | 2 | $\color{blue}{\mathbf{1.22\times}}$ | 0.43× | PASS | 0 |
| 34 | MICM | standard, in-place Doolittle | 32 cells | 23,141 (22,759–23,522) (preliminary) | 2 | $\color{blue}{\mathbf{1.20\times}}$ | 0.42× | PASS | 1e-13 |
| 35 | MICM | vector2, separate Doolittle | one per thread | 23,413 (23,294–23,531) (preliminary) | 2 | $\color{blue}{\mathbf{1.19\times}}$ | 0.42× | PASS | 1e-13 |
| 36 | MICM | standard, in-place Mozart | 32 cells | 23,480 (22,585–24,502) | 6 | $\color{blue}{\mathbf{1.18\times}}$ | 0.42× | PASS | 0 |
| 37 | MICM | vector1, separate Doolittle | 32 cells | 24,015 (23,885–24,145) (preliminary) | 2 | $\color{blue}{\mathbf{1.16\times}}$ | 0.41× | PASS | 1e-13 |
| 38 | MICM | vector1, separate Mozart | 32 cells | 24,019 (23,924–24,114) (preliminary) | 2 | $\color{blue}{\mathbf{1.16\times}}$ | 0.41× | PASS | 0 |
| 39 | MICM | standard, separate Doolittle | 32 cells | 24,022 (23,813–24,231) (preliminary) | 2 | $\color{blue}{\mathbf{1.16\times}}$ | 0.41× | PASS | 1e-13 |
| 40 | MICM | standard, separate Mozart | 32 cells | 24,381 (23,960–24,803) (preliminary) | 2 | $\color{blue}{\mathbf{1.14\times}}$ | 0.40× | PASS | 0 |
| 41 | MICM | vector1, in-place Doolittle | one per thread | 27,191 (27,023–27,358) (preliminary) | 2 | $\color{blue}{\mathbf{1.02\times}}$ | 0.36× | PASS | 1e-13 |
| 42 | MICM | vector1, in-place Mozart | one per thread | 27,357 (26,805–27,649) | 3 | $\color{blue}{\mathbf{1.01\times}}$ | 0.36× | PASS | 0 |
| 43 | MICM | standard, in-place Doolittle | one per thread | 27,534 (26,910–28,158) (preliminary) | 2 | $\color{blue}{\mathbf{1.01\times}}$ | 0.35× | PASS | 1e-13 |
| 44 | MICM | standard, in-place Mozart | one per thread | 27,751 (27,013–28,304) | 6 | $\color{blue}{\mathbf{1.00\times}}$ | 0.35× | PASS | 0 |
| 45 | MICM | vector1, separate Mozart | one per thread | 27,849 (27,788–27,910) (preliminary) | 2 | $\color{blue}{\mathbf{1.00\times}}$ | 0.35× | PASS | 0 |
| 46 | MICM | standard, separate Doolittle | one per thread | 28,067 (27,647–28,487) (preliminary) | 2 | $\color{blue}{\mathbf{0.99\times}}$ | 0.35× | PASS | 1e-13 |
| 47 | MICM | vector1, separate Doolittle | one per thread | 28,103 (27,890–28,316) (preliminary) | 2 | $\color{blue}{\mathbf{0.99\times}}$ | 0.35× | PASS | 1e-13 |
| 48 | MICM | standard, separate Mozart | one per thread | 28,717 (28,361–29,072) (preliminary) | 2 | $\color{blue}{\mathbf{0.97\times}}$ | 0.34× | PASS | 0 |
| 49 | MICM | vector128, in-place Mozart | 32 cells | 36,531 (35,340–37,389) | 3 | $\color{blue}{\mathbf{0.76\times}}$ | 0.27× | PASS | 0 |
| 50 | MICM | vector128, in-place Doolittle | 32 cells | 36,919 (36,657–38,242) | 3 | $\color{blue}{\mathbf{0.75\times}}$ | 0.26× | PASS | 1e-13 |
| 51 | MICM | vector128, separate Doolittle | 32 cells | 47,392 (46,862–47,914) | 3 | $\color{blue}{\mathbf{0.59\times}}$ | 0.21× | PASS | 1e-13 |
| 52 | MICM | vector128, separate Mozart | 32 cells | 49,635 (49,204–50,984) | 3 | $\color{blue}{\mathbf{0.56\times}}$ | 0.20× | PASS | 0 |

The configurations are explained on [[MICM configurations|MICM-Configurations]].
The data are in
[`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations),
and the board is generated by
[`admin/leaderboard.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/leaderboard.py).
