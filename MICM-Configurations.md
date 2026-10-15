# MICM's CPU configurations

MICM's CPU Rosenbrock solver can be built in 24 configurations. So far, TurboMICM
has compared the entries with one of them: `micm_bench`'s default, standard
ordering with in-place Mozart LU, which is what `reference/micm_ts1_ref.cpp`
builds. This page describes the 24 configurations and MICM's own published
benchmarks. The SSE's timings of all 24 on the Tier 1 benchmark will be added
here as matrix tables. TS1 is the MOZART-TS1 chemistry mechanism; see
[[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]].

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

If MICM's ratios hold on the run machine, MICM's fastest CPU configuration is
about twice as fast as the default behind the Tier 1 speedups. The SSE's
measurement will settle that for the Tier 1 benchmark.

## The SSE's measurement

All 24 configurations will be built from `reference/micm_ts1_ref.cpp` and timed
on the Tier 1 benchmark: 10,000 cells, 100 steps of 30 s, with one group per
thread and with 32-cell groups.
- **When:** in one interleaved session with the entries, once astra-high
  finishes and the machine is idle.
- **Correctness:** every run is checked against MICM's default result.
- **Tools:**
  [`admin/micm_configs.sh`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs.sh)
  builds and times the configurations, and
  [`admin/micm_configs_table.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs_table.py)
  writes the matrix tables. The reference itself is left unchanged, because it
  is one of the agents' read-only inputs; the configurations are built from a
  generated copy.

The results will appear here in three matrix tables:
- one for each grouping, giving each configuration's median time and its speed
  relative to the default;
- one giving each configuration's largest difference from MICM's default
  result.
