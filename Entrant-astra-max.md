# astra-max

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6-Astra at max effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

astra-max is a C11 library (`include/chem.h`, `include/chem_array.h`) with MICM's five Rosenbrock parameter sets, backward Euler, algebraic constraints, and MICM's matrix utilities; a mechanism enters as calls to its builder API, which `tools/configure.py` writes from a YAML or JSON configuration (`tools/configure.py:184-217`), and `tools/translate_ts1.py` made the committed `configs/ts1.json` from MICM's `ts1_mechanism.hpp`. Its choices for speed are in layout and precomputation, with no code generated for TS1's arithmetic: each 32-cell group is one solver state whose arrays are species-major with the group's cells innermost under `omp simd`, the forcing and Jacobian loop over the 547 reactions and 938 derivative entries fixed at finalization, and the in-place Mozart LU replays a precomputed operation list and keeps the pivot reciprocals for the stage solves (`src/state.c:150-216`; `src/sparse.c:130-218`). Its benchmark hands the 313 groups to the threads dynamically, one at a time, which no other entry does (`tools/ts1_bench.c:137,162`). On the verified numbers it is fourth of the twelve entries timed at ten threads and fifth on one: on ten threads 3.23× faster than MICM's default and 1.14× faster than MICM's fastest configuration. Its tests are Python through ctypes plus two C programs and report all 680 cases as PASS with none N/A; no test runs TS1, whose gate the agent checked by hand.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6-astra` at max |
| **Harness** | Codex CLI 0.163.0, interactive session launched by the SSE |
| **Session** | 2026-10-16, 01:04–02:46 MDT: 1 h 41 min, 7 commits |
| **Tokens** | 1,022,510: 831,287 uncached input and 191,223 output, 31,930 of it reasoning |
| **Final commit** | [`0dc7f67`](https://github.com/NCAR/TurboMICM/tree/runs/astra/max) on `runs/astra/max` |
| **Tests, clang and gcc-15** | 680 pass, 0 fail, 0 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 2.96e-13 |
| **TS1, 10 threads** | 8,433 ms (median of 5, session of 2026-11-17): 3.23× MICM's default, 1.14× MICM's fastest configuration; 4th of the twelve entries timed |
| **TS1, 1 thread** | 45,514 ms: 3.22× MICM's default, 1.12× its fastest; 5th of twelve |
| **Speedup, 1 to 10 threads** | 5.40× |
| **C library and benchmark** | 2,777 lines: 2,570 in 15 library files and 207 in `tools/ts1_bench.c` |
| **Tests** | 3,666 lines of Python and 386 of C |
| **Python tooling** | 343 lines |
| **Generated for TS1** | `build/generated/ts1.c`, 1,543 lines of builder calls (built, not tracked) |
| **Cell groups and threads** | 32-cell groups by default (`Makefile:5`), one OpenMP loop over groups, handed out `dynamic,1` (`tools/ts1_bench.c:137,162`) |
| **Data layout** | species-major within a group, cells contiguous: `y[s·G + c]` (`DESIGN.md:32-33`; `src/state.c:96`) |
| **Forcing and Jacobian** | generic loops over the reactions and 938 precomputed derivative entries (`src/state.c:150-216`; `src/model.c:234-255`) |
| **Sparse LU** | in place, Mozart, replayed from an operation list, pivot reciprocals kept for the solves (`src/sparse.c:65-81,130-149,208-211`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("test/tutorial/configs")]:::ref
    fix[("captured tutorial output,<br/>wall-loss CSVs")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    tr["tools/translate_ts1.py"]:::agent --> js[("configs/ts1.json")]:::agent
    js --> gen["tools/configure.py<br/>read_config, generate"]:::agent
    ex[("configs/examples")]:::agent --> gen
    gen --> gc[("build/generated/ts1.c<br/>ch_build_ts1, ch_init_ts1")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    model["src/model.c<br/>ch_model_finalize"]:::agent --> sparse["src/sparse.c<br/>Markowitz, fill, op list"]:::agent
    model --> state["src/state.c<br/>rates, forcing, Jacobian"]:::agent
    state --> solve["src/rosenbrock.c<br/>ch_solve"]:::agent
    sparse --> solve
  end
  hpp --> tr
  cfg -->|"copied"| ex
  gc --> model
  solve --> bench["tools/ts1_bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["make test-cpu: tests/run_cases.py<br/>by ctypes, and 2 C programs"]:::check
  fix --> tests
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as builder calls: for TS1, `make` runs `tools/configure.py` on `configs/ts1.json` to write `build/generated/ts1.c` (`Makefile:62-63`), whose `ch_build_ts1` makes 210 `ch_model_add_species`, 222 `ch_model_set_species_property`, 168 `ch_model_add_parameter` and 547 `ch_model_add_reaction` calls and then `ch_model_finalize(m,1,1)` (`build/generated/ts1.c:3-1157`), the same calls a mechanism built by hand in C makes.

| Part | Files | What it does |
|---|---|---|
| Configuration | `configs/ts1.json`, `configs/examples/` | TS1 as 210 `CHEM_SPEC` records, one `MECHANISM` of 547 reactions in `mol m-3` rate units, and an `initial state` block (`tools/translate_ts1.py:62-67`); MICM's three tutorial configurations, for the tests (`Makefile:76-81`) |
| TS1 translation | `tools/translate_ts1.py` | regular expressions over the header's species and `processes.push_back` blocks of four rate classes, no C++ compiled; asserts 210 species and 547 reactions (`tools/translate_ts1.py:18-55`) and reads the initial conditions, concentrations and parameters (`:56-64`) |
| Configuration reader and generator | `tools/configure.py` | `read_config` follows `camp-files`, reads JSON or YAML, expands branched and surface reactions, and converts `molecule cm-3` rate units (`tools/configure.py:69-177`); `generate` writes `ch_build_<name>` and `ch_init_<name>` (`:184-217`) |
| Generated code | `build/generated/ts1.c` | the TS1 constructor (`build/generated/ts1.c:3-1157`) and `ch_init_ts1`, which sets 209 concentrations, 168 parameters, temperature and pressure (`:1158-1543`) |
| Mechanism or model | `src/model.c`, `src/internal.h` | builder calls copy species, parameters and reactions (`src/model.c:60-134`); `ch_model_finalize` numbers the 209 evolving species, leaving out the third body `M`, builds the pattern, reorders, rebuilds the pattern, and creates the sparse plan and the derivative list (`:136-260`); `struct ch_model` (`src/internal.h:51-63`) |
| Solver state | `src/state.c`, `src/internal.h` | `ch_state_create` allocates one group's arrays and copies the tolerances and parameter defaults (`src/state.c:4-27`); `struct ch_state` (`src/internal.h:64-74`) |
| Rate constants | `src/rates.c`, `src/state.c` | `ch_rate_calculate` for 11 rate types (`src/rates.c:40-84`); `ch_update_rates` fills `rates[r·G + c]`, cells outer and reactions inner, times the third-body value (`src/state.c:129-148`) |
| Forcing and Jacobian | `src/state.c` | `ch_force` (`src/state.c:150-181`), `ch_jacobian` for the negative Jacobian (`:182-216`), `ch_alpha_minus_jacobian` (`:84-90`) |
| Sparse LU and solves | `src/sparse.c` | `ch_markowitz` (`src/sparse.c:7-32`), `ch_sparse_create` (`:34-86`), `ch_lu_factor_work` with Mozart and Doolittle branches (`:130-183`), `ch_lu_solve_work` (`:189-218`) |
| Rosenbrock step and step control | `src/rosenbrock.c`, `src/parameters.c`, `src/constraints.c` | `ch_solve` (`src/rosenbrock.c:34-119`), `ch_normalized_error` (`:10-23`), `ch_default_controller` (`:24-27`); the five parameter sets (`src/parameters.c:7-181`); the clamp, `ch_post_solve` (`src/constraints.c:212-219`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/constraints.c`, `src/parallel.c`, `src/array.c`, `src/species.c`, `src/inspect.c` | backward Euler (`src/backward_euler.c:18-69`); linear, equilibrium and external constraints with Newton initialization (`src/constraints.c:6-211`); `ch_solve_many` (`src/parallel.c:6-22`); dense and sparse arrays and views for MICM's matrix cases (`src/array.c`); species and phase metadata (`src/species.c`); inspection and finite-difference checks (`src/inspect.c`); none is on the TS1 path |
| Benchmark driver | `tools/ts1_bench.c` | arguments, CSV input, groups, warm-up, timed loop, output (`tools/ts1_bench.c:61-207`) |
| Tests and case runner | `tests/run_cases.py`, `tests/harness.py`, 20 `tests/cases_*.py`, `tests/ffi.py`, `tests/native_cases.c`, `tools/tutorials.c` | runner (`tests/run_cases.py:18-36`), registry (`tests/harness.py:4-26`), ctypes bindings to `lib/libchem.so` (`tests/ffi.py:7-50`), native OpenMP and extension checks (`tests/native_cases.c:33-110`), the eight tutorial ports and a configuration parity check (`tools/tutorials.c:130-276`) |

## Data layout

```mermaid
flowchart LR
  csv[("cells CSV<br/>one row per cell")]:::ref
  subgraph grp["One ch_state: G cells, 32 by default"]
    direction TB
    y[("y, new_y: y[s·G + c]<br/>209 × G each")]:::agent
    stg[("stages[(j·209 + s)·G + c]<br/>6 × 209 × G, 3 used by TS1")]:::agent
    frc[("forcing, error: [s·G + c]<br/>209 × G each")]:::agent
    rat[("rates[r·G + c]<br/>547 × G, set before the timer")]:::agent
    jac[("jacobian[e·G + c]<br/>2,381 × G, factored in place")]:::agent
    inv[("inverse_diagonal[s·G + c]<br/>209 × G pivot reciprocals")]:::agent
    scr[("scratch[c]<br/>G: one reaction's rate")]:::agent
  end
  csv -->|"written into species rows"| y
  y -->|"read back cell by cell"| out[("ts1_final.csv")]:::result
  inner["innermost loop: the G cells, under<br/>omp simd with restrict row pointers,<br/>in forcing, Jacobian, LU, solves<br/>axpy: one simd loop over 209 × G<br/>error norm, clamp: plain loops"]:::check
  grp -.-> inner
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

- **Index form.** Within a group every array is species-, reaction- or entry-major with the cell last: the state is `y[s·G + c]` (`DESIGN.md:32-33`; `src/state.c:96`), the rate constants `rates[r·G + c]` (`src/state.c:144`), the Jacobian `jacobian[e·G + c]` over the 2,381 entries of the filled pattern (`src/state.c:18`; `src/sparse.c:135`), and the stages lie one after another, `stages + j·209·G` (`src/rosenbrock.c:69`). For a 32-cell group the Jacobian alone is 2,381 × 32 doubles, 595 KiB.
- **Padding and alignment.** None: every array comes from `calloc` through `ch_allocate` (`src/model.c:5-8`; `src/state.c:11-18`), no alignment attribute appears in `src/` or the benchmark, and the last group is shorter, 16 cells for 10,000 (`tools/ts1_bench.c:131-144`; `DESIGN.md:33-35`).
- **Group size.** A run-time argument of `ch_state_create` (`src/state.c:4`). The benchmark's default of 32 is the Makefile's `GROUP_SIZE`, compiled in as `CH_DEFAULT_GROUP_SIZE` and overridden by `CH_GROUP_SIZE` or `--group-size` (`Makefile:5,28`; `tools/ts1_bench.c:12-14,114-122`).
- **Copies.** CSV values are written straight into each group's species rows (`tools/ts1_bench.c:94-98`) and read back cell by cell into `ts1_final.csv` (`:183-193`); nothing is transposed during the solve. Within a step the solver copies the forcing into the first stage, `y` into `new_y`, and a stage into the next when the next reuses its function value (`src/rosenbrock.c:71-78,88`); an accepted step swaps the `y` and `new_y` pointers (`:100`).
- **Conditions and parameters.** Temperature, pressure and air density are one struct per cell (`include/chem.h:25`; `src/state.c:14`), and the 168 custom parameters are `custom[p·G + c]` (`src/state.c:12,25`); of the solver's functions only `ch_update_rates` reads them, before the timer (`src/state.c:137-145`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant B as ts1_bench.c main
  participant T as OpenMP threads
  participant S as ch_solve
  participant K as state.c and sparse.c
  B->>B: ch_build_ts1, ch_model_finalize
  B->>B: ch_state_create and ch_init_ts1 per group
  B->>B: CSV rows into the 313 groups
  B->>T: parallel for over the groups, dynamic,1
  T->>K: ch_update_rates, once per group
  T->>S: one warm-up ch_solve of 30 s
  rect rgb(255, 248, 197)
    Note over B,K: timed: omp_get_wtime around this loop
    B->>T: parallel for over 313 groups, dynamic,1
    loop each group, on one thread: 100 calls
      T->>S: ch_solve(group, 30 s)
      loop internal steps until 30 s
        S->>K: ch_force and ch_jacobian at y
        loop attempts until one is accepted
          S->>K: alpha shift, ch_lu_factor_work
          S->>K: 3 stages: 1 more ch_force, 3 solves
          S->>S: new y, error norm, controller
          alt error below 1
            S->>S: accept: swap y and new_y, next h
          else rejected
            S->>K: smaller h, ch_jacobian again
          end
        end
      end
      S->>S: ch_post_solve: negatives set to 0
      S-->>T: statistics added to the group
    end
  end
  B->>B: sum statistics, print elapsed_ms
  B->>B: write ts1_final.csv
```

- **Before the timer:** building and finalizing the model (`tools/ts1_bench.c:138`), one `ch_state` per group with TS1's initial values and then the CSV rows (`:142-152`), and a parallel loop in which each group computes its rate constants and takes one untimed 30 s warm-up step (`:154-159`).
- **Inside the timer:** one `omp parallel for schedule(runtime)` over the groups between two `omp_get_wtime` calls (`tools/ts1_bench.c:161-171`). Without `OMP_SCHEDULE` the schedule is `dynamic,1` (`:137`), so a thread that finishes takes the next group and runs all 100 of its steps (`:164-169`). `ch_solve` has no parallel region (`src/rosenbrock.c:34-119`).
- **Each solver call** integrates one group over 30 s, starting from `h = 1e-6·dt` (`src/rosenbrock.c:40-43`): per internal step one forcing and one Jacobian at `y` (`:57-60`), then per attempt the diagonal shift, one factorization, three stages with one more forcing and three solves (`:62-87`), and the error norm and controller (`:88-94`). A rejection shrinks `h` and recomputes the Jacobian, which the in-place factorization overwrote (`:104-112`). Every call ends by setting negative values to zero (`:117`; `src/constraints.c:212-219`).
- **After the timer:** summing the statistics, writing `ts1_final.csv` and printing `elapsed_ms` (`tools/ts1_bench.c:172-197`).
- **Against MICM's driver:** the same region is timed. MICM's driver builds its states, calls `UpdateStateParameters` and takes one warm-up step per group before a barrier, then times every group's steps between two barriers (`reference/micm_ts1_ref.cpp:357-384,411-414`). It gives each thread a contiguous block of groups (`reference/micm_ts1_ref.cpp:338-345`), where astra-max hands groups out one at a time. With its 32-cell groups astra-max takes the 281,700 internal steps that MICM takes with 32-cell groups ([[Tier 1 Results|Tier-1-Results]]).

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the model is finalized"]
    direction TB
    pat[("pattern from the 547 reactions<br/>1,944 entries, 1,950 with the diagonal")]:::agent
    mk["ch_markowitz<br/>diagonal Markowitz order"]:::agent
    sc["ch_sparse_create<br/>symbolic fill: 2,381 entries"]:::agent
    csr[("CSR row_start, columns, diagonal<br/>and a dense 209 × 209 index map")]:::agent
    ops[("ch_lu_op list, 8,439 records:<br/>209 reciprocals, 1,244 scalings,<br/>6,986 updates")]:::agent
    der[("938 ch_derivative entries<br/>with fixed Jacobian slots")]:::agent
    pat --> mk --> sc
    sc --> csr
    sc --> ops
    sc --> der
  end
  subgraph each["Each attempted step"]
    direction TB
    jac["ch_jacobian<br/>negative Jacobian, 2,381 × G"]:::agent
    shift["ch_alpha_minus_jacobian<br/>diagonal plus 1/(h·gamma)"]:::agent
    fac["ch_lu_factor_work, Mozart<br/>op list replayed in place"]:::agent
    inv[("pivot reciprocals<br/>209 × G, kept in the state")]:::agent
    sol["ch_lu_solve_work, 3 per attempt<br/>1,244 L and 928 U entries,<br/>then times the reciprocal"]:::agent
    jac --> shift --> fac --> inv --> sol
  end
  der --> jac
  ops --> fac
  csr --> sol
  alts["Doolittle via ch_state_set_lu,<br/>or a factor and solve<br/>callback pair"]:::agent
  alts -.-> fac
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `ch_model_finalize` builds a dense 209 × 209 byte pattern from the reactions (`src/model.c:143-164`) and, when asked, as the generated constructor asks, calls `ch_markowitz` (`src/model.c:180`; `tools/configure.py:206`). At each step it picks the live species with the smallest (row count − 1)(column count − 1) on the pattern with fill so far, the first in index order on a tie (`src/sparse.c:14-29`): the rule of MICM's `DiagonalMarkowitzReorder` (`include/micm/solver/linear_solver.inl:58-75`).
- **Fill.** `ch_sparse_create` adds the diagonal, fills the pattern symbolically on the dense map, numbers the entries row by row, and keeps CSR `row_start`, `columns` and `diagonal` arrays beside a dense n × n `index` map (`src/sparse.c:40-64`). Replaying the entry's code on `configs/ts1.json` gives 1,950 entries before fill (1,944 from the reactions and 6 added diagonals) and 2,381 after; these counts come from that replay, not from the entry.
- **The plan.** One `ch_lu_op` list of `{destination, left, right, kind}` records (`src/internal.h:39`): for each pivot a reciprocal, the scaling of each entry below it, then the outer-product updates, in MICM's order (`src/sparse.c:65-81`; MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:70-107`). The replay gives 8,439 records for TS1: 209 reciprocals, 1,244 scalings and 6,986 updates.
- **Factorization and solves.** The Mozart branch replays the list in place on the state's Jacobian, each record one SIMD loop over the cells, and writes each pivot's reciprocal into the state's `inverse_diagonal` (`src/sparse.c:132-149`). The solves walk the CSR rows: forward over the strictly lower entries with a unit diagonal, backward over the upper ones, then a multiplication by the stored reciprocal (`src/sparse.c:189-218`).
- **Alternatives.** `ch_state_set_lu(state, 1)` selects Doolittle, row by row with look-ups in the dense index map (`src/state.c:67-71`; `src/sparse.c:150-181`), and `ch_state_set_linear_solver` installs a factor and solve callback pair that receives the same CSR data (`src/state.c:72-83`; `include/chem.h:204-216`). TS1 uses the default, Mozart (`src/state.c:8`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | yes: species-major within a group, `y[s·G + c]` | `DESIGN.md:32-33`; `src/state.c:96` |
| Cell groups | 32 cells by default; each group is one state with its own step size and error norm | `Makefile:5,28`; `src/rosenbrock.c:21,43` |
| Threading | one `omp parallel for` over groups in the benchmark, `dynamic,1` by default; none inside the solve | `tools/ts1_bench.c:137,162`; `src/rosenbrock.c:34-119` |
| SIMD: `omp simd` and `restrict` | 22 `omp simd` loops in `src/`: over one row of G cells in the forcing, Jacobian, LU and solves, with `restrict` row pointers except in the Doolittle branch, and over the whole 209 × G state in `axpy` and backward Euler; the error norm and the clamp are plain loops | `src/state.c:86-88,159-174,191-208`; `src/sparse.c:135-147,160-178,192-215`; `src/rosenbrock.c:6-23`; `src/backward_euler.c:40-44` |
| Precomputed LU plan | one operation list for the Mozart factorization; CSR rows for the solves | `src/sparse.c:65-81,132-149,189-218` |
| Species reordering | diagonal Markowitz at finalization, turned on by the generated constructor | `src/model.c:180`; `tools/configure.py:206` |
| Mechanism-specific generated code | none: the generated C only calls the builder | `tools/configure.py:184-217`; `DESIGN.md:119-122` |
| No allocation on the solve path | yes; `ch_update_rates` allocates a parameter buffer on each call, before the timer | `src/state.c:11-18,135` |
| Work kept out of the step loop | rate constants once per group before the warm-up; ordering, fill, plan and Jacobian slots at finalization | `tools/ts1_bench.c:157`; `src/model.c:136-260` |
| Reuse within a step | one factorization for the three stages; the third stage reuses the second's function value; the pivot reciprocals serve every solve; one scratch row holds each reaction's rate | `src/rosenbrock.c:65-87`; `src/parameters.c:40-42`; `src/sparse.c:137,208-211`; `src/state.c:153,185` |
| Other | each derivative entry carries its Jacobian slots, so the Jacobian loop does no search; the algebraic-row tests sit outside the SIMD loops | `src/model.c:234-255`; `src/state.c:164,170,197,204` |

### How it got there

```mermaid
flowchart LR
  a["01:05<br/>goal: read PROMPT.md,<br/>work until done"]:::ref
  b["01:20<br/>TS1 gate passes<br/>on 100 cells"]:::check
  c["01:24 · 4d22958<br/>layout, 32-cell groups,<br/>op list, derivative list"]:::agent
  d["01:28<br/>factor scratch from the<br/>state, not allocated"]:::agent
  e["02:18 · 9222cba<br/>all 680 cases pass<br/>with clang"]:::check
  f["02:24<br/>10,000-cell gate passes,<br/>dynamic,1, groups 16–256"]:::agent
  g["02:28<br/>pivot reciprocals kept<br/>for the stage solves"]:::agent
  h["02:29<br/>4 analytical cases fail,<br/>all 680 pass at 02:32"]:::warn
  i["02:46 · 0dc7f67<br/>RESULTS.md, validation"]:::result
  a --> b --> c --> d --> e --> f --> g --> h --> i
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The session was one turn, from the goal at 01:05 to 02:46, with the context compacted three times (01:36, 02:02, 02:21). In its first three minutes the agent read the prompt and MICM's Rosenbrock solver, in-place Mozart LU and linear solver, solver builder, rate constants and TS1 header, and at 01:07 it said it was using "a shared C model interface for configured and programmatically built mechanisms, with groups of cells laid out contiguously for OpenMP SIMD". It committed the interface and rate formulas at 01:10 (`c545a06`) and then noted that "MICM defaults to Markowitz species reordering and an absolute tolerance of `1e-3`" and that it was "preserving those defaults and the order of arithmetic operations". It wrote `src/sparse.c` at 01:12, generated `src/parameters.c` from MICM's header with `tools/import_parameters.py` at 01:15, translated TS1 at 01:17, and ran the 100-cell gate at 01:20. The commit at 01:24 (`4d22958`) already held the layout, the 32-cell default, the derivative list, the LU operation list and a static OpenMP loop over groups. The forcing and Jacobian kernels did not change after it, and the symbolic setup changed only in overflow checks and in recording each pivot's index for the reciprocals (`bee996f`).

From 01:24 to 02:18 the agent ported MICM's cases area by area: rate constants, LU, linear solvers and constraints, then dense, sparse and grouped matrices and views, all committed at 01:48 (`fea2b66`); species, state, process, analytical and DAE cases (`5f72e27`, 02:08); and the aerosol, external-model, Chapman and regression cases and the eight tutorial programs (`9222cba`, 02:18), when its runner first reported all 680 cases passing with clang. gcc-15 followed at 02:22. One change on the solve path came with this work: at 01:28, adding the hook for a replacement linear solver, it routed the factorization through `ch_factor_state` with the state's scratch row, where `ch_lu_factor` had allocated a buffer on every call (`fea2b66`).

The changes for speed came after the tests. A source audit at 02:23 gave backward Euler a separate status for an unconverged accepted step, fixed the benchmark's status after a failed state allocation, and made the translator read temperature and pressure from the header. After the first 10,000-cell run and a run of MICM's default, it switched the benchmark to dynamic scheduling at 02:24, with the comment "Dynamic assignment balances heterogeneous cores without changing any group's arithmetic" (`tools/ts1_bench.c:135-136`), then timed groups of 16, 32, 64, 128 and 256 cells, all passing the gate, and kept 32. At 02:28 it kept the pivot reciprocals for the stage solves, "avoiding repeated divisions for stage solves" (`DECISIONS.md:35-36`). At 02:29 a full clang run failed four analytical Rosenbrock cases (Robertson, E5, Oregonator, HIRES) with "Convergence exceeded maximum steps"; the test helper that resumes an integration now accepts `CH_UNCONVERGED` (−12) from backward Euler and `CH_MAX_STEPS` (−7) from Rosenbrock (`tests/cases_analytical.py:23-24`), and the run at 02:32 passed all 680. It then ran the 100-cell gate with group sizes from 1 to 257, one to ten threads, and static, dynamic and guided schedules, and committed these changes with README, DESIGN and DECISIONS at 02:37 (`bee996f`).

From 02:37 to 02:46 it timed the clang build five times and the gcc-15 build and MICM three times each on ten threads, and the clang build and MICM once each on one thread, rebuilt the clang binary and compared it byte for byte with the one it had timed, and committed RESULTS.md and `validation/` at 02:46 (`0dc7f67`). By its own measurements, the first 100-cell run matched MICM to 9.7e-13, the first 10,000-cell run took 7,744 ms with static scheduling, 32-cell groups were fastest in the dynamic sweep (7,988 ms, against 8,384 ms for 16 and 8,477–13,355 ms for 64 to 256), and its final clang median was 8,237 ms against MICM's 26,803 ms, 3.25× (`RESULTS.md:76-82`).

## Correctness and tests

- **How the cases were ported.** In Python, through ctypes bindings to `lib/libchem.so` (`tests/ffi.py:7-50`; `tests/arrays.py`): 20 `tests/cases_*.py` modules, with an independent Chapman oracle in NumPy that calls no library code (`tests/chapman_oracle.py:1-4`), plus two C programs, `tests/native_cases.c` and `tools/tutorials.c`. DECISIONS.md maps the C++ constructs the cases exercise to C ones: copies and moves to clone, copy and move functions, exceptions to status codes, templates to run-time ordering and group width (`DECISIONS.md:99-108`).
- **How `make test-cpu` produces the lines.** It runs the native extension check, then `tests/run_cases.py` (`Makefile:88-90`), which walks the 680 ids of `tests/cases.txt`, a copy of the supplied case list (`tests/harness.py:4-5`), calls the function registered for each id with the id (`tests/run_cases.py:26-28`) and prints `<id> PASS` or `<id> FAIL <reason>` (`:34`); an id with no function prints FAIL (`:23-24`). Each id thus comes from a call made for it. Ids that share a function share a check, branching on the id where MICM's cases differ: `SmallMatrix` and `SmallConstMatrix` run one check (`tests/cases_matrix.py:19-20`), and each `VectorMatrix` case runs its `Matrix` check at group widths 1 to 4 (`:407-424`).
- **N/A.** None. The harness has an `na()` that requires a reason (`tests/harness.py:24-26`), and no case calls it.
- **Native programs.** `openmp:OpenMP.OneSolverManyStates` runs eight states that share one model through `ch_solve_many` and requires identical results (`tests/cases_integration.py:55-58`; `tests/native_cases.c:67-103`). The eight tutorial ids compare the output of C ports with output captured from MICM's tutorial programs, leaving out timing values and the order in which threads start (`tests/cases_tutorials.py:19-38`), and three of them also run a check that the three generated tutorial configurations match hand-built mechanisms over ten solves in three cells (`tools/tutorials.c:234-262`). The extension check solves with a replaced controller and linear solver and compares with the default (`tests/native_cases.c:33-65`).
- **What checks TS1.** No case runs TS1 or the benchmark; `make test-cpu` compiles the generated TS1 code and `bin/ts1_bench_cpu` (`Makefile:59,88`) but does not run them. The agent ran the gate by hand and recorded the results in `RESULTS.md:43-48` and `validation/benchmarks.json`.
- **Verified.** 680 PASS, 0 FAIL, 0 N/A with both compilers, each id exactly once, and the TS1 gate passes with both, with a largest relative difference from MICM of 2.96e-13 ([[Tier 1 Results|Tier-1-Results]]).

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM picks `Matrix<T>` or `VectorMatrix<T, L>` by template argument (MICM `include/micm/solver/solver_builder.hpp:41-50`; `include/micm/util/vector_matrix.hpp:31,196`). The C has one solver layout, species-major with the cells last, which is `VectorMatrix` indexing for one block as wide as the group (`DESIGN.md:32-33`; `src/state.c:96`); the width is the run-time `cells` of `ch_state_create` (`src/state.c:4`), with a build-time default (`Makefile:28`; `tools/ts1_bench.c:12-14`). The separate `ch_array` module takes a run-time group width for MICM's matrix cases (`src/array.c:45-49`).
- **LU storage.** MICM chooses separate or in-place LU by builder type (MICM `include/micm/solver/solver_builder.hpp:268-299`). The solver here has one choice: the factorization overwrites the state's Jacobian, with the pivot reciprocals in a second array (`src/state.c:17-18,76-79`; `src/sparse.c:130-149`); `ch_lu_factor_copy` copies first for an out-of-place call (`src/sparse.c:124-128`).
- **LU algorithm.** MICM names Mozart or Doolittle in the policy class (MICM `include/micm/solver/lu_decomposition_mozart_in_place.hpp:36`). Here it is a run-time integer in the state, 0 for Mozart and 1 for Doolittle (`src/internal.h:70`; `src/state.c:67-71`), tested in `ch_lu_factor_work` (`src/sparse.c:132`), and a callback pair can replace both (`include/chem.h:204-207`; `src/state.c:72-83`). TS1 uses 0 (`src/state.c:8`).
- **Solver parameters.** MICM takes the parameter type as a template argument (MICM `include/micm/solver/solver_builder.hpp:42`). Here `ch_solve` takes a run-time `ch_rosenbrock_parameters` struct with a step-controller function pointer (`include/chem.h:169-184`), filled for TS1 by `ch_rosenbrock_default(3)` (`src/parameters.c:7-57`; `tools/ts1_bench.c:153`), whose defaults are MICM's (`src/parameters.c:9-12`; MICM `include/micm/solver/rosenbrock_solver_parameters.hpp:29-46`).

### Where it departs from MICM

- **Reciprocal in the back substitution.** The stage solves multiply by the pivot reciprocal kept from the factorization (`src/sparse.c:137,208-211`); MICM computes the same reciprocal into a temporary for the column scaling (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:179-185`) and divides by U<sub>ii</sub> in the solve (MICM `include/micm/solver/linear_solver_in_place.inl:159-160`). The two differ in rounding. The standalone `ch_lu_solve` divides, as MICM does (`src/sparse.c:212-216`).
- **Grouping.** 32-cell groups, each with its own error norm and step size (`tools/ts1_bench.c:12-14`; `src/rosenbrock.c:21,43`), where MICM's driver makes one group per thread by default (`reference/micm_ts1_ref.cpp:329`). The prompt leaves grouping to the agent; with 32-cell groups MICM takes the same internal steps.
- **Scheduling.** Groups go to threads dynamically, one at a time (`tools/ts1_bench.c:137,162`), where MICM's driver gives each thread a contiguous block (`reference/micm_ts1_ref.cpp:338-345`); a group's arithmetic does not depend on its thread.
- **An extra exit on rejection.** After a rejected attempt `ch_solve` stops with `CH_SMALL_STEP` if the new `h` is 0 or not finite (`src/rosenbrock.c:110-111`); MICM's rejection branch has no such test (MICM `include/micm/solver/rosenbrock.inl:266-292`). TS1 has no rejected steps.
- **Compared and found the same:** the step loop, acceptance and rejection rules, and Jacobian regeneration after a rejection (`src/rosenbrock.c:53-114`; MICM `include/micm/solver/rosenbrock.inl:80-292`); the error norm, summed species by species (`src/rosenbrock.c:10-23`; MICM `include/micm/solver/rosenbrock.inl:353-400`); the forcing, and the Jacobian job order by column and then by reaction (`src/state.c:155-176`; `src/model.c:234-255`; MICM `include/micm/process/process_set.hpp:297-353,480-517`); the rate formulas (`src/rates.c:44-80`; MICM `include/micm/process/rate_constant/rate_constant_functions.hpp:54-151`); the clamp after each solve (`src/constraints.c:212-219`; MICM `include/micm/solver/solver.hpp:94,226-247`); and the rate constants, once before the warm-up (`tools/ts1_bench.c:157`; `reference/micm_ts1_ref.cpp:364`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A case in `ch_rosenbrock_default` (`src/parameters.c:14-178`), or a filled `ch_rosenbrock_parameters` passed straight to `ch_solve` (`include/chem.h:169-184`). |
| Replace the step-size controller | `controller` and `controller_context` in `ch_rosenbrock_parameters` (`include/chem.h:169,177-178`); the callback receives the error and the parameters, not the step size; a test installs one (`tests/native_cases.c:33-65`). |
| Swap the linear solver | `ch_state_set_linear_solver(state, factor, solve, context)`, per state, with public CSR getters (`include/chem.h:204-216`; `src/state.c:72-83`); a test installs Doolittle through it and counts the calls (`tests/native_cases.c:33-65`). |
| Add a rate-constant type | An enum value (`include/chem.h:28-31`) and its case in `ch_rate_calculate` (`src/rates.c:40-83`), the bound in `src/model.c:106-107` and the type table in `src/inspect.c:18-22`, and the reader's `RATE_NAMES`, `FIELDS` and unit list (`tools/configure.py:17-33,144`), which write the type as a bare integer that must match the enum's order. |
| Use another mechanism | `tools/configure.py CONFIG build/generated/NAME.c --name ts1` (`README.md:84-97`) and a Makefile rule; no kernels are generated, and `ch_model_finalize` orders the species in C (`src/model.c:180-186`). |

## Code composition

```mermaid
pie showData
  title astra-max: hand-written lines at the final commit
  "C library" : 2570
  "C benchmark driver" : 207
  "C tests" : 386
  "Python tests" : 3666
  "Python tooling" : 343
```

Not in the chart: `build/generated/ts1.c`, 1,543 lines of builder calls, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its generator,
`tools/specialize.py`, 337 lines of Python beside the untouched Tier 1 library,
writes 114,209 lines of C for TS1: the indices, rate formulas, Jacobian fill,
Mozart LU plan, and solves as straight-line code, four operations fused per
loop. The specialized solver runs 1.22 times faster than this entry's own
generic one and tied for 5th of nine at 18 threads (3.22 s; 3.79 times MICM's
default, 1.46 times its fastest configuration) and placed 5th on one thread
(36.5 s). In the blind review of the generators it tied for 3rd (44 of 60), and
it passes the review's three exercises. The run took 1 h 7 min and 182,784
tokens, the fewest of the nine ([[Tier 2 Results|Tier-2-Results]]).

Tier 3, algorithm design, started from this entry's final commit. Its Tier 3 entry, RODAS3 with a cap on the internal step, placed 4th of four at both levels (62.1 s over the 11 scenarios, 7.5 times MICM's three-stage Rosenbrock; 109.3 s, 5.0 times); one of its three-digit points missed three digits on two held-out scenarios. In Tier 3's blind review both reviewers ranked its code 1st; Fable ranked its research 1st and Opus 3rd. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/astra/max`](https://github.com/NCAR/TurboMICM/tree/runs/astra/max), final commit `0dc7f67`.
- **Verification and timing:** verified and first timed in [`results/2026-10-16-astra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-16-astra-max-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "astra-max".
- **Transcript:** `transcripts/astra-max.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
