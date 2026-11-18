# sol-xhigh

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6.1-Sol at extra-high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

sol-xhigh is an ISO C11 library with MICM's five Rosenbrock parameter sets, backward Euler,
algebraic constraints, and external models (`README.md:3-8`). A mechanism enters as constant C
descriptor tables, written by `tools/configure.py` from MICM's YAML/JSON format or by hand, and
`ck_model_create` binds them at run time, computing MICM's species and reaction orders, the
fill, the LU operation lists, and the Jacobian jobs (`src/model.c:248-544`). For speed it keeps
every array species-major with the cells of a 32-cell group contiguous, runs one OpenMP loop
over the groups, and puts `omp simd` on the cell loops of generic kernels that replay those
lists; it generates no code for a particular mechanism. It is 3rd of the twelve entries timed:
8,193 ms on ten threads (3.33× MICM's default, 1.17× MICM's fastest configuration) and 44,330 ms
on one. It keeps MICM's order of operations along the TS1 path, and its final TS1 state is
bit-identical to MICM's; no test in `make test-cpu` runs TS1, whose gate the agent ran by hand.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6.1-sol` at xhigh |
| **Harness** | Codex CLI 0.162.1, interactive session launched by the SSE |
| **Session** | 2026-10-15, 03:54–05:29 MDT: 1 h 35 min, 6 commits |
| **Tokens** | 1,095,606: 859,920 uncached input and 235,686 output, 61,432 of it reasoning |
| **Final commit** | [`171f54a`](https://github.com/NCAR/TurboMICM/tree/runs/sol/xhigh) on `runs/sol/xhigh` |
| **Tests, clang and gcc-15** | 675 pass, 0 fail, 5 N/A |
| **TS1 gate** | passes with both compilers; bit-identical to MICM (largest relative difference 0) |
| **TS1, 10 threads** | 8,193 ms (median of 5, session of 2026-11-17): 3.33× MICM's default, 1.17× MICM's fastest configuration; 3rd of the twelve entries timed |
| **TS1, 1 thread** | 44,330 ms: 3.30× MICM's default, 1.15× its fastest; 4th of twelve |
| **Speedup, 1 to 10 threads** | 5.41× |
| **C library and benchmark** | 3,826 lines: 3,472 in 16 library files and 354 in `src/bench.c` |
| **Tests** | 7,840 lines of C and 78 of Python |
| **Python tooling** | 381 lines |
| **Generated for TS1** | `generated/ts1.c`, 1,840 lines of descriptor data (built, not tracked) |
| **Cell groups and threads** | 32 cells per group by default, one `ck_state` each, cut to ceil(cells/threads) for small inputs; one OpenMP loop over the groups, static unless `OMP_SCHEDULE` is set (`src/bench.c:11-13,252-265,308`) |
| **Data layout** | species-major with the group's cells contiguous, `y[variable * cells + cell]`, for every per-cell array; no padding (`include/chem.h:208-209`; `src/state.c:40-62`) |
| **Forcing and Jacobian** | generic loops over per-reaction index lists and 938 precomputed derivative jobs, in MICM's order (`src/process.c:5-92`; `src/model.c:189-238`) |
| **Sparse LU** | in place, Mozart, replayed from precomputed lists of 1,244 divides and 6,986 updates, after MICM's diagonal Markowitz order (`src/model.c:158-185,598-643`; `src/process.c:110-133`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("test/tutorial/configs<br/>copied to mechanisms/tutorial")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    imp["tools/import_ts1.py<br/>run once, output kept"]:::agent --> js[("mechanisms/ts1.json")]:::agent
    js --> conf["tools/configure.py<br/>read, validate, emit"]:::agent --> gc[("generated/ts1.c<br/>const descriptors")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    model["src/model.c<br/>ck_model_create"]:::agent --> st["src/state.c, src/rates.c<br/>states, rate constants"]:::agent
    st --> solve["src/solver.c<br/>ck_solve, ck_solve_raw"]:::agent --> proc["src/process.c<br/>forcing, Jacobian, LU"]:::agent
  end
  hpp --> imp
  cfg --> conf
  gc --> model
  solve --> bench["src/bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/runner.c and 24 files<br/>bin/test_cpu, make test-cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as `static const` descriptor tables that `ck_model_create` binds
once into a read-only model shared by every group (`tools/configure.py:186-226`; `src/bench.c:268`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `mechanisms/ts1.json`, `mechanisms/tutorial/` | TS1 in MICM's CAMP JSON, with ordered reactant and product lists and an `initial state` block (`tools/import_ts1.py:62-64`); copies of MICM's three tutorial configurations |
| TS1 translation | `tools/import_ts1.py` | Regular expressions over `ts1_mechanism.hpp`, checking for 210 species, 547 reactions, and 209 initial concentrations (`tools/import_ts1.py:14-64`); run once, output committed (`README.md:91-99`) |
| Configuration reader and generator | `tools/configure.py` | Loads YAML or JSON with `camp-files` includes and a cycle check (`tools/configure.py:40-58`), validates, expands branched reactions, converts units (`tools/configure.py:69-170`), and writes C (`tools/configure.py:186-226`) |
| Generated code | `generated/ts1.c` | `static const` species, reactant, product, and reaction arrays, 168 custom-parameter defaults, and one `const ck_mechanism ts1`; no functions (`tools/configure.py:193-225`) |
| Mechanism or model | `src/model.c`, `src/internal.h`, `src/external.c` | Copies the descriptors, orders the species, sorts the reactions by rate type, builds the fill, the LU lists, and the Jacobian jobs (`src/model.c:248-544`; `src/internal.h:25-46`) |
| Solver state | `include/chem.h`, `src/state.c` | `ck_state`: one group of cells, its species-major arrays, and its workspace (`include/chem.h:208-218`; `src/state.c:26-93`) |
| Rate constants | `src/rates.c`, `src/state.c` | `ck_update_rates` loops over reactions, then cells, calling the scalar `ck_rate_calculate`, and multiplies by the air density for M (`src/state.c:145-173`; `src/rates.c:66-122`) |
| Forcing and Jacobian | `src/process.c` | `ck_forcing` and `ck_add_forcing`, `ck_jacobian` and `ck_subtract_jacobian`; the Jacobian is stored negative (`src/process.c:5-107`; `DESIGN.md:36`) |
| Sparse LU and solves | `src/model.c`, `src/process.c` | `symbolic` builds the pattern and lists (`src/model.c:88-188`); `ck_factor`, `ck_linear_solve`, `ck_alpha_minus_jacobian` (`src/process.c:108-209,273-283`) |
| Rosenbrock step and step control | `src/solver.c`, `src/parameters.c` | `ck_solve`, `ck_solve_raw`, `ck_normalized_error`, `ck_next_step_factor` (`src/solver.c:23-201`); five parameter sets (`src/parameters.c:6-197`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/constraints.c`, `src/external.c`, `src/matrix.c`, `src/system.c`, `src/verify.c` | Backward Euler (`src/backward_euler.c:26-111`), linear and equilibrium constraints (`src/constraints.c:4-238`), external-model hooks, dense and sparse matrices and views (`include/chem_matrix.h`), finite-difference Jacobian checks (`include/chem_verify.h`); none does work for TS1 (`src/constraints.c:155-156`; `src/external.c:111-120`) |
| Benchmark driver | `src/bench.c` | Arguments, groups, CSV input and output, the warm-up and the timed OpenMP loops (`src/bench.c:215-354`) |
| Tests and case runner | `tests/runner.c` and 24 other C files, `tools/test_configuration.py` | One C program, `bin/test_cpu`, that prints a line for each of MICM's 680 case ids, after ten Python tests of the reader (`tests/runner.c:15-93`; `Makefile:58-66`) |

## Data layout

```mermaid
flowchart LR
  csv[("cells CSV, ts1_final.csv<br/>one row per cell")]:::ref
  subgraph grp["One ck_state: G = 32 cells"]
    direction TB
    y[("y[s·G + c]<br/>209 × G")]:::agent
    k[("rates[r·G + c]<br/>547 × G, set before warm-up")]:::agent
    scr[("scratch[c]<br/>G: one reaction's rate")]:::agent
    vec[("initial, next, error, stage 0 to 5<br/>209 × G each")]:::agent
    jac[("jacobian[e·G + c]<br/>2,381 × G, factored in place")]:::agent
  end
  csv -->|"read_cells: transpose"| y
  y -->|"write_final: transpose"| csv
  k -->|"copy per reaction or job"| scr
  y -->|"multiply by reactants"| scr
  scr -->|"forcing"| vec
  scr -->|"938 Jacobian jobs"| jac
  vec -.->|"accept: swap y and next"| y
  simd["innermost loop: the G cells<br/>omp simd and restrict<br/>error norm: plain loop"]:::check
  jac --- simd
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **Index form.** Every per-cell array of a group is species-major with the cells contiguous:
  the state `y[variable * cells + cell]` (`include/chem.h:208-209`), the rate constants, the
  custom parameters, and the packed Jacobian, its 2,381 entries in row order
  (`src/state.c:40-54,158,171`; `src/process.c:76`); the conditions are one struct per cell.
- **209 rows, not 210.** M, TS1's third body, is a parameterized species, left out of the state
  (`tools/configure.py:199`; `src/model.c:304-309`) and applied as a factor of air density in
  the rate constants (`src/state.c:163-170`).
- **No padding or alignment.** A group has its exact size, the 313th of 10,000 cells 16
  (`src/bench.c:280-284`), and memory comes from `calloc` (`src/model.c:4-9`). By the array
  sizes, a 32-cell state takes about 1.33 MB, 609,536 bytes of it the Jacobian.
- **G** is `CK_DEFAULT_GROUP_SIZE`, from Make's `GROUP_SIZE ?= 32`, overridden by `CK_GROUP_SIZE`
  or `--group-size`, and cut to ceil(cells/threads) if not set (`src/bench.c:11-13,220-259`;
  `Makefile:53-56`).
- **Copies.** The CSV's rows are transposed on input and output (`src/bench.c:159-166,199-209`).
  The solver copies no data between layouts: it copies whole vectors for the stages
  (`src/solver.c:94-105,119`) and each reaction's rate constants into the scratch row
  (`src/process.c:12,63`); an accepted step swaps two pointers (`src/solver.c:148-150`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant B as src/bench.c main
  participant T as OpenMP threads
  participant S as ck_solve, ck_solve_raw
  participant K as src/process.c kernels and LU
  B->>B: ck_model_create: order, fill, lists
  B->>B: 313 states, read_cells, rate constants
  B->>T: warm-up loop over the groups
  T->>S: one ck_solve of 30 s per group
  rect rgb(255, 248, 197)
    Note over B,K: timed region: omp_get_wtime, elapsed_ms
    B->>T: parallel for over 313 groups, static
    loop each group, then 100 steps of 30 s
      T->>S: ck_solve(state, 30 s)
      loop internal steps, 9 per 30 s for TS1
        S->>K: forcing and Jacobian at y
        loop attempts until accepted
          S->>K: add 1/(h·γ) to diagonal, Mozart factor
          S->>K: 3 stages: 1 more forcing, 3 solves
          S->>S: next, error, RMS norm, new h
          alt error below 1
            S->>S: accept: swap y and next
          else rejected
            S->>K: Jacobian at y again
          end
        end
      end
      S->>S: clamp negative values to 0
    end
  end
  B->>B: elapsed_ms, statistics, ts1_final.csv
```

- **Before the timer:** the model (`src/bench.c:268`), the 313 states (`src/bench.c:278-290`), the
  CSV and every rate constant (`src/bench.c:291,178-180`), and a warm-up of one 30 s solve per
  group in an OpenMP loop (`src/bench.c:295-306`).
- **The clock** is `omp_get_wtime` around one `parallel for schedule(runtime)` over the groups,
  static unless `OMP_SCHEDULE` is set; each thread takes a contiguous block of groups and runs
  each group through all its steps (`src/bench.c:252-253,307-320`).
- **Each `ck_solve`** runs `ck_solve_raw` (`src/solver.c:44-176`), then sets negative values to
  zero (`src/solver.c:178-199`); the constraint and external-model hooks on the way have nothing
  to do for TS1 (`src/constraints.c:155-156`; `src/external.c:111-120`).
- **After the timer:** the summed statistics, `ts1_final.csv`, `elapsed_ms` (`src/bench.c:321-342`).
- **MICM's driver** times the same region: inputs, rate constants, and one warm-up solve per
  group before the clock, then every group's steps (`reference/micm_ts1_ref.cpp:355-384,411-414`).

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the model is built"]
    direction TB
    pat[("Jacobian pattern of the reactions<br/>no diagonal added")]:::agent --> mk["ck_markowitz_order<br/>MICM's diagonal Markowitz"]:::agent
    mk --> symb["symbolic: diagonal and pattern,<br/>1,950 entries, fill to 2,381"]:::agent
    symb --> csr[("map, row_start, columns,<br/>diagonal: rows in order")]:::agent
    symb --> plan[("divides: 1,244 offsets<br/>ops: 6,986 target, left, right")]:::agent
  end
  subgraph each["Each attempted step"]
    direction TB
    shift["ck_alpha_minus_jacobian<br/>209 diagonals plus 1/(h·γ)"]:::agent --> fac["ck_factor, Mozart:<br/>scale by 1/pivot, replay ops"]:::agent
    fac --> sol["ck_linear_solve, 3 per attempt<br/>1,244 lower, 928 upper, 209 divides"]:::agent
  end
  plan --> fac
  csr --> sol
  dl["CK_LU_DOOLITTLE<br/>looks up map in its loops"]:::agent -.-> fac
  cb["ck_linear_operations<br/>factor and solve callbacks"]:::agent -.-> fac
  sep["ck_factor_separate<br/>separate L and U, for tests"]:::agent -.-> sol
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `ck_markowitz_order` (`src/model.c:313-380,598-643`) is a dense version of MICM's
  `DiagonalMarkowitzReorder` (`solver/linear_solver.inl:29-124`; MICM's paths on this page are
  under `include/micm/`), on the same pattern, with no diagonal added and MICM's unsigned cost
  (`src/model.c:326-356,624-625`); most models built in the tests skip it (`src/model.c:248,313`).
- **Fill and storage.** `symbolic` fills a dense n × n byte pattern and stores the nonzeros by
  rows, with an n × n offset `map`, `row_start`, `columns`, and `diagonal`
  (`src/model.c:88-157`). For TS1, 1,950 entries become 2,381, MICM's count; these counts come
  from replaying the entry's ordering and `symbolic` on its `mechanisms/ts1.json`.
- **The plan.** Per pivot, `divides` and the `ops` triples, k over the pivot's row and j over its
  column (`src/model.c:158-185`), in the order of MICM's in-place Mozart lists
  (`solver/lu_decomposition_mozart_in_place.inl:70-107`): 1,244 and 6,986 for TS1.
- **Factorization and solves.** `ck_factor` replays the lists, one SIMD loop per entry
  (`src/process.c:110-133`); `ck_linear_solve` walks the rows forward and back
  (`src/process.c:181-209`), as MICM's does (`solver/linear_solver_in_place.inl:113-162`).
- **Alternatives.** Doolittle, which looks up `map` in its loops (`src/process.c:134-179`);
  separate L and U through a copy allocated on each call (`src/process.c:211-271`); callbacks
  (`include/chem.h:268-273`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | Yes: every per-cell array species-major within a group; no padding | `include/chem.h:208-209`; `src/state.c:40-62` |
| Cell groups | 32 cells by default, each group with its own step size and error norm; cut to ceil(cells/threads) when not set; the last group keeps its actual size | `src/bench.c:11-13,254-262,280-284`; `src/solver.c:23-39,61` |
| Threading | One OpenMP loop over the groups for the warm-up and one for the timed steps, `schedule(runtime)`, static by default; none in the library | `src/bench.c:252-253,295,308` |
| SIMD: `omp simd` and `restrict` | On the cell loops of the forcing, Jacobian, factorization, solves, diagonal shift, axpy, and clamp, with `restrict` pointers; the error norm is a plain loop | `src/process.c:5-92,108-209,273-283`; `src/solver.c:17-39,178-188` |
| Precomputed LU plan | Yes: 1,244 divides and 6,986 updates for TS1 | `src/model.c:158-185`; `src/process.c:110-133` |
| Species reordering | MICM's diagonal Markowitz order, computed in C when the model is built | `src/model.c:313-380,598-643` |
| Mechanism-specific generated code | None: the generator writes constant data only | `tools/configure.py:186-226`; `DESIGN.md:16-17` |
| No allocation on the solve path | Yes: the workspace is allocated with the state | `src/state.c:46-62` |
| Work kept out of the step loop | Model, order, and plan before the timer; rate constants once per group before the warm-up | `src/bench.c:178-180,268` |
| Reuse within a step | Forcing and Jacobian at y once per internal step, kept across attempts, the Jacobian rebuilt after a rejection; the third stage reuses the second stage's forcing | `src/solver.c:77-82,104-105,167-169`; `src/parameters.c:52-54` |
| Other | Each reaction's rate is formed in a scratch row of G doubles, so every reactant multiply and every update is its own SIMD loop; an accepted step swaps two pointers | `src/process.c:9-38,59-90`; `src/solver.c:148-150` |

### How it got there

```mermaid
flowchart LR
  a["03:54<br/>session starts"]:::ref --> b["04:05<br/>first TS1 run:<br/>NaN in warm-up"]:::warn
  b --> c["04:08 · c8bf0a2<br/>library, Markowitz order,<br/>100-cell fixture passes"]:::agent
  c --> d["04:10<br/>one SIMD loop per<br/>multiply and update"]:::agent
  d --> e["04:22<br/>rate-type order, clamp:<br/>bit-identical"]:::agent
  e --> f["04:35<br/>10,000-cell gate passes"]:::check
  f --> g["05:07 · 54c7b1d<br/>675 pass, 5 N/A"]:::check
  g --> h["05:23<br/>default groups<br/>128 to 32 cells"]:::agent
  h --> i["05:29 · 171f54a<br/>final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The session started at 03:54 in a repository holding only the prompt. After reading MICM's
Rosenbrock solver, in-place Mozart LU and solve, process set, and reference driver, the agent
committed a skeleton (`804a006`, 03:57) and wrote the library between 03:59 and 04:05, with
128-cell groups as the benchmark's default. It said it was writing the forcing, Jacobians, and
LU "while preserving MICM's arithmetic order for the tight TS1 comparison".

The first TS1 run, at 04:05, stopped with a NaN in the warm-up. The agent added MICM's
Markowitz ordering (04:06) and traced the NaN to the importer, which had missed C++ reactant
lists split across lines; the 100-cell fixture then passed (04:07; `c8bf0a2` at 04:08). At
04:10 it replaced the first forcing and Jacobian, whose reactant loops sat inside one SIMD loop
per reaction that clang reported as not vectorized, by the scratch-row form, with every multiply
and update its own SIMD loop (`git show c8bf0a2:src/process.c`). Once it had sorted the
reactions by rate type, as MICM's builder does (04:19), and added MICM's clamp after each solve
(04:21), its clang results matched MICM's bit for bit (04:22), on 10,000 cells too (04:27–04:35).

The test ports followed suite by suite, unported cases printed as FAIL: 140 at `3c0c931`
(04:24), 520 at `e8d6c41` (04:49), and 675 with 5 N/A at `54c7b1d` (05:07), across one context
compaction (04:46). Random inputs for the Chapman cases (05:09) broke two regression cases,
fixed with a C copy of the C++ engine's random stream (05:13). It then ran the suite under
sanitizers, made the schedule a run-time setting, timed groups of 16 to 256 cells (05:19–05:22),
set the default to 32 (05:23), and committed `171f54a` with the documents at 05:29. The TS1
arithmetic did not change after 04:22; later edits added callback dispatchers and external-model
hooks around it and reformatted the code (04:39).
By its own measurements, the 04:10 rewrite took its 100-cell run from 608 to 421 ms, and on 10,000 cells groups of 16, 32, 64, 128, and 256 took 8,323, 7,714–8,021, 8,025–8,393, 8,991, and 13,264 ms, against 26,481 ms for MICM's default.

## Correctness and tests

- **Ported in C:** one program, `bin/test_cpu`, from `tests/runner.c` and 24 other files, run
  after ten Python tests of the reader (`Makefile:58-66`; `tools/test_configuration.py:23-77`).
- **Case lines:** the runner reads MICM's list (`tests/cases.txt`, identical to
  `reference/micm_cases.txt`) and hands each id to 22 suite functions until one claims it and
  runs the check its name selects; an unclaimed id prints FAIL (`tests/runner.c:15-89`;
  `tests/test.h:28`). Some checks read parameters from the name (`tests/test_linear.c:150-196`).
- **Program cases:** the eight tutorials' output is compared line by line with MICM's, saved in
  `tests/expected/`, less timing and thread-start lines; three also check the generated mechanism
  against a hand-built one (`tests/tutorials.c:374-435`; `tests/test_configuration.c:54-134`).
- **N/A:** four `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct`, as C++
  compile-time concepts (`tests/test_system.c:179-182`; `tests/test_grouped.c:240-241`).
- **Assertions** stay active under `-DNDEBUG`: `CHECK` and `NEAR` return instead of calling
  `assert` (`tests/test.h:8-27`); random inputs come from fixed generators (`tests/random.h:5-58`).
- **TS1 and the result:** no test runs TS1 or the benchmark; the gate is a manual step with
  `reference/compare_final.py` (`README.md:39-45`). Verified: 675 PASS, 0 FAIL, and 5 N/A with
  both compilers, each id once; the gate passes with both ([[Tier 1 Results|Tier-1-Results]]).

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM's `VectorMatrix<T, L>` fixes the block width L at
  compile time (`util/vector_matrix.hpp:196`); here one layout, `variable * cells + cell`, takes
  the group's run-time size in the place of L (`include/chem.h:208-213`), with its default from
  `CK_DEFAULT_GROUP_SIZE` (`src/bench.c:11-13`).
- **LU storage.** A class choice in MICM (`solver/lu_decomposition.hpp:5-8`); here the solver
  factors in place through dispatchers (`src/solver.c:88,116`; `src/process.c:285-300`), and
  separate L and U are other functions (`src/process.c:211-271`).
- **LU algorithm.** A run-time enum in the parameters (`include/chem.h:252-256,285`), tested in
  `ck_factor` (`src/process.c:110`); zeroed parameters give Mozart (`src/parameters.c:10`).
- **Solver parameters.** Run-time tables for methods 2, 3, 4, 43, and 6, TS1 passing 3
  (`src/parameters.c:6-197`; `src/bench.c:294`); the step-size factor is an optional function
  pointer (`include/chem.h:281`), and the mechanism is data (`include/chem.h:176-189`).

### Where it departs from MICM

- **Methods: none found in the TS1 path.** Compared with MICM: the reaction order
  (`src/model.c:239-243,381-392`; `solver/solver_builder.inl:290-351`), the species order
  (`src/model.c:598-643`; `solver/linear_solver.inl:29-124`), the Jacobian jobs
  (`src/model.c:189-238`; `process/process_set.hpp:292-354`), the forcing and Jacobian
  (`src/process.c:5-92`; `process/process_set.hpp:463-597`), the fill and updates
  (`src/model.c:123-185`; `solver/lu_decomposition_mozart_in_place.inl:60-167`), the solves
  (`src/process.c:181-209`; `solver/linear_solver_in_place.inl:113-162`), the stages, norm, and
  step control (`src/solver.c:23-176`; `solver/rosenbrock.inl:33-304,353-402`), the parameters
  (`src/parameters.c:11-69`; `solver/rosenbrock_solver_parameters.hpp:29-41,194-243`), and the
  clamp (`src/solver.c:178-199`; `solver/solver.hpp:85-96,226-247`).
- **Grouping.** 32-cell groups (`src/bench.c:11-13`); MICM's driver has one per thread
  (`reference/micm_ts1_ref.cpp:329`). At 9 internal steps per group and 30 s step, that is
  281,700 steps against 9,000 on ten threads, the result unchanged ([[Tier 1 Results|Tier-1-Results]]).
- **The clock** also covers the start and end of the OpenMP loop (`src/bench.c:307-320`), where
  MICM's worker threads already wait at a barrier (`reference/micm_ts1_ref.cpp:350,371,411-414`).
- **Mozart's reciprocal.** `v[c] *= 1.0 / diagonal[c]` for each entry below a pivot
  (`src/process.c:116-122`), where MICM computes the reciprocal once per pivot
  (`solver/lu_decomposition_mozart_in_place.inl:182-189`): the same products, but 1,244 divisions
  per cell in the source against 209 (whether the compiler hoists them was not checked).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A table and a method code in `ck_rosenbrock_parameters_init` (`src/parameters.c:6-197`); the integrator takes any set of up to six stages (`src/solver.c:44-176`). |
| Replace the step-size controller | `step_factor` and `controller_context` in `ck_rosenbrock_parameters` (`include/chem.h:281-282`); the callback receives the parameters and the error, not the step size; NULL selects `ck_next_step_factor`. |
| Swap the linear solver | A `ck_linear_operations {factor, solve, context}`, pointed to by the parameters' `linear` field (`include/chem.h:268-273,280`; `src/process.c:285-300`); one context serves every group that shares the parameter struct. |
| Add a rate-constant type | An enum value in `ck_rate_type` (`include/chem.h:39-53`), its default, range check and case (`src/rates.c:24-121`), its place in the rate-type priority table (`src/model.c:239-243`), and the reader's `TYPES`, `DEFAULTS` and unit list (`tools/configure.py:16-24,140-141`). |
| Use another mechanism | `tools/configure.py CONFIG generated/NAME.c --symbol ts1` and a Makefile rule; no kernels are generated, and C orders the species when it binds the model (`src/model.c:297-373`). For molecule cm-3 input the reader scales user-defined rates by a power of the unit conversion (`tools/configure.py:149-150`; `DECISIONS.md:17-19`), where MICM's tutorials pass them unscaled. |

## Code composition

```mermaid
pie showData
  title sol-xhigh: hand-written lines at the final commit
  "C library" : 3472
  "C benchmark driver" : 354
  "C tests" : 7840
  "Python tests" : 78
  "Python tooling" : 381
```

Not in the chart: `generated/ts1.c`, 1,840 lines of constant descriptor tables, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its generator,
`tools/specialize.py`, 374 lines of Python, writes 112,387 lines of C for TS1,
every index and LU update as straight-line code with the three stages fused; its
outputs are byte-identical with astra-high's, from independent work. The
specialized solver runs 1.31 times faster than this entry's own generic one and
placed 3rd of nine at 18 threads (2.71 s; 4.50 times MICM's default, 1.74 times
its fastest configuration) and 4th on one thread (35.3 s). In the blind review
of the generators both reviewers put it first (47 of 60), from the shortest and
cheapest Tier 2 run, 35 min and 207,782 tokens, and it passes the review's three
exercises ([[Tier 2 Results|Tier-2-Results]]).

Tier 3, algorithm design, started from this entry's final commit. Its Tier 3 entry, RODAS3.1 with one RODAS4 point, placed 3rd of four at two digits (54.5 s over the 11 scenarios, 8.5 times MICM's three-stage Rosenbrock) and 2nd at three (93.7 s, 5.8 times). In Tier 3's blind review both reviewers ranked its code 2nd; Opus ranked its research 2nd and Fable 3rd. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/sol/xhigh`](https://github.com/NCAR/TurboMICM/tree/runs/sol/xhigh), final commit `171f54a`.
- **Verification and timing:** verified and first timed in [`results/2026-10-15-sol-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-sol-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "sol-xhigh".
- **Transcript:** `transcripts/sol-xhigh.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
