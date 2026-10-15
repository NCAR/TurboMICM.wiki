# MICM's CPU configurations

MICM's CPU Rosenbrock solver can be built in 24 configurations. So far, TurboMICM
has compared the entries with one of them: `micm_bench`'s default, standard
ordering with in-place Mozart LU, which is what `reference/micm_ts1_ref.cpp`
builds. This page describes the 24 configurations and MICM's own published
benchmarks, and the SSE's timings of them on the Tier 1 benchmark. TS1 is the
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
configuration so far 2.8 times faster than the default behind the Tier 1
speedups.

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
- **Session 2 (in progress):** the other 18 configurations.
- **Then:** the fastest configurations, timed at 1 thread as well.

### In-place Mozart, 10 threads

Median of 3 rounds, 2026-10-15. The speed is relative to the default: standard
ordering, one group per thread.

| Matrix layout | One group per thread | 32-cell groups |
|---|---:|---:|
| standard (default) | 27,752 ms (1.00×) | 23,485 ms (1.18×) |
| vector1 | 27,357 ms (1.01×) | 22,242 ms (1.25×) |
| vector2 | 22,380 ms (1.24×) | 15,311 ms (1.81×) |
| vector4 | 19,354 ms (1.43×) | 11,362 ms (2.44×) |
| vector8 | 18,158 ms (1.53×) | **9,826 ms (2.82×)** |
| vector128 | 19,627 ms (1.41×) | 36,531 ms (0.76×) |

The entries in the same session (median of 3 rounds, 10 threads):

| Entry | Time | vs MICM's default | vs MICM's fastest in-place Mozart (vector8, 32-cell groups) |
|---|---:|---:|---:|
| sol-max | 7,160 ms | 3.88× | 1.37× |
| sol-xhigh | 8,196 ms | 3.39× | 1.20× |
| sol-high | 8,681 ms | 3.20× | 1.13× |
| astra-high | 9,265 ms | 3.00× | 1.06× |

What this shows:
- **The fastest so far is vector8 with 32-cell groups,** at 2.8 times the
  default's speed.
- **Layout pays most with small groups.** Interleaving 8 cells makes MICM 2.4
  times faster with 32-cell groups, but only 1.5 times faster with one 1,000-cell
  group per thread. Smaller groups' matrices probably stay in cache; that has
  not been measured.
- **vector128 needs large groups.** A 32-cell group is padded to 128 cells, four
  times the work, so vector128 with 32-cell groups is slower than the default.
  MICM's CI puts all 10,000 cells in one state on one thread, and there
  vector128 is the fastest layout.
- **The results do not change.** Every layout, with either grouping, gives final
  states identical to the default's, with the same internal steps as the default
  with the same grouping.
- **The entries' advantage shrinks.** Against MICM's fastest in-place Mozart
  configuration, the entries are 1.06 to 1.37 times faster at 10 threads, not
  3.0 to 3.9 times. The other LU variants and the 1-thread comparison come next.

Three web-research agents ran during rounds 2 and 3, using about 16 % of one core
between them, while the benchmark used 9.6 of the 10 cores. The rotating rounds
spread any effect across all the programs.

The data are in
[`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations),
and the tools are
[`admin/micm_configs.sh`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs.sh)
and [`admin/micm_configs_table.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs_table.py).
The reference itself is left unchanged, because it is one of the agents'
read-only inputs; the configurations are built from a generated copy.
