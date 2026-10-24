# MICM's CPU configurations

MICM's CPU Rosenbrock solver can be built in 24 configurations. The first Tier 1
speedups were measured against one of them: `micm_bench`'s default, standard
ordering with in-place Mozart LU, which is what `reference/micm_ts1_ref.cpp`
builds. This page describes all 24 configurations, MICM's own published
benchmarks of them, and the SSE's timings of all 24 on the Tier 1 benchmark,
against which the entries are ranked on the [[Leaderboard]]. TS1 is the
MOZART-TS1 chemistry mechanism; see
[[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]]. Published results for other
chemistry solvers are in
[[Appendix: chemistry solver performance|Appendix-Chemistry-Solver-Performance]].

## The configurations

A configuration makes three choices, each a template argument of MICM's solver
builder. They form a matrix: six matrix layouts (rows) by four LU variants
(columns).

- **Matrix layout:**
  - With *standard* ordering, each cell's values are stored together (`Matrix`,
    `SparseMatrixStandardOrdering`).
  - With *vector* ordering, cells are interleaved L at a time: the same species
    of L cells sit side by side in memory, so loops over cells can be vectorized
    (`VectorMatrix<L>`, `SparseMatrixVectorOrdering<L>`).
  - `micm_bench` offers L = 1, 2, 4, 8, and 128. A state's cells are padded up to
    a multiple of L.
- **LU storage:**
  - *In-place* factorization overwrites the matrix with its L and U factors, in
    one sparse matrix (`CpuSolverBuilderInPlace`, added to MICM in January
    2025).
  - *Separate* storage keeps A, L, and U as three sparse matrices
    (`CpuSolverBuilder`).
- **LU algorithm:**
  - *Mozart* is the column-by-column factorization from the MOZART chemistry
    preprocessor used for CAM-chem.
  - *Doolittle* is the row-by-row Doolittle factorization.

| Matrix layout | In-place Mozart | In-place Doolittle | Separate Mozart | Separate Doolittle |
|---|---|---|---|---|
| standard | **default** | | | |
| vector1 | | | | |
| vector2 | | | | |
| vector4 | | | | |
| vector8 | | | | |
| vector128 | | | | |

MICM issue [#1067](https://github.com/NCAR/micm/issues/1067) (open since August
2026) proposes keeping only in-place Mozart, recalled as "consistently the
fastest across all solver configurations". It asks for a full comparison on CPU,
CUDA, and Kokkos first, and none has been published.

## MICM's published benchmarks

MICM's continuous integration benchmarks every commit to `main` and publishes the
history as charts; see MICM's [README](https://github.com/NCAR/micm#performance)
and [`docs/performance.md`](https://github.com/NCAR/micm/blob/main/docs/performance.md).
It varies only the matrix layout, always with in-place Mozart LU, so it covers
only the first column of the matrix above. These are its TS1 results at MICM
commit `e15898ce`, the commit TurboMICM uses:

| Matrix layout | [Wall clock](https://ncar.github.io/micm/dev/bench/ts1/timing/), ms | vs standard | [Instructions](https://ncar.github.io/micm/dev/bench/ts1/instructions/), billions | vs standard |
|---|---:|---:|---:|---:|
| standard | 100,049 | 1.00× | 41.78 | 1.00× |
| vector1 | 104,874 | 0.95× | 41.61 | 1.00× |
| vector2 | 93,973 | 1.06× | 29.32 | 1.43× |
| vector4 | 79,474 | 1.26× | 22.29 | 1.87× |
| vector8 | 76,117 | 1.31× | 17.99 | 2.32× |
| vector128 | 44,046 | 2.27× | 14.90 | 2.80× |

- **Wall clock:** 10,000 cells, one warm-up step, then 30 steps of 30 s; best of
  3 runs, on a GitHub `ubuntu-latest` runner.
- **Instructions:** callgrind counts over 2,000 cells and 5 steps. They are
  deterministic.
- **History:** over the 28 commits charted since 2026-08-11:
  - vector128's wall-clock advantage over standard ranged from 1.68× to 2.65×
    (median 2.48×);
  - its instruction-count advantage stayed between 2.79× and 2.87×.

  MICM's documentation warns that wall-clock times on shared runners are noisy.
- **Chapman** (7 reactions, the same setup): vector128 is 2.79× faster than
  standard at `e15898ce`.
- **GPU:** MICM also charts TS1 on an NVIDIA A10 runner, with the same 10,000
  cells and 30 steps. The [CUDA solver](https://ncar.github.io/micm/dev/bench/gpu/timing/)
  takes 7,781 ms with vector128 and 102,717 ms with vector1. The
  [Kokkos solver](https://ncar.github.io/micm/dev/bench/kokkos/timing/) takes
  33,112 ms with vector128. That runner is a different machine from the CPU
  runner, so these times do not compare directly with the table.
- **Earlier work:** a 2023 SIParCS poster by Qina Tan, Jian Sun, John Dennis,
  and Matthew Dawson ([PDF](https://www.cisl.ucar.edu/sites/default/files/2023-10/Qina_Tan_SIParCS_Project_9_Poster.pdf))
  ported one function, `AddForcingTerms()`, to CUDA. On a synthetic mechanism of
  500 reactions and 400 species, one A100 was 2.62× faster than one CPU,
  including data transfer, and 66.3× faster without it.

MICM's benchmark differs from TurboMICM's in ways that can change the ratios:

| | MICM's CI | TurboMICM Tier 1 |
|---|---|---|
| Machine | GitHub `ubuntu-latest` (x86-64) | Apple M5 laptop (ARM) |
| Cells | 10,000, all identical | 10,000, each different (`make_cells_csv.py`, seed 2026) |
| Cell groups | one MICM state for all 10,000 cells | one group per thread, or groups of 32 |
| Threads | 1 | 10 and 1 |
| Steps | warm-up, then 30 timed steps of 30 s | warm-up, then 100 timed steps of 30 s |
| Statistic | best of 3 | median of 5 rotating rounds |

On the run machine, the SSE's measurement below finds MICM's fastest
configuration 2.85 times faster than the default behind the Tier 1 speedups.

## The SSE's measurement

All 24 configurations were built from a generated copy of
`reference/micm_ts1_ref.cpp` and run on the 100-cell example. Every one passes
the gate. The Mozart configurations reproduce MICM's default result exactly, and
the Doolittle ones differ from it by at most 3.6e-14 relative.

They are timed on the Tier 1 benchmark: 10,000 cells (seed 2026), 100 steps of
30 s, clang, 10 threads. Each is timed with one cell group per thread and with
32-cell groups, in rotating rounds, and every run is checked against MICM's
default result.
- **Session 1 (done):** in-place Mozart, the LU variant MICM's developers recall
  as the fastest, in all six layouts, alongside the four finished entries.
- **Session 2 (done):** the other 18 configurations, with the default and
  vector8 in-place Mozart again as baselines. The baselines matched session 1
  within 2 %.
- **Session 3 (done):** after astra-xhigh finished, the default, the default
  with 32-cell groups, and the fastest configuration, with all five entries, at
  10 and 1 threads. On one thread the fastest configuration is 2.86 times faster
  than the default (2.84 at ten threads in the same session), and every entry
  is faster still; see the [[Leaderboard]]. Session 4, after astra-max, repeated it with six entries, within 1.2 %; sessions 5 and 6, after luna-max and luna-xhigh, with seven and eight, within 1.3 and 2.2 %.

### All 24 configurations, 10 threads

Medians of all runs from both sessions: three per configuration, and five or six
for the two baselines. The speed is relative to MICM's default:
standard ordering, in-place Mozart LU, one group per thread. The fastest is in
bold. The entries are ranked against all of these on the
[[Leaderboard|Leaderboard]].

Median ms at 10 threads (speed relative to MICM's default), one cell group per thread:

| Matrix layout | in-place Mozart (default) | in-place Doolittle | separate Mozart | separate Doolittle |
|---|---:|---:|---:|---:|
| standard | 27,751 (1.00×) | 27,880 (1.00×) | 28,361 (0.98×) | 28,487 (0.97×) |
| vector1 | 27,357 (1.01×) | 27,358 (1.01×) | 27,910 (0.99×) | 28,316 (0.98×) |
| vector2 | 22,380 (1.24×) | 22,115 (1.25×) | 22,908 (1.21×) | 23,531 (1.18×) |
| vector4 | 19,354 (1.43×) | 19,076 (1.45×) | 20,311 (1.37×) | 20,241 (1.37×) |
| vector8 | 18,192 (1.53×) | 18,014 (1.54×) | 19,123 (1.45×) | 19,027 (1.46×) |
| vector128 | 19,627 (1.41×) | 19,672 (1.41×) | 22,085 (1.26×) | 20,914 (1.33×) |

Median ms at 10 threads (speed relative to MICM's default), 32-cell groups:

| Matrix layout | in-place Mozart (default) | in-place Doolittle | separate Mozart | separate Doolittle |
|---|---:|---:|---:|---:|
| standard | 23,480 (1.18×) | 22,759 (1.22×) | 24,694 (1.12×) | 24,231 (1.15×) |
| vector1 | 22,242 (1.25×) | 22,443 (1.24×) | 24,114 (1.15×) | 24,145 (1.15×) |
| vector2 | 15,311 (1.81×) | 15,361 (1.81×) | 16,640 (1.67×) | 17,056 (1.63×) |
| vector4 | 11,362 (2.44×) | 11,309 (2.45×) | 12,815 (2.17×) | 12,873 (2.16×) |
| vector8 | **9,752 (2.85×)** | 9,819 (2.83×) | 10,890 (2.55×) | 10,990 (2.53×) |
| vector128 | 36,531 (0.76×) | 36,919 (0.75×) | 49,635 (0.56×) | 47,392 (0.59×) |

What this shows:
- **The fastest is vector8 ordering with 32-cell groups and in-place LU,** at
  2.85 times the default's speed with Mozart and 2.83 with Doolittle.
- **Layout matters most.** With 32-cell groups, going from standard ordering to
  vector8 makes MICM 2.2 to 2.4 times faster, with every LU variant.
- **In-place storage helps a little.** Separate L and U factors cost 2–14 %
  more, and 28–36 % with vector128 and 32-cell groups.
- **The algorithm hardly matters.** Mozart and Doolittle differ by a median of
  0.9 %, and by at most 5.6 %. This supports MICM issue
  [#1067](https://github.com/NCAR/micm/issues/1067)'s view that in-place Mozart
  is the fastest, though in-place Doolittle ties it.
- **Layout pays most with small groups.** With one 1,000-cell group per thread,
  vector8 gains only about 1.5 times. Smaller groups' matrices probably stay in
  cache; that has not been measured.
- **vector128 needs large groups.** A 32-cell group is padded to 128 cells, four
  times the work. MICM's CI puts all 10,000 cells in one state on one thread,
  and there vector128 is the fastest layout.
- **The results barely change.** Every Mozart configuration's final state is
  bit-identical to the default's. Doolittle's differ by about 1e-13 relative.

Web-research agents ran during parts of both sessions, using about 16 % of one
core between them, while the benchmark used 9.6 of the 10 cores. The rotating
rounds spread any effect across all the programs.

The data are in
[`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations),
and the tools are
[`admin/micm_configs.sh`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs.sh)
and [`admin/micm_configs_table.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs_table.py).
The reference itself is left unchanged, because it is one of the agents'
read-only inputs; the configurations are built from a generated copy.
