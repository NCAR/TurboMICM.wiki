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
  LU, one cell group per thread) and to the fastest MICM configuration.
- **Cell groups:** "one per thread" means 1,000 cells per group on 10 threads.
  All four entries use 32-cell groups by default.
- **Preliminary rows:** a row marked preliminary has fewer than 3 runs. Its
  configuration's session is still running, and the board will be updated in
  place.
- **Not yet included:** the 1-thread comparison of the fastest configurations
  with the entries.

| Rank | Entrant | Configuration | Cell groups | Median ms (range) | Runs | vs MICM default | vs fastest MICM | Gate | Largest relative difference |
|---:|---|---|---|---:|---:|---:|---:|---|---:|
| 1 | **sol-max** | the agent's C port | 32 cells | 7,160 (7,135–7,166) | 3 | 3.88× | 1.36× | PASS | 1e-13 |
| 2 | **sol-xhigh** | the agent's C port | 32 cells | 8,196 (8,112–8,250) | 3 | 3.39× | 1.19× | PASS | 0 |
| 3 | **sol-high** | the agent's C port | 32 cells | 8,681 (8,610–8,759) | 3 | 3.20× | 1.12× | PASS | 2e-13 |
| 4 | **astra-high** | the agent's C port | 32 cells | 9,265 (9,200–9,299) | 3 | 3.00× | 1.05× | PASS | 0 |
| 5 | MICM | vector8, in-place Doolittle | 32 cells | 9,766 (9,713–9,819) (preliminary) | 2 | 2.84× | 1.00× | PASS | 1e-13 |
| 6 | MICM | vector8, in-place Mozart | 32 cells | 9,776 (9,704–10,135) | 5 | 2.84× | 1.00× | PASS | 0 |
| 7 | MICM | vector8, separate Mozart | 32 cells | 10,929 (10,890–10,968) (preliminary) | 2 | 2.54× | 0.89× | PASS | 0 |
| 8 | MICM | vector8, separate Doolittle | 32 cells | 11,005 (10,990–11,020) (preliminary) | 2 | 2.52× | 0.89× | PASS | 1e-13 |
| 9 | MICM | vector4, in-place Doolittle | 32 cells | 11,211 (11,112–11,309) (preliminary) | 2 | 2.48× | 0.87× | PASS | 1e-13 |
| 10 | MICM | vector4, in-place Mozart | 32 cells | 11,362 (11,272–11,692) | 3 | 2.44× | 0.86× | PASS | 0 |
| 11 | MICM | vector4, separate Mozart | 32 cells | 12,686 (12,558–12,815) (preliminary) | 2 | 2.19× | 0.77× | PASS | 0 |
| 12 | MICM | vector4, separate Doolittle | 32 cells | 12,847 (12,822–12,873) (preliminary) | 2 | 2.16× | 0.76× | PASS | 1e-13 |
| 13 | MICM | vector2, in-place Doolittle | 32 cells | 15,211 (15,060–15,361) (preliminary) | 2 | 1.82× | 0.64× | PASS | 1e-13 |
| 14 | MICM | vector2, in-place Mozart | 32 cells | 15,311 (15,144–15,446) | 3 | 1.81× | 0.64× | PASS | 0 |
| 15 | MICM | vector2, separate Mozart | 32 cells | 16,600 (16,561–16,640) (preliminary) | 2 | 1.67× | 0.59× | PASS | 0 |
| 16 | MICM | vector2, separate Doolittle | 32 cells | 16,950 (16,843–17,056) (preliminary) | 2 | 1.64× | 0.58× | PASS | 1e-13 |
| 17 | MICM | vector8, in-place Doolittle | one per thread | 17,886 (17,758–18,014) (preliminary) | 2 | 1.55× | 0.55× | PASS | 1e-13 |
| 18 | MICM | vector8, in-place Mozart | one per thread | 18,192 (18,010–18,405) | 6 | 1.53× | 0.54× | PASS | 0 |
| 19 | MICM | vector8, separate Doolittle | one per thread | 19,042 (18,995–19,090) (preliminary) | 2 | 1.46× | 0.51× | PASS | 1e-13 |
| 20 | MICM | vector4, in-place Doolittle | one per thread | 19,076 (19,076–19,076) (preliminary) | 2 | 1.45× | 0.51× | PASS | 1e-13 |
| 21 | MICM | vector8, separate Mozart | one per thread | 19,295 (19,123–19,466) (preliminary) | 2 | 1.44× | 0.51× | PASS | 0 |
| 22 | MICM | vector4, in-place Mozart | one per thread | 19,354 (19,133–19,723) | 3 | 1.43× | 0.50× | PASS | 0 |
| 23 | MICM | vector128, in-place Mozart | one per thread | 19,627 (19,431–19,803) | 3 | 1.41× | 0.50× | PASS | 0 |
| 24 | MICM | vector128, in-place Doolittle | one per thread | 19,654 (19,635–19,672) (preliminary) | 2 | 1.41× | 0.50× | PASS | 1e-13 |
| 25 | MICM | vector4, separate Doolittle | one per thread | 20,180 (20,119–20,241) (preliminary) | 2 | 1.38× | 0.48× | PASS | 1e-13 |
| 26 | MICM | vector4, separate Mozart | one per thread | 20,218 (20,125–20,311) (preliminary) | 2 | 1.37× | 0.48× | PASS | 0 |
| 27 | MICM | vector128, separate Doolittle | one per thread | 20,865 (20,795–20,935) (preliminary) | 2 | 1.33× | 0.47× | PASS | 1e-13 |
| 28 | MICM | vector128, separate Mozart | one per thread | 22,052 (22,015–22,090) (preliminary) | 2 | 1.26× | 0.44× | PASS | 0 |
| 29 | MICM | vector2, in-place Doolittle | one per thread | 22,106 (22,098–22,115) (preliminary) | 2 | 1.26× | 0.44× | PASS | 1e-13 |
| 30 | MICM | vector1, in-place Mozart | 32 cells | 22,242 (22,221–22,894) | 3 | 1.25× | 0.44× | PASS | 0 |
| 31 | MICM | vector1, in-place Doolittle | 32 cells | 22,333 (22,224–22,443) (preliminary) | 2 | 1.24× | 0.44× | PASS | 1e-13 |
| 32 | MICM | vector2, in-place Mozart | one per thread | 22,380 (22,327–22,543) | 3 | 1.24× | 0.44× | PASS | 0 |
| 33 | MICM | vector2, separate Mozart | one per thread | 22,816 (22,723–22,908) (preliminary) | 2 | 1.22× | 0.43× | PASS | 0 |
| 34 | MICM | standard, in-place Doolittle | 32 cells | 23,141 (22,759–23,522) (preliminary) | 2 | 1.20× | 0.42× | PASS | 1e-13 |
| 35 | MICM | vector2, separate Doolittle | one per thread | 23,413 (23,294–23,531) (preliminary) | 2 | 1.19× | 0.42× | PASS | 1e-13 |
| 36 | MICM | standard, in-place Mozart | 32 cells | 23,485 (22,585–24,502) | 5 | 1.18× | 0.42× | PASS | 0 |
| 37 | MICM | vector1, separate Doolittle | 32 cells | 24,015 (23,885–24,145) (preliminary) | 2 | 1.16× | 0.41× | PASS | 1e-13 |
| 38 | MICM | vector1, separate Mozart | 32 cells | 24,019 (23,924–24,114) (preliminary) | 2 | 1.16× | 0.41× | PASS | 0 |
| 39 | MICM | standard, separate Doolittle | 32 cells | 24,022 (23,813–24,231) (preliminary) | 2 | 1.16× | 0.41× | PASS | 1e-13 |
| 40 | MICM | standard, separate Mozart | 32 cells | 24,381 (23,960–24,803) (preliminary) | 2 | 1.14× | 0.40× | PASS | 0 |
| 41 | MICM | vector1, in-place Doolittle | one per thread | 27,191 (27,023–27,358) (preliminary) | 2 | 1.02× | 0.36× | PASS | 1e-13 |
| 42 | MICM | vector1, in-place Mozart | one per thread | 27,357 (26,805–27,649) | 3 | 1.01× | 0.36× | PASS | 0 |
| 43 | MICM | standard, in-place Doolittle | one per thread | 27,534 (26,910–28,158) (preliminary) | 2 | 1.01× | 0.35× | PASS | 1e-13 |
| 44 | MICM | standard, in-place Mozart | one per thread | 27,750 (27,013–28,144) | 5 | 1.00× | 0.35× | PASS | 0 |
| 45 | MICM | vector1, separate Mozart | one per thread | 27,849 (27,788–27,910) (preliminary) | 2 | 1.00× | 0.35× | PASS | 0 |
| 46 | MICM | standard, separate Doolittle | one per thread | 28,067 (27,647–28,487) (preliminary) | 2 | 0.99× | 0.35× | PASS | 1e-13 |
| 47 | MICM | vector1, separate Doolittle | one per thread | 28,103 (27,890–28,316) (preliminary) | 2 | 0.99× | 0.35× | PASS | 1e-13 |
| 48 | MICM | standard, separate Mozart | one per thread | 28,717 (28,361–29,072) (preliminary) | 2 | 0.97× | 0.34× | PASS | 0 |
| 49 | MICM | vector128, in-place Mozart | 32 cells | 36,531 (35,340–37,389) | 3 | 0.76× | 0.27× | PASS | 0 |
| 50 | MICM | vector128, in-place Doolittle | 32 cells | 36,788 (36,657–36,919) (preliminary) | 2 | 0.75× | 0.27× | PASS | 1e-13 |
| 51 | MICM | vector128, separate Doolittle | 32 cells | 47,127 (46,862–47,392) (preliminary) | 2 | 0.59× | 0.21× | PASS | 1e-13 |
| 52 | MICM | vector128, separate Mozart | 32 cells | 49,419 (49,204–49,635) (preliminary) | 2 | 0.56× | 0.20× | PASS | 0 |

The configurations are explained on [[MICM configurations|MICM-Configurations]].
The data are in
[`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations),
and the board is generated by
[`admin/leaderboard.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/leaderboard.py).
