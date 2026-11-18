# terra-xhigh

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6.1-Terra at extra-high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria, which does not yet cover the Terra entries.

terra-xhigh is a C11 library, `include/chem.h` with seven further headers and eleven C files, with MICM's five Rosenbrock parameter sets, backward Euler, linear and equilibrium constraints, external-model callbacks, and grouped Rosenbrock and backward Euler solvers with a shared step; a mechanism enters at build time as static C tables that `tools/generate.py` writes from a tutorial-style configuration, and TS1's comes from `ts1_mechanism.hpp` through `tools/import_ts1.py`. Its benchmark integrates each cell on its own, with its own step-size control, through a dense 209 × 209 Jacobian of which only a symbolic pattern's entries are touched, with an in-place Mozart LU walking that pattern's row and column lists after a minimum-degree species ordering in its generator; one workspace serves each thread, and no loop carries `omp simd`. On the verified numbers it is tenth of the twelve entries timed at ten threads and tenth on one: 29,239 ms at ten threads, 0.93× MICM's default and 0.33× its fastest configuration, and 168,884 ms on one thread, 0.87× MICM's default. It passes the gate with both compilers, at 1.77e-13 with clang and 2.33e-13 with gcc-15, and reports 676 PASS and 4 N/A, each line from a check run for that case. Its one-cell solves take MICM's 9 internal steps per interval in every cell, 9,000,000 at 10,000 cells, where MICM's default takes 9,000 in ten groups.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6.1-terra` at xhigh |
| **Harness** | Codex CLI 0.169.0, interactive session launched by Claude Code with `admin/launch_codex_run.sh` |
| **Session** | 2026-11-17, 01:39–04:29 MST: 2 h 50 min, 37 commits, two turns |
| **Tokens** | 1,349,531: 972,137 uncached input and 377,394 output, 76,770 of it reasoning |
| **Final commit** | [`288f274`](https://github.com/NCAR/TurboMICM/tree/runs/terra/xhigh) on `runs/terra/xhigh` |
| **Tests, clang and gcc-15** | 676 pass, 0 fail, 4 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 1.77e-13 with clang and 2.33e-13 with gcc-15 |
| **TS1, 10 threads** | 29,239 ms (median of 5, session of 2026-11-17): 0.93× MICM's default, 0.33× MICM's fastest configuration; 10th of the twelve entries timed |
| **TS1, 1 thread** | 168,884 ms: 0.87× MICM's default, 0.30× its fastest; 10th of twelve |
| **Speedup, 1 to 10 threads** | 5.78× |
| **C library and benchmark** | 2,865 lines: 2,658 in 20 library files and 207 in `src/ts1_bench.c` |
| **Tests** | 4,209 lines of C in 32 files and 151 of Python (its case report, `tools/test_cpu.py`, and a reader test) |
| **Python tooling** | 366 lines |
| **Generated for TS1** | `build/ts1.c`, 3,703 lines of static tables (built, not tracked) |
| **Cell groups and threads** | one cell per solve, 10,000 at 10,000 cells; static, one workspace per thread (`src/ts1_bench.c:174-196`) |
| **Data layout** | cell-major, `y[c·209 + s]`; one cell at a time through dense 209 × 209 arrays (`src/ts1_bench.c:165-168`; `src/rosenbrock.c:147`) |
| **Forcing and Jacobian** | generic loops over the reaction tables, one cell at a time, the Jacobian cleared on its pattern only (`src/chem.c:168-221`; `src/rosenbrock.c:265-275`) |
| **Sparse LU** | unpivoted, in place, Mozart, on a dense copy of the Jacobian, walking the pattern's lists (`src/rosenbrock.c:287-347`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("tutorial configurations")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    imp["tools/import_ts1.py"]:::agent --> js[("configs/ts1/*.json")]:::agent
    js --> rd["tools/mechanism.py<br/>read and validate"]:::agent
    rd --> gen["tools/generate.py<br/>minimum-degree order"]:::agent
    gen --> gc[("build/ts1.c<br/>static tables")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    ws["src/rosenbrock.c<br/>chem_workspace_create<br/>pattern, fill, lists"]:::agent --> solve["src/rosenbrock.c<br/>chem_rosenbrock_solve"]:::agent
    solve --> kern["src/chem.c<br/>rates, forcing, Jacobian"]:::agent
    solve --> lu["src/rosenbrock.c<br/>factor, substitute"]:::agent
  end
  hpp --> imp
  cfg --> rd
  gc --> ws
  solve --> bench["src/ts1_bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/*.c, tools/test_cpu.py<br/>make test-cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as data: Make runs `tools/generate.py` on `configs/ts1/config.json` to write `build/ts1.c`, whose tables end in `const ChemMechanism generated_mechanism` and its initial conditions, which `src/ts1_bench.c` declares `extern` and passes to every call (`Makefile:36-37`; `tools/generate.py:171-173`; `src/ts1_bench.c:11-12,161`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `configs/ts1/` (three JSON files, tracked) | TS1 in the tutorial layout with `rate units: mol m-3`; `M` is a `third body` species with no state variable, and `initial environment` carries the default temperature and pressure (`DECISIONS.md:6-20`). |
| TS1 translation | `tools/import_ts1.py` (94 lines) | Extracts the species, reactions, and defaults from the C++ header, with checks for 210 species and 547 reactions (`tools/import_ts1.py:31-37`). |
| Configuration reader and generator | `tools/mechanism.py` (83), `tools/generate.py` (189) | The reader follows `camp-files` and validates the configuration (`DESIGN.md:7-8`); the generator maps reaction types, converts units by reaction order, orders the species, and writes the tables (`tools/generate.py:17-45,48-142,145-174`). |
| Generated code | `build/ts1.c` (3,703 lines, built) | Species and parameter names, initial values, reactant and product terms, 547 reactions with their rate parameters as hexadecimal floating literals, and the initial conditions (`tools/generate.py:10-14,145-174`). Data only. |
| Mechanism or model | `include/chem.h` | `ChemTerm`, `ChemReaction`, `ChemMechanism`, `ChemConditions`; rate types as an enum (`include/chem.h:14-40`). |
| Solver state | `src/rosenbrock.c` | The opaque `ChemWorkspace`: one cell's dense Jacobian and factorization arrays, stage vectors, pattern, and lists (`src/rosenbrock.c:23-36,133-156`). The state and rate constants stay in the caller's arrays (`src/ts1_bench.c:13,164-168`). |
| Rate constants | `src/chem.c` | `chem_rate_constants_with_callbacks`, one cell at a time, a `switch` on rate type that multiplies in third bodies and parameterized species (`src/chem.c:84-166`). |
| Forcing and Jacobian | `src/chem.c` | `chem_forcing` and `chem_jacobian_add`, reaction by reaction for one cell (`src/chem.c:168-221`). |
| Sparse LU and solves | `src/rosenbrock.c` | `finalize_pattern` (`src/rosenbrock.c:158-179`), `factor` (`src/rosenbrock.c:287-331`), `substitute` (`src/rosenbrock.c:333-347`). |
| Rosenbrock step and step control | `src/rosenbrock.c` | `chem_rosenbrock_solve`, the benchmark's integrator, one cell (`src/rosenbrock.c:561-635`); the error norm (`src/rosenbrock.c:116-131`); the parameter sets (`src/rosenbrock.c:38-114`). |
| Other integrators and APIs | `src/rosenbrock.c`, `src/constraint.c`, `src/constraint_matrix.c`, `src/matrix.c`, `src/sparse.c`, `src/state.c`, `src/rate_store.c`, `src/solver.c`, `src/jacobian_verify.c`, `src/model.c` | The grouped Rosenbrock solver (`src/rosenbrock.c:637-724`); backward Euler, single and grouped (`src/rosenbrock.c:726-860`); constraint projection (`src/rosenbrock.c:497-559`); constraints; matrix, sparse, and state utilities; the rate store; the solver builder; finite-difference Jacobian checks; a C Markowitz routine (`src/rosenbrock.c:412-434`). The benchmark calls none of them. |
| Benchmark driver | `src/ts1_bench.c` (207 lines) | Reads the CSV by label and computes each cell's rate constants, runs the warm-up and the timed loop in one parallel region, and writes the statistics and `ts1_final.csv` (`src/ts1_bench.c:70-207`). |
| Tests and case runner | 32 C files (4,209 lines), `tools/test_cpu.py` (66) | 25 programs print `<id> 1|0` for their cases; the runner adds the tutorial comparisons and prints every id (`tools/test_cpu.py:10-66`). |

## Data layout

```mermaid
flowchart LR
  subgraph caller["Caller arrays, src/ts1_bench.c"]
    direction TB
    y[("ys[c·209 + s]<br/>10,000 × 209")]:::agent
    k[("rates[c·547 + r]<br/>10,000 × 547")]:::agent
    tp[("conditions per cell<br/>T, p, density")]:::agent
  end
  subgraph ws["One workspace per thread"]
    direction TB
    jac[("jacobian[i·209 + j], dense<br/>2,359 pattern entries used")]:::agent
    a[("matrix[i·209 + j], L and U<br/>copy of minus jacobian plus 1/(h·γ)")]:::agent
    lst[("pattern bytes, lower and upper lists<br/>4 arrays of 209 × 209 size_t")]:::agent
    st[("initial, trial, error: 209<br/>stage: 6 × 209")]:::agent
  end
  y --> jac
  y --> st
  k --> st
  jac -->|"pattern entries copied"| a
  lst --> a
  a --> st
  st -->|"accepted: memcpy"| y
  chk["innermost loops: one cell's species<br/>or one pivot's lists, no omp simd"]:::check
  a --> chk
  style caller fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style ws fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **The state is cell-major.** Each cell's 209 concentrations and 547 rate constants are contiguous rows of two arrays the driver allocates, `ys[c·209 + s]` and `rates[c·547 + r]`, with the cell's conditions in its record (`src/ts1_bench.c:13,164-168`).
- **One workspace per thread.** `jacobian` and `matrix` are dense 209 × 209 arrays addressed `[i·209 + j]`; the pattern is a 209 × 209 byte map; four 209 × 209 `size_t` arrays hold each pivot's lower rows and upper columns and each row's lower and upper columns; the stage vectors take 6 × 209 (`src/rosenbrock.c:133-156`). Each thread creates one at the start of the parallel region (`src/ts1_bench.c:178`).
- **Only the pattern is touched.** `clear_jacobian` zeroes the diagonal and the listed entries (`src/rosenbrock.c:265-275`), `factor` copies just those entries into `matrix` (`src/rosenbrock.c:292-300`), and the solves read them (`src/rosenbrock.c:333-347`).
- **No padding, alignment, or layout change.** Buffers come from `calloc` and `malloc` (`src/rosenbrock.c:138-149`; `src/ts1_bench.c:164-166`). An accepted step copies the trial state into the caller's row (`src/rosenbrock.c:620`).
- **Sizes, estimated from the array sizes.** A workspace holds about 2.1 MB: 0.7 MB for the two dense arrays and 1.4 MB for the lists, of which a factorization touches 2,359 entries of `matrix`, about 19 KB, spread over its 209 rows. The caller's arrays hold about 6 KB per cell.

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant D as src/ts1_bench.c driver
  participant T as OpenMP threads, cells static
  participant S as chem_rosenbrock_solve
  participant K as kernels: chem.c, factor, substitute
  D->>D: read the CSV by label, rate constants per cell
  D->>T: omp parallel: one chem_workspace_create per thread
  T->>S: warm-up: omp for over cells, one 30 s solve each
  T->>T: barrier
  rect rgb(255, 248, 197)
  Note over D,K: timed region, omp_get_wtime in omp single before and after, src/ts1_bench.c:185-198
  loop each cell: 100 calls of 30 s
    T->>S: chem_rosenbrock_solve
    loop internal steps until 30 s
      S->>K: forcing, then clear and fill the Jacobian's pattern
      loop attempts
        S->>K: copy minus Jacobian, add 1/(h·γ), factor
        S->>K: stages: 1 more forcing, 3 substitutions
        S->>S: error norm for the cell
        alt error below 1
          S->>S: accept: copy trial into y, new h
        else error 1 or more
          S->>S: reject: shrink h, keep the Jacobian
        end
      end
    end
    S->>S: clamp negatives to 0
  end
  end
  D->>D: reduce statistics, write ts1_final.csv, print elapsed_ms
```

- **Before the timer.** The driver reads the CSV, maps its columns by label, and computes each cell's rate constants (`src/ts1_bench.c:70-125`); in one parallel region each thread creates its workspace, which builds the pattern, fill, and lists, and an `omp for` runs one untimed 30 s step per cell (`src/ts1_bench.c:176-184`).
- **Timed.** After a barrier, an `omp single` reads `omp_get_wtime`; an `omp for schedule(runtime)` over the cells, static unless `OMP_SCHEDULE` is set, runs each cell's 100 calls in turn; another `omp single` reads the clock after the loop's implicit barrier (`src/ts1_bench.c:174,185-198`). The library has no parallel region.
- **One call.** Each internal step evaluates the forcing and fills the Jacobian's pattern once; each attempt copies and shifts the Jacobian, factors, and runs three stages with one more forcing; the cell's error norm accepts or rejects the step, and a rejection keeps the Jacobian, since the factorization works on a copy (`src/rosenbrock.c:578-631`). The call ends by setting every negative value to 0 (`src/rosenbrock.c:633`).
- **After the timer.** The thread workspaces are freed, the statistics are reduced, and the driver writes `ts1_final.csv` and prints `elapsed_ms` and the counters (`src/ts1_bench.c:199-204`).
- **Against MICM's driver.** MICM's driver builds each group's state, computes its rate constants, runs one warm-up `Solve`, and times each group's 100 `Solve` calls between two barriers (`reference/micm_ts1_ref.cpp:355-384,411-414`). terra-xhigh times the same steps with nothing else inside the timer, but each cell is its own group: at ten threads the verified run took 9,000,000 internal steps, 18,000,000 function calls, 9,000,000 Jacobian updates and decompositions, and 27,000,000 solves, MICM's 9 steps per interval in every cell, where MICM's default takes 9,000 internal steps in ten groups.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once: the generator, then each workspace"]
    direction TB
    ord["tools/generate.py reorder_species<br/>minimum degree, every diagonal"]:::agent
    pat["src/rosenbrock.c finalize_pattern<br/>1,950 entries, 409 fill, 2,359 after"]:::agent
    lst[("pivot lists: lower rows, upper columns<br/>row lists: lower, upper columns")]:::agent
    ord --> pat --> lst
  end
  subgraph each["Each attempted step, one cell"]
    direction TB
    cp["copy minus the pattern's entries<br/>add 1/(h·γ) to the 209 diagonals"]:::agent
    fac["factor, Mozart: 1,153 scalings<br/>6,633 updates, dense addressing"]:::agent
    sol["substitute, once per stage<br/>1,153 lower, 997 upper, 209 divisions"]:::agent
    cp --> fac --> sol
  end
  lst --> cp
  alt["CHEM_LU_DOOLITTLE: pattern tested<br/>for each product, same arrays"]:::agent
  fac --- alt
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `reorder_species`, applied to every generated mechanism, picks at each step the live species with the least (row count − 1)(column count − 1), ties to the lowest index, with every diagonal present, then adds the pivot's fill (`tools/generate.py:17-45,141`); DESIGN.md calls it "a diagonal minimum-degree species ordering" (`DESIGN.md:14-16`). MICM's builder makes the same selection on a graph with no diagonal for species that are never reactants (MICM `include/micm/solver/linear_solver.inl:30-123`).
- **Fill and lists.** `chem_workspace_create` marks the diagonals and the Jacobian's entries on a 209 × 209 byte map (`src/rosenbrock.c:201-216`); `finalize_pattern` adds the fill of an unpivoted elimination in the generated order and lists, for each pivot, the rows below it and the columns right of it, and for each row its columns on either side of the diagonal (`src/rosenbrock.c:158-179`). Replayed on `build/ts1.c` for this page: 1,950 entries, 409 added by fill, 2,359 after, as for terra-max; MICM's order gives 2,381.
- **Factorization.** `factor` copies minus the Jacobian's pattern entries into `matrix`, adding 1/(h γ) to each differential diagonal (`src/rosenbrock.c:292-300`; `src/internal.h:4-7`), then for each pivot checks it, takes its reciprocal, scales the column below it, and for each upper column updates every lower row in place, addressing `matrix[row·209 + column]` directly (`src/rosenbrock.c:316-330`): 1,153 scalings and 6,633 updates per factorization, in MICM's in-place Mozart order (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`). No operation list is precomputed.
- **Solves.** `substitute` walks each row's lower columns forward, then its upper columns backward, and divides by the diagonal (`src/rosenbrock.c:333-347`): 1,153 lower and 997 upper updates and 209 divisions per stage.
- **Storage.** L and U share `matrix`, apart from the Jacobian in `jacobian`, so the Jacobian survives the factorization (`src/rosenbrock.c:287-300`).
- **Alternatives.** `CHEM_LU_DOOLITTLE`, chosen by an enum in the parameters, factors the same arrays, testing the pattern for each product (`src/rosenbrock.c:301-315`; `include/chem.h:67`). There is no callback; DESIGN.md says "the interface should be made pluggable before swapping it" (`DESIGN.md:46-48`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | No: cell-major, each cell's species contiguous | `src/ts1_bench.c:164-168` |
| Cell groups | None in the benchmark: each cell is solved alone, with its own step size and error norm; the grouped solver is not used | `src/ts1_bench.c:189-196`; `src/rosenbrock.c:561-635` |
| Threading | One parallel region: an `omp for schedule(runtime)` over cells for the warm-up and one for the timed steps, static by default; none in the library | `src/ts1_bench.c:174-198` |
| SIMD: `omp simd` and `restrict` | None | `src/`, `include/` |
| Precomputed LU plan | No operation list: pivot and row lists built once per workspace, walked on every attempt | `src/rosenbrock.c:158-179,316-347` |
| Species reordering | Minimum degree in the generator, every diagonal present | `tools/generate.py:17-45,141` |
| Mechanism-specific generated code | None: the generator writes data tables only | `tools/generate.py:145-174` |
| No allocation on the solve path | Yes: one workspace per thread, created before the warm-up | `src/ts1_bench.c:178`; `src/rosenbrock.c:561-635` |
| Work kept out of the step loop | Rate constants while reading the CSV; the pattern and lists per workspace | `src/ts1_bench.c:117`; `src/rosenbrock.c:191-255` |
| Reuse within a step | Forcing and Jacobian once per step; the Jacobian kept apart from its factorization and reused after a rejection; the third stage reuses the second stage's forcing | `src/rosenbrock.c:581-602,624-630` |
| Other | Jacobian clearing and copying limited to the pattern | `src/rosenbrock.c:265-300` |

### How it got there

```mermaid
flowchart LR
  a["01:39<br/>goal sent, empty repository"]:::ref --> b["01:46 · 696a8fe<br/>reader, kernels"]:::agent
  b --> c["01:54 · 409e950<br/>Rosenbrock, benchmark, ordering"]:::agent
  c --> d["02:19<br/>gate passes, 1.94e-13"]:::check
  d --> e["02:22 · 19da347<br/>row lists, pattern-only clearing"]:::agent
  e --> f["03:35 · ba962ca<br/>grouped solver, not timed"]:::agent
  f --> g["04:08<br/>676 pass, 4 N/A"]:::check
  g --> h["04:17 · 6da7385<br/>audit turn"]:::agent
  h --> i["04:29 · 288f274<br/>final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

The goal was sent at 01:39 to an empty repository. The TS1 translator and the reader came first; at 01:46 the agent committed the configuration pipeline and the generic rate, forcing, and Jacobian kernels, with a finite-difference check over TS1 (`696a8fe`). It then wrote a three-stage Rosenbrock solver for one cell, with a dense Jacobian and a symbolic sparse pattern for the factorization, and the benchmark; the 100-cell comparison with MICM passed at 01:50 (9.7e-13). At 01:52 it noted that "the current scalar-per-cell design is much slower than the reference" on the 100-cell run, and at 01:54 it committed the integration with the minimum-degree ordering in the generator (`409e950`).

The first 10,000-cell comparison passed at 02:19 (1.94e-13). At 02:20–02:22 the agent precomputed the row lists for the substitutions and removed a dense clearing of the matrix from the step loop (`19da347`); the next full run's output was identical to the previous one. At 02:27, after it moved the multipliers of parameterized species into the rate update, the full comparison gave 1.77e-13, the final value. By its own measurements the full run at ten threads took 86.5 s before the 02:22 change and 30.0 s after, and its final run took 30,496 ms against 29,617 ms for MICM's default.

From 02:27 to 04:12 the agent ported MICM's cases, with the APIs they need: parameterized species, constraint sets, model metadata, dense and grouped matrices (02:35–02:41), sparse matrices (02:44–02:52), the LU and linear-solver cases on the same routines the integrator uses (02:58), grouped views, state, Jacobian verification, process sets, analytical and stiff trajectories, external models, where a multi-cell aerosol case needed one step size across cells and the agent added the grouped Rosenbrock solver (`ba962ca`, 03:35), the rate store, the solver builder, Chapman, and the tutorial programs. The count rose from 18 cases at 01:58 to 420 at 02:52 and 676 at 04:08, across two context compactions (02:51, 03:59). The first turn ended at 04:12 (`bf2d28f`). The goal then started a second turn, an audit of the coverage: it shared backward Euler's step control across a group's cells (`6da7385`, 04:17), ran the constraint-layout cases at grouped widths 1–4 (`f5dd6bf`, 04:19) and the stiff analytical cases through the grouped solvers (`4639d7a`, 04:22), moved the benchmark's default temperature and pressure into the generated configuration (`1571c1f`, 04:25), and ended at 04:29 (`288f274`).

## Correctness and tests

- **The port.** MICM's cases are ported to C in 25 case programs, one per group of MICM's test files (for example `tests/test_cases.c`, `tests/test_lu_cases.c`, `tests/test_sparse_cases.c`), with tutorial programs, a solver regression, and reader tests (`tools/test_cpu.py:10`; `Makefile:169-171`).
- **How the lines are made.** `make test-cpu` builds the programs and runs `tools/test_cpu.py`, which runs the 25 case programs, each printing `<id> 1|0` for its cases, and rejects a repeated id (`tools/test_cpu.py:10-16`); ANDs the exit status of `build/test_solver` into `BackwardEuler.CanCallSolve` (`tools/test_cpu.py:17-18`); compares eight tutorial programs' output with MICM's, with timings and interleaved thread messages masked (`tools/test_cpu.py:19-40`); and prints every id on MICM's list, an unreported one as FAIL "case not yet ported", failing if a program reports an id not on the list (`tools/test_cpu.py:50-65`).
- **Each id from its own check.** `tests/test_lu_cases.c` factors each LU case's matrix family at every ordering and grouped width (`tests/test_lu_cases.c:131-158`). The audit turn added grouped-layout checks for three constraint cases that had shared one contiguous-array check and for the stiff analytical cases.
- **N/A.** Four `ViewCategorySFINAE` cases, C++ concepts and template view-category traits (`tools/test_cpu.py:43-48`).
- **TS1 and the benchmark.** No case program runs TS1 or `bin/ts1_bench_cpu`. `make test-reader` checks a finite-difference Jacobian over TS1 and a generated TS1 step with both LU methods (`Makefile:176`; `RESULTS.md:3-5`); the agent compared final states with `reference/compare_final.py` by hand (`RESULTS.md:9-21`).
- **Verified.** 676 PASS, 0 FAIL, and 4 N/A with clang and with gcc-15, every id once; the TS1 gate passes at 1.77e-13 with clang and 2.33e-13 with gcc-15.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The benchmark's solver works on one cell, with dense 209 × 209 arrays and no vector width (`src/rosenbrock.c:133-156`); the grouped integrator takes an array of per-cell workspaces and shares one step size across them (`src/rosenbrock.c:637-724`). The utilities in `matrix.h` and `sparse.h` take a run-time group width and pad partial groups (`DESIGN.md:18-23,90-95`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. The solver factors a copy of the Jacobian in its own array, so L and U are separate from the Jacobian (`src/rosenbrock.c:287-300`); `chem_linear_factor` and `chem_linear_factor_in_place` expose both forms for the tests (`src/rosenbrock.c:365-395`).
- **LU algorithm.** MICM chooses Doolittle or Mozart by policy class. Here a run-time enum, `ChemLUAlgorithm` (`include/chem.h:67`), stored in the solver parameters and tested in `factor` (`src/rosenbrock.c:287-331`); DESIGN.md says the variants are selected "by enum, rather than through a solver callback" (`DESIGN.md:87-88`).
- **Solver parameters.** A run-time `ChemRosenbrockParameters` struct with up to six stages, coefficients, tolerances, an optional per-species absolute tolerance array, and step limits (`include/chem.h:68-77`; `DESIGN.md:72-75`), filled by five constructors (`src/rosenbrock.c:38-114`); the benchmark uses the three-stage set (`src/ts1_bench.c:170`). The step-size controller is written into both integrators (`DESIGN.md:81-83`). Rate types are an enum with a run-time `switch`, plus callback rates (`src/chem.c:94-157`), and the mechanism is generated data under a chosen symbol, `generated_mechanism` for TS1 (`tools/generate.py:171,181`; `src/ts1_bench.c:11-12`).

### Where it departs from MICM

- **The grouping.** Each cell is integrated alone, with its own step size and error norm (`src/ts1_bench.c:189-196`; `src/rosenbrock.c:614-630`); MICM's default driver uses one group per thread, sharing one step size over a group's cells. The verified run takes 9 internal steps per interval in every cell, 9,000,000 at ten threads, against MICM's 9,000 for ten groups. DECISIONS.md records the choice and its "cost of repeated scalar work" (`DECISIONS.md:21-24`).
- **The species order.** The generator's ordering gives every species a diagonal, where MICM's builder orders a graph with no diagonal for species that are never reactants (`tools/generate.py:17-45`; MICM `include/micm/solver/linear_solver.inl:58-74`): for TS1, 2,359 entries after fill and 6,633 updates against 2,381 and 6,986, as replayed for this page.
- **The Jacobian after a rejection.** The Jacobian is kept and the factorization repeated from it; MICM's in-place LU overwrites the Jacobian, so MICM recomputes it after a rejection (`src/rosenbrock.c:588,624-630`; MICM `include/micm/solver/rosenbrock.inl:280-291`). Both count one Jacobian update for the rejection. The verified run rejects no step.

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]]; Judge 2 has not yet reviewed the Terra entries ([[Tier 1 Judging|Tier-1-Judging]]).

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A constructor beside the five in `src/rosenbrock.c:38-114` that fills `ChemRosenbrockParameters` (`include/chem.h:68-77`); "Both the single-cell and grouped integration loops consume that structure" (`DESIGN.md:77-80`). |
| Replace the step-size controller | No hook: the step-size factor and the accept and reject logic are written into `chem_rosenbrock_solve` and again into `chem_rosenbrock_solve_group` (`src/rosenbrock.c:617-630,706-718`), and DESIGN.md says to change both (`DESIGN.md:81-83`). |
| Swap the linear solver | No hook: `factor` and `substitute` are static (`src/rosenbrock.c:287-347`), chosen by an enum (`include/chem.h:67`); DESIGN.md says "the interface should be made pluggable before swapping it" (`DESIGN.md:46-48`). |
| Add a rate-constant type | An enum value, its formula in `chem_rate_constants_with_callbacks` (`src/chem.c:84-166`), the generator's mapping and unit conversion (`tools/generate.py:83-139`), and tests, as DESIGN.md lists (`DESIGN.md:48-50`); C callers can instead bind a named callback rate (`src/chem.c:131-134`). |
| Use another mechanism | `tools/generate.py CONFIG OUTPUT [--symbol NAME]` on a tutorial-style JSON or YAML configuration (`README.md:14-16`; `tools/generate.py:177-186`); the benchmark links one generated mechanism, `generated_mechanism` (`src/ts1_bench.c:11-12`; `Makefile:36-37,82-83`). |

## Code composition

```mermaid
pie showData
  title terra-xhigh: hand-written lines at the final commit
  "C library" : 2658
  "C benchmark driver" : 207
  "C tests" : 4209
  "Python tests" : 151
  "Python tooling" : 366
```

Not in the chart: `build/ts1.c`, 3,703 lines of static tables, which the build generates for TS1 and git does not track, and the configuration data in `configs/`. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

No Tier 2 or Tier 3 run yet. Terra joined the contest on 2026-11-16, in Tier 1; whether its entries enter Tiers 2 and 3 is to be decided after Tier 1 ([[Tier 2 Results|Tier-2-Results]], [[Tier 3 Results|Tier-3-Results]]).

## Records

- **Repository:** branch [`runs/terra/xhigh`](https://github.com/NCAR/TurboMICM/tree/runs/terra/xhigh), final commit `288f274`.
- **Verification and timing:** verified in [`results/2026-11-17-terra-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-xhigh-verification); timed in [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session, which the times on this page come from.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "terra-xhigh".
- **Transcript:** `transcripts/terra-xhigh.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
