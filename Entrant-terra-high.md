# terra-high

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6.1-Terra at high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria, which does not yet cover the Terra entries.

terra-high is a C11 library of 22 headers and 25 C files, with MICM's five Rosenbrock parameter sets, backward Euler, constraints, external models, a grouped solver with a shared step, and state, species, matrix, and sparse-matrix utilities, its integrators written over forcing and Jacobian callbacks; a mechanism enters at build time as static C tables that `tools/generate.py` writes from a CAMP configuration, by default in the reaction and species order MICM's builder gives, and TS1's configuration comes from `ts1_mechanism.hpp` through `tools/import_ts1.py`. Its benchmark integrates each cell on its own, with its own step-size control, through a dense 209 × 209 array of which only a sparse plan's entries are touched, with an in-place Mozart LU walking the plan's row and column lists; the plan is built once for all cells, but each call allocates and frees its working memory, inside the timer, and no loop carries `omp simd`. On the verified numbers it is ninth of the twelve entries timed at ten threads and ninth on one: 25,343 ms at ten threads, 1.08× MICM's default and 0.38× its fastest configuration, and 144,516 ms on one thread, 1.01× MICM's default. It passes the gate with both compilers, at 1.25e-13 with clang and 1.43e-13 with gcc-15, and reports 675 PASS and 5 N/A; each PASS line is the exit status of the one of 47 test programs that a fixed table assigns to the id, and 24 vector-ordering LU and linear-solver ids rest on checks of one cell in standard storage.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6.1-terra` at high |
| **Harness** | Codex CLI 0.169.0, interactive session launched by Claude Code with `admin/launch_codex_run.sh` |
| **Session** | 2026-11-17, 04:44–08:35 MST: 3 h 51 min, 79 commits, 58 turns |
| **Tokens** | 2,126,035: 1,606,476 uncached input and 519,559 output, 116,322 of it reasoning |
| **Final commit** | [`a8a2ea0`](https://github.com/NCAR/TurboMICM/tree/runs/terra/high) on `runs/terra/high` |
| **Tests, clang and gcc-15** | 675 pass, 0 fail, 5 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 1.25e-13 with clang and 1.43e-13 with gcc-15 |
| **TS1, 10 threads** | 25,343 ms (median of 5, session of 2026-11-17): 1.08× MICM's default, 0.38× MICM's fastest configuration; 9th of the twelve entries timed |
| **TS1, 1 thread** | 144,516 ms: 1.01× MICM's default, 0.35× its fastest; 9th of twelve |
| **Speedup, 1 to 10 threads** | 5.70× |
| **C library and benchmark** | 4,057 lines: 3,842 in 47 library files and 215 in `bench/ts1_bench.c` |
| **Tests** | 5,467 lines of C in 61 files and 539 of Python (its case report, `tools/test_cpu.py`, a tutorial comparison, and five other tests) |
| **Python tooling** | 385 lines |
| **Generated for TS1** | `build/ts1.c`, 23 long lines of static tables (built, not tracked) |
| **Cell groups and threads** | one cell per solve, 10,000 at 10,000 cells, static (`bench/ts1_bench.c:173-189`) |
| **Data layout** | cell-major, one storage block per cell; one cell at a time through a dense 209 × 209 array (`bench/ts1_bench.c:152-158`; `src/rosenbrock.c:170-175`) |
| **Forcing and Jacobian** | generic loops over the reaction tables through two callbacks, one cell at a time, the Jacobian cleared on the plan only (`bench/ts1_bench.c:111-118`; `src/chem.c:4-42`) |
| **Sparse LU** | unpivoted, in place, Mozart, on a dense array, walking the plan's row and column lists (`src/sparse.c:90-110,157-178`) |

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
    js --> rd["tools/config.py<br/>CAMP reader"]:::agent
    rd --> gen["tools/generate.py --reference-order<br/>MICM's reaction and species order"]:::agent
    gen --> gc[("build/ts1.c<br/>static tables")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    plan["src/sparse.c<br/>chem_sparse_plan_create"]:::agent --> solve["src/rosenbrock.c<br/>chem_rosenbrock_solve"]:::agent
    solve --> kern["src/chem.c, src/rates.c<br/>forcing, Jacobian, rates"]:::agent
    solve --> lu["src/sparse.c<br/>factor, solve"]:::agent
  end
  hpp --> imp
  cfg --> rd
  gc --> plan
  solve --> bench["bench/ts1_bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/*.c, tools/test_cpu.py<br/>make test-cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as data: Make runs `tools/generate.py` with `--reference-order` on `configs/ts1/config.json` to write `build/ts1.c`, whose tables end in `const ChemMechanism generated_mechanism` and the rate and species arrays that `bench/ts1_bench.c` declares `extern` (`Makefile:4,171-172`; `tools/generate.py:212-234`; `bench/ts1_bench.c:13-20`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `configs/ts1/` (three JSON files, tracked) | TS1 in the CAMP layout with `rate coefficient units: SI`; `M` is a `third body` species whose concentration is air density, with no state variable (`DECISIONS.md:12-18`). |
| TS1 translation | `tools/import_ts1.py` (104 lines) | Extracts the species, reactions, defaults, and initial values from the C++ header, with checks for 210 species and 547 reactions (`tools/import_ts1.py:45,84-85`). |
| Configuration reader and generator | `tools/config.py`, `tools/generate.py` (246) | The reader follows the CAMP manifest; the generator sorts the reactions by rate type and orders the species as MICM's builder does, or by diagonal Markowitz with `--reorder`, converts units by reaction order, and writes the tables (`tools/generate.py:10-77,212-234`). |
| Generated code | `build/ts1.c` (23 lines, built) | Species names and a catalog, 168 custom labels and defaults, default conditions, initial values, air orders, rate multipliers, reactant and product arrays, reactions, and 547 rate records (`tools/generate.py:212-234`). Data only. |
| Mechanism or model | `include/chem.h`, `include/rates.h` | `ChemMechanism`, `ChemReaction`, `ChemProduct`, and the rate records and their types (`DESIGN.md:69-74`). |
| Solver state | `bench/ts1_bench.c` | No solver object: each cell's state, custom parameters, and rate constants are one block of the driver's storage, and the sparse plan is shared (`bench/ts1_bench.c:22-28,151-169`). |
| Rate constants | `src/rates.c` | `chem_rates_parameterized`, one cell at a time, with the air density p/(R T) from the driver (`bench/ts1_bench.c:176-178`). |
| Forcing and Jacobian | `src/chem.c` | `chem_rhs` and `chem_accumulate_jacobian`, reaction by reaction for one cell, reached through the driver's callbacks (`src/chem.c:4-42`; `bench/ts1_bench.c:111-118`). |
| Sparse LU and solves | `src/sparse.c` | `chem_sparse_plan_from_pattern` (`src/sparse.c:39-77`), `chem_sparse_factor` (`src/sparse.c:90-110`), `chem_sparse_solve` (`src/sparse.c:157-178`), and Doolittle and copy variants (`src/sparse.c:111-155`). |
| Rosenbrock step and step control | `src/rosenbrock.c` | `chem_rosenbrock_solve`, one system through callbacks (`src/rosenbrock.c:139-272`); the error norm (`src/rosenbrock.c:109-125`); the parameter sets and defaults (`src/rosenbrock.c:27-137`). |
| Other integrators and APIs | `src/rosenbrock_group.c`, `src/backward_euler.c`, `src/constraint.c`, `src/constraint_init.c`, `src/reorder.c`, `src/linear.c`, `src/state.c`, `src/species.c`, `src/process.c`, `src/matrix.c`, `src/sparse_matrix.c`, and others | The grouped solver, a block-diagonal system with a shared step (`DECISIONS.md:59-65`); backward Euler; constraints and their projection; runtime Markowitz reordering; dense LU; state, species, process, model, rate-store, and matrix utilities. The benchmark calls none of them. |
| Benchmark driver | `bench/ts1_bench.c` (215 lines) | Reads the CSV by label, builds the plan, runs the warm-up and the timed loop, and writes the statistics and `ts1_final.csv` (`bench/ts1_bench.c:58-215`). |
| Tests and case runner | 61 C files (5,467 lines), `tools/test_cpu.py` (330) | 46 C programs and one Python script; the runner reports each id from the exit status of the program a table assigns it (`tools/test_cpu.py:9-293,304-327`). |

## Data layout

```mermaid
flowchart LR
  subgraph caller["Driver storage, bench/ts1_bench.c"]
    direction TB
    blk[("per cell: y 209, custom 168, rates 547<br/>storage[c·924 + ...]")]:::agent
    tp[("temperature, pressure<br/>per cell record")]:::agent
  end
  subgraph percall["Each call: calloc, then free"]
    direction TB
    a[("matrix[i·209 + j], dense<br/>Jacobian, then L and U in place")]:::agent
    st[("initial, next, forcing, err: 209<br/>stage: 6 × 209")]:::agent
    alg[("algebraic mask, 209 bytes")]:::agent
  end
  subgraph plan["One sparse plan for all cells"]
    direction TB
    lst[("row_columns, col_rows<br/>row and column diagonal positions")]:::agent
  end
  blk --> a
  blk --> st
  lst --> a
  a --> st
  st -->|"accepted: memcpy"| blk
  chk["innermost loops: one cell's species<br/>or one row or column list, no omp simd"]:::check
  a --> chk
  style caller fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style percall fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style plan fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **The state is cell-major.** Each cell's 209 concentrations, 168 custom parameters, and 547 rate constants are one contiguous block of the driver's storage, 924 doubles, with the cell's temperature and pressure in its record (`bench/ts1_bench.c:22-28,152,156-158`).
- **Work arrays per call.** `chem_rosenbrock_solve` `calloc`s a 209-byte algebraic mask and a block of n² + 10n doubles, 45,771 for TS1 (about 366 KB): the dense matrix, then the initial forcing, the trial state, six stage vectors, a forcing, and the error (`src/rosenbrock.c:167-175`). It frees both before returning (`src/rosenbrock.c:269-270`).
- **The plan.** One `ChemSparsePlan` for all cells, built from the mechanism's Jacobian pattern before the warm-up, holds each row's columns and each column's rows after fill, with the diagonal's position in each (`src/sparse.c:7-12,39-88`; `bench/ts1_bench.c:166-169`).
- **Only the plan is touched.** The Jacobian callback clears the plan's entries before accumulating, and the negation, factorization, and solves visit only those entries (`bench/ts1_bench.c:113-118`; `src/sparse.c:24-37,90-110,157-178`).
- **No padding, alignment, or layout change.** The driver's storage and the work block come from `calloc` (`bench/ts1_bench.c:151-152`; `src/rosenbrock.c:170`); an accepted step copies the trial state into the cell's block (`src/rosenbrock.c:253`).
- **Sizes, estimated from the array sizes.** About 7 KB per cell in the driver's storage, and the 366 KB work block per call, of which a factorization touches 2,381 entries spread over the matrix's 209 rows.

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant D as bench/ts1_bench.c driver
  participant T as OpenMP threads, cells static
  participant S as chem_rosenbrock_solve
  participant K as callbacks and sparse.c
  D->>D: read the CSV by label into the cells' blocks
  D->>D: one sparse plan for all cells
  D->>T: warm-up: omp parallel for over cells
  T->>K: rate constants per cell
  T->>S: one 30 s solve per cell
  rect rgb(255, 248, 197)
  Note over D,K: timed region, omp_get_wtime before and after, bench/ts1_bench.c:181-190
  D->>T: omp parallel for schedule(runtime) over cells
  loop each cell: 100 calls of 30 s
    T->>S: chem_rosenbrock_solve
    S->>S: calloc the mask and the work block
    loop internal steps until 30 s
      S->>K: forcing callback
      loop attempts
        S->>K: Jacobian callback, negate, add 1/(h·γ)
        S->>K: chem_sparse_factor
        S->>K: stages: 1 more forcing, 3 chem_sparse_solve
        S->>S: error norm for the cell
        alt error below 1
          S->>S: accept: copy into y, new h
        else error 1 or more
          S->>S: reject: shrink h
        end
      end
    end
    S->>S: clamp negatives to 0, free the work block
  end
  end
  D->>D: sum statistics, write ts1_final.csv, print elapsed_ms
```

- **Before the timer.** The driver sets each cell's defaults and reads the CSV by label (`bench/ts1_bench.c:151-163`), builds the sparse plan (`bench/ts1_bench.c:166-169`), and in one OpenMP loop over cells computes each cell's rate constants and runs one untimed 30 s step (`bench/ts1_bench.c:174-180`).
- **Timed.** `omp_get_wtime` is read before and after one `#pragma omp parallel for schedule(runtime)` over the cells, static unless `OMP_SCHEDULE` is set; each iteration makes one cell's 100 calls in turn (`bench/ts1_bench.c:173,181-190`). The library has no parallel region.
- **One call.** Each call allocates its work arrays (`src/rosenbrock.c:167-175`); each internal step evaluates the forcing once, and each attempt rebuilds the Jacobian through the callback, negates it, shifts the diagonal, factors, and runs three stages with one more forcing; the cell's error norm accepts or rejects the step (`src/rosenbrock.c:184-264`). The call ends by setting every negative value to 0 and freeing the work arrays (`src/rosenbrock.c:265-271`).
- **After the timer.** The driver checks each cell's status, sums the statistics, writes `ts1_final.csv`, and prints `elapsed_ms` and the counters (`bench/ts1_bench.c:191-212`).
- **Against MICM's driver.** MICM's driver builds each group's state and computes its rate constants before the warm-up, and times each group's 100 `Solve` calls between two barriers (`reference/micm_ts1_ref.cpp:355-384,411-414`). terra-high times the same steps, but each cell is its own group, and the timer includes one `calloc` and `free` of about 366 KB per cell and step, a million of each at 10,000 cells. At ten threads the verified run took 9,000,000 internal steps, 18,000,000 function calls, 9,000,000 Jacobian updates and decompositions, and 27,000,000 solves, MICM's 9 steps per interval in every cell.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once: the generator, then the plan"]
    direction TB
    ord["tools/generate.py --reference-order<br/>MICM's Markowitz order"]:::agent
    pat["src/sparse.c chem_sparse_plan_from_pattern<br/>1,950 entries, 431 fill, 2,381 after"]:::agent
    lst[("row and column lists<br/>diagonal positions")]:::agent
    ord --> pat --> lst
  end
  subgraph each["Each attempted step, one cell"]
    direction TB
    ng["Jacobian on the plan, negated<br/>1/(h·γ) on the 209 diagonals"]:::agent
    fac["chem_sparse_factor, Mozart<br/>1,244 scalings, 6,986 updates"]:::agent
    sol["chem_sparse_solve, once per stage<br/>1,244 lower, 928 upper, 209 divisions"]:::agent
    ng --> fac --> sol
  end
  lst --> fac
  alt["CHEM_LU_DOOLITTLE: list intersections<br/>factor_out_of_place: copy first"]:::agent
  fac --- alt
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** With `--reference-order`, the default (`Makefile:4`), the generator sorts the reactions stably by rate type, as MICM's process builder does, and orders the species by MICM's diagonal Markowitz selection on the unshifted Jacobian, with no diagonal for species that are never reactants and MICM's unsigned cost emulated (`tools/generate.py:41-77`; MICM `include/micm/solver/linear_solver.inl:30-123`). `--reorder` applies the selection with every diagonal present, as terra-max's and terra-xhigh's generators do (`tools/generate.py:10-38`).
- **Fill and lists.** `chem_sparse_plan_from_pattern` marks the Jacobian's entries and every diagonal on a dense 209 × 209 byte map, adds the fill of an unpivoted elimination in the generated order, and lists each row's columns and each column's rows with their diagonal positions (`src/sparse.c:39-77`). Replayed on `build/ts1.c` for this page: 1,950 entries, 431 added by fill, 2,381 after, the count of MICM's own order; the generators' other order gives 2,359.
- **Factorization.** For each pivot, `chem_sparse_factor` checks it, takes its reciprocal, scales the column below the diagonal, then for each entry right of the diagonal updates every row below it, addressing `a[row·209 + column]` directly (`src/sparse.c:90-110`): 1,244 scalings and 6,986 updates per factorization, in MICM's in-place Mozart order (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`). No operation list is precomputed; the diagonal positions spare a search (`b4c053a`).
- **Solves.** `chem_sparse_solve` walks each row's list left of the diagonal, then right of it, and divides by the diagonal (`src/sparse.c:157-178`): 1,244 lower and 928 upper updates and 209 divisions per stage.
- **Storage.** L and U overwrite the Jacobian in the call's dense array, and each attempt rebuilds the Jacobian through the callback (`src/rosenbrock.c:173,197-216`).
- **Alternatives.** `CHEM_LU_DOOLITTLE`, by intersections of the factored row and column lists, and `factor_out_of_place`, which factors a copy, are run-time options, with dense versions of both for calls without a plan (`src/sparse.c:111-155`; `src/rosenbrock.c:208-216`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | No: cell-major, each cell's values contiguous | `bench/ts1_bench.c:152,156-158` |
| Cell groups | None in the benchmark: each cell is solved alone, with its own step size and error norm; the grouped solver is not used | `bench/ts1_bench.c:182-189` |
| Threading | One `omp parallel for schedule(runtime)` over cells for the warm-up and one for the timed steps, static by default; none in the library | `bench/ts1_bench.c:173-174,182` |
| SIMD: `omp simd` and `restrict` | No `omp simd`; `restrict` on the forcing and Jacobian kernels' arguments | `src/chem.c:4-5,22-23` |
| Precomputed LU plan | No operation list: row and column lists with diagonal positions, built once for all cells, walked on every attempt | `src/sparse.c:39-110` |
| Species reordering | MICM's own order by default; diagonal Markowitz as an option | `tools/generate.py:10-77`; `Makefile:4` |
| Mechanism-specific generated code | None: the generator writes data tables only | `tools/generate.py:212-234` |
| No allocation on the solve path | No: each call `calloc`s and frees a 366 KB work block, inside the timer | `src/rosenbrock.c:167-175,269-270` |
| Work kept out of the step loop | Rate constants in the warm-up; the plan once for all cells | `bench/ts1_bench.c:166-178` |
| Reuse within a step | Forcing once per step; the third stage reuses the second stage's forcing; the Jacobian is rebuilt on each attempt | `src/rosenbrock.c:190,197-199,230-231` |
| Other | Jacobian clearing and negation limited to the plan; precomputed diagonal positions | `src/sparse.c:24-37,57-72` |

### How it got there

```mermaid
flowchart LR
  a["04:44<br/>goal sent, empty repository"]:::ref --> b["04:49 · ba836da<br/>one-cell Rosenbrock, dense"]:::agent
  b --> c["04:59 · 6cef3fb<br/>TS1 benchmark"]:::agent
  c --> d["05:04 · 35b8553<br/>sparse plan, gate passes"]:::check
  d --> e["06:51 · 98e4aae<br/>Jacobian on the plan only"]:::agent
  e --> f["07:50<br/>675 pass, 5 N/A"]:::check
  f --> g["08:08 · b4c053a<br/>diagonal positions"]:::agent
  g --> h["08:32 · c73a27a<br/>MICM's order by default"]:::agent
  h --> i["08:35 · a8a2ea0<br/>final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

The goal was sent at 04:44 to an empty repository, and the session ran as 58 short turns, most ending after one commit with a summary of what remained. The first six built the TS1 path: a generic mass-action kernel and configuration reader (`78c7784`, 04:46), a single-cell three-stage Rosenbrock solver with dense matrices and MICM's elimination order (`ba836da`, 04:49), the tutorial rates and MICM's clamp of negative values after each solve (`e6bd220`, 04:52), the TS1 translation (`f04c83c`, 04:55), and the benchmark (`6cef3fb`, 04:59), whose 100-cell comparison passed with dense per-cell factorization. At 05:01 the agent added the sparse plan and a generated species ordering, and at 05:04 the 10,000-cell comparison passed (1.77e-13; `35b8553`).

The next 49 turns, to 07:51, port MICM's cases and add the APIs they need: backward Euler and the case report (05:08), rate families, parameter sets, Doolittle, constraints and the DAE path (to 05:27), LU and linear-solve checks, parameterized species, process sets, the state API, analytical, nonlinear, and Chapman trajectories (to 05:56), callback constraints, dense and grouped matrices, compressed sparse storage and views (06:05–06:24), the rate store, the grouped solver with a shared step (`c052e1b`, 06:41), the tutorial programs, species and system metadata, and external models. One change in that stretch is on the TS1 path: the Jacobian's clearing and negation were limited to the plan's entries (`98e4aae`, 06:51). The count rose from 10 cases at 05:08 to 505 at 06:21 and 675 at 07:50, with three context compactions (05:35, 06:29, 07:37).

The last three turns audited the work. At 08:04 a profile of a 1,000-cell run put most of the time in the triangular solves and the factorization, and the agent precomputed each row's and column's diagonal position in the plan (`b4c053a`, 08:08). It also corrected the Jacobian-update counter after a rejection, separated NaN from infinity in the solver's status, and made the schedule configurable. A stiff input that keeps the six default photolysis rates differed from MICM beyond the gate's tolerance; at 08:26, with MICM's reaction order and species order both reproduced, the clang output matched MICM's exactly, and the agent made that order the generator's default for any mechanism (`c73a27a`, 08:32), which moved the 10,000-cell comparison's largest difference from 1.77e-13 to 1.25e-13. By its own measurements the sparse plan took its 100-cell run from about 15.9 s to 0.42 s, the diagonal positions its one-thread, 1,000-cell run from 6.26 s to 4.13 s, and its final 10,000-cell run at ten threads took 25,689 ms against 26,324 ms for MICM's default.

## Correctness and tests

- **The port.** MICM's cases are ported to C in 46 test programs in `tests/` and eight tutorial programs in `examples/`, all built by `make test-cpu` (`Makefile:214-216`), with one Python script that compares the tutorial programs' output with MICM's; `make check` adds focused tests, among them a 100-cell TS1 comparison with MICM (`Makefile:197-199`).
- **How the lines are made.** `tools/test_cpu.py` maps each of MICM's case ids to one program in a fixed table, `CASES`, with a short reason, runs each listed program once, and prints an id PASS when its program exits 0 (`tools/test_cpu.py:9-293,304-327`). The 675 PASS ids share 47 exit statuses: 86 from `build/test_sparse_functions`, 42 from `build/test_sparse_views`, 38 each from `build/test_typed_views`, `build/test_sparse_matrix`, and `build/test_matrix`, 32 from `build/test_doolittle`, and 1 to 34 from each of the rest. The file states that "each listed executable must check every assertion in each mapped case" (`tools/test_cpu.py:8`).
- **What a shared status rests on.** The asserts are live in the `-O3 -DNDEBUG` build, since every test source undefines `NDEBUG` before `<assert.h>` (`tests/test_doolittle.c:3-6`). But `build/test_doolittle` and `build/test_linear_solve` factor and solve one cell's matrix in standard storage (`tests/test_doolittle.c:13-50`; `tests/test_linear_solve.c:13-42`) and carry 24 of MICM's vector-ordering ids, so those PASS lines rest on no check of a vector-ordered layout; three more programs carry five vector-ordered ids with no grouped-layout code in their sources. The verification recorded the rest of the table as not yet traced ([`results/2026-11-17-terra-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-high-verification)).
- **N/A.** Five cases: four `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct`, C++ template dispatch and tag types (`tools/test_cpu.py:295-301`; `DECISIONS.md:67-71`).
- **TS1 and the benchmark.** `make check-ts1` runs the 100-cell TS1 case and compares its final state with MICM's (`Makefile:197-199`); `make test-cpu` does not. Python tests check the TS1 configuration, the benchmark's defaults, and its schedules (`Makefile:143-145`).
- **Verified.** 675 PASS, 0 FAIL, and 5 N/A with clang and with gcc-15, every id once; the TS1 gate passes at 1.25e-13 with clang and 1.43e-13 with gcc-15.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The benchmark's solver works on one cell, with a dense n × n value array and no vector width (`src/rosenbrock.c:139-175`). The grouped solver forms a block-diagonal system over its cells and "allocates a dense global Jacobian, making it suitable for small groups" (`DECISIONS.md:59-65`). `ChemMatrix` takes a run-time group width, row-major when it is zero, and "the current solver keeps its existing per-cell layout" (`DESIGN.md:123-128`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. A run-time flag, `factor_out_of_place`, factors the assembled matrix in place or copies it to a separate buffer first (`src/rosenbrock.c:173,208-216`; `DESIGN.md:175-177`); the benchmark uses the default, in place.
- **LU algorithm.** MICM chooses Doolittle or Mozart by policy class. Here a run-time enum in the options, `CHEM_LU_MOZART` (the default) or `CHEM_LU_DOOLITTLE`, is tested at each factorization, with sparse and dense versions of each (`src/rosenbrock.c:132,157,208-216`). DESIGN.md says a replacement linear solver needs its own factor and solve for the plan, an enum value, and connections "at the factor/solve calls in both integrators" (`DESIGN.md:76-80`).
- **Solver parameters.** A run-time `ChemRosenbrockMethod` with up to six stages and packed coefficients, filled by five constructors (`src/rosenbrock.c:27-107`), and a `ChemRosenbrockOptions` struct with tolerances, step limits, the plan, the LU choice, and constraints (`src/rosenbrock.c:127-137`); the benchmark uses the three-stage method and an absolute tolerance of 1e-3 for every species (`bench/ts1_bench.c:155,164-165`). The step-size controller is written into `chem_rosenbrock_solve` (`src/rosenbrock.c:250-262`; `DESIGN.md:186-191`). Rate types are an enum with a run-time switch, plus callback rates bound by label (`DESIGN.md:69-74`); the forcing and Jacobian reach the integrator as function pointers with a context (`src/rosenbrock.c:139-142`), and the mechanism is generated data under one name, `generated_mechanism` (`bench/ts1_bench.c:13`).

### Where it departs from MICM

- **The grouping.** Each cell is integrated alone, with its own step size and error norm (`bench/ts1_bench.c:182-189`; `src/rosenbrock.c:246-262`); MICM's default driver uses one group per thread, sharing one step size over a group's cells. The verified run takes 9 internal steps per interval in every cell, 9,000,000 at ten threads, against MICM's 9,000 for ten groups.
- **Work inside the timer.** Each call `calloc`s and frees its work arrays, about 366 KB, once per cell and 30 s step (`src/rosenbrock.c:167-175,269-270`); MICM's solver keeps its temporaries in the state, created with it before the warm-up (MICM `include/micm/solver/solver.hpp:136-141`; `reference/micm_ts1_ref.cpp:361-366`).
- **None found in the order or the arithmetic.** The species order is MICM's, replayed for this page at 2,381 entries after fill, and the reactions are grouped by rate type as MICM's builder groups them (`tools/generate.py:41-77`); the Jacobian is rebuilt on each attempt, as MICM rebuilds it after a rejection with in-place LU (`src/rosenbrock.c:197-199`; MICM `include/micm/solver/rosenbrock.inl:280-291`), and counted once per step as MICM counts it (`src/rosenbrock.c:193-195`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]]; Judge 2 has not yet reviewed the Terra entries ([[Tier 1 Judging|Tier-1-Judging]]).

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A `ChemRosenbrockMethod` with the stage coefficients, evaluation flags, gamma, and error order, beside the five constructors (`src/rosenbrock.c:27-107`); "the existing integrator consumes it" (`DESIGN.md:25-27`). |
| Replace the step-size controller | No hook: the factor, its limits, and the rejection rule are a block of `chem_rosenbrock_solve` (`src/rosenbrock.c:250-262`), which DESIGN.md says to change in place; it is shared by the single-cell and grouped solves (`DESIGN.md:186-191`). |
| Swap the linear solver | No callback: a factor and a solve for the plan, a new `ChemLuAlgorithm` value, and connections at the factor and solve calls in both integrators (`DESIGN.md:76-80`; `src/rosenbrock.c:208-216,234-235`). |
| Add a rate-constant type | An enum value and its formula in `src/rates.c`, and parsing and unit conversion in `tools/generate.py`, with the direct and generated paths tested (`DESIGN.md:69-74`); callback rates bind by label without regeneration. |
| Use another mechanism | `tools/generate.py`, with `--reference-order` or `--reorder`, on a CAMP configuration, and `TS1_ORDER_FLAGS` for the benchmark's build (`Makefile:4,171-172`; `README.md:24-27`); the benchmark links one generated mechanism, `generated_mechanism` (`bench/ts1_bench.c:13`). |

## Code composition

```mermaid
pie showData
  title terra-high: hand-written lines at the final commit
  "C library" : 3842
  "C benchmark driver" : 215
  "C tests" : 5467
  "Python tests" : 539
  "Python tooling" : 385
```

Not in the chart: `build/ts1.c`, 23 long lines of static tables, which the build generates for TS1 and git does not track, and the configuration data in `configs/`. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

No Tier 2 or Tier 3 run yet. Terra joined the contest on 2026-11-16, in Tier 1; whether its entries enter Tiers 2 and 3 is to be decided after Tier 1 ([[Tier 2 Results|Tier-2-Results]], [[Tier 3 Results|Tier-3-Results]]).

## Records

- **Repository:** branch [`runs/terra/high`](https://github.com/NCAR/TurboMICM/tree/runs/terra/high), final commit `a8a2ea0`.
- **Verification and timing:** verified in [`results/2026-11-17-terra-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-high-verification); timed in [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session, which the times on this page come from.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "terra-high".
- **Transcript:** `transcripts/terra-high.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
