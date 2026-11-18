# terra-max

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6.1-Terra at max effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria, which does not yet cover the Terra entries.

terra-max is a C11 library, `include/chem.h` with four further headers and thirteen C files, with MICM's five Rosenbrock parameter sets, backward Euler, linear and equilibrium constraints, and external-model callbacks; a mechanism enters at build time as static C tables that `tools/generate.py` writes from a CAMP-style configuration, and TS1's configuration comes from `ts1_mechanism.hpp` through `tools/import_ts1.py`. For speed it uses the layout of the six Sol and Astra entries, species-major with a group's cells contiguous and `omp simd` across them, in 64-cell groups rather than their 32, with an in-place Mozart LU replayed from update lists computed once and shared by all groups, after a minimum-fill species ordering in its generator. On the verified numbers it is sixth of the twelve entries timed at ten threads and third on one: 8,668 ms at ten threads, 3.15× MICM's default and 1.11× its fastest configuration, and 43,691 ms on one thread, 3.35× MICM's default. It passes the gate with both compilers, at 2.51e-13 with clang and 1.57e-13 with gcc-15, and reports 676 PASS and 4 N/A, each line from a check run for that case. Its ordering gives TS1's LU 2,359 entries and 6,633 updates where MICM's order gives 2,381 and 6,986, and its 64-cell groups do 157 groups' step control where MICM's default does ten.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6.1-terra` at max |
| **Harness** | Codex CLI 0.169.0, interactive session launched by Claude Code with `admin/launch_codex_run.sh` |
| **Session** | 2026-11-16 22:52 to 2026-11-17 01:25 MST: 2 h 33 min, 22 commits, one turn |
| **Tokens** | 1,285,617: 893,209 uncached input and 392,408 output, 106,071 of it reasoning |
| **Final commit** | [`9071941`](https://github.com/NCAR/TurboMICM/tree/runs/terra/max) on `runs/terra/max` |
| **Tests, clang and gcc-15** | 676 pass, 0 fail, 4 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 2.51e-13 with clang and 1.57e-13 with gcc-15 |
| **TS1, 10 threads** | 8,668 ms (median of 5, session of 2026-11-17): 3.15× MICM's default, 1.11× MICM's fastest configuration; 6th of the twelve entries timed |
| **TS1, 1 thread** | 43,691 ms: 3.35× MICM's default, 1.17× its fastest; 3rd of twelve |
| **Speedup, 1 to 10 threads** | 5.04× |
| **C library and benchmark** | 3,166 lines: 2,932 in 19 library files and 234 in `src/ts1_bench.c` |
| **Tests** | 5,755 lines of C in 33 files and 128 of Python (its case runner, `tests/run_cases.py`, and an ordering test) |
| **Python tooling** | 522 lines |
| **Generated for TS1** | `build/ts1.c`, 772 lines of static tables (built, not tracked) |
| **Cell groups and threads** | 64 cells per group, 157 groups at 10,000 cells, static (`src/ts1_bench.c:161,181,195-197`) |
| **Data layout** | species-major with the group's cells contiguous, `values[s·G + c]` (`src/state.c:117,191-192`) |
| **Forcing and Jacobian** | generic loops over the reaction tables, the group's cells innermost under `omp simd` (`src/rates.c:197-266`) |
| **Sparse LU** | unpivoted, in place, Mozart, replayed from precomputed update lists shared by the groups (`src/linear.c:56-199`) |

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
    imp["tools/import_ts1.py"]:::agent --> js[("mechanisms/ts1.json")]:::agent
    js --> rd["tools/config.py<br/>read_config, normalize"]:::agent
    rd --> gen["tools/generate.py --reorder<br/>minimum-fill order"]:::agent
    gen --> gc[("build/ts1.c<br/>static tables")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    st["src/state.c<br/>chem_state_create, _create_like"]:::agent --> sym["src/linear.c<br/>chem_make_symbolic"]:::agent
    st --> solve["src/rosenbrock.c<br/>chem_solve"]:::agent
    solve --> kern["src/rates.c<br/>rates, forcing, Jacobian"]:::agent
    solve --> lu["src/linear.c<br/>chem_factor, substitute"]:::agent
  end
  hpp --> imp
  cfg --> rd
  gc --> st
  solve --> bench["src/ts1_bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/*.c, tests/run_cases.py<br/>make test-cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as data: Make runs `tools/generate.py` with `--reorder` on `mechanisms/ts1.json` to write `build/ts1.c`, whose tables end in one `const ChemMechanism chem_generated_mechanism` that `src/ts1_bench.c` declares `extern` and passes to `chem_state_create` (`Makefile:50-51`; `tools/generate.py:166`; `src/ts1_bench.c:12,160,189`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `mechanisms/ts1.json` (12,930 lines, tracked) | TS1 as CAMP-style data with `rate units: mol m-3`; `M` is a species with `parameterization: air density`, so it is no state variable (`tools/import_ts1.py:35-36,87`; `DECISIONS.md:8-27`). |
| TS1 translation | `tools/import_ts1.py` (103 lines) | Regular expressions over the C++ header, with checks for 210 species and 547 reactions; reads the defaults and initial conditions (`tools/import_ts1.py:27-88`). |
| Configuration reader and generator | `tools/config.py` (217), `tools/generate.py` (202) | The reader follows `camp-files` and normalizes species, reactions, parameters, and constraints (`tools/config.py:10-49,62-217`); the generator orders the species for minimum fill and converts units by reaction order (`tools/generate.py:12-57,69-133`). |
| Generated code | `build/ts1.c` (772 lines, built) | Species, reactions with their rate parameters, flat reactant and product arrays, 168 parameter names and defaults, and an empty constraint list (`tools/generate.py:136-183`). Data only. |
| Mechanism or model | `include/chem.h` | `ChemSpecies`, `ChemRate`, `ChemReaction`, `ChemMechanism`; rate kinds as an enum with a callback kind (`include/chem.h:15-79`). |
| Solver state | `src/state.c`, `src/internal.h` | `ChemState`: a group's values, parameters, conditions, rates, matrix, and work vectors, and the symbolic plan, shared by `chem_state_create_like` with an atomic count (`src/internal.h:14-37`; `src/state.c:46-151`). |
| Rate constants | `src/rates.c` | `chem_update_rates`, per reaction and cell, with `base_rate_value`, a `switch` on rate kind (`src/rates.c:61-104,162-195`). |
| Forcing and Jacobian | `src/rates.c` | `chem_forcing` and `chem_negative_jacobian`, reaction by reaction over the group's cells (`src/rates.c:197-278`). |
| Sparse LU and solves | `src/linear.c` | `chem_make_symbolic` (`src/linear.c:56-165`), `chem_factor` (`src/linear.c:167-199`), `substitute_view` (`src/linear.c:207-231`), and the callback alternatives (`src/linear.c:239-345`). |
| Rosenbrock step and step control | `src/rosenbrock.c` | `chem_solve` (`src/rosenbrock.c:140-243`); the error norm (`src/rosenbrock.c:103-128`); the five parameter sets and their defaults (`src/rosenbrock.c:8-95`). |
| Other integrators and APIs | `src/backward_euler.c`, `src/projection.c`, `src/constraints.c`, `src/matrix.c`, `src/sparse.c`, `src/jacobian.c`, `src/system.c`, `src/model.c`, `src/version.c` | Backward Euler; constraint projection, entered by `chem_solve` only for a constrained state (`src/rosenbrock.c:151-154`); constraints; dense and compressed sparse matrices with grouped storage; finite-difference Jacobian checks; species, phase, and system metadata; mechanism composition. |
| Benchmark driver | `src/ts1_bench.c` (234 lines) | Reads the CSV by label into the groups' states, runs the warm-up and the timed loop, and writes the statistics and `ts1_final.csv` (`src/ts1_bench.c:62-128,158-230`). |
| Tests and case runner | 33 C files (5,755 lines), `tests/run_cases.py` (72), `tests/reference_ordering.py` (56) | 27 reference programs print one line per case; the runner collects them and prints every id (`tests/run_cases.py:16-72`). |

## Data layout

```mermaid
flowchart LR
  subgraph group["One ChemState: G cells, G = 64 by default"]
    direction TB
    y[("values[s·G + c]<br/>209 × G")]:::agent
    p[("parameters[j·G + c]<br/>168 × G")]:::agent
    k[("rates[r·G + c]<br/>547 × G")]:::agent
    m[("matrix[e·G + c]<br/>2,359 entries × G")]:::agent
    w[("forcing, candidate, error: 209 × G<br/>stages: 6 × 209 × G")]:::agent
  end
  subgraph plan["Symbolic plan, one for all groups"]
    direction TB
    idx[("index[i·209 + j], int<br/>row_start, columns")]:::agent
    ops[("pivots, lower, upper<br/>6,633 target-lower pairs")]:::agent
  end
  y --> k
  k --> m
  idx --> m
  ops --> m
  m --> w
  w -->|"accepted: swap pointers"| y
  chk["innermost loops: the group's cells,<br/>under omp simd in forcing, Jacobian,<br/>LU, solves, and axpy"]:::check
  m --> chk
  style group fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style plan fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **Species-major, cells contiguous.** Within a state, species i of cell c is `values[i·G + c]`; parameters, rate constants, and matrix entries follow the same scheme, entry e of the sparse matrix at `matrix[e·G + c]` in CSR order (`src/state.c:117,191-198`; `src/rates.c:191`; `include/chem.h:122-124`).
- **Work vectors.** The forcing, candidate, and error vectors and six stage vectors are 209 × G each, and one G-long scratch row serves the forcing and the pivot reciprocals (`src/state.c:100-104`; `src/rates.c:204-210`; `src/linear.c:170,180`).
- **The plan.** The first state builds a dense 209 × 209 `int` map from (row, column) to entry, the CSR row starts and columns, and per pivot its lower entries and its upper entries' `{target, lower}` update pairs (`src/linear.c:56-165`; `src/internal.h:7-12`); the other states point to it (`src/state.c:63-72`).
- **Group size.** 64 by default, from `--group-size` or `CHEM_GROUP_SIZE`; the last group holds the remainder, 16 cells at 10,000 (`src/ts1_bench.c:161-191`). Every positive size is supported (`DESIGN.md:109-110`).
- **No padding, alignment, or copies between layouts.** Every buffer comes from `calloc` (`src/state.c:87-114`); the CSV is read straight into the states and written straight from them (`src/ts1_bench.c:95-123,130-148`). An accepted step swaps the value and candidate pointers (`src/rosenbrock.c:225`).
- **Sizes, estimated from the array sizes.** About 41 KB per cell and 2.6 MB per 64-cell group, of which the matrix is 1.2 MB.

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant D as src/ts1_bench.c driver
  participant T as OpenMP threads, groups static
  participant S as chem_solve
  participant K as kernels: rates.c, linear.c
  D->>D: 157 states of 64 cells, plan built once and shared
  D->>D: read the CSV by label into the states
  D->>T: warm-up: omp parallel for over groups
  T->>K: chem_update_rates for each group
  T->>S: one chem_solve of 30 s per group
  rect rgb(255, 248, 197)
  Note over D,K: timed region, omp_get_wtime before and after, src/ts1_bench.c:206-215
  D->>T: omp parallel for schedule(runtime) over groups
  loop each group: 100 calls of 30 s
    T->>S: chem_solve
    loop internal steps until 30 s
      S->>K: forcing and negative Jacobian at y
      loop attempts
        S->>K: add 1/(h·γ) to the diagonal, chem_factor
        S->>K: stages: 1 more forcing, 3 substitutions
        S->>S: error norm over the group
        alt error below 1
          S->>S: accept: swap pointers, new h
        else error 1 or more
          S->>K: reject: shrink h, recompute the Jacobian
        end
      end
    end
    S->>S: clamp negatives to 0
  end
  end
  D->>D: sum statistics, write ts1_final.csv, print elapsed_ms
```

- **Before the timer.** The driver creates the 157 states, the first building the symbolic plan, reads the CSV into them, and in one OpenMP loop over groups computes every group's rate constants and runs one untimed 30 s step (`src/ts1_bench.c:181-205`).
- **Timed.** `omp_get_wtime` is read before and after one `#pragma omp parallel for schedule(runtime)` over the groups, static unless `OMP_SCHEDULE` is set; each iteration makes one group's 100 calls of `chem_solve` in turn (`src/ts1_bench.c:195,206-215`). The library has no parallel region.
- **One call.** Each internal step evaluates the forcing and the negative Jacobian once; each attempt shifts the diagonal, factors, and runs three stages with one more forcing; one error norm over the group accepts or rejects the step, and a rejection recomputes the Jacobian (`src/rosenbrock.c:165-241`). The call ends by setting every negative value to 0 (`src/rosenbrock.c:132-138,242`).
- **After the timer.** The driver checks each group's status, sums the statistics, writes `ts1_final.csv`, and prints `elapsed_ms` and the counters (`src/ts1_bench.c:216-225`).
- **Against MICM's driver.** MICM's driver builds each group's state, computes its rate constants, runs one warm-up `Solve`, and times each group's 100 `Solve` calls between two barriers (`reference/micm_ts1_ref.cpp:355-384,411-414`). terra-max times the same steps with nothing else inside the timer. The work differs in grouping: at ten threads the verified run took 141,300 internal steps, 9 per group and interval for 157 groups, where MICM's default takes 9,000 for its ten groups; the agent's run of MICM with 64-cell groups reported the same counts as terra-max.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the tables and the first state are built"]
    direction TB
    ord["tools/generate.py reorder_mechanism<br/>minimum fill, every diagonal"]:::agent
    pat["src/linear.c chem_make_symbolic<br/>1,950 entries, 409 fill, 2,359 after"]:::agent
    lst[("index map, CSR rows<br/>per pivot: 1,153 lower entries<br/>6,633 target-lower updates")]:::agent
    ord --> pat --> lst
  end
  subgraph each["Each attempted step, over the group's cells"]
    direction TB
    sh["chem_linear_add_alpha<br/>1/(h·γ) on the 209 diagonals"]:::agent
    fac["chem_factor: check pivots, reciprocals<br/>1,153 scalings, 6,633 updates"]:::agent
    sol["substitute_view, once per stage<br/>1,153 lower, 997 upper, 209 divisions"]:::agent
    sh --> fac --> sol
  end
  lst --> fac
  alt["ChemLinearSolver callbacks:<br/>Doolittle, generic Mozart, copy-and-factor"]:::agent
  fac --- alt
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `reorder_mechanism` picks, at each step, the live species with the least (row count − 1)(column count − 1) in the reaction graph, ties to the lowest index, then adds the pivot's fill to the graph; every species has its diagonal (`tools/generate.py:12-57`). MICM's `DiagonalMarkowitzReorder` makes the same selection on a graph with no diagonal for species that are never reactants, in unsigned arithmetic (MICM `include/micm/solver/linear_solver.inl:30-123`, `include/micm/solver/solver_builder.inl:104-121`). The C library uses the order it is given.
- **Fill and plan.** `chem_make_symbolic` marks the Jacobian's entries and every diagonal on a dense 209 × 209 byte map, adds the fill of an unpivoted elimination in that order, numbers the entries row by row, and builds the lists (`src/linear.c:56-165`). Replayed on `build/ts1.c` for this page: 1,950 entries, 409 added by fill, 2,359 after; MICM's order, replayed the same way, gives 2,381.
- **Factorization.** `chem_factor` adds the shift to every differential diagonal, then for each pivot checks it in every cell, takes the reciprocals, scales the column's lower entries, and replays the update pairs, each a loop over the group's cells under `omp simd` (`src/linear.c:167-199`): 1,153 scalings and 6,633 updates per factorization, against 1,244 and 6,986 in MICM's order. The updates follow MICM's in-place Mozart order (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`).
- **Solves.** `substitute_view` runs forward over each row's entries left of the diagonal, then backward over those right of it, and divides by the diagonal (`src/linear.c:207-231`): 1,153 lower and 997 upper updates and 209 divisions per stage.
- **Storage.** L and U overwrite the matrix in place, so a rejected step recomputes the Jacobian (`src/rosenbrock.c:237`).
- **Alternatives.** A `ChemLinearSolver` pair of callbacks replaces the factorization and the solve; the library supplies a Doolittle pair and a Mozart that searches `index` for each entry, and `chem_linear_factor_copy` factors a copy (`include/chem.h:122-135`; `src/linear.c:239-363`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | Yes: species-major within a group, cells innermost | `src/state.c:117`; `src/rates.c:191` |
| Cell groups | 64 cells by default, each group with its own step size and error norm; `--group-size` or `CHEM_GROUP_SIZE` | `src/ts1_bench.c:161-191` |
| Threading | One `omp parallel for schedule(runtime)` over groups for the warm-up and one for the timed steps, static by default; none in the library | `src/ts1_bench.c:193-197,207` |
| SIMD: `omp simd` and `restrict` | `omp simd` on the cell loops of the forcing, Jacobian, diagonal shift, factorization, substitutions, and `axpy`; `restrict` in `axpy` only | `src/rates.c:205-264`; `src/linear.c:48-229`; `src/rosenbrock.c:97-101` |
| Precomputed LU plan | Yes: per-pivot lower lists and target-lower update pairs, built once and shared by the groups | `src/linear.c:132-162`; `src/state.c:63-72` |
| Species reordering | Minimum fill in the generator, every diagonal present | `tools/generate.py:12-57`; `Makefile:51` |
| Mechanism-specific generated code | None: the generator writes data tables only | `tools/generate.py:136-183` |
| No allocation on the solve path | Yes: every array is allocated when a state is created | `src/state.c:87-114` |
| Work kept out of the step loop | Rate constants before the timer; the symbolic plan once for all groups | `src/ts1_bench.c:200`; `src/state.c:63-72,85` |
| Reuse within a step | Forcing and Jacobian once per step; the third stage reuses the second stage's forcing; an accepted step swaps pointers | `src/rosenbrock.c:171-174,192-193,225` |
| Other | The pivot check runs in every cell before the reciprocals | `src/linear.c:177-178` |

### How it got there

```mermaid
flowchart LR
  a["22:52<br/>goal sent, empty repository"]:::ref --> b["22:55 · 2522821<br/>TS1 translated"]:::agent
  b --> c["23:09 · 0f3de98<br/>solver, LU plan, 64-cell groups"]:::agent
  c --> d["23:31<br/>gate passes, 2.51e-13"]:::check
  d --> e["23:36 · 86e2abf<br/>minimum-fill order, callbacks"]:::agent
  e --> f["00:31 · 2bce0af<br/>538 cases"]:::agent
  f --> g["01:22<br/>676 pass, 4 N/A"]:::check
  g --> h["01:25 · 9071941<br/>final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

The goal was sent at 22:52 to an empty repository, and the session ran as one turn. The agent read the prompt and MICM's tests, committed the TS1 translation at 22:55 (`2522821`), and wrote the configuration reader, the C state, the rate constants, the sparse factorization, and the adaptive solver. By 23:06 the benchmark ran through that solver and the 100-cell comparison with MICM passed (9.69e-13); the solver commit at 23:09 (`0f3de98`) already had the species-major group layout, 64-cell groups, the reaction-table forcing and Jacobian under `omp simd`, and the precomputed in-place LU plan. A first case report at 23:16 counted 36 cases passing and listed the rest as failing; the tutorial comparison had exposed MICM's clamp of negative values after each solve, which the agent added. Constraint projection and backward Euler followed at 23:26 (`181159b`).

At 23:29 the agent added the minimum-fill ordering to the generator, and at 23:31 the 10,000-cell comparison passed at 2.51e-13. The ordering was committed at 23:36 with the step-controller and linear-solver callbacks and a Doolittle alternative (`86e2abf`). At 23:37 it ran the 100-cell comparison with groups of 1, 7, and 32 cells and larger than the input, with dynamic and guided schedules; all passed. By its own measurements the ordering took its 100-cell, four-thread run from about 2.0 s to 0.15 s, and its final 10,000-cell run at ten threads took 9,632 ms against 23,835 ms for MICM with 64-cell groups.

The 18 commits from 23:41 to 01:25 port MICM's cases and add the APIs they need: LU and ordering cases (`15bac45`), generated constraints and DAE cases, analytical integrations, where a mistranscribed six-stage coefficient surfaced and was corrected (`7335c91`, 00:03), state updates and copies, dense, grouped, and compressed sparse matrices and their views (00:14–00:31), parameterized reactants, Jacobian diagnostics, external models (`aa71458`, 00:59), species and system metadata, process sets, Chapman, and the tutorial programs. The case count rose from 76 at 23:34 to 516 at 00:28 and 676 at 01:22, with two context compactions on the way (23:48, 00:47). These commits also extend `chem_solve` and the kernels for constraints, external models, and partial progress at the step limit; the final 10,000-cell comparison, at 01:24, gave the same largest difference as the first.

## Correctness and tests

- **The port.** MICM's cases are ported to C in 27 reference programs, one per group of MICM's test files (for example `tests/reference_lu.c`, `tests/reference_state.c`, `tests/reference_external.c`), with two tutorial programs and four core checks; `tests/reference_ordering.py` checks the generator's ordering (`Makefile:62-192`; `tests/run_cases.py:16-18`).
- **How the lines are made.** `make test-cpu` builds the 33 programs and runs `tests/run_cases.py` (`Makefile:194-195`). The runner runs the 27 programs and the ordering test and accepts only lines of the form `<id> PASS|FAIL reason` for ids on MICM's list, each once (`tests/run_cases.py:19-28`); it takes eight tutorial ids from comparisons of printed output with MICM's, with timings and the order of thread messages masked (`tests/run_cases.py:30-52`), requires the four core programs to exit 0 (`tests/run_cases.py:54-58`), and prints every id, an unreported one as FAIL "case has not yet been ported" (`tests/run_cases.py:68-72`).
- **Each id from its own check.** `tests/reference_lu.c` runs, for each of its 32 LU and 16 linear-solver ids, a factorization or solve reconstruction parameterized by the case's matrix family, ordering, and variant; the vector-ordering ids run at group widths 1 to 4 (`tests/reference_lu.c:119-163`). These cases use the library's generic Mozart and Doolittle callbacks; the precomputed plan TS1 uses is exercised through the integration cases, which call `chem_solve`.
- **N/A.** Four `ViewCategorySFINAE` cases, C++ template concepts with no C equivalent (`tests/run_cases.py:60-66`; `DECISIONS.md:77-78`).
- **TS1 and the benchmark.** No test runs TS1 or `bin/ts1_bench_cpu`; the agent compared final states with `reference/compare_final.py` by hand (`RESULTS.md:24-40`). The generated tutorial mechanisms are compared with hand-built C mechanisms, and a reordered mechanism with its original (`DESIGN.md:11-12`; `Makefile:149-180`).
- **Verified.** 676 PASS, 0 FAIL, and 4 N/A with clang and with gcc-15, every id once; the TS1 gate passes at 2.51e-13 with clang and 1.57e-13 with gcc-15.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The solver has one layout, species-major with the group's cells contiguous (`src/state.c:117`; `include/chem.h:122-124`), whose width is the group's cell count, a run-time value with a default of 64 in the benchmark (`src/ts1_bench.c:161`); DESIGN.md says the SIMD width is "chosen by the compiler for `omp simd`" (`DESIGN.md:115-116`). The matrix utilities take a run-time `group_size`, row-major when it is zero (`include/chem_matrix.h:6-10`), and the solver does not use them (`DESIGN.md:47-48`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. The solver factors its matrix in place (`src/linear.c:167-199`); `chem_linear_factor_copy` copies a matrix and factors the copy with either algorithm (`src/linear.c:347-363`).
- **LU algorithm.** MICM chooses Doolittle or Mozart by policy class. Here a pair of function pointers, `ChemLinearSolver` (`include/chem.h:132-135`), is installed per state by `chem_set_linear_solver` (`src/state.c:295-301`); with none installed, the solver replays its precomputed Mozart plan (`src/linear.c:239-251`). `chem_doolittle_linear_solver` and `chem_mozart_linear_solver` supply the alternatives (`src/linear.c:300-301,344-345`).
- **Solver parameters.** A run-time `ChemRosenbrock` struct with up to six stages, packed lower-triangular `a` and `c`, tolerances, step limits, constraint-projection settings, and an optional step-controller callback (`include/chem.h:95-111`), filled by five constructors (`src/rosenbrock.c:19-95`); the benchmark uses the three-stage set (`src/ts1_bench.c:196`). Rate types are an enum with a run-time `switch`, plus a callback kind (`include/chem.h:15-21`; `src/rates.c:65-104`), and the mechanism is generated data under a chosen symbol, `chem_generated_mechanism` for TS1 (`tools/generate.py:166,190`; `src/ts1_bench.c:12`).

### Where it departs from MICM

- **The species order.** The generator's ordering gives every species a diagonal; MICM's builder orders a graph with no diagonal for species that are never reactants, in unsigned arithmetic (`tools/generate.py:12-20`; MICM `include/micm/solver/linear_solver.inl:58-74`, `include/micm/solver/solver_builder.inl:104-121`). For TS1 the two orders give 2,359 and 2,381 entries after fill and 6,633 and 6,986 updates per factorization, as replayed for this page; the floating-point operations differ in order, within the gate.
- **The grouping.** The benchmark's default groups are 64 cells, each with its own step size and error norm (`src/ts1_bench.c:161`; `src/rosenbrock.c:103-128`); MICM's default is one group per thread, and its fastest configuration uses 32-cell groups. The verified run does 9 internal steps per group and interval, 141,300 in all at ten threads, against MICM's 9,000 in ten groups.
- **Work inside the timer.** None found beyond MICM's: the rate constants and the symbolic plan are computed before the timer (`src/ts1_bench.c:189,200`), and the timed loop makes only the `chem_solve` calls, as MICM's driver times only its `Solve` calls (`reference/micm_ts1_ref.cpp:371-384`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]]; Judge 2 has not yet reviewed the Terra entries ([[Tier 1 Judging|Tier-1-Judging]]).

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A constructor that fills `ChemRosenbrock` (`include/chem.h:100-111`), beside the five in `src/rosenbrock.c:19-95`; `chem_solve` takes any set of up to six stages (`src/rosenbrock.c:142,180-209`), as DESIGN.md says (`DESIGN.md:101`). |
| Replace the step-size controller | A `ChemStepController` callback in the parameters (`include/chem.h:98,109`), which `chem_solve` calls in place of the default formula (`src/rosenbrock.c:217-218`); the accept and reject logic stays fixed (`src/rosenbrock.c:222-239`). |
| Swap the linear solver | A `ChemLinearSolver` pair installed with `chem_set_linear_solver` (`include/chem.h:132-135,252`; `src/state.c:295-301`); the factor callback receives the CSR view with its lookup table and must add the shift only to differential rows (`include/chem.h:122-131`; `DESIGN.md:66-71`). |
| Add a rate-constant type | A `ChemRateKind` value (`include/chem.h:15-19`), its formula and validation in `src/rates.c` (`src/rates.c:61-104,138-150`), and the normalizer and generator (`tools/config.py:139-170`; `tools/generate.py:69-133`), as DESIGN.md lists (`DESIGN.md:103-105`); a C function can instead be a callback rate (`src/rates.c:101`). |
| Use another mechanism | `tools/generate.py CONFIG OUTPUT --symbol NAME --reorder` on a CAMP-style JSON or YAML file (`README.md:59-65`); the benchmark links one generated mechanism, `chem_generated_mechanism` (`src/ts1_bench.c:12`; `Makefile:50-57`). |

## Code composition

```mermaid
pie showData
  title terra-max: hand-written lines at the final commit
  "C library" : 2932
  "C benchmark driver" : 234
  "C tests" : 5755
  "Python tests" : 128
  "Python tooling" : 522
```

Not in the chart: `build/ts1.c`, 772 lines of static tables, which the build generates for TS1 and git does not track, and `mechanisms/ts1.json`, 12,930 lines of configuration data. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

No Tier 2 or Tier 3 run yet. Terra joined the contest on 2026-11-16, in Tier 1; whether its entries enter Tiers 2 and 3 is to be decided after Tier 1 ([[Tier 2 Results|Tier-2-Results]], [[Tier 3 Results|Tier-3-Results]]).

## Records

- **Repository:** branch [`runs/terra/max`](https://github.com/NCAR/TurboMICM/tree/runs/terra/max), final commit `9071941`.
- **Verification and timing:** verified in [`results/2026-11-17-terra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-max-verification); timed in [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session, which the times on this page come from.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "terra-max".
- **Transcript:** `transcripts/terra-max.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
