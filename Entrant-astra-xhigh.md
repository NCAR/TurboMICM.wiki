# astra-xhigh

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6-Astra at extra-high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

astra-xhigh is a C11 library, `chem`, with Rosenbrock and backward Euler
integrators; a mechanism is an immutable `chem_mechanism`, written in C or emitted
by `tools/generate.py` from MICM's YAML/JSON format, TS1's from `configs/ts1.json`
(`README.md:3-4,78-94`; `DESIGN.md:3-7`). For speed it generates TS1's forcing and
Jacobian as 1,485 `omp simd` loops with literal indices, solves 32-cell groups with
the cells contiguous in one OpenMP loop, and factors each group in place from a
precomputed Mozart operation list after a diagonal Markowitz ordering
(`tools/generate.py:79-99`; `src/bench.c:13-15,201`; `src/linear.c:53-103`). It
ranks second of the twelve entries timed: 7,370 ms on ten threads, 3.70× MICM's
default and 1.30× its fastest configuration. All 680 cases pass, none N/A, but
`make test-cpu` does not run TS1, which `tools/check_ts1.py` checks separately,
and the generator repeats the library's Markowitz ordering and fill in Python to
get its indices (`tools/check_ts1.py:27-42`; `tools/generate.py:13-34,60-75`).

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6-astra` at xhigh |
| **Harness** | Codex CLI 0.163.0, interactive session launched by the SSE |
| **Session** | 2026-10-15, 21:17–23:35 MDT: 2 h 18 min, 11 commits |
| **Tokens** | 1,879,105: 1,607,225 uncached input and 271,880 output, 48,132 of it reasoning |
| **Final commit** | [`fbd365c`](https://github.com/NCAR/TurboMICM/tree/runs/astra/xhigh) on `runs/astra/xhigh` |
| **Tests, clang and gcc-15** | 680 pass, 0 fail, 0 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 2.03e-13 |
| **TS1, 10 threads** | 7,370 ms (median of 5, session of 2026-11-17): 3.70× MICM's default, 1.30× MICM's fastest configuration; 2nd of the twelve entries timed |
| **TS1, 1 thread** | 38,275 ms: 3.82× MICM's default, 1.33× its fastest; 2nd of twelve |
| **Speedup, 1 to 10 threads** | 5.19× |
| **C library and benchmark** | 3,312 lines: 3,085 in 28 library files and 227 in `src/bench.c` |
| **Tests** | 6,573 lines of C and 66 of Python |
| **Python tooling** | 464 lines |
| **Generated for TS1** | `generated/ts1.c`, 16,341 lines (built, not tracked) |
| **Cell groups and threads** | 32 cells per group, 313 groups for 10,000 cells; OpenMP loops over groups in the benchmark only, one for the warm-up and one timed, static by default (`src/bench.c:13-15,148,177,190,201`) |
| **Data layout** | species-major with the group's cells contiguous, `y[s·G + c]`; no padding (`src/state.c:20-23,32`) |
| **Forcing and Jacobian** | generated for the mechanism: 547 forcing and 938 Jacobian `omp simd` loops with literal indices (`tools/generate.py:79-99`) |
| **Sparse LU** | in place, Mozart, replayed from a precomputed operation list after a diagonal Markowitz ordering (`src/linear.c:53-103`; `src/model.c:122-137`) |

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
    tr["tools/translate_ts1.py"]:::agent --> js[("configs/ts1.json")]:::agent
    js --> gen["tools/configure.py read,<br/>tools/generate.py emit"]:::agent --> gc[("generated/ts1.c<br/>tables, forcing, jacobian")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    model["src/model.c<br/>chem_model_create"]:::agent --> plan["src/linear.c<br/>Markowitz, LU plan"]:::agent --> st["src/state.c<br/>states, rate constants"]:::agent
    st --> solve["src/rosenbrock.c<br/>chem_ros_solve"]:::agent --> lin["src/linear.c<br/>chem_lu_factor, chem_lu_solve"]:::agent
  end
  hpp --> tr
  cfg --> gen
  gc --> model
  gc -.->|"kernels"| solve
  solve --> bench["src/bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  bench --> chk["tools/check_ts1.py<br/>100-cell gate, 9 settings"]:::check
  solve --> tests["make test-cpu<br/>bin/test_cpu, 680 cases"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

Make compiles `generated/ts1.c` into the benchmark, and `chem_model_create` derives the
species order, jobs, and LU plan from it (`Makefile:61-66,75-77`; `src/bench.c:12,174`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `configs/ts1.json`; `configs/chapman.json` and three tutorial directories | TS1 in CAMP-style JSON with ordered reactant and product arrays, initial conditions, and default rate parameters; the other four serve the tests (`DECISIONS.md:16-31`; `Makefile:68-73,103-122`) |
| TS1 translation | `tools/translate_ts1.py` | transcribes species, reactions, concentrations, parameters, and conditions from the header's text with regular expressions, without compiling it; rejects an unrecognized reaction and requires 210 species and 547 reactions (`tools/translate_ts1.py:13-63`) |
| Configuration reader and generator | `tools/configure.py`, `tools/generate.py` | `read` resolves `camp-files`, expands `qty` and branched reactions, and converts molecule cm⁻³ rate units (`tools/configure.py:23-110`); `emit` writes the species, reaction, and default tables and, unless `--no-kernels`, the two kernels (`tools/generate.py:8-109`) |
| Generated code | `generated/ts1.c` | `ts1_mechanism`: 210 species, 547 reactions, 168 default parameters, and static `forcing` and `jacobian` functions (`tools/generate.py:35-108`) |
| Mechanism or model | `include/chem.h`, `src/model.c` | `chem_mechanism` borrows immutable arrays (`include/chem.h:107-122`); `chem_model_create` maps species, names custom parameters, builds the pattern, Markowitz order, LU plan, and Jacobian jobs, and picks the kernels (`src/model.c:53-209`) |
| Solver state | `src/state.c` | `chem_state_create` allocates one group's concentrations, rates, parameters, conditions, tolerances, nine work vectors, Jacobian, and scratch row (`src/state.c:14-45`) |
| Rate constants | `src/state.c`, `src/rates.c`, `src/system.c` | `chem_calculate_rates` calls `chem_rate_calculate`, a switch on the rate type, per reaction and cell, and multiplies in the third body's air density (`src/state.c:167-188`; `src/rates.c:50-100`; `src/system.c:105-110`) |
| Forcing and Jacobian | `generated/ts1.c`, `src/model.c`, `src/external.c` | the generated kernels, or the generic `chem_forcing` and `chem_jacobian` (`src/model.c:211-252`), called through `chem_state_forcing` and `chem_state_jacobian` (`src/external.c:166-169`) |
| Sparse LU and solves | `src/linear.c`, `src/constraints.c`, `src/state.c` | `chem_markowitz`, `chem_lu_create`, `chem_lu_factor`, `chem_lu_solve` (`src/linear.c:25-155`); the diagonal shift (`src/constraints.c:103-112`); per-state dispatch (`src/state.c:83-94`) |
| Rosenbrock step and step control | `src/rosenbrock.c`, `src/parameters.c` | `chem_ros_solve`, `chem_ros_controller`, `chem_normalized_error` (`src/rosenbrock.c:14-120`); five parameter sets (`src/parameters.c:6-179`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/solver.c`, `src/process.c`, `src/system.c`, `src/array.c`, `src/sparse.c`, `src/factor.c`, `src/verify.c` | backward Euler (`src/backward_euler.c:19-75`); an owned solver built from species, phases, and processes that runs either integrator (`src/solver.c:11-82`); constraints and external models (`src/constraints.c`, `src/external.c`); matrix utilities, separate L/U, finite-difference checks; none on the TS1 path |
| Benchmark driver | `src/bench.c` | parses options, builds the model with Mozart, makes one state per group, reads the CSV, warms up, times the steps, writes `ts1_final.csv` (`src/bench.c:144-227`) |
| Tests and case runner | `tests/main.c`, `tests/test_*.c`, `examples/tutorials.c`, `tools/test_registry.py`, `tools/check_ts1.py` | one C program for the 680 cases (`Makefile:45-52`; `tests/main.c:4-28`); the separate TS1 check (`tools/check_ts1.py:1-42`) |

## Data layout

```mermaid
flowchart LR
  csv[("cells CSV<br/>one row per cell")]:::ref
  subgraph grp["One state: a group of G cells, G = 32"]
    direction TB
    cond[("conditions[c]<br/>G structs: T, p, air density")]:::agent
    cust[("custom[p·G + c]<br/>168 × G")]:::agent
    rk[("rates[r·G + c]<br/>547 × G")]:::agent
    y[("y[s·G + c]<br/>209 × G")]:::agent
    work[("work[(k·209 + s)·G + c]<br/>9 × 209 × G: ynew, forcing, error, K")]:::agent
    jac[("jacobian[e·G + c]<br/>2,381 × G, factored in place")]:::agent
    scr[("scratch[c]<br/>G pivot reciprocals")]:::agent
  end
  csv -->|"read_cells"| cond --> rk
  csv --> cust --> rk
  csv --> y --> work
  rk --> jac --> scr
  y -->|"write_final"| out[("ts1_final.csv<br/>one row per cell")]:::result
  inner["innermost loop: the G cells<br/>omp simd in kernels, LU, axpy<br/>none in error norm, rates, clamp"]:::check
  y -.- inner
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

- **Index forms and padding.** Each item has one contiguous run of the group's G
  cells: `y`, `rates`, `custom`, `jacobian`, and nine work vectors, `ynew`, the
  forcing at y, the error, and six stages (`src/state.c:20-23,32,176-183`;
  `src/rosenbrock.c:40-43`). G is 32 (`CHEM_GROUP_SIZE` or `--group-size`), 16 for
  the last of 313 groups; no padding, plain `calloc` (`src/bench.c:13-15,162,177-185`).
- **Copies.** CSV rows into the group's columns and back (`src/bench.c:91-98,123-129`);
  in the solver, whole-vector `memcpy` and `memset` only (`src/rosenbrock.c:59-103`).
- **Innermost loop.** The cells: under `omp simd` in the generated kernels, LU,
  `axpy`, and shift (`tools/generate.py:79-82`; `src/linear.c:86-124`;
  `src/rosenbrock.c:10`; `src/constraints.c:109`), without it in the error norm, rate
  constants, clamp, and generic kernels (`src/rosenbrock.c:17-24`;
  `src/state.c:160-185`; `src/model.c:214-251`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant B as bench.c main
  participant T as OpenMP threads
  participant R as chem_ros_solve
  participant K as kernels and LU
  B->>B: model with Mozart plan, 313 states, read CSV
  B->>T: parallel for over groups, untimed
  T->>R: after the rate constants, one 30 s warm-up step, clamp
  rect rgb(255, 248, 197)
    Note over B,K: timed region, omp_get_wtime
    B->>T: parallel for schedule(runtime), static blocks
    loop 100 steps of 30 s, for each group in turn
      T->>R: chem_ros_solve(state, 30 s, ROS3)
      loop internal steps, 9 per 30 s step
        R->>K: forcing and Jacobian at y
        loop until accepted
          R->>K: shift diagonal, chem_lu_factor
          R->>K: 3 stages: 1 new forcing, 3 solves
          alt error norm below 1, controller sets h
            R->>R: accept, y takes ynew
          else rejected
            R->>K: Jacobian at y again
          end
        end
      end
      T->>T: chem_state_clamp, add statistics
    end
  end
  B->>B: elapsed_ms, statistics, ts1_final.csv
```

- **Before the timer.** The model with the Mozart plan, one state per group, the
  CSV, and ROS3; then an OpenMP loop computes each group's rate constants, once,
  solves one warm-up step, and clamps (`src/bench.c:174-195`).
- **Timer and threads.** `omp_get_wtime` around a second loop,
  `omp parallel for schedule(runtime)`, static unless `--schedule` or `--chunk`
  changes it (`src/bench.c:148,172,200-210`): each of ten threads takes a
  contiguous block of about 31 groups and runs each group's 100 steps in turn.
- **Each solver call.** Per internal step, the forcing and Jacobian at y; per
  attempt, the shift, the factorization, and three stages with one new forcing and
  three solves; then acceptance, or rejection and a new Jacobian; then the clamp
  (`src/rosenbrock.c:59-114`; `src/parameters.c:39-41`; `src/bench.c:205`). The
  work equals MICM's with 32-cell groups: 281,700 internal steps, none rejected,
  563,400 function calls, and 845,100 linear solves.
- **MICM's driver** also puts its setup, rate constants, and one warm-up step before
  the timer, and each of its `Solve` calls ends in a clamp
  (`reference/micm_ts1_ref.cpp:355-414`; MICM's `include/micm/solver/solver.hpp:85-96`);
  it defaults to one group per thread (`reference/micm_ts1_ref.cpp:329`).

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the model is built"]
    direction TB
    pat["Jacobian pattern<br/>1,944 nonzeros, 209 rows"]:::agent --> mk["chem_markowitz<br/>diagonal Markowitz order"]:::agent --> dg["permute, add diagonal<br/>1,950 nonzeros"]:::agent
    dg --> fill["chem_lu_create: symbolic fill<br/>2,381 nonzeros, 431 fill-ins"]:::agent
    fill --> moz[("Mozart operation list<br/>209 + 1,244 + 6,986 = 8,439")]:::agent
    fill -.-> doo[("Doolittle list, unused by TS1<br/>6,986 + 1,244 = 8,230")]:::agent
  end
  subgraph each["Each attempted step"]
    direction TB
    jac["generated Jacobian<br/>2,381 × G values"]:::agent --> sh["add 1/(h·γ) to 209 diagonals"]:::agent
    sh --> fac["chem_lu_factor, in place<br/>8,439 omp simd cell loops"]:::agent --> sol["chem_lu_solve, 3 per attempt<br/>1,244 + 928 updates, 209 divisions"]:::agent
  end
  py["tools/generate.py repeats<br/>Markowitz and fill"]:::agent -.->|"literal indices"| jac
  moz --> fac
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering and fill.** The pattern comes from each variable reactant's column
  (`src/model.c:101-113`); `chem_markowitz` uses MICM's cost (r − 1)(c − 1) and
  lowest-index ties (`src/linear.c:128-155`; MICM's
  `include/micm/solver/linear_solver.inl:30-124`); `chem_lu_create` computes the fill
  on a dense n × n byte matrix and numbers the nonzeros by row (`src/linear.c:30-51`).
  The diagram's counts were made for this page from `configs/ts1.json` by these
  lines; 2,381 matches the generated Jacobian's largest index, 2,380, and without
  the reordering the fill gives 12,982.
- **Plan, factorization, and solves.** A flat `{target, left, right, kind}` list
  (`include/chem.h:125`; `src/linear.c:53-69`) in the order of MICM's in-place Mozart
  (MICM's `include/micm/solver/lu_decomposition_mozart_in_place.inl:70-107`),
  replayed in place, one `omp simd` cell loop per operation (`src/linear.c:78-103`);
  forward and backward solves as in MICM (`src/linear.c:105-126`; MICM's
  `include/micm/solver/linear_solver_in_place.inl:113-167`).
- **Alternatives.** A Doolittle list for the same executor (`src/linear.c:61-67`),
  the owned solver's default (`src/solver.c:7`); per-state LU hooks
  (`src/state.c:75-94`); CSR or CSC matrices with combined or separate L and U
  (`src/factor.c:56-99`). Nothing at run time checks the generator's Python copy of
  the ordering and fill against the C plan (`src/model.c:201-202`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | every solver array keeps the group's cells contiguous for each species, reaction, or matrix element; no padding or alignment | `src/state.c:20-23,32`; `src/linear.c:82-83` |
| Cell groups | 32 cells by default, with one state, step size, and error norm per group; `--group-size` at run time | `src/bench.c:13-15,162,177-187`; `src/rosenbrock.c:47,96` |
| Threading | one `omp parallel for schedule(runtime)` over groups for the warm-up and one for the timed steps, static by default; no parallel region in the library | `src/bench.c:148,172,190,201` |
| SIMD: `omp simd` and `restrict` | `omp simd` on the cell loop of every generated kernel loop, LU operation, substitution, `axpy`, and the diagonal shift; `restrict` on the kernels, `axpy`, and the solve | `tools/generate.py:77-80`; `src/linear.c:86-124`; `src/rosenbrock.c:8-12`; `src/constraints.c:109` |
| Precomputed LU plan | flat `{target, left, right, kind}` list, 8,439 operations for TS1 with Mozart | `include/chem.h:125`; `src/linear.c:53-69` |
| Species reordering | diagonal Markowitz, in C when the model is built and again in Python when the kernels are generated | `src/linear.c:128-155`; `src/model.c:122-137`; `tools/generate.py:13-34` |
| Mechanism-specific generated code | forcing and Jacobian: 547 and 938 loops with literal species, element, and rate indices and yields | `tools/generate.py:83-99`; `Makefile:61-66` |
| No allocation on the solve path | all arrays allocated by `chem_state_create` before the warm-up; the solver only resets and copies | `src/state.c:20-24`; `src/rosenbrock.c:59-62,73-81` |
| Work kept out of the step loop | rate constants once per group before the warm-up; branched and surface terms, Jacobian jobs, and the LU plan when the model is built | `src/bench.c:192`; `src/rates.c:26-43`; `src/model.c:86,167-200` |
| Reuse within a step | the forcing at y is computed once per internal step and reused by retries; ROS3's third stage reuses the second's forcing | `src/rosenbrock.c:60,73,81`; `src/parameters.c:39-41` |
| Other | stage and solution updates are one `axpy` over all 209 × G values; run-time schedule and chunk; `--generic` selects the table-driven kernels | `src/rosenbrock.c:76,83,91,93`; `src/bench.c:150-163,176` |

### How it got there

```mermaid
flowchart LR
  a["21:17<br/>goal given"]:::ref --> b["21:22<br/>rate formulas, both LU lists"]:::agent --> c["21:31<br/>bench: 32-cell groups,<br/>generated kernels"]:::agent
  c --> d["21:32<br/>TS1 check passes, 100 cells"]:::check --> e["21:41 · 342a206<br/>numerical core, 32 cases"]:::agent --> f["22:15<br/>LU cases miss 1e-12,<br/>C++ random engines ported"]:::warn
  f --> g["23:24 · 13712a5<br/>680 cases, clamp after solves"]:::check --> h["23:28<br/>group and schedule pilot,<br/>32 cells, static kept"]:::agent --> i["23:35 · fbd365c<br/>final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The speed design came first. After reading MICM's Rosenbrock, LU, and
process-set sources (21:18–21:20), the agent wrote the rate formulas and both LU
lists by 21:22, and at 21:31 `src/bench.c` with 32-cell groups, a static OpenMP
loop, and the generated kernels, saying it had "ported the reference's species
reordering, which reduces sparse LU work; the generated chemistry kernels and
runtime model must use the same ordering." Its first comparison with MICM's
100-cell result passed at 21:32; `342a206` (21:41) committed the core, and the
generator, `src/linear.c`, and `configs/ts1.json` did not change after it.

The test port took 1 h 43 min, one area of MICM per commit: the ported cases in the
code went from 32 to 86, 420, 501, 550, 606, 634, 672, and 680 (`13712a5`, 23:24).
At 22:15 two LU cases missed MICM's 1e-12 tolerance until the agent reproduced the
C++ random engines in test-only C (`DECISIONS.md:59-62`). The port routed the TS1
path through wrappers (`src/rosenbrock.c:50-64,68-69,87`).

At 23:21 the agent removed the generic kernels' `omp simd` pragmas, which clang had
reported as "loop not vectorized" since the first build ("Avoid misleading warnings
for indirect generic loops," the edit says); at 23:22 it added the clamp after each
solve (`DECISIONS.md:106-110`); and at 23:28, after adding `--schedule` and
`--chunk`, it ran a 20-step pilot of 16- to 256-cell groups and kept 32 cells,
static (`DECISIONS.md:112-118`). By its own measurements, its 21:32 check differed
from MICM by at most 9.7e-13, and five 10,000-cell runs had a median of 7,307 ms
against 28,084 ms for MICM's default at ten threads (`RESULTS.md:76-86`).
It committed `fbd365c` at 23:35, ending one turn with four context compactions
(21:52, 22:21, 22:50, 23:17).

## Correctness and tests

- **Port.** 672 `TEST` functions in 24 C files and 8 `PROGRAM` functions that run C
  ports of the tutorials (`tests/test_tutorials.c:30-37`; `examples/tutorials.c`),
  all in `bin/test_cpu` (`Makefile:50-52`). Helpers take MICM's layout variants as
  parameters (`tests/test_sparse.c:384-403`), and a test backend copies the Jacobian
  into `chem_sparse` matrices for the integration variants (`tests/test_backend.h:7-38`).
- **The PASS lines.** `tools/test_registry.py` registers each id, rejecting unknown
  or duplicate ones (`tools/test_registry.py:8-17`); `tests/main.c` reads
  `tests/cases.txt`, byte-identical to MICM's list, runs each id's function, and
  prints PASS if none of its checks failed, else FAIL, or "FAIL not yet ported"
  (`tests/main.c:13-24`). Each line comes from a check run for that id; none is N/A,
  since every case gets a null reason (`tools/test_registry.py:21`).
- **Tutorials.** Output compared line by line with MICM's, except the solve time
  and the thread order (`tests/test_tutorials.c:5-29`); three also compare the
  generated tutorial mechanisms with hand-built ones (`tests/config_equivalence.h:12-76`).
- **TS1.** No case runs it; generated kernels are tested on Chapman and the
  tutorial configurations (`tests/test_chapman.c:108,138,171`), and
  `tools/check_ts1.py` runs nine settings on the 100-cell input through
  `compare_final.py` (`tools/check_ts1.py:27-42`).
- **Verified.** 680 PASS, 0 FAIL, 0 N/A with clang and gcc-15, each id once; the
  10,000-cell gate passes with both, within 2.03e-13 of MICM.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** One layout, cells contiguous for each item, with
  a run-time width: the cell count given to `chem_state_create` (`src/state.c:14,20`).
  `chem_array`'s `vector_length` and `chem_sparse`'s CSR or CSC order are run-time
  values too, off the TS1 path (`src/array.c:15-29,51-55`; `src/sparse.c:20-41`).
- **LU storage.** In place on `state->jacobian` (`src/state.c:86`); `chem_factor.h`
  offers combined or separate L and U through a temporary buffer
  (`src/factor.c:39-74`); per-state pointers replace the LU (`include/chem.h:171-172`).
- **LU algorithm.** A run-time enum selects which list `chem_lu_create` writes for
  one executor (`include/chem.h:124`; `src/linear.c:56-68,84-101`); the owned solver
  defaults to Doolittle (`src/solver.c:7`), the benchmark to Mozart, as MICM's
  driver does (`src/bench.c:174`; `reference/micm_ts1_ref.cpp:46-50`).
- **Solver parameters.** A run-time struct from a method enum, up to six stages
  (`src/parameters.c:6-179`; `src/rosenbrock.c:38,42`); the step controller and the
  kernels are function pointers (`include/chem.h:106,152,225`).

### Where it departs from MICM

- **Reaction order.** MICM's builder stable-sorts the reactions by rate-constant
  type (MICM's `include/micm/solver/solver_builder.inl:290-351`);
  `chem_model_create` keeps the configuration's order (`src/model.c:83-85`;
  `DESIGN.md:133-135`), for TS1 361 Arrhenius, 123 user-defined, 13 surface, 31
  Troe, and 19 user-defined reactions. Each reaction's terms are MICM's (MICM's
  `include/micm/process/process_set.hpp:480-518`; `tools/generate.py:84-91`), summed
  in another order; the final state agrees with MICM's to 2.03e-13.
- **Cell grouping.** 32 cells by default (`src/bench.c:13-15`), where MICM's driver
  defaults to one group per thread (`reference/micm_ts1_ref.cpp:329`); MICM with
  32-cell groups takes the same 281,700 internal steps.
- **Compared and found the same** (MICM paths under `include/micm/`): the step loop
  and its rejections (`src/rosenbrock.c:55-116`; `solver/rosenbrock.inl:80-294`),
  ROS3 (`src/parameters.c:31-56`; `solver/rosenbrock_solver_parameters.hpp:194-243`),
  the error norm (`src/rosenbrock.c:14-26`; `solver/rosenbrock.inl:353-402`), the
  TS1 rate formulas (`src/rates.c:45-61,91-96`;
  `process/rate_constant/rate_constant_functions.hpp:54-64,141-150`), the LU and
  solves (above), the clamp (`src/state.c:157-165`; `solver/solver.hpp:224-248`),
  and the timed region (`src/bench.c:189-210`; `reference/micm_ts1_ref.cpp:355-414`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A value of `chem_ros_method` and its case (`include/chem.h:213`; `src/parameters.c:6-179`); `chem_ros_solve` takes any set of up to six stages (`src/rosenbrock.c:34-120`). |
| Replace the step-size controller | The `chem_step_controller` argument of `chem_ros_solve`, which receives the step size, the error, the parameters and a context, and returns the next step size (`include/chem.h:224-226`). |
| Swap the linear solver | `chem_state_set_linear_backend(state, factor, solve, context)`, per state, used by Rosenbrock, backward Euler and constraint initialization (`include/chem.h:171-173,199-205`; `src/state.c:75-94`); the generated Jacobian kernels write at fixed packed offsets. |
| Add a rate-constant type | An enum value and a member of the `chem_rate` parameter union (`include/chem.h:21-54`), its default and case (`src/rates.c:8-24,50-99`), and a `rate_initializer` branch and unit-list entry in the reader (`tools/configure.py:97-98,120-158`); the generated kernels read computed rate constants and need no change. |
| Use another mechanism | `tools/generate.py CONFIG generated/NAME.c --symbol ts1_mechanism` (`README.md:78-86`) and a Makefile rule. Kernels are generated by default, with indices from Python copies of the C ordering and fill (`tools/generate.py:13-75`), and nothing compares them with the run-time plan when the model is built (`src/model.c:201-202`). |

## Code composition

```mermaid
pie showData
  title astra-xhigh: hand-written lines at the final commit
  "C library" : 3085
  "C benchmark driver" : 227
  "C tests" : 6573
  "Python tests" : 66
  "Python tooling" : 464
```

Not in the chart: `generated/ts1.c`, 16,341 lines of the mechanism tables and the generated forcing and Jacobian kernels, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its Tier 2 generator
adds 492 lines of Python in five modules and a 112-line C template of the
three-stage solver to this entry's kernel generator, and writes 75,172 lines of
C for TS1: Doolittle elimination in local variables, reciprocal pivots, and
four-cell tiles inside each 32-cell group. The specialized solver runs 1.46
times faster than this entry's own generic one and placed 1st of nine at 18
threads (2.05 s; 5.95 times MICM's default, 2.30 times its fastest
configuration) and 1st on one thread (26.5 s). In the blind review of the
generators it placed 5th (41 of 60), and it passes the review's three exercises.
The run took 1 h 14 min and 369,502 tokens ([[Tier 2 Results|Tier-2-Results]]).

Tier 3, algorithm design, started from this entry's final commit. Its Tier 3 entry, RODAS3 for two digits and extrapolated linearly implicit Euler of order 4 for three, placed 1st of four at both levels (34.7 s over the 11 scenarios, 13.4 times MICM's three-stage Rosenbrock; 74.5 s, 7.3 times). In Tier 3's blind review Opus ranked its research 1st and Fable 2nd; Opus ranked its code 4th and Fable 3rd. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/astra/xhigh`](https://github.com/NCAR/TurboMICM/tree/runs/astra/xhigh), final commit `fbd365c`.
- **Verification and timing:** verified and first timed in [`results/2026-10-15-astra-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-astra-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "astra-xhigh".
- **Transcript:** `transcripts/astra-xhigh.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
