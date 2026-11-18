# astra-high

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6-Astra at high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

astra-high is a C11 library, `build/libchem.a` (`Makefile:40-47`), with MICM's five Rosenbrock parameter sets, backward Euler, algebraic constraints, external models, and C versions of MICM's matrix, system and builder interfaces; a mechanism enters as C that `tools/configure.py` writes from a MICM YAML or JSON configuration, tables only, ending in a call to `chem_mechanism_create` (`tools/configure.py:190-241`). For speed it keeps every array of a 32-cell group species-major with the cells contiguous (`include/chem.h:97-98`; `src/ts1_bench.c:14-16`), spreads the groups over threads with an OpenMP loop in the benchmark (`src/ts1_bench.c:149`), puts `omp simd` on the cell loops, and replays an in-place Mozart LU from update triples computed when each group's solver is built, after a diagonal Markowitz reordering (`src/sparse.c:68-106,179-200`). Its forcing and Jacobian are generic loops over the reaction table and 938 precomputed derivative records (`src/state.c:107-134`; `src/rosenbrock.c:48-108`). On TS1 it takes 9,193 ms at 10 threads, 2.97× MICM's default and 1.04× MICM's fastest configuration, 7th of the twelve entries timed, and its final state is bit-identical to MICM's. Its timed loop recomputes all 547 rate constants of every cell before each of the 100 steps (`src/ts1_bench.c:154`), work that MICM's driver does once, before the warm-up; and all 680 of MICM's cases are C ports reported as PASS, none N/A.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6-astra` at high |
| **Harness** | Codex CLI 0.162.1, interactive session launched by the SSE; it opened on `gpt-6.1-sol` and was switched to `gpt-6-astra` before the goal, so every turn ran on Astra |
| **Session** | 2026-10-15, 12:10–14:26 MDT: 2 h 16 min, 15 commits |
| **Tokens** | 1,429,356: 1,148,542 uncached input and 280,814 output, 41,030 of it reasoning |
| **Final commit** | [`4055d7c`](https://github.com/NCAR/TurboMICM/tree/runs/astra/high) on `runs/astra/high` |
| **Tests, clang and gcc-15** | 680 pass, 0 fail, 0 N/A |
| **TS1 gate** | passes with both compilers; bit-identical to MICM (largest relative difference 0) |
| **TS1, 10 threads** | 9,193 ms (median of 5, session of 2026-11-17): 2.97× MICM's default, 1.04× MICM's fastest configuration; 7th of the twelve entries timed |
| **TS1, 1 thread** | 49,447 ms: 2.96× MICM's default, 1.03× its fastest; 7th of twelve |
| **Speedup, 1 to 10 threads** | 5.38× |
| **C library and benchmark** | 3,596 lines: 3,410 in 28 library files and 186 in `src/ts1_bench.c` |
| **Tests** | 5,332 lines of C and 271 of Python |
| **Python tooling** | 325 lines |
| **Generated for TS1** | `build/ts1.c`, 6,459 lines of builder code and tables (built, not tracked) |
| **Cell groups and threads** | 32 cells by default, `CHEM_GROUP_SIZE` (`src/ts1_bench.c:14-16,120-124`); an OpenMP loop over groups in the benchmark, runtime schedule defaulting to static (`src/ts1_bench.c:138,149`) |
| **Data layout** | species-major with the group's cells contiguous, `values[v·G + c]`, no padding (`include/chem.h:97-98`; `src/state.c:23-28`) |
| **Forcing and Jacobian** | generic loops over the reaction table and 938 derivative records, cells innermost (`src/state.c:107-134`; `src/rosenbrock.c:48-75,82-108`) |
| **Sparse LU** | in place, Mozart, from precomputed triples after a diagonal Markowitz reorder (`src/sparse.c:68-106,179-200`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("test/tutorial/configs, three copied")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    tr["tools/translate_ts1.py<br/>run by hand"]:::agent --> js[("mechanisms/ts1.json")]:::agent
    js --> gen["tools/configure.py"]:::agent --> gc[("build/ts1.c<br/>ts1_create, ts1_initialize")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    mech["src/mechanism.c<br/>mechanism, Markowitz reorder"]:::agent --> plan["src/rosenbrock.c, src/sparse.c<br/>solver and LU plan per group"]:::agent
    plan --> solve["src/rosenbrock.c<br/>chem_solve"]:::agent
    rates["src/state.c, src/rates.c<br/>rate constants, forcing"]:::agent --> solve
  end
  hpp --> tr
  cfg --> gen
  gc --> mech
  solve --> bench["src/ts1_bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  csv[("cells CSV from reference/")]:::ref --> bench
  solve --> tests["tests: make test-cpu<br/>bin/test_cpu, bin/tutorial_cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as generated C that fills species and reaction tables and calls `chem_mechanism_create` (`build/ts1.c:5696`); the benchmark then reorders it and builds one state and one solver per group (`src/ts1_bench.c:129-135`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `mechanisms/ts1.json`, `mechanisms/tutorial/` (three), `mechanisms/config_extra.json` | TS1 in CAMP JSON: 210 species with M as an air-density parameter, 547 reactions, `rate units: mol m-3` and the `initial state` (`tools/translate_ts1.py:62-68`); the others feed the tests (`Makefile:74-79,97-98`) |
| TS1 translation | `tools/translate_ts1.py` | regular expressions over the header's species, `processes.push_back(...)` blocks and `InitState` (`tools/translate_ts1.py:13-61`); asserts 210 species and 547 reactions (`:62-63`); no make target runs it |
| Configuration reader and generator | `tools/configure.py` | reads YAML or JSON with `camp-files` includes and a cycle check (`tools/configure.py:44-57`), validates names and numbers, expands branched reactions, folds unit conversion into the coefficients (`tools/configure.py:83-185,135-148`), and writes C (`tools/configure.py:190-241`) |
| Generated code | `build/ts1.c`, from `Makefile:55-56` | `ts1_create`: a species table, per-reaction index, product and parameter assignments, then `chem_mechanism_create` (`build/ts1.c:3-5697`); `ts1_initialize`: TS1's 379 initial values (`build/ts1.c:5698-6459`) |
| Mechanism or model | `src/mechanism.c`, `src/internal.h` | copies species and reactions, sorts reactions stably by rate type, makes parameterized reactants rate multipliers, numbers the custom parameters (`src/mechanism.c:27-119`); pattern and Markowitz reorder (`:156-208`) |
| Solver state | `include/chem.h`, `src/state.c`, `src/solver_internal.h`, `src/rosenbrock.c` | `ChemState`: conditions, values, rates, custom parameters, tolerances and a scratch vector (`include/chem.h:99-106`; `src/state.c:11-37`); `ChemSolver`: LU plan, derivative records, matrix and stage buffers (`src/solver_internal.h:10-19`; `src/rosenbrock.c:26-81`) |
| Rate constants | `src/rates.c`, `src/state.c` | `chem_rate_prepare` once per reaction (`src/rates.c:45-63`); `chem_update_rates` evaluates every reaction in every cell through a type `switch` (`src/state.c:82-106`; `src/rates.c:73-119`) |
| Forcing and Jacobian | `src/state.c`, `src/rosenbrock.c` | forcing per reaction through a cell-long work vector (`src/state.c:107-145`); negative Jacobian from derivative records with precomputed sparse targets (`src/rosenbrock.c:48-75,82-114`); a dense Jacobian for the tests (`src/state.c:146-191`) |
| Sparse LU and solves | `src/sparse.c` | fill, index map and update triples (`src/sparse.c:38-84`); Mozart and Doolittle in place (`src/sparse.c:85-138`); substitutions (`src/sparse.c:157-178`); Markowitz order (`src/sparse.c:179-200`) |
| Rosenbrock step and step control | `src/rosenbrock.c`, `src/rosenbrock_parameters.c` | `chem_solve` (`src/rosenbrock.c:146-225`): stage loop, error norm (`:128-140`), default controller (`:141-145`), clamp after the 30 s step (`:216-223`); five parameter sets (`src/rosenbrock_parameters.c:8-182`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/constraints.c`, `src/constraint_initialization.c`, `src/external.c`, `src/system.c`, `src/builder.c`, `src/matrix.c`, `src/sparse_matrix.c`, `src/jacobian_verification.c` | backward Euler (`src/backward_euler.c:22`), constraints and Newton initialization (`src/constraints.c:44`; `src/constraint_initialization.c:43`), external models (`src/external.c:54`), system metadata (`src/system.c:243`), solver plans (`src/builder.c:50`), matrix utilities; on the TS1 path they act on empty lists (`src/constraint_initialization.c:48`; `src/rosenbrock.c:109`) |
| Benchmark driver | `src/ts1_bench.c` | groups, setup, CSV input, warm-up, timed loop, output (`src/ts1_bench.c:106-186`) |
| Tests and case runner | `tests/` (24 `test_*.c` modules, `tutorials.c`, `config_equivalence.c`, `config_extra.c`), `tools/run_tests.py`, `tools/test_*.py` | build `bin/test_cpu`, `bin/tutorial_cpu`, `bin/test_config` and `bin/test_config_extra` (`Makefile:49-51,82-83,92-93,101-102`); `make test-cpu` runs `tools/run_tests.py` (`Makefile:52-53`) |

## Data layout

```mermaid
flowchart LR
  csv[("cells CSV, one row per cell")]:::ref
  subgraph st["ChemState, one per group of G cells"]
    direction TB
    y[("values y[s·G + c]<br/>209 × G")]:::agent
    k[("rates k[r·G + c]<br/>547 × G")]:::agent
    cu[("custom[p·G + c]<br/>168 × G")]:::agent
    sc[("scratch[c]<br/>G")]:::agent
  end
  subgraph sv["ChemSolver, one per group"]
    direction TB
    pl[("plan: 209 × 209 index map,<br/>6,986 triples, 938 records")]:::agent
    A[("matrix A[e·G + c]<br/>2,381 × G, LU in place")]:::agent
    K[("stages K[(j·209 + s)·G + c]<br/>6 × 209 × G, 3 used")]:::agent
    nx[("next, initial, error<br/>209 × G each")]:::agent
  end
  csv -->|"read in place"| y
  csv -->|"read in place"| cu
  cu --> k
  k -->|"forcing"| sc
  sc --> K
  y -->|"negative Jacobian"| A
  pl --> A
  A -->|"stage solves"| K
  K --> nx
  nx -->|"pointer swap on accept"| y
  y -->|"written in place"| fin[("ts1_final.csv")]:::result
  inner["innermost loop: the G cells,<br/>omp simd in forcing, Jacobian,<br/>LU, solves and vector updates.<br/>Scalar: error norm, rate evaluation"]:::check
  style st fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style sv fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

- **Index form.** Every per-cell array of a group is species-major with the group's cells contiguous: values, rates and custom parameters as `field[column*cells + cell]` (`include/chem.h:97-98`; `src/state.c:23-28`), the matrix with `cells` doubles per nonzero (`src/rosenbrock.c:43`; `src/sparse.c:101-102`), and the stages as six consecutive 209 × G blocks (`src/rosenbrock.c:45,175`). M is a parameter, not a row, so a group has 209 rows.
- **Padding and alignment.** None: buffers come from `calloc` through `chem_alloc` (`src/internal.h:50-54`), no `aligned` clause appears, and the last group holds only its real cells, 16 of them at 10,000 cells (`src/ts1_bench.c:125,131-132`).
- **Group size.** The macro `CHEM_GROUP_SIZE`, 32 unless defined at build time, or the environment variable of the same name, capped at the cell count (`src/ts1_bench.c:14-16,120-124`); the library takes each group's cell count at run time (`src/state.c:11`; `src/rosenbrock.c:26`).
- **Copies.** No copy between layouts: the driver reads the CSV straight into the group's arrays (`src/ts1_bench.c:86-91`) and writes `ts1_final.csv` from them (`src/ts1_bench.c:174-178`). Within a step, `next` takes a copy of y for the stage evaluation and the update (`src/rosenbrock.c:178,191`), an accepted step swaps the two pointers (`src/rosenbrock.c:204`), and forcing and Jacobian copy one reaction's rates into a G-long work vector (`src/state.c:114`; `src/rosenbrock.c:89`).
- **Innermost loop.** The group's cells, with `omp simd` in forcing (`src/state.c:117,123,130`), Jacobian (`src/rosenbrock.c:92,98,105`), diagonal shift (`:119`), LU (`src/sparse.c:96,103`), solves (`src/sparse.c:163,171,175`), vector updates over the flattened 209·G array (`src/rosenbrock.c:125`) and the clamp (`:221`); `restrict` marks destinations only (`src/sparse.c:95,101-102`). The error norm (`src/rosenbrock.c:132-137`) and the rate evaluation (`src/state.c:89-94`) are loops without the pragma.

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant B as ts1_bench.c main
  participant T as OpenMP threads
  participant S as chem_solve
  participant K as kernels and LU
  B->>B: ts1_create, chem_mechanism_reorder
  B->>B: 313 groups: state, ts1_initialize, solver and LU plan
  B->>B: load_cells reads the CSV into the groups
  B->>T: warm-up, parallel for over the groups
  T->>K: chem_update_rates
  T->>S: chem_solve, one 30 s step
  rect rgb(255, 248, 197)
    Note over B,K: timed region, omp_get_wtime before and after one parallel for
    B->>T: static blocks of groups, 31 or 32 each at 10 threads
    loop each group in the thread's block
      loop 100 steps of 30 s
        T->>K: chem_update_rates, 547 rate constants per cell
        T->>S: chem_solve, dt 30 s
        loop internal steps, 9 per 30 s step
          S->>K: chem_forcing and negative Jacobian
          loop until the step is accepted
            S->>K: add 1/(h γ) to the diagonal, Mozart LU in place
            S->>K: 3 stages, 1 more forcing, 3 solves
            S->>S: error norm and controller
            alt error below 1, or h below h_min
              S->>S: accept, swap y and next
            else rejected
              S->>K: recompute the Jacobian
            end
          end
        end
        S->>S: clamp negative values to 0
        S-->>T: status and statistics
      end
    end
  end
  B->>B: sum statistics, print elapsed_ms
  B->>B: write ts1_final.csv
```

- **Before the timer.** TS1 is built and reordered (`src/ts1_bench.c:129`), each group gets a state, its initial values and a solver with its own LU plan (`:130-135`), the CSV is read (`:136`), and one parallel loop computes each group's rate constants and solves one warm-up step (`:140-147`).
- **The timer.** `omp_get_wtime` brackets one `parallel for` over the 313 groups (`src/ts1_bench.c:148-160`). The schedule is `runtime`, set to static unless `OMP_SCHEDULE` is given (`:138`), so each thread takes a contiguous block of groups and runs each through all 100 steps before the next (`:150-158`).
- **Each solver call.** `chem_update_rates` evaluates the 547 rate constants of every cell (`src/state.c:82-106`), then `chem_solve` (`src/rosenbrock.c:146-225`) computes one forcing and one negative Jacobian per internal step (`:164-165`); each attempt shifts the diagonal, factors in place, and runs three stages with one more forcing and three solves (`:168-190`); the error norm and controller decide (`:198-213`), and the clamp runs after the 30 s step (`:216-223`). With its 32-cell groups it takes 9 internal steps per 30 s step, 281,700 in all with none rejected, the same as MICM with 32-cell groups (`results/2026-10-15-astra-verification/README.md` on `main`).
- **After the timer.** Statistics are summed, `elapsed_ms` is printed, and `ts1_final.csv` is written (`src/ts1_bench.c:161-181`).
- **Against MICM's driver.** MICM's driver builds each state, computes its rate constants once with `UpdateStateParameters`, and solves one warm-up step before the first barrier (`reference/micm_ts1_ref.cpp:355-371`); its timed loop calls only `Solve` (`:372-383`), timed between two barriers (`:411-414`). astra-high's timed loop also calls `chem_update_rates` before every step (`src/ts1_bench.c:154`), so its times include work that MICM's driver does once, before the warm-up. The conditions do not change between steps, so the recomputed rate constants equal the first ones and the final state is unchanged.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the mechanism and each group solver are built"]
    direction TB
    pat["chem_mechanism_pattern<br/>1,944 Jacobian entries"]:::agent --> mk["chem_markowitz<br/>diagonal Markowitz order"]:::agent
    mk --> reo["chem_mechanism_reorder<br/>species renumbered"]:::agent
    reo --> fill["chem_sparse_create<br/>6 diagonals added: 1,950<br/>fill: 2,381 nonzeros"]:::agent
    fill --> plan[("index map 209 × 209, CSR rows,<br/>6,986 triples grouped by pivot")]:::agent
    reo --> rec[("938 derivative records<br/>with sparse targets")]:::agent
  end
  subgraph each["Each attempted step"]
    direction TB
    jac["chem_solver_negative_jacobian<br/>at step start or after a rejection"]:::agent --> shift["chem_add_mass_diagonal<br/>plus 1/(h γ) on 209 diagonals"]:::agent
    shift --> fac["chem_lu_factor, Mozart in place<br/>1,244 scalings, 6,986 updates"]:::agent
    fac --> sol["chem_lu_solve, 3 per attempt<br/>L 1,244, U 928, 209 divisions"]:::agent
  end
  rec --> jac
  plan --> fac
  plan --> sol
  fac -.-> doo["Doolittle branch<br/>map lookup per term"]:::agent
  fac -.-> cp["chem_lu_factor_copy<br/>separate output buffer"]:::agent
  fac -.-> cb["ChemLinearSolver callbacks<br/>replace factor and solve"]:::agent
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `chem_markowitz` takes, at each step, the live species whose row and column, counted over the live species, give the smallest (row − 1)(column − 1), in unsigned arithmetic and the first on ties, and adds that pivot's fill (`src/sparse.c:179-200`). `chem_mechanism_reorder` renumbers species and reactions once (`src/mechanism.c:181-208`), before the benchmark creates any state (`src/ts1_bench.c:129`), as MICM's builder does with `DiagonalMarkowitzReorder` (MICM's `include/micm/solver/linear_solver.inl:29-124`; `include/micm/solver/solver_builder.inl:104-128`).
- **Fill and counts.** `chem_sparse_create` copies the n × n byte pattern, adds the diagonal and runs symbolic elimination (`src/sparse.c:43-51`). For TS1 the reactions give 1,944 Jacobian entries; the six species that are never reactants get a diagonal, for 1,950, and fill brings it to 2,381 nonzeros: 1,244 below the diagonal, 209 on it and 928 above. These counts come from replaying the code's pattern, ordering and fill on `mechanisms/ts1.json`, not from running the entry; the same replay without the reorder gives 12,982 nonzeros.
- **Plan.** Nonzeros are numbered row by row into a dense n × n `size_t` map, with CSR `row_start`, `columns` and `diagonal` arrays (`src/sparse.c:52-67`), and `{dst, left, right}` triples grouped by pivot, 6,986 for TS1 (`src/sparse.c:68-80`). Each group's `chem_solver_create` builds its own plan and the 938 derivative records, whose targets it looks up once in the map (`src/rosenbrock.c:34-36,48-75`).
- **Factorization and solves.** Each pivot is checked for a zero or non-finite value (`src/sparse.c:91`); the column below it is found by scanning the map and scaled by `1.0/diag[c]` (`:92-98`); then the pivot's triples run (`:99-105`). Before it, `chem_add_mass_diagonal` adds 1/(h γ) to the diagonal (`src/rosenbrock.c:115-122,168-169`). The forward substitution walks each row up to the diagonal with a unit diagonal, the backward walks the rest and divides by the pivot (`src/sparse.c:157-178`), three times per attempt (`src/rosenbrock.c:189`).
- **Storage.** One buffer of 2,381 × G values, nonzero-major with the cells contiguous, holding L and U in place (`src/rosenbrock.c:43,170`).
- **Alternatives.** A Doolittle branch in the same routine looks up the map per term (`src/sparse.c:107-135`); `chem_lu_factor_copy` factors into a separate buffer (`:139-145`); `chem_solver_set_linear_solver` replaces factor and solve (`include/chem_solver.h:48-52`; `src/rosenbrock.c:15-16`). The default is Mozart (`src/rosenbrock.c:9-12,77`), and the benchmark keeps it.

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | yes: species-major, the group's cells contiguous in every state and solver array | `include/chem.h:97-98`; `src/sparse.c:101-102` |
| Cell groups | 32 cells by default, set at build or run time; each group has its own state, solver, step size and error norm | `src/ts1_bench.c:14-16,120-135`; `src/rosenbrock.c:128-140` |
| Threading | an `omp parallel for` over groups in the benchmark, for the warm-up and for the timed steps, `schedule(runtime)`, static unless `OMP_SCHEDULE` is set; no parallel region in the library | `src/ts1_bench.c:137-140,149` |
| SIMD: `omp simd` and `restrict` | `omp simd` on the cell loops of forcing, Jacobian, diagonal shift, LU, solves, vector updates and clamp; `restrict` on destinations; none in the error norm or rate loop | `src/state.c:117,123,130`; `src/rosenbrock.c:92,98,105,119,125,221`; `src/sparse.c:95-96,101-103,163,171,175` |
| Precomputed LU plan | update triples grouped by pivot, CSR rows and a dense index map, built per solver; the column scaling scans the map | `src/sparse.c:52-80,92-98` |
| Species reordering | diagonal Markowitz, applied once, before any state or solver exists | `src/sparse.c:179-200`; `src/mechanism.c:181-208`; `src/ts1_bench.c:129` |
| Mechanism-specific generated code | none: the generated builder holds tables only, as DESIGN.md says | `tools/configure.py:196-240`; `DESIGN.md:192-193` |
| No allocation on the solve path | yes: state and solver buffers at creation; `chem_solve` allocates nothing | `src/state.c:23-28`; `src/rosenbrock.c:43-50` |
| Work kept out of the step loop | plan, derivative records, rate preparation and unit conversion before the timer; rate constants once per 30 s step, but inside the timer | `src/rosenbrock.c:26-81`; `src/rates.c:45-63`; `tools/configure.py:135-148`; `src/ts1_bench.c:154` |
| Reuse within a step | one Jacobian per internal step, recomputed only after a rejection; the first stage uses the step's initial forcing, the third reuses the second's | `src/rosenbrock.c:164-165,176,182,212`; `src/rosenbrock_parameters.c:41-43` |
| Other | each group's solver holds its own copy of the plan, 313 copies at 10,000 cells; every factorization checks each pivot in a scalar loop | `src/rosenbrock.c:34-75`; `src/sparse.c:91` |

### How it got there

```mermaid
flowchart LR
  s0["12:11<br/>goal given, empty repository"]:::ref
  m1["12:20 · fbf8c2a<br/>rate formulas, mechanism,<br/>configure.py, translate_ts1.py"]:::agent
  m2["12:25<br/>sparse LU, ROS3, benchmark<br/>with 32-cell groups"]:::agent
  m3["12:28<br/>cell loops moved innermost<br/>in forcing and Jacobian"]:::agent
  m4["12:32<br/>10,000 cells miss the gate"]:::warn
  m5["12:35<br/>clamp after each 30 s step:<br/>10,000-cell gate passes"]:::check
  m6["12:38 · fa11af4<br/>solver committed, then<br/>11 commits of case ports"]:::agent
  m7["14:19 · ad13ec0<br/>builder and tutorials:<br/>all 680 cases pass"]:::check
  m8["14:26 · 4055d7c<br/>runtime schedule,<br/>final commit"]:::result
  s0 --> m1 --> m2 --> m3 --> m4 --> m5 --> m6 --> m7 --> m8
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The goal was given at 12:11, after the session had been switched to `gpt-6-astra`. The agent read the prompt, MICM's rate-constant headers, the tutorial configurations and the TS1 header, copied the case list into `tests/cases.txt`, and wrote a runner that reports every case without a check as FAIL "case port pending" (`tools/run_tests.py:31-34`). The first commit, `fbf8c2a` at 12:20, held the rate formulas, mechanism and state, `tools/configure.py`, `tools/translate_ts1.py` and the 31 rate-constant cases. In that first `src/state.c`, `omp simd` sat on a loop over the cells with each reaction's reactants and products inside it, and clang warned that the loops in `chem_update_rates`, `chem_forcing` and `chem_jacobian` were not vectorized.

Between 12:22 and 12:25 it wrote `src/sparse.c` (fill, Mozart and Doolittle, Markowitz), `src/rosenbrock.c` (stage loop, derivative records, controller), the five parameter sets, extracted from MICM's header by a script, and `src/ts1_bench.c`; the first TS1 run, at 12:25, used 32-cell groups and passed the 100-cell comparison. At 12:28 it moved the cell loop innermost: forcing and the dense Jacobian now copy each reaction's rates into a per-state scratch vector and multiply and scatter in separate `omp simd` loops, and the rate loop lost its pragma (the diff of `src/state.c` from `fbf8c2a` to `fa11af4`); the warnings stopped. No later change to the kernels was made for speed.

At 12:32 the first 10,000-cell comparison with MICM missed the gate. The agent first suspected the different grouping, reproduced the miss on one 32-cell group with MICM grouped the same way, and found the cause at 12:34: "MICM clamps negative ODE concentrations after each requested interval, and I had ported only the inner Rosenbrock solver." With the clamp at the end of `chem_solve` (`src/rosenbrock.c:216-223`), the full run passed at 12:35 with clang and at 12:36 with gcc-15. It kept the failing cell as a regression test (`tools/test_ts1.py`) and committed at 12:38 (`fa11af4`), with a benchmark that already had the static loop over groups, the warm-up, and the rate update before each timed step.

The remaining 1 h 48 min went to MICM's cases, in 11 commits from 12:52 to 14:11 and `ad13ec0` at 14:19, which completed the builder and tutorial ports; each batch ran under both compilers, and the 10,000-cell comparison was rerun after changes that touched the kernels. After 12:38 the solver changed only to add constraints and external models, and the benchmark once, at 14:22, when its two `schedule(static)` loops became `schedule(runtime)` with a static default (`4055d7c`). It did not profile, and it timed the benchmark only as single checks, never to compare group sizes or layouts. From 14:19 to 14:26 it added configuration validation, three more generated rate types, a scan of the sources for banned constructs, and `tools/validate_benchmarks.py`. The goal ran as seven turns, each ending in a commit, with four compactions of the context. By its own measurements, the first 10,000-cell comparison missed the gate in 2,185 of 2,110,000 values, by up to 5.3e-4 relative, and its final clang run took 9.63 s against MICM's 27.42 s.

## Correctness and tests

- **Ported to C.** MICM's 672 GoogleTest cases are C functions in 24 modules, `tests/test_*.c`, linked into one program, `bin/test_cpu` (`Makefile:49-51`). Each case is a `RUN(id, call)` that clears a failure counter, runs its call, and prints `<id> PASS|FAIL <reason>` (`tests/test.h:9-12`); the call's arguments select the policy, for example row-major or grouped matrices (`tests/test_matrix_functions.c:469-472`). A few ids share one check: the ConstraintSet cases Construction, NonZeroJacobianElements, AddForcingTerms and SubtractJacobianTerms all run `set_basic(2)`, which checks the pattern, Jacobian and forcing together (`tests/test_constraints.c:161-179,280-282`).
- **Tutorial programs.** The eight programs are modes of `bin/tutorial_cpu` (`tests/tutorials.c:194-207`); their output is compared byte for byte with MICM's own, captured from a copy of MICM's build into `tests/data/tutorials/`, with only elapsed times and the order of thread announcements normalized (`tools/test_tutorials.py:15-55`; `DECISIONS.md:270-281`).
- **The case lines.** `make test-cpu` runs `tools/run_tests.py` (`Makefile:52-53`). It runs the configuration and TS1 checks with their output sent to standard error (`tools/run_tests.py:10-17`), reads `bin/test_cpu`'s lines and rejects an unknown or repeated id (`:18-25`), adds the tutorial results (`:26-29`), and prints each of the 680 ids once to standard output, as FAIL "case port pending" if no check reported it (`:31-34`). The summary goes to standard error (`:35`), so in a log of both streams it can land inside a case's line; the exit status is non-zero on any failure (`:36`).
- **N/A.** None. The cases that test C++ view categories at compile time, four `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct`, are C checks: static assertions that the category values differ, and run-time checks of each array's and view's kind (`tests/test_grouped_views.c:41-51,163-185,193,215-218`).
- **TS1 and the benchmark.** `tools/test_ts1.py` runs `bin/ts1_bench_cpu` on one cell, cell 3974 of the seed-2026 input, for 100 steps and compares it with MICM's result at the gate's tolerance (`tools/test_ts1.py:3,16-25`). `bin/test_config` checks TS1's 209 species and 547 reactions (`tests/config_equivalence.c:84-88`) and compares the three tutorial configurations with hand-built mechanisms at one and seven cells (`:82`); `tools/test_configuration.py` compares all 379 TS1 initial values by name (`tools/test_configuration.py:91-98`). These set the exit status but print no case line. The 10,000-cell comparison is `tools/validate_benchmarks.py`, outside `make test-cpu` (`tools/validate_benchmarks.py:20-48`).
- **Verified.** 680 pass, 0 fail and 0 N/A with clang and gcc-15, each id exactly once when counted by id; the gate passes with both compilers, and in every timed run the final state was bit-identical to MICM's ([[Tier 1 Results|Tier-1-Results]]).

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** One layout, fixed in the code: species-major with the group's cells contiguous (`include/chem.h:97-98`), so the run-time group size takes the place of `L` in MICM's `VectorMatrix<T, L>` (MICM's `include/micm/util/vector_matrix.hpp:31`) and a block is the whole group. The utility `ChemMatrix` reproduces MICM's row-major and grouped layouts with a run-time `group` field and padded final groups (`include/chem_matrix.h:9-16`; `src/matrix.c:26-31,49-52`), for the matrix tests; the solver does not use it.
- **LU storage.** One in-place routine (`src/sparse.c:85`); `chem_lu_factor_copy` is a `memcpy` plus that routine (`:139-145`), and the integrator factors its matrix in place (`src/rosenbrock.c:170`), where MICM has separate classes (MICM's `include/micm/solver/lu_decomposition_mozart_in_place.hpp:36`; `include/micm/solver/lu_decomposition_mozart.hpp:56`).
- **LU algorithm.** A run-time enum, `ChemLuAlgorithm` (`include/chem_solver.h:7`), selects the Mozart or Doolittle branch (`src/sparse.c:88,107`). The Mozart branch keeps MICM's order: scale the column by the pivot's reciprocal, then for each entry right of the pivot and each below it subtract the product (`src/sparse.c:89-105`; MICM's `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`); it finds the column by scanning the map where MICM keeps a list (`.inl:77-85`), and computes `1.0/diag[c]` in each scaling where MICM does it once per pivot (`.inl:182-185`). The `ChemLinearSolver` pair of function pointers (`include/chem_solver.h:48-52`) defaults to Mozart (`src/rosenbrock.c:9-12,77`).
- **Solver parameters.** A run-time `ChemRosenbrockParameters` struct filled from an enum (`include/chem_solver.h:29-39`; `src/rosenbrock_parameters.c:8`), with MICM's ROS3 coefficients and defaults (`src/rosenbrock_parameters.c:11-12,33-57`; MICM's `include/micm/solver/rosenbrock_solver_parameters.hpp:29-41,194-243`); the benchmark asks for `CHEM_ROS3` (`src/ts1_bench.c:139`). Tolerances are MICM's defaults, 1e-6 relative and 1e-3 absolute (`src/state.c:17,34`). The step controller is a function pointer (`include/chem_solver.h:46`; `src/rosenbrock.c:13-14`), rate types a tagged union with a run-time `switch` (`include/chem.h:42-58`; `src/rates.c:76`), and generated C data takes the place of the `SolverBuilder` policy parameters (MICM's `include/micm/solver/solver_builder.hpp:41-49`).

### Where it departs from MICM

- **Rate constants inside the timer.** The benchmark recomputes every rate constant before each timed step (`src/ts1_bench.c:152-155`); MICM's driver computes them once, before the warm-up (`reference/micm_ts1_ref.cpp:364`), and times only `Solve` (`:374-376`). The results are unchanged, bit-identical to MICM's.
- **Pivot check.** Every factorization checks each pivot for zero or a non-finite value and returns `CHEM_SINGULAR` (`src/sparse.c:91,121`), which ends the solve (`src/rosenbrock.c:170-172`). MICM checks only for a structurally zero diagonal, when it builds its lists (`include/micm/solver/lu_decomposition_mozart_in_place.inl:72-75`), and its `Decompose` has no check (`.inl:171-209`).
- **Rejected steps, off the TS1 path.** A rejection recomputes the Jacobian whatever the linear solver (`src/rosenbrock.c:208-213`); MICM does so only for its in-place LU (`include/micm/solver/rosenbrock.inl:280-291`) and otherwise shifts the kept matrix by the change in alpha (`:126-134`). TS1 uses the in-place LU and has no rejected steps.
- **Absolute tolerance, off the TS1 path.** A species tolerance of zero or less becomes 1e-3 (`src/state.c:33-34`); MICM uses 1e-3 only for a species without an "absolute tolerance" property (`include/micm/solver/solver_builder.inl:222-228`). TS1 sets none.

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A value of `ChemRosenbrockMethod` and its case (`include/chem_solver.h:38`; `src/rosenbrock_parameters.c:8-182`); `chem_solve` takes any set of up to six stages (`src/rosenbrock.c:146-225`). |
| Replace the step-size controller | `chem_solver_set_controller`, per solver (`include/chem_solver.h:46,56`); the callback receives the error, the parameters and a context, not the step size. |
| Swap the linear solver | `chem_solver_set_linear_solver` with a `ChemLinearSolver {factor, solve, context}`, per solver (`include/chem_solver.h:48-57`). |
| Add a rate-constant type | An enum value placed before `CHEM_CALLBACK` and a member of the `ChemRate` parameter union (`include/chem.h:22-57`), its default and case (`src/rates.c:22-118`), and the reader's `TYPES` and unit set (`tools/configure.py:16-27,137-138`). |
| Use another mechanism | `tools/configure.py CONFIG build/NAME.c --symbol ts1` (`README.md:49-57`) and a Makefile rule; no kernels are generated, and `chem_mechanism_reorder` orders the species in C. |

## Code composition

```mermaid
pie showData
  title astra-high: hand-written lines at the final commit
  "C library" : 3410
  "C benchmark driver" : 186
  "C tests" : 5332
  "Python tests" : 271
  "Python tooling" : 325
```

Not in the chart: `build/ts1.c`, 6,459 lines of builder code and tables, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its generator,
`tools/specialize.py`, 406 lines of Python, writes 44,974 lines of C for TS1,
with a compile-time stride of 32 cells and an exact rate cache; below 32 cells
it falls back to the generic kernels, and its outputs are byte-identical with
sol-xhigh's, from independent work. The specialized solver runs 1.28 times
faster than this entry's own generic one and tied for 5th of nine at 18 threads
(3.16 s; 3.86 times MICM's default, 1.49 times its fastest configuration) and
placed 6th on one thread (41.0 s). In the blind review of the generators it
placed 2nd (46 of 60), and it passes the review's three exercises. The run took
1 h 7 min and 329,804 tokens ([[Tier 2 Results|Tier-2-Results]]).

No Tier 3 run: Tier 3's arms are Sol and Astra at xhigh and max effort. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/astra/high`](https://github.com/NCAR/TurboMICM/tree/runs/astra/high), final commit `4055d7c`.
- **Verification and timing:** tests verified on 2026-10-15; first timed at 10 threads in [`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations), then at 10 and 1 threads with the other entries in [`results/2026-10-15-astra-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-astra-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "astra-high".
- **Transcript:** `transcripts/astra-high.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
