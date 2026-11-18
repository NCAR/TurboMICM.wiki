# luna-max

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6-Luna at max effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

luna-max is a C11 library (`include/kinetics.h`) with MICM's three-stage Rosenbrock method as its default, two-, four- and six-stage parameter sets, a backward Euler step, and DAE constraints; a mechanism enters as a MICM YAML or JSON configuration, or as the entry's own JSON for TS1, and `tools/generate_c.py` turns it into static C tables. Its TS1 path keeps the shape of MICM's default run: cell-major arrays (MICM's standard ordering), one group of cells per thread, and one OpenMP loop over the groups, here inside the library and entered once per 30 s step. Within a group it takes the cells one at a time through assembly, factorization and all three stages, on a per-thread copy of the Jacobian, with an unpivoted elimination that walks the sparsity lists at run time; it has no `omp simd`, `restrict` or generated arithmetic, and the one change the session made for speed was the generator's diagonal Markowitz species order. On the verified numbers it is 11th of the twelve entries timed: 31,541 ms at 10 threads, 0.86× MICM's default and 0.30× MICM's fastest configuration, doing the same solver work as MICM's default. Of its 680 case ids, 363 run one of seven shared checks, and `regression:RosenbrockRegression.FlowTube` reports the 100-cell TS1 comparison with MICM.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6-luna` at max |
| **Harness** | Codex CLI 0.163.0, interactive session launched by Claude Code with `admin/launch_codex_run.sh` |
| **Session** | 2026-10-19, 19:14–21:05 MDT: 1 h 50 min, 5 commits, two turns |
| **Tokens** | 2,918,597: 2,262,991 uncached input and 655,606 output, 354,791 of it reasoning |
| **Final commit** | [`da2d722`](https://github.com/NCAR/TurboMICM/tree/runs/luna/max) on `runs/luna/max` |
| **Tests, clang and gcc-15** | 671 pass, 0 fail, 9 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 2.78e-13 with clang and 2.2e-13 with gcc-15 |
| **TS1, 10 threads** | 31,541 ms (median of 5, session of 2026-11-17): 0.86× MICM's default, 0.30× MICM's fastest configuration; 11th of the twelve entries timed |
| **TS1, 1 thread** | 182,483 ms: 0.80× MICM's default, 0.28× its fastest; 11th of twelve |
| **Speedup, 1 to 10 threads** | 5.79× |
| **C library and benchmark** | 4,275 lines: 3,903 in 14 library files and 372 in `src/benchmark.c` |
| **Tests** | 4,877 lines of C and 151 of Python |
| **Python tooling** | 505 lines |
| **Generated for TS1** | `build/ts1_model.c`, 950 lines of static tables (built, not tracked) |
| **Cell groups and threads** | one group per thread by default, 1,000 cells at 10 threads; a static `omp parallel for` over the groups inside `chem_solver_step` (`src/solver.c:829-832,980`) |
| **Data layout** | cell-major, `y[c·n + s]`, MICM's standard ordering; each cell taken through all stages before the next (`src/solver.c:686-751`) |
| **Forcing and Jacobian** | generic loops over the reaction tables, one cell at a time; Jacobian entries found through a dense 209 × 209 position map (`src/solver.c:247-287`) |
| **Sparse LU** | unpivoted right-looking elimination on a per-thread copy of the Jacobian, walking CSR and CSC lists at run time, with `fma` (`src/solver.c:326-382`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("test/tutorial/configs<br/>copied to examples/")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    tr["tools/translate_ts1.py<br/>run by hand"]:::agent --> js[("mechanisms/ts1.json<br/>committed")]:::agent
    js --> gen["tools/generate_c.py<br/>Markowitz order, C tables"]:::agent --> gc[("build/ts1_model.c<br/>const chem_model")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    kin["src/kinetics.c<br/>chem_rate_constant"]:::agent --> create["src/solver.c<br/>chem_solver_create"]:::agent
    create --> step["src/solver.c<br/>chem_solver_step, solve_group"]:::agent
    step --> rhs["src/solver.c<br/>evaluate_rhs, factor, solve_lu"]:::agent
  end
  hpp --> tr
  cfg --> gen
  gc --> create
  step --> bench["src/benchmark.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  step --> tests["tests: make test-cpu<br/>run_cases.py, bin/test_cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as C data: `tools/generate_c.py` writes it into `build/ts1_model.c` at build time, and `chem_solver_create` reads `chem_model`, builds the sparsity pattern, and computes every cell's rate constants (`src/solver.c:799-855`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `mechanisms/ts1.json`, `examples/` | TS1 as committed JSON, with `M` marked as a third body that has no state column (`tools/translate_ts1.py:39`; `tools/generate_c.py:197`); MICM's three tutorial configurations, copied unchanged (`README.md:45-47`) |
| TS1 translation | `tools/translate_ts1.py` | regular expressions over the species, reaction builders and `InitState` of `ts1_mechanism.hpp` (`tools/translate_ts1.py:20-121`), checking for 210 species and 547 reactions (`:43-44,101-102`); run by hand, not by the Makefile |
| Configuration reader and generator | `tools/generate_c.py` | `read_config` follows `camp-files`, expands integer reactant quantities and branched reactions, and converts Troe and ternary units (`tools/generate_c.py:43-151`); `markowitz_order` (`:165-192`); `compile_model` (`:195-339`); run by Make (`Makefile:43-44,131-138`) |
| Generated code | `build/ts1_model.c` | `static const` species, reaction, reactant, product and yield tables and one `const chem_mechanism chem_model` (`tools/generate_c.py:293-339`): 209 species, 547 reactions, 168 custom parameters |
| Mechanism or model | `include/kinetics.h` | `chem_reaction` and `chem_mechanism` (`include/kinetics.h:71-109`), and the global `chem_model` (`:120-121`) |
| Solver state | `src/solver.c` | the opaque `struct chem_solver`: rates, nine work vectors for all cells, per-thread LU workspace, sparse pattern (`src/solver.c:18-36`), built by `chem_solver_create` (`:799-855`) |
| Rate constants | `src/kinetics.c` | `chem_rate_constant`, a `switch` on the rate kind (`src/kinetics.c:24-114`); `chem_effective_rate_constant` multiplies by air density to the third-body power (`:116-125`) |
| Forcing and Jacobian | `src/solver.c` | `evaluate_rhs`: forcing and negative Jacobian for one cell (`src/solver.c:247-324`) |
| Sparse LU and solves | `src/solver.c` | `chem_make_pattern` (`src/solver.c:93-190`), `factor` (`:326-356`), `solve_lu` (`:358-382`), behind default callbacks (`:384-399`) |
| Rosenbrock step and step control | `src/solver.c` | `solve_group` (`src/solver.c:644-797`), `chem_normalized_error` (`:50-81`), `default_step_factor` (`:401-406`), parameter sets (`:408-604`); `chem_solver_step` runs the groups, then clamps (`:939-1029`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/constraint.c`, `src/matrix.c`, `src/state.c`, `src/species.c`, `src/system.c` | backward Euler (`src/backward_euler.c:35-117`); linear, equilibrium and callback constraints and their projection (`src/constraint.c:27-91,470-624`), attached by `chem_solver_set_constraints` (`src/solver.c:868-923`); strided views, compressed sparse matrices and dense LU (`src/matrix.c:8-239,241-522,524-599`); state, species and system objects |
| Benchmark driver | `src/benchmark.c` | CSV reader matching columns by name (`src/benchmark.c:74-211`) and `main` with warm-up, timed loop and output (`:259-372`), linked with `kinetics.o`, `matrix.o`, `constraint.o`, `solver.o` and the model (`Makefile:33`) |
| Tests and case runner | `tests/test_cpu.c`, `tests/test_programs.c`, `tests/test_example_runtime.c`, `tests/run_cases.py` | `make test-cpu` runs `tests/run_cases.py` (`Makefile:104-105`), which runs `bin/test_cpu` for the 680 ids and replaces ten rows with other programs' results (`tests/run_cases.py:108-147`) |

## Data layout

```mermaid
flowchart LR
  subgraph grp["One group: G cells, 1,000 at 10 threads"]
    direction TB
    y[("y[c·209 + s]<br/>209 × G, held by the caller")]:::agent
    k[("rates[c·547 + r]<br/>547 × G")]:::agent
    w[("work[v][c·209 + s]<br/>9 vectors × 209 × G")]:::agent
  end
  subgraph thr["Per thread, reused for each cell"]
    direction TB
    nj[("negative_jacobian[p]<br/>2,360 values")]:::agent
    lu[("lu[p], L and U packed<br/>2,360 values")]:::agent
  end
  subgraph shr["Shared, built once"]
    direction TB
    pos[("position[i·209 + j] gives p<br/>209 × 209 size_t")]:::agent
    lst[("CSR and CSC index lists<br/>2,360 entries each")]:::agent
  end
  y -->|"one cell row"| nj
  k -->|"one cell row"| nj
  pos --> nj
  nj -->|"memcpy, alpha on diagonal"| lu
  lst --> lu
  lu -->|"three stage solves"| w
  w -->|"accepted step: ynew rows"| y
  inner["Innermost loops stay in one cell:<br/>pivot row, reaction terms, species.<br/>No omp simd anywhere"]:::check
  lu --- inner
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style thr fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style shr fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **Concentrations** are the caller's array, one row per cell, `y[cell * n + species]` with n = 209 for TS1 (`src/benchmark.c:308,320`; `src/solver.c:687-688`); a group is a contiguous block of rows (`src/solver.c:983-988`).
- **Rate constants** are `rates[cell * nr + reaction]`, 547 per cell (`src/solver.c:691,837,850`). The **work vectors** are nine arrays over all cells in the same cell-major form, `work[vector][cell][species]` (`src/solver.c:14,83-86,838`): six stage vectors, of which the default method uses three, then `ynew`, the error estimate and a temporary.
- **The Jacobian and its factors** live in two `nnz`-long buffers per thread, 2 × 2,360 doubles for TS1, reused for every cell (`src/solver.c:655-656,839`). A nonzero's place is its CSR position, found through `position[row * n + column]`, a dense n × n `size_t` map (`src/solver.c:136,176-178,279`).
- **The group size** comes from `omp_get_max_threads()` at solver creation, one group per thread, unless `--group-size` sets a fixed size (`src/solver.c:823,829-832`; `src/benchmark.c:277-283,297-298`). Buffers come from `malloc` with no padding or alignment (`src/solver.c:837-839`).
- **No copies between layouts:** the copies are the negative Jacobian into the LU buffer (`src/solver.c:330`), one stage's forcing into the next (`:704,727`), and an accepted step's rows from `ynew` into `y` (`:775-776`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant B as src/benchmark.c main
  participant T as OpenMP threads
  participant S as solve_group
  participant K as evaluate_rhs, factor, solve_lu
  B->>B: read the CSV into cell-major arrays
  B->>B: chem_solver_create: pattern, fill, buffers, all rate constants
  B->>T: warm-up chem_solver_step, untimed
  rect rgb(255, 248, 197)
    Note over B,K: Timed with omp_get_wtime: STEPS calls of chem_solver_step
    loop each 30 s step
      B->>T: calloc group statistics, parallel for, schedule static
      T->>S: one group per thread
      loop internal steps until the 30 s are covered
        loop attempts until one is accepted
          loop each cell of the group
            S->>K: forcing and negative Jacobian at y
            S->>K: copy to lu, add alpha, factor
            S->>K: stage 1 solve, stage 2 forcing and solve, stage 3 solve
          end
          S->>S: one error norm over all cells of the group
          alt error below 1, or h below h_min
            S->>S: accept, copy ynew rows into y, next h from the controller
          else
            S->>S: reject, smaller h, repeat the attempt
          end
        end
      end
      T-->>B: implicit barrier at the end of the loop
      B->>B: sum statistics, serial clamp of negatives to zero, free
    end
  end
  B->>B: write ts1_final.csv, print elapsed_ms and statistics
```

- **Outside the timer:** reading the CSV, `chem_solver_create` (validation, sparsity and fill, allocation, and 5,470,000 rate constants), and one warm-up `chem_solver_step` (`src/benchmark.c:322-334`; `src/solver.c:809-853`); after it, `ts1_final.csv` and the printout (`src/benchmark.c:351-358`).
- **Inside the timer:** `STEPS` calls of `chem_solver_step` between two `omp_get_wtime` readings (`src/benchmark.c:216,335-350`). Each call `calloc`s two per-group arrays, runs one `omp parallel for schedule(static)` over the groups, sums the statistics, sets every non-positive concentration of all 10,000 cells to zero in one serial loop, and frees the arrays (`src/solver.c:972-1027`).
- **Threads and groups:** each thread takes one group per call and indexes its LU workspace by `omp_get_thread_num()` (`src/solver.c:989-995,655`); the loop's implicit barrier ends every 30 s step.
- **Each call on a group** covers the 30 s with one step size for the whole group: per attempt, each cell's forcing, Jacobian, factorization and three stages, then one error norm over the group's cells and the accept or reject decision (`src/solver.c:672-795`).
- **Against MICM's driver:** MICM's reference also builds its states and computes the rate constants (`UpdateStateParameters`) before one untimed warm-up solve, and times the steps between two barriers (`reference/micm_ts1_ref.cpp:358-371,411-414`). There each thread runs its groups through all the timed steps without meeting the others, and each `Solve` clamps its own group (`reference/micm_ts1_ref.cpp:372-383`; MICM `include/micm/solver/solver.hpp:93-94`). The verified solver work is the same: 9,000 internal steps at ten threads and 900 on one.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the solver is built"]
    direction TB
    ord["tools/generate_c.py markowitz_order<br/>species emitted in that order"]:::agent
    pat["chem_make_pattern<br/>1,950 nonzeros from the reactions"]:::agent
    fil["symbolic fill on a 209 × 209 byte map<br/>2,360 nonzeros, 410 of them fill"]:::agent
    idx[("CSR, CSC, diagonal,<br/>position map 209 × 209")]:::agent
    ord --> pat --> fil --> idx
  end
  subgraph each["Each attempted step, for each cell"]
    direction TB
    jac["evaluate_rhs<br/>4,255 Jacobian updates via position"]:::agent
    sh["factor: memcpy into lu,<br/>alpha added to 209 diagonals"]:::agent
    el["right-looking elimination<br/>1,153 divisions, 6,640 fma"]:::agent
    sv["solve_lu, three per attempt<br/>2,151 fma, 209 divisions each"]:::agent
    jac --> sh --> el --> sv
  end
  idx --> jac
  idx --> el
  alts["Alternatives: factor and solve callbacks,<br/>dense pattern with constraints,<br/>dense LU for backward Euler.<br/>No Doolittle, no operation list"]:::agent
  el -.-> alts
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering:** the generator picks a diagonal Markowitz order: at each pivot the cost (rows − 1)(columns − 1) over the remaining submatrix, with the fill of each choice added, and ties broken by the smaller row-plus-column count, then the index (`tools/generate_c.py:165-192`); it emits the species in that order (`:198-200`). MICM's `DiagonalMarkowitzReorder` uses the same cost and takes the first minimum (MICM `include/micm/solver/linear_solver.inl:62-74`).
- **Fill:** `chem_make_pattern` marks the diagonal and, for each reactant, the rows of the reaction's reactants and products on a dense n × n byte map, then eliminates symbolically in the given order (`src/solver.c:102-127`). Replaying it on `build/ts1_model.c` gives 1,950 nonzeros before fill and 2,360 after; these and the operation counts below come from that replay, not from the entry.
- **Storage:** CSR (`row_offsets`, `columns`), CSC (`column_offsets`, `rows`), the diagonal positions and the position map, with the values in CSR order (`src/solver.c:131-187`; `include/kinetics.h:160-170`). L and U share one array, apart from the Jacobian (`src/solver.c:330`).
- **Factorization:** `factor` adds alpha times the mass diagonal to the diagonal (`src/solver.c:331-332`), then for each pivot checks that it is finite and nonzero, walks its CSC column for the rows below, divides each by the pivot, and walks the pivot's CSR row to update the targets through `position` with `fma` (`:333-354`). For TS1 that is 1,153 divisions and 6,640 fused updates per factorization, reached by visiting 15,525 row entries.
- **Solves:** `solve_lu` walks every CSR row once forward and once backward, skipping the other triangle, with `fma`, and divides by the diagonal (`src/solver.c:358-382`): 2,151 fused updates and 209 divisions per solve.
- **Alternatives:** any `factor` and `solve` pair through the function pointers in `chem_rosenbrock_parameters` (`include/kinetics.h:174-181,208-210`; `src/solver.c:657-658`); with constraints, a dense n × n pattern in the same routines (`src/solver.c:885-918`); dense LU for backward Euler and the constraint projection (`src/matrix.c:558-599`). The sparse path has no Doolittle variant and no precomputed operation list.

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | No: cell-major, each cell's 209 species contiguous | `src/solver.c:687`; `include/kinetics.h:230` |
| Cell groups | One group per thread by default; `--group-size G` gives fixed groups; a group shares one step size and error norm | `src/solver.c:829-832,983-988,752-755`; `src/benchmark.c:277-283` |
| Threading | One static `omp parallel for` over the groups, inside the library, once per 30 s step | `src/solver.c:979-996` |
| SIMD: `omp simd` and `restrict` | Not used | `src/solver.c:980` is the library's only pragma |
| Precomputed LU plan | CSR, CSC and position lists built once; the elimination walks them per pivot, with no operation list | `src/solver.c:93-190,333-354` |
| Species reordering | Diagonal Markowitz order in the generator | `tools/generate_c.py:165-199` |
| Mechanism-specific generated code | None: the generated file holds data only | `tools/generate_c.py:293-339`; `DESIGN.md:100-101` |
| No allocation on the solve path | Two `calloc`s and `free`s per `chem_solver_step`; none per cell without constraints | `src/solver.c:972-973,1026-1027,288-295` |
| Work kept out of the step loop | Rate constants, sparsity and fill at solver creation | `src/solver.c:833,844-853` |
| Reuse within a step | One factorization for all three stages; the third stage reuses the second stage's forcing | `src/solver.c:705-708,726-727,737` |
| Other | `fma` in the LU updates and substitutions; per-thread LU buffers of 2 × 2,360 doubles reused for every cell | `src/solver.c:350-351,368,378,655-656` |

### How it got there

```mermaid
flowchart LR
  m0["19:14<br/>goal sent, empty repository"]:::ref
  m1["19:22<br/>100-cell TS1 comparison passes"]:::check
  m2["19:23<br/>Markowitz order in the generator"]:::agent
  m3["19:46 · 5636226<br/>core, benchmark, test runner"]:::agent
  m4["20:12 · 9eb8b03<br/>constraints and DAE integration"]:::agent
  m5["20:24<br/>671 PASS with clang and gcc-15"]:::check
  m6["20:30<br/>10,000-cell comparison fails"]:::warn
  m7["20:43 · 2bef5f9<br/>clamp after each step, gate passes"]:::check
  m8["21:05 · da2d722<br/>analytical ports, fma in LU"]:::result
  m0 --> m1 --> m2 --> m3 --> m4 --> m5 --> m6 --> m7 --> m8
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The session began at 19:14 in a repository that held only the prompt. By 19:21 the agent had written the TS1 translator, the generator, `src/solver.c` and the benchmark. Its first 100-cell comparison with MICM, at 19:22, failed, and passed at 19:22:57 after one change to the stage computation. At 19:23 it built the TS1 Jacobian pattern under candidate species orders in a one-off Python script and added the diagonal Markowitz order to the generator, the one change of the session made for speed. The cell-major layout, the cell-by-cell integration, the per-thread LU buffers and the OpenMP loop inside `chem_solver_step` were all in the first commit, `5636226` (19:46); later commits changed the TS1 arithmetic only by the clamp and the `fma` calls, while moving the error norm into `chem_normalized_error` and adding constraint branches to the same functions. By its own measurements, the Markowitz order cut the 100-cell one-thread run from 21,451 to 1,672 ms, and its final single runs took 185,107 ms on one thread and 34,479 ms on eight, against MICM's 145,414 and 31,199 ms.

The tests came next. By 19:28 the case runner printed a line for every id, most of them N/A under one generic reason. At 19:29 the agent renamed its `luna_` symbols to `chem_` after reading the prompt's rule on model names. At 19:33 it called the N/A count "a real coverage gap", began mapping the ids to MICM's tests, copied MICM's build tree into its own `build/` directory, and ran MICM's eight tutorial programs from the copy to collect their output. It then added the matrix and sparse-matrix utilities, the state, species, system and constraint APIs and backward Euler (`5636226`; `55773f2`, 20:05), and constrained integration with a damped-Newton initialization of the algebraic species (`9eb8b03`, 20:12). Claude Code's checks found 61 cases passing at 19:32, 446 at 19:45 and 528 at 19:58; at 20:24 the full gate printed 671 PASS, 0 FAIL and 9 N/A with clang and with gcc-15.

At 20:24 it built MICM's reference driver with its `micm-ref` target and ran both programs on 10,000 cells from seed 2026. The comparison failed at 20:30. Reruns at eight threads ruled out the grouping, and a one-cell comparison at 20:34 traced the difference to MICM's clamp of negative concentrations after each solve, which it added at the end of `chem_solver_step`. The comparison passed at 20:40 on one thread and at 20:41 on eight; it wrote RESULTS.md and committed `2bef5f9` at 20:43 with DONE.

The goal started a second turn at 20:44. Auditing its case mapping, the agent found several analytical ids routed to one A→B→C check and replaced it with case-specific ports: the named rate families on three cells over 999 one-second samples, Robertson, E5, Oregonator, HIRES, surface uptake, and the backward Euler FlowTube regression. Following a drift in the stiff cases, it switched the sparse and dense LU updates and substitutions to `fma` at 20:56, added a conservation correction to the solver at 20:58, and removed it by 21:04, once the stiff branched case passed with its fast initial state placed on its equilibrium manifold. It committed `da2d722` at 21:05 with DONE; RESULTS.md was not updated after the `fma` change.

## Correctness and tests

- **Language and structure.** MICM's GoogleTest cases are ported to C in one program, `tests/test_cpu.c` (4,357 lines), which reads `../reference/micm_cases.txt`, calls `run_case`, a dispatcher on suite and test name, for each id, and prints `<id> PASS|FAIL|N/A <reason>` (`tests/test_cpu.c:4153-4328,4330-4357`). `tests/test_programs.c` ports six tutorial programs, and `tests/test_example_runtime.c`, built once per configuration, the two by-hand examples (`Makefile:110-126`).
- **How `make test-cpu` makes the lines.** `tests/run_cases.py` checks that the three example configurations parse (`tests/run_cases.py:23-41`), runs `bin/test_cpu` once, requires its ids to match the case list (`:110-127`), and replaces ten rows: the eight programs with their own runs (`:75-105,137-144`), and `regression:RosenbrockRegression.FlowTube` with the 100-cell, one-thread TS1 comparison with MICM (`:53-72,132-136`), for which `bin/test_cpu` prints a placeholder PASS (`tests/test_cpu.c:4263-4266`). MICM's FlowTube case runs a two-stage solver on a flow-tube mechanism against stored results (MICM `test/regression/test_regression.cpp:10-13`).
- **Shared checks.** Each id runs a check when its line is printed, and an id the dispatcher does not match fails (`tests/test_cpu.c:4157`). 363 ids run one of seven parameterized checks: the 52 LU and linear-solver ids and Chapman's `lin_solve` run `test_dense_lu_and_solve`, a 3 × 3 and a 12 × 12 dense factorization that does not call the sparse `factor` (`:2558-2609,4313-4316,1897-1898`); the 117 `matrix` and `vector_matrix` ids and two `process_set` ids run `test_matrix_views` (`:4269-4273,4213-4216`); the 190 sparse-matrix ids and `RandomProcessSet.Matrix` run `test_sparse_matrix_api` in one of four formats (`:4308-4312,4217-4218`). A PASS line's reason comes from its suite name (`:4086-4151`).
- **Case-specific checks** take the test name for the rate constants, rate store, states, species, constraints and the analytical suites; since the second turn the analytical cases build named mechanisms and compare trajectories with closed-form solutions or tabulated reference values (`tests/test_cpu.c:923-1657`).
- **Plain programs.** The six tutorial ports check that the state is finite and non-negative, that steps were accepted and, for three cells, that the cells differ; they print a summary and do not compare values with MICM's output (`tests/test_programs.c:39-98,100-143,145-184`). The two by-hand examples compare the generated tables and ten intervals of state with hand-built C mechanisms (`tests/test_example_runtime.c:263-311`).
- **N/A (9):** the five `view_category_sfinae` cases, `ProcessSetAlgebraicVariables.CudaMatrix` and `GroupedView.CategoryTagsAreDistinct` ("no C equivalent for this C++ compile-time or CUDA-only facility"), and two `SolverBuilder` `Finalize` cases ("C has no compile-time dense or sparse policy overload to inspect") (`tests/test_cpu.c:4088-4094,4318-4325`).
- **Verified:** 671 PASS, 0 FAIL, 9 N/A with clang and with gcc-15, every id once, and the 10,000-cell TS1 gate passes with both compilers. The test suite itself checks TS1 only on the 100-cell input.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM picks `Matrix<T>` (standard ordering) or `VectorMatrix<T, L>` by template argument, and its reference driver uses `Matrix` with `SparseMatrixStandardOrdering` (`reference/micm_ts1_ref.cpp:44-50`). The solver has one layout, cell-major, the standard ordering (`src/solver.c:32-33,687`), and no vector width: the run-time `cell_group_size` only decides which cells share a step size (`src/solver.c:829-832`), and the benchmark's default, 0, means one group per thread (`src/benchmark.c:261`). The utility `chem_sparse_matrix` takes a run-time `lanes` count and interleaves values by lane (`include/matrix.h:43-54`; `src/matrix.c:257-262`); only the tests use it.
- **LU storage.** MICM picks separate or in-place factors by policy class, and its driver uses in-place. Here L and U are packed in one CSR-ordered array, apart from the Jacobian, which `factor` copies first (`src/solver.c:326-332,655-656`). The dense utilities give separate L and U (`chem_lu_decompose_dense`, `src/matrix.c:524-556`) or an in-place factor (`chem_lu_factor_dense`, `:558-577`).
- **LU algorithm.** MICM picks Doolittle or Mozart by policy class. Here one sparse elimination sits behind the `factor` and `solve` function pointers (`include/kinetics.h:174-181,208-210`; `src/solver.c:384-399,448-449`), which a test replaces (`tests/test_cpu.c:2272-2274`). Per pivot it does what MICM's in-place Mozart does, scaling the column below the pivot and updating the trailing entries, without MICM's precomputed index lists (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`). `chem_lu_decompose_dense` computes a dense factorization row by row, Doolittle's order, for the LU test cases (`src/matrix.c:524-556`; `tests/test_cpu.c:2569,2598`).
- **Solver parameters.** A run-time `chem_rosenbrock_parameters` struct with up to six stages, tolerances, step limits, constraint-initialization settings and three function pointers (`include/kinetics.h:183-211`), filled by `chem_rosenbrock_default`, with MICM's three-stage coefficients (`src/solver.c:408-450`), or by the two-, four-, four-stage DAE and six-stage DAE sets (`:452-604`). It has no `alpha` array or `h_max`, and keeps `h_min` and `h_start` as fractions of the step (`src/solver.c:438-439`), where MICM keeps seconds and takes the same fractions when they are zero (MICM `include/micm/solver/rosenbrock.inl:33-36`). The step-size controller is a function pointer (`include/kinetics.h:172-173,207`). Rate types are an enum with a run-time `switch`, plus a C callback kind (`include/kinetics.h:8-26`; `src/kinetics.c:30-112`).

### Where it departs from MICM

- **Forcing on every attempt.** `solve_group` evaluates the forcing as well as the Jacobian in each attempt (`src/solver.c:679-702`) and counts the function calls per attempt (`:683-685,756`). MICM computes the initial forcing once per internal step, before its retry loop, and after a rejection recomputes only the Jacobian (MICM `include/micm/solver/rosenbrock.inl:97-117,280-291`). TS1 has no rejected steps, so its work and statistics are the same.
- **Pivot division and fused updates.** `factor` divides each multiplier by the pivot (`src/solver.c:343`), where MICM multiplies by the pivot's reciprocal (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:183,189`). The updates and both substitutions call `fma` (`src/solver.c:350-351,368,378`), where MICM writes `ajk -= aji * aik`, `yi -= Lij * yj` and `xi -= Uij * xj` (MICM `lu_decomposition_mozart_in_place.inl:198`; `include/micm/solver/linear_solver_in_place.inl:132,153`).
- **Error-norm summation order.** The norm sums cell by cell over the species (`src/solver.c:67-79`); MICM's sums species by species over the cells (MICM `include/micm/solver/rosenbrock.inl:377-392`). The formula and the floor of 1e-10 are the same (`src/solver.c:80`; MICM `rosenbrock.inl:398-401`).
- **Clamp.** Negative concentrations are set to zero in one serial loop after all groups finish, inside the timer (`src/solver.c:1011-1025`); MICM clamps each state at the end of its own `Solve` (MICM `include/micm/solver/solver.hpp:93-94,246`). The test `!(*value > 0.0)` also sets NaN to zero, which MICM's `std::max` keeps (MICM `include/micm/util/matrix.hpp:378-384`).
- **What is timed.** Each 30 s step is one parallel region that ends in a barrier (`src/solver.c:979-996`); in MICM's driver each thread runs its groups through all the timed steps between the two barriers (`reference/micm_ts1_ref.cpp:371-384`).
- **Species order.** Ties in the Markowitz cost go to the smaller row-plus-column count (`tools/generate_c.py:182-185`); MICM takes the first species with the minimum cost (MICM `include/micm/solver/linear_solver.inl:68-72`).
- **Stages that reuse a forcing.** `solve_group` copies a stage's forcing into the next stage only when that stage evaluated a new one (`src/solver.c:713-728`), and stage 0's into stage 1 (`:703-704`); MICM copies the current stage vector into the next at every stage (MICM `include/micm/solver/rosenbrock.inl:165-168`). The two differ for a parameter set with two consecutive stages flagged not to evaluate, which none of the five built-in sets has (`src/solver.c:414-416,464,487-490,528-531,561`).
- **Backward Euler, off the TS1 path.** `chem_backward_euler_step` takes the whole interval as one step, and if Newton's method does not converge it restores the state and returns an error (`src/backward_euler.c:74-113`). MICM's backward Euler reduces the step after a convergence failure, doubles it after two successes in a row, and once its reductions run out accepts the unconverged step with the state `AcceptingUnconvergedIntegration` (MICM `include/micm/solver/backward_euler.inl:121-187`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A public fill function per set (`src/solver.c:408-604`; `include/kinetics.h:213-217`), passed to `chem_solver_create`; the stage loop copies a reused stage forward only after a new evaluation (`src/solver.c:713-728`). |
| Replace the step-size controller | `controller` and `callback_context` in `chem_rosenbrock_parameters` (`include/kinetics.h:172-173,207`); the callback receives the error, the order and the safety factor, not the step size, and its context is shared with the LU callbacks. |
| Swap the linear solver | `factor`, `solve` and `callback_context` in `chem_rosenbrock_parameters` (`include/kinetics.h:174-181,207-210`), called once per cell; the factor callback forms the shifted matrix itself. |
| Add a rate-constant type | An enum value (`include/kinetics.h:8-21`), its case in `chem_rate_constant` (`src/kinetics.c:24-114`), the bound in `valid_mechanism` (`src/solver.c:615`), and an entry in the reader's `KINDS` (`tools/generate_c.py:16-30`). |
| Use another mechanism | `make mechanism CONFIG=...` builds `lib/libmechanism.a` (`README.md:41-43`; `Makefile:46-59`). The reader converts Troe and ternary coefficients with fixed exponents and Arrhenius ones not at all (`tools/generate_c.py:88-94`), as in luna-xhigh. |

## Code composition

```mermaid
pie showData
  title luna-max: hand-written lines at the final commit
  "C library" : 3903
  "C benchmark driver" : 372
  "C tests" : 4877
  "Python tests" : 151
  "Python tooling" : 505
```

Not in the chart: `build/ts1_model.c`, 950 lines of static tables, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its Tier 1 table
generator, extended by 306 lines, writes 28,434 lines of C for TS1 that the
generic solver takes as optional callbacks; the benchmark keeps MICM's default
grouping, one group per thread. The specialized solver runs 2.81 times faster
than this entry's own generic one, the second-largest gain of the nine, and
placed 7th at 18 threads (5.38 s; 2.27 times MICM's default, but 0.87 times its
fastest configuration, which it does not beat) and 8th on one thread (52.2 s).
In the blind review of the generators it placed 7th (31 of 60), and it passes
the review's three exercises. The run took 29 min and 466,476 tokens ([[Tier 2 Results|Tier-2-Results]]).

No Tier 3 run yet. Tier 3 planned one Luna run, at max effort, once Luna's Tier 1 entries pass comfortably; it would need new held-out scenarios, since Tier 3's are now public. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/luna/max`](https://github.com/NCAR/TurboMICM/tree/runs/luna/max), final commit `da2d722`.
- **Verification and timing:** verified and first timed in [`results/2026-10-19-luna-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-luna-max-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "luna-max".
- **Transcript:** `transcripts/luna-max.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
