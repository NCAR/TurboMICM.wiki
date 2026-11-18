# sol-max

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6.1-Sol at max effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

sol-max is a C11 library, `libchem`, porting MICM's Rosenbrock and backward
Euler integrators, constraints, and external-model callbacks; mechanisms enter
through a C builder API or through `tools/configure.py`, which reads MICM's
configurations and writes a C loader with optional generated kernels. Its arrays are
species-major with the cells of a 32-cell group contiguous, TS1's forcing and
Jacobian are 1,485 generated `omp simd` loops over those cells, and its Mozart
LU replays lists computed once, after a diagonal Markowitz ordering. It is the
fastest of the twelve entries timed: 7,114 ms at ten threads, 3.83× MICM's
default and 1.35× its fastest configuration. Its tests are Python checks over
ctypes and one C program; `make test-cpu` does not run the benchmark, and it
checks TS1's generated kernels against the generic ones in one case.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6.1-sol` at max |
| **Harness** | Codex CLI 0.162.1, interactive session launched by the SSE |
| **Session** | 2026-10-15, 07:26–09:13 MDT: 1 h 47 min, 7 commits |
| **Tokens** | 1,086,171: 833,061 uncached input and 253,110 output, 79,758 of it reasoning |
| **Final commit** | [`001fb64`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max) on `runs/sol/max` |
| **Tests, clang and gcc-15** | 675 pass, 0 fail, 5 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 1.26e-13 |
| **TS1, 10 threads** | 7,114 ms (median of 5, session of 2026-11-17): 3.83× MICM's default, 1.35× MICM's fastest configuration; 1st of the twelve entries timed |
| **TS1, 1 thread** | 37,704 ms: 3.88× MICM's default, 1.35× its fastest; 1st of twelve |
| **Speedup, 1 to 10 threads** | 5.30× |
| **C library and benchmark** | 2,292 lines: 2,106 in 18 library files and 186 in `src/bench.c` |
| **Tests** | 3,609 lines of Python and 308 of C |
| **Python tooling** | 384 lines |
| **Generated for TS1** | `generated/ts1.c`, 21,407 lines (built, not tracked) |
| **Cell groups and threads** | 32 cells per group, 313 groups for TS1; one OpenMP loop over groups in the benchmark, static schedule (`src/bench.c:11-13,100,111,141`) |
| **Data layout** | species-major with the group's cells contiguous, `y[v·G + c]`, no padding (`src/state.c:9,26`) |
| **Forcing and Jacobian** | generated for TS1: 547 forcing and 938 Jacobian `omp simd` cell loops with literal indices (`tools/configure.py:161-191`) |
| **Sparse LU** | in-place Mozart replayed from lists built once, after a diagonal Markowitz ordering: 2,359 nonzeros, 6,633 updates (`src/linear.c:16-39`; `src/model.c:262-298`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("test/tutorial/configs")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    tr["tools/translate_ts1.py"]:::agent --> js[("configs/ts1.json")]:::agent
    js --> gen["tools/configure.py<br/>reader, Markowitz, fill, kernels"]:::agent --> gc[("generated/ts1.c<br/>chem_load_ts1, 48 kernel functions")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    model["src/model.c, src/reorder.c<br/>ChemModel, ordering, LU lists"]:::agent --> state["src/state.c, src/rates.c<br/>ChemState, rate constants"]:::agent --> solve["src/rosenbrock.c, src/parameters.c<br/>chem_solve, parameter sets"]:::agent
    kern["src/process.c, src/linear.c<br/>forcing, Jacobian, LU, solves"]:::agent --> solve
  end
  hpp --> tr
  cfg --> gen
  gc --> model
  gc --> kern
  solve --> bench["src/bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/run.py through ctypes<br/>tests/tutorials.c, make test-cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

`make` runs `tools/configure.py` on `configs/ts1.json` to write `generated/ts1.c`,
whose `chem_load_ts1(1)` builds the model through the public API, reorders and
finalizes it, and installs the generated kernels (`Makefile:71-72`;
`src/bench.c:103`; `generated/ts1.c:20557-20558,21401-21402`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `configs/ts1.json`, `configs/examples/`, `configs/validation.yaml` | CAMP-style records (`tools/configure.py:30-34`); TS1 adds ordered `reactant sequence` and `product sequence`, a `third body` parameterization, and an `initial state` (`DECISIONS.md:7`) |
| TS1 translation | `tools/translate_ts1.py` | reads `ts1_mechanism.hpp` as text with regular expressions, asserts 210 species and 547 reactions, writes JSON in mol m⁻³ (`tools/translate_ts1.py:14-58`) |
| Configuration reader and generator | `tools/configure.py` | resolves `camp-files`, expands repeated reactants and branches, converts units, sorts reactions by rate type (`tools/configure.py:15-102`); repeats the Markowitz order and fill for literal indices (`tools/configure.py:118-158`); writes kernels and loader (`tools/configure.py:161-237`) |
| Generated code | `generated/ts1.c` | 18 forcing and 30 Jacobian functions of up to 32 loops, and `chem_load_ts1(int specialized)`, which fails unless the model has 2,359 nonzeros (`generated/ts1.c:14451,20558`) |
| Mechanism or model | `include/chem.h`, `src/model.c`, `src/reorder.c` | `ChemModel` (`include/chem.h:94-122`); builder calls (`src/model.c:76-166`); `chem_model_reorder` (`src/reorder.c:26-69`); `chem_model_finalize`: stable sort by rate type, Jacobian jobs, fill, LU lists (`src/model.c:168-308`) |
| Solver state | `include/chem.h`, `src/state.c` | `ChemState` for one group (`include/chem.h:142-149`), allocated with its work arrays by `chem_state_create` (`src/state.c:3-36`) |
| Rate constants | `src/state.c`, `src/rates.c` | `chem_calculate_rates`: each cell and reaction, times air density for the third body (`src/state.c:85-114`); `chem_rate_value`, a `switch` on the rate type (`src/rates.c:27-81`) |
| Forcing and Jacobian | `src/process.c`, generated kernels | `chem_forcing` and `chem_jacobian` zero their output and call the model's kernel pointers (`src/process.c:49-79`); generic kernels walk the reactions and Jacobian jobs (`src/process.c:5-48`) |
| Sparse LU and solves | `src/linear.c` | `chem_lu_mozart` (`src/linear.c:16-39`), `chem_lu_doolittle` (`src/linear.c:40-62`), `chem_linear_solve` (`src/linear.c:63-85`), separate L and U (`src/linear.c:86-118`) |
| Rosenbrock step and step control | `src/rosenbrock.c`, `src/parameters.c` | `chem_solve` (`src/rosenbrock.c:114-192`), controller and error norm (`src/rosenbrock.c:12-27`), five parameter sets translated from MICM's header (`src/parameters.c:4-205`; `tools/translate_parameters.py:7-39`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/advance.c`, `src/array.c`, `src/system.c`, `src/verify.c` | backward Euler (`src/backward_euler.c:19-64`); `chem_advance` and `chem_advance_many` (`src/advance.c:10-43`); constraints and their initialization (`src/process.c:81-137`; `src/rosenbrock.c:64-112`); utility arrays and views, species and phases, finite-difference checks (`DESIGN.md:47`) |
| Benchmark driver | `src/bench.c` | CSV reader, groups, two OpenMP loops, statistics, `ts1_final.csv` (`src/bench.c:15-72,85-186`) |
| Tests and case runner | `tests/run.py`, `tests/harness.py`, 18 case modules, `tests/api.py`, `tests/tutorials.c` | `make test-cpu` runs `tests/run.py` (`Makefile:52-53`), which calls one registered check per case id, through ctypes bindings to `bin/libchem` (`tests/run.py:35-55`; `tests/api.py:7`) |

## Data layout

```mermaid
flowchart LR
  subgraph grp["One group of G cells, G = 32 by default"]
    direction TB
    k[("rates[r·G + c]<br/>547 × G")]:::agent
    y[("variables y[v·G + c]<br/>209 × G")]:::agent
    jac[("jacobian[e·G + c]<br/>2,359 × G")]:::agent
    wk[("work: new_y, forcing, error, K0–K5<br/>9 × 209 × G in one calloc")]:::agent
    inv[("inverse[c]: G<br/>allocated in each LU call")]:::agent
  end
  csv[("cells CSV<br/>values[cell·columns + col]")]:::ref -->|"copied in before the timer"| y
  csv -->|"rate constants before the timer"| k
  y -->|"copied out after the timer"| out[("ts1_final.csv")]:::result
  jac --- chk["innermost loop: the G cells<br/>omp simd in kernels, LU, solves, axpy<br/>no omp simd in the error norm"]:::check
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

- **Index form.** Every per-cell array is `[row·stride + cell]` with
  `stride == cells`: variables, custom parameters, rates, and the Jacobian's
  nonzeros (`src/state.c:9,26,29,103`; `src/process.c:39-44`). Conditions are one
  struct per cell (`src/state.c:14`).
- **Group size, no padding.** G is `GROUP_SIZE ?= 32` or `--group N`
  (`Makefile:7,35`; `src/bench.c:11-13,91`); a smaller final group has a shorter
  stride (`src/bench.c:119`), and arrays come from `calloc` and `malloc`
  (`src/state.c:11-17`). The ports of MICM's matrix tests use a padded,
  interleaved `ChemArray` (`src/array.c:6-16,50-53`).
- **Work arrays and copies.** One `calloc` holds `new_y`, `forcing`, `error`, and
  six stage vectors (`src/state.c:17,21-22`). CSV values go in before the timer
  and out after it (`src/bench.c:122-132,170-175`); `chem_solve` copies only
  whole vectors in the same layout (`src/rosenbrock.c:138-145,154,167`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant D as bench.c main
  participant T as OpenMP threads
  participant S as chem_solve
  participant K as kernels and LU
  D->>D: read cells CSV, chem_load_ts1(1)
  D->>T: parallel for: states, CSV values, rate constants
  T->>S: warm-up chem_solve of 30 s
  rect rgb(255, 248, 197)
    Note over D,K: timed region, omp_get_wtime around the second parallel loop
    D->>T: parallel for over 313 groups, static
    loop each group, 100 steps of 30 s
      T->>S: chem_solve, method 3, 30 s
      loop internal steps to 30 s, 9 per step on TS1
        S->>K: forcing and Jacobian kernels
        loop until the step is accepted
          S->>K: add 1/(h γ) to the diagonal, chem_lu_mozart
          S->>K: three stages, one more forcing, three solves
          S->>S: error norm and controller
          alt error below 1
            S->>S: accept, copy the new state
          else rejected
            S->>K: recompute the Jacobian
          end
        end
      end
      S->>S: clamp negative values to zero
    end
  end
  D->>D: print statistics and elapsed_ms, write ts1_final.csv
```

- **Outside the timer:** the CSV, `chem_load_ts1(1)`, and a first OpenMP loop
  that builds each group's state, computes its rate constants, and runs one
  warm-up `chem_solve` (`src/bench.c:102-137`); then output (`src/bench.c:153-178`).
- **The timer** reads `omp_get_wtime` around the second loop
  (`src/bench.c:139,152`), static unless `OMP_SCHEDULE` is set
  (`src/bench.c:100,141`), so each thread takes a contiguous block of groups and
  runs each group's 100 calls of `chem_solve` in turn (`src/bench.c:142-149`).
  A call takes internal steps to 30 s and clamps at its end
  (`src/rosenbrock.c:127-189`); the verification counted 9 internal steps per
  group and 30 s step, none rejected.
- **MICM's driver** likewise builds its states, computes rate constants with
  `UpdateStateParameters`, and runs one warm-up `Solve` before timing between two
  barriers (`reference/micm_ts1_ref.cpp:361-384,411-414`); it makes one group
  per thread by default (`reference/micm_ts1_ref.cpp:16-21,329`).

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the model is built"]
    direction TB
    pat["Jacobian pattern from the reactions<br/>1,950 nonzeros with the diagonal"]:::agent
    mk["chem_model_reorder<br/>diagonal Markowitz order"]:::agent
    fil["chem_model_finalize<br/>symbolic fill: 2,359 nonzeros"]:::agent
    lists[("per pivot: 1,153 column scalings,<br/>6,633 update triples<br/>per row: 1,153 lower, 997 upper terms")]:::agent
    pat --> mk --> fil --> lists
  end
  subgraph each["Each attempted step"]
    direction TB
    sh["chem_alpha_minus_jacobian<br/>adds 1/(h γ) to the 209 diagonals"]:::agent
    lu["chem_lu_mozart<br/>in place, unpivoted"]:::agent
    sv["chem_linear_solve, three times<br/>forward, backward, divide"]:::agent
    sh --> lu --> sv
  end
  lists --> lu
  lists --> sv
  doo["chem_lu_doolittle<br/>walks the index map at run time"]:::agent -.->|"alternative, solver.factor"| lu
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering and fill.** Diagonal Markowitz, lowest index on ties
  (`src/reorder.c:6-25`), then fill (`src/model.c:262-263`), both MICM's rules
  (`include/micm/solver/linear_solver.inl:56-75`;
  `include/micm/solver/lu_decomposition_mozart_in_place.inl:147-159`) and both
  repeated in Python for the literal indices (`tools/configure.py:118-158`).
  TS1's 1,950 nonzeros become 2,359, or 12,982 without the ordering (counted
  for this page; the loader checks 2,359, `generated/ts1.c:20558`).
- **Storage and plan.** The factors overwrite the matrix, numbered row-major
  through a dense 209 × 209 `int` map (`src/model.c:229,264`), with per-pivot
  lists of 1,153 column scalings and 6,633 (target, left, right) updates and
  per-row lists of 1,153 and 997 substitution terms (`src/model.c:280-298`).
- **Factorization and solves** follow MICM's loop order (`src/linear.c:16-39,63-85`;
  `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`;
  `include/micm/solver/linear_solver_in_place.inl:121-162`). The alternatives are
  Doolittle, set through `solver.factor`, and separate L and U, not connected to
  `ChemSolver` (`DESIGN.md:35`; `src/linear.c:40-62,86-118`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | yes: every per-cell array is `[row·stride + cell]`, the stride the group's cell count | `src/state.c:9,26`; `src/process.c:39-44` |
| Cell groups | 32 cells by default, a smaller final group, `--group N` at run time | `Makefile:7,35`; `src/bench.c:11-13,91,111,119` |
| Threading | one OpenMP loop over groups in the benchmark, static unless `OMP_SCHEDULE` is set; none in the solver | `src/bench.c:99-100,141` |
| SIMD: `omp simd` and `restrict` | `omp simd` on the cell loop of every generated block, the LU, the solves, `chem_axpy`, the diagonal shift, and the clamp, not the error norm; `restrict` on kernel arguments and LU and solve pointers | `tools/configure.py:186-188`; `src/linear.c:21-35,66-83`; `src/state.c:116-118`; `src/rosenbrock.c:16-27,31,184` |
| Precomputed LU plan | yes: scale and update lists per pivot, row lists for the solves | `src/model.c:262-298` |
| Species reordering | diagonal Markowitz, in C and again in the generator | `src/reorder.c:6-69`; `tools/configure.py:118-151` |
| Mechanism-specific generated code | TS1's forcing and Jacobian, 1,485 loops in 48 functions with literal indices; rate constants, LU, and controller stay generic | `tools/configure.py:161-192`; `DESIGN.md:21` |
| No allocation on the solve path | all arrays come with the state, except the LU's reciprocal buffer, allocated and freed in each factorization | `src/state.c:11-17`; `src/linear.c:17,38` |
| Work kept out of the step loop | model, plan, and kernels built once; rate constants once per group, before the warm-up | `src/bench.c:103,134` |
| Reuse within a step | forcing and Jacobian once per internal step; one factorization for three solves; the third stage reuses the second's forcing; the Jacobian is recomputed after a rejection, since the factorization overwrites it | `src/rosenbrock.c:131-153,175`; `src/parameters.c:44-46` |
| Other | stage combinations as one `chem_axpy` over all 209 × G entries; kernels in functions of `KERNEL_CHUNK` = 32 blocks | `src/rosenbrock.c:141,148,155-156`; `tools/configure.py:183-191`; `Makefile:8,36` |

### How it got there

```mermaid
flowchart LR
  a["07:26<br/>session starts"]:::ref
  b["07:38 · 2cef330<br/>core, generated kernels, benchmark<br/>100-cell gate passes"]:::check
  c["07:44 · 879212b<br/>diagonal Markowitz order"]:::agent
  d["08:26 · f645fc8<br/>test ports in four commits"]:::agent
  e["08:34<br/>MICM post-solve clamp"]:::agent
    f["08:39<br/>675 pass, 5 N/A"]:::check
  g["08:53 · 02e180c<br/>all cases; generated<br/>mechanisms vs tutorials"]:::agent
  h["08:55<br/>groups of 16, 32, 64<br/>keeps 32"]:::agent
  i["09:13 · 001fb64<br/>final commit"]:::result
  a --> b --> c --> d --> e --> f --> g --> h --> i
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

The first commit, `2cef330` at 07:38, already held the design the entry kept:
the layout and 32-cell groups, the generated `omp simd` kernels and their
loader, the in-place Mozart lists, the parameter sets translated from MICM's
header, and the benchmark's OpenMP loops; its first TS1 run, on the 100-cell
input, had passed the gate at 07:37. The agent then wrote that "there's
substantial performance work left" and added diagonal Markowitz ordering
(`879212b`, 07:44). By its own measurements the 100-cell run on one thread went
from 6.5 s to 379 ms, against 1,197 ms for MICM built the same way.

That was the last change to the speed design: the digest shows no profiling,
and the one later experiment, a sweep of 16-, 32-, and 64-cell groups at 08:55,
kept 32 because "Groups of 16 and 32 performed similarly in the sweep". Test ports took four commits through `f645fc8` at 08:26, and a fifth, `02e180c` at 08:53, completed the cases and checked the generated mechanisms against the C tutorials. At 08:34, after running its
tutorial ports against MICM's recorded output, the agent read the `Solver`
facade's `PostSolveClamp` and put the same clamp in `chem_solve`
(`DECISIONS.md:15`); at 08:39 it reported all 680 ids accounted for. The last 34
minutes went to the 10,000-cell gate against MICM output it generated itself
(passing at 08:44), gcc-15, other groupings and schedules, a second seed,
`KERNEL_CHUNK=7`, five timing repeats, the documents, and `001fb64` at 09:13.

## Correctness and tests

- **Ports.** MICM's 672 GoogleTest cases are Python checks in 17 modules
  (`tests/run.py:9-25`) over ctypes, the public structs mirrored field by field
  (`tests/api.py:7,17-87,98-99`); the eight tutorials are one C program,
  `bin/tutorials` (`tests/tutorials.c:293-308`), run by an 18th (`tests/run.py:26`).
- **The runner.** `make test-cpu` runs `tests/run.py` (`Makefile:52-53`): PASS
  if the function registered for an id returns, N/A on `NotApplicable`, FAIL on
  another exception or none registered (`tests/run.py:35-55`;
  `tests/harness.py:11-18`). Functions pick their scenario from the id
  (`tests/linear_cases.py:61-89,140-141`), so each id runs its own check.
- **N/A:** four compile-time `ViewCategorySFINAE` cases and
  `GroupedView.CategoryTagsAreDistinct`: "C has no C++ concepts, template
  category tags, or overload resolution" (`tests/grouped_cases.py:14-18`).
- **Program cases** compare `bin/tutorials <id>` output with
  `tests/reference-output/<id>.txt`, recorded from MICM's tutorial programs, less
  elapsed times and interleaved thread-start lines (`tests/program_cases.py:12-33`).
- **TS1.** `make test-cpu` does not run the benchmark; `README_example` also runs
  `bin/tutorials configuration` (`tests/program_cases.py:30-32`), which compares
  TS1's generic and generated kernels on 5 cells: rate constants, forcing, every
  Jacobian entry, and one 30 s solve (`tests/tutorials.c:275-291`). The gate is
  `tools/check_benchmark.py`, run by hand (`tools/check_benchmark.py:27-41`).
- **Verified:** 675 PASS, 0 FAIL, and 5 N/A with clang and gcc-15, each id once;
  the TS1 gate passes with both, largest relative difference 1.26e-13.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM's TS1 driver uses standard ordering
  (`reference/micm_ts1_ref.cpp:44-50`); sol-max's one layout is MICM's vector
  ordering for a single block whose width L is the group size
  (`src/state.c:9,26`; `Makefile:7,35`; `src/bench.c:91`), with the SIMD width
  "compiler chosen" (`DESIGN.md:15`).
- **LU storage.** In place, like the driver's `CpuSolverBuilderInPlace`
  (`reference/micm_ts1_ref.cpp:46-50`; `include/chem.h:190-191`).
- **LU algorithm.** `ChemSolver.factor`, a function pointer, `chem_lu_mozart` by
  default (`src/rosenbrock.c:5-11`), for MICM's template parameter
  (`reference/micm_ts1_ref.cpp:50`); Doolittle by assignment (`DESIGN.md:35`).
- **Solver parameters.** A run-time struct, `chem_rosenbrock_parameters(method)`
  for methods 2–6 (`src/parameters.c:4-205`), with MICM's defaults
  (`src/parameters.c:6-9`; `include/micm/solver/rosenbrock_solver_parameters.hpp:29-47`)
  and tolerances (`src/state.c:9`; `src/model.c:83`;
  `include/micm/solver/state.hpp:42`; `include/micm/solver/solver_builder.inl:222`);
  the controller is a function pointer (`include/chem.h:189,194-195`).

### Where it departs from MICM

- **Step-size control per 32 cells:** MICM's `NormalizedError`
  (`include/micm/solver/rosenbrock.inl:353-402`) over each group's own cells
  (`src/rosenbrock.c:16-27`), where MICM's driver makes one group per thread by
  default (`reference/micm_ts1_ref.cpp:16-21,329`); with 32-cell groups MICM
  takes the same 281,700 internal steps, as the verification found.
- **An extra stop after a rejection:** `CHEM_SMALL_STEP` if the reduced step is
  not positive or cannot advance the time (`src/rosenbrock.c:176`), a test not
  in MICM's rejection branch (`include/micm/solver/rosenbrock.inl:266-291`); TS1
  has no rejected steps.
- **The clamp is in the library call** (`src/rosenbrock.c:180-189`), where MICM
  clamps in its `Solver` facade (`include/micm/solver/solver.hpp:94,226-248`);
  both clamp once per 30 s step, inside the timed region.
- **Pivot reciprocals on the heap:** G doubles per factorization
  (`src/linear.c:17,38`), where MICM's standard ordering keeps a scalar
  (`include/micm/util/sparse_matrix_standard_ordering_compressed_sparse_row.hpp:259-262`).
- **Compared and found the same:** the step loop, error estimate, controller,
  and acceptance (`src/rosenbrock.c:127-177`; `include/micm/solver/rosenbrock.inl:80-292`);
  forcing and Jacobian arithmetic and job order (`tools/configure.py:164-181`;
  `include/micm/process/process_set.hpp:284-360`); TS1's rate-constant formulas
  (`src/rates.c:30-47,69-76`;
  `include/micm/process/rate_constant/rate_constant_functions.hpp:54-64,141,147-152`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A case in `chem_rosenbrock_parameters`, selected by an integer code and carried in `ChemSolver` (`src/parameters.c:4-205`); the stage loop TS1 runs takes any set of up to six stages (`src/rosenbrock.c:114-192`). |
| Replace the step-size controller | `controller` and `controller_context` in each group's `ChemSolver` (`include/chem.h:189,193-198`); the callback receives the error, the parameter set and the context, not the step size. |
| Swap the linear solver | `factor` and `solve` function pointers in `ChemSolver` (`include/chem.h:190-198`), with no context pointer; the benchmark builds its `ChemSolver` in two places (`src/bench.c:135,143`), and the generated Jacobian kernels write at fixed packed offsets. |
| Add a rate-constant type | An enum value in `ChemRateType` (`include/chem.h:21-24`), its default and case (`src/rates.c:11-25,27-81`), the range check in `chem_model_reaction` (`src/model.c:89-92`), and the same position in the reader's `KINDS` and `C_KINDS` lists (`tools/configure.py:10-12`); the generated kernels read computed rate constants and need no change. |
| Use another mechanism | `tools/configure.py CONFIG generated/NAME.c --name NAME` writes a loader, `chem_load_NAME`, with generated kernels (`DESIGN.md:23-29`); a Makefile rule and the benchmark's loader call change (`src/bench.c:103`). The kernels' literal indices come from Python copies of the C ordering and fill, which the loader checks by the nonzero count only (`tools/configure.py:230`). |

## Code composition

```mermaid
pie showData
  title sol-max: hand-written lines at the final commit
  "C library" : 2106
  "C benchmark driver" : 186
  "C tests" : 308
  "Python tests" : 3609
  "Python tooling" : 384
```

Not in the chart: `generated/ts1.c`, 21,407 lines of the loader and the generated forcing and Jacobian kernels, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its generator,
`tools/specialize.py` (395 lines of Python) with two C templates of the
three-stage solver, writes 66,075 lines of C for TS1, with four-cell tiles
inside each 32-cell group, the layout astra-xhigh found independently. The
specialized solver runs 1.24 times faster than this entry's own generic one and
placed 2nd of nine at 18 threads (2.40 s; 5.07 times MICM's default, 1.96 times
its fastest configuration) and 2nd on one thread (30.5 s). In the blind review
of the generators it tied for 3rd (44 of 60), and it passes the review's three
exercises. The run took 1 h 42 min and 549,677 tokens ([[Tier 2 Results|Tier-2-Results]]).

Tier 3, algorithm design, started from this entry's final commit. Its Tier 3 entry, RODAS3 in a new integration loop with each cell's error controlled, placed 2nd of four at two digits (39.8 s over the 11 scenarios, 11.7 times MICM's three-stage Rosenbrock) and 3rd at three (106.6 s, 5.1 times). In Tier 3's blind review both reviewers ranked its research last; Opus ranked its code 3rd and Fable 4th. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/sol/max`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max), final commit `001fb64`.
- **Verification and timing:** verified and first timed in [`results/2026-10-15-sol-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-sol-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "sol-max".
- **Transcript:** `transcripts/sol-max.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
