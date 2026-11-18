# luna-high

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6-Luna at high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

luna-high is a C11 library, `include/chemistry.h` with an internal header and ten C files, with MICM's five Rosenbrock parameter sets, a constrained (DAE) Rosenbrock path, and backward Euler; a mechanism enters at build time as static C tables that `tools/generate_c.py` writes from JSON, and TS1's JSON comes from `ts1_mechanism.hpp` through `tools/import_ts1.py`. For speed it keeps MICM's default grouping, one group of cells per thread sharing one step size, and integrates a group's cells one at a time in cell-major arrays, through a dense 210 × 210 Jacobian and factorization array of which only the 2,382 entries of the sparsity pattern are touched; the LU follows MICM's in-place Mozart order over the pattern's row and column lists, and the Jacobian walks a per-column list of reactant dependencies built once per workspace. It passes the gate with both compilers, at 5.34e-14 with clang and 1.43e-13 with gcc-15, and reports 662 PASS and 18 N/A; it is the slowest of the twelve entries timed, 50,942 ms at ten threads, 0.54× MICM's default and 0.19× its fastest configuration, and gains the most from threads of any program timed (6.11×). Its 662 PASS lines are printed from a fixed list once one C test program and a generator test have passed, and its generator, for a configuration in MICM's CAMP format, emits each reaction's species indices in the input order beside a species table in Markowitz order, a path TS1 does not take.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6-luna` at high |
| **Harness** | Codex CLI 0.163.0, interactive session launched by Claude Code with `admin/launch_codex_run.sh` |
| **Session** | 2026-10-20, 14:27–18:20 MDT: 3 h 52 min, 128 commits, eleven turns; a rerun, after a first attempt on 2026-10-16 was stopped at 1 h 23 min |
| **Tokens** | 4,475,652: 3,325,961 uncached input and 1,149,691 output, 533,305 of it reasoning |
| **Final commit** | [`d3c2480`](https://github.com/NCAR/TurboMICM/tree/runs/luna/high) on `runs/luna/high` |
| **Tests, clang and gcc-15** | 662 pass, 0 fail, 18 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 5.34e-14 with clang and 1.43e-13 with gcc-15 |
| **TS1, 10 threads** | 50,942 ms (median of 5, session of 2026-11-17): 0.54× MICM's default, 0.19× MICM's fastest configuration; 12th of the twelve entries timed |
| **TS1, 1 thread** | 311,252 ms: 0.47× MICM's default, 0.16× its fastest; 12th of twelve |
| **Speedup, 1 to 10 threads** | 6.11×, the most of any program timed |
| **C library and benchmark** | 4,667 lines: 4,276 in 12 library files and 391 in `src/main.c` |
| **Tests** | 5,445 lines of C and 907 of Python (its case report, `tools/test_cases.py`, and a generator test) |
| **Python tooling** | 453 lines |
| **Generated for TS1** | `generated/ts1.c`, 5,648 lines of static tables (built, not tracked) |
| **Cell groups and threads** | one group per thread, 1,000 cells at 10 threads, static (`src/main.c:291-292,330`) |
| **Data layout** | cell-major, `states[c·210 + s]`; one cell at a time through dense 210 × 210 arrays (`src/solver.c:90-91,837`) |
| **Forcing and Jacobian** | generic loops over the reaction tables and a per-column list of reactant dependencies, one cell at a time (`src/mechanism.c:297-338,516-580`) |
| **Sparse LU** | unpivoted, right-looking, in MICM's in-place Mozart order, on a dense copy of the Jacobian, walking the pattern's lists (`src/solver.c:305-344`) |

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
    imp["tools/import_ts1.py"]:::agent --> js[("mechanisms/ts1.json<br/>own normalized format")]:::agent
    rc["tools/read_config.py<br/>CAMP reader"]:::agent --> nj[("normalized JSON")]:::agent
    js --> gen["tools/generate_c.py<br/>rate-type sort, Markowitz order"]:::agent
    nj --> gen
    gen --> gc[("generated/ts1.c<br/>static tables")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    ws["src/solver.c<br/>chem_solver_workspace_init_group<br/>fill, lists, Jacobian plan"]:::agent --> solve["src/solver.c<br/>chem_rosenbrock3_solve_group_with_workspace"]:::agent
    solve --> mech["src/mechanism.c<br/>rate constants, forcing, Jacobian"]:::agent
    solve --> lu["src/solver.c<br/>factor, solve_factored"]:::agent
  end
  hpp --> imp
  cfg --> rc
  gc --> ws
  solve --> bench["src/main.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/test_core.c, tests/test_codegen.py<br/>make test-cpu"]:::check
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as data: Make runs `tools/generate_c.py` on a JSON file to write `generated/ts1.c`, whose tables end in one `const chem_mechanism chem_generated_mechanism` that `src/main.c` declares `extern` and passes to every library call (`Makefile:36-37`; `tools/generate_c.py:220-226`; `src/main.c:14,240`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `mechanisms/ts1.json` (18,861 lines, tracked) | TS1 in the entry's own JSON, `"format": "c-mechanism-1"`, with species, reactions, and `InitState` defaults (`tools/import_ts1.py:113-114`), `M` marked as a third body (`tools/import_ts1.py:48`). It goes to the generator directly, not through `tools/read_config.py` (`Makefile:36-37`), and no Make rule regenerates it. |
| TS1 translation | `tools/import_ts1.py` (119 lines) | Parenthesis matching and regular expressions over the C++ header, with checks for 210 species and 547 reactions; parses `InitState` (`tools/import_ts1.py:9-104`). |
| Configuration reader and generator | `tools/read_config.py` (102), `tools/generate_c.py` (232) | The reader follows `camp-files`, maps reaction types, splits branched reactions, and converts Troe and ternary units (`tools/read_config.py:21-90`); the generator sorts reactions by rate type, orders species by diagonal Markowitz with the third body last, and writes the tables (`tools/generate_c.py:24-37,40-86,93-228`). |
| Generated code | `generated/ts1.c` (5,648 lines, built) | Term arrays for each reaction, 210 species records, 547 reaction records with a 24-double parameter array, 168 custom-parameter labels and defaults (`tools/generate_c.py:119-226`). Data only, no code. |
| Mechanism or model | `include/chemistry.h` | `chem_term`, `chem_reaction`, `chem_species`, `chem_mechanism` (`include/chemistry.h:38-53,75-86,182-192`); rate kinds as an enum (`include/chemistry.h:12-26`). |
| Solver state | `src/solver.c` | The opaque `chem_solver_workspace` (`include/chemistry.h:672-674`) over `solver_workspace_data`: one cell's dense matrices and stage vectors, the pattern's lists, the Jacobian plan, and per-cell rows for a group (`src/solver.c:29-42,68-132`). Concentrations stay in the caller's arrays (`src/main.c:246-250`). |
| Rate constants | `src/mechanism.c` | `chem_rate_constants`, per cell, folding the third body's air density into k (`src/mechanism.c:243-295`), with `chem_reaction_rate`, a `switch` on rate kind (`src/mechanism.c:140-225`), and `chem_surface_rate` (`src/mechanism.c:227-241`). |
| Forcing and Jacobian | `src/mechanism.c` | `chem_forcing_impl`, reaction by reaction (`src/mechanism.c:297-338`); `chem_negative_jacobian_with_plan_pattern`, column by column over the plan from `chem_jacobian_plan_init`, which lists each column's (reaction, reactant) pairs in reaction order, 938 for TS1 as counted for this page (`src/mechanism.c:433-486,516-580`). |
| Sparse LU and solves | `src/solver.c` | `make_pattern` (`src/solver.c:254-303`), `factor` (`src/solver.c:305-328`), `solve_factored` (`src/solver.c:330-344`). |
| Rosenbrock step and step control | `src/solver.c` | `chem_rosenbrock3_solve_group_with_workspace`, the benchmark's entry point, three-stage only (`src/solver.c:767-945`); `rosenbrock_solve_impl`, one cell, any parameter set, with or without constraints (`src/solver.c:489-690`); the parameter sets (`src/solver.c:170-252`); the defaults (`src/solver.c:140-146`). |
| Other integrators and APIs | `src/solver.c`, `src/constraints.c`, `src/lu.c`, `src/linear.c`, `src/matrix.c`, `src/sparse.c`, `src/state.c`, `src/system.c`, `src/version.c` | Backward Euler (`src/solver.c:964-1095`); the constraint projection and a grouped constrained entry point that integrates cells one after another (`src/solver.c:353-487,716-753`); dense Doolittle and Mozart LU (`src/lu.c:9-88`); pivoted Gaussian elimination and a C Markowitz routine (`src/linear.c:8-138`); views and records for MICM's matrix, sparse-matrix, state, and system cases. The benchmark calls none of them. |
| Benchmark driver | `src/main.c` (391 lines) | Reads the CSV by label into cell-major arrays, creates one workspace per group, runs the warm-up and the timed loop, and writes the statistics and `ts1_final.csv` (`src/main.c:199-391`). |
| Tests and case runner | `tests/test_core.c` (5,445), `tests/test_codegen.py` (129), `tools/test_cases.py` (778) | One C test program, a generator test, and a case report that prints its lines from fixed lists (`Makefile:48-51`). |

## Data layout

```mermaid
flowchart LR
  subgraph caller["Caller arrays, src/main.c"]
    direction TB
    y[("states[c·210 + s]<br/>G × 210")]:::agent
    k[("rates[c·168 + j]<br/>G × 168 custom parameters")]:::agent
    tpd[("temperature, pressure, density<br/>G each")]:::agent
  end
  subgraph group["Per-cell rows in the workspace"]
    direction TB
    rc[("group_rate_constants[c·547 + r]<br/>G × 547, cached")]:::agent
    cp[("group_cached_parameters[c·168 + j]<br/>G × 168, with 3 conditions")]:::agent
    yn[("group_ynew, group_yerror[c·210 + s]<br/>G × 210 each")]:::agent
  end
  subgraph cell["One cell at a time, reused"]
    direction TB
    jac[("jac[i·210 + j], dense 210 × 210<br/>2,382 pattern entries used")]:::agent
    a[("a[i·210 + j], L and U<br/>copy of jac plus 1/(h·γ)")]:::agent
    st[("forcing, stage[0..2], stage_y<br/>210 each")]:::agent
  end
  y --> jac
  y --> st
  rc --> st
  k --> cp
  tpd --> cp
  jac -->|"pattern entries copied"| a
  a --> st
  st --> yn
  yn -->|"accepted: one memcpy per cell"| y
  chk["innermost loops: one cell's species<br/>or pattern entries. One omp simd,<br/>factor's row update, src/solver.c:320"]:::check
  a --> chk
  style caller fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style group fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style cell fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **The state is cell-major.** Concentrations are `states[c·n + s]` with n = 210 (209 species and `M` last), held by the caller and passed to each call as the group's slice; custom parameters are `rates[c·168 + j]`, and temperature, pressure, and density are one value per cell (`src/main.c:246-250,262,270,316,337`; `src/solver.c:837`).
- **Per-cell rows in the workspace.** `group_ynew` and `group_yerror` (G × 210), `group_rate_constants` (G × 547), `group_cached_parameters` (G × 168), and the cached conditions are allocated for the group's capacity and indexed by `c·210`, `c·547`, and `c·168` (`src/solver.c:107-114,815-818,838-839`).
- **One cell's work arrays, reused for every cell.** `jac` and `a` are dense 210 × 210 arrays addressed `[i·210 + j]`, and the pattern's row and column lists are 210 × 210 `size_t` arrays (`src/solver.c:90-91,103-106`); the forcing, six stage vectors (three used here), `stage_y`, and `reused_forcing` hold 210 values each (`src/solver.c:92-97`). Only the 2,382 pattern entries of `jac` and `a` are written or read (`src/mechanism.c:532-535`; `src/solver.c:848-852`).
- **No padding, alignment, or layout change.** Every buffer comes from `calloc` (`src/solver.c:85-114`), and the group size is not a parameter: the benchmark sets it to ⌈cells/threads⌉ (`src/main.c:291-292`). Each attempt copies the Jacobian's pattern entries into `a` (`src/solver.c:848-852`), and an accepted step copies each cell's `ynew` row into the caller's state (`src/solver.c:920-921`).
- **Sizes, estimated from the array sizes.** A workspace's four 210 × 210 arrays take 1.4 MB. Per cell, the group's and the caller's arrays hold about 1,519 doubles (12 KB), about 12 MB for a 1,000-cell group, which the error norm reads species by species with a stride of 210 doubles (`src/solver.c:894-906`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant D as src/main.c driver
  participant T as OpenMP threads, one per group
  participant S as chem_rosenbrock3_solve_group_with_workspace
  participant K as kernels: mechanism.c, factor, solve_factored
  D->>D: read CSV by label, TS1 defaults, density = p/(R·T)
  D->>D: one workspace per group: fill, row and column lists, Jacobian plan
  D->>T: warm-up: omp parallel for over groups
  T->>S: one call per group, 30 s
  S->>K: rate constants for each cell, cached in the workspace
  rect rgb(255, 248, 197)
  Note over D,K: timed region, timespec_get before and after, src/main.c:329-349
  D->>T: omp parallel for schedule(static) over groups
  loop 100 steps of 30 s, one call per group and step
    T->>S: chem_rosenbrock3_solve_group_with_workspace
    S->>S: check every cell's conditions
    loop internal steps until 30 s
      loop each cell of the group
        S->>K: cache check: 3 conditions, memcmp of 168 parameters
        S->>K: forcing, negative Jacobian over the plan
        S->>K: copy pattern into a, add 1/(h·γ), factor
        S->>K: stages: 1 more forcing, 3 solves, ynew and yerror
      end
      S->>S: error norm, species outer, cells inner
      alt error below 1
        S->>S: accept: copy each cell's ynew, new h
      else error 1 or more
        S->>S: reject: shrink h, repeat every cell
      end
    end
    S->>S: clamp negatives to 0, M excluded
  end
  end
  D->>D: sum statistics, write ts1_final.csv, print elapsed_ms
```

- **Before the timer.** The driver reads the CSV and maps its columns by label, takes TS1's defaults for the rest, and computes each cell's density as p/(R T) (`src/main.c:230-280`); it creates one workspace per group, which builds the pattern, fill, lists, and Jacobian plan (`src/main.c:294-307`; `src/solver.c:124-129`); and one untimed warm-up call per group, in an OpenMP loop, computes and caches every cell's rate constants and advances the state by one 30 s step (`src/main.c:308-320`; `src/solver.c:822-836`).
- **Timed.** `timespec_get` is read before and after one `#pragma omp parallel for schedule(static) num_threads(threads)` over the groups, in which each thread makes one library call per 30 s step for its contiguous range of cells (`src/main.c:187-191,329-349`). The library has no parallel region.
- **One call.** The call checks every cell's conditions (`src/solver.c:783-787`), then runs the internal steps: in each attempt every cell in turn gets its cache check, forcing, negative Jacobian, copy into `a`, factorization, and three stages (`src/solver.c:810-888`), and one error norm over the group then accepts or rejects the step for all its cells (`src/solver.c:890-935`). At the end of the call every negative value outside `M`'s row is set to 0 (`src/solver.c:939-942`).
- **After the timer.** The driver sums the statistics, writes `ts1_final.csv`, and prints `elapsed_ms` and the counters (`src/main.c:350-387`).
- **Against MICM's driver.** MICM's driver builds each group's state, computes its rate constants (`UpdateStateParameters`), runs one warm-up `Solve`, and times one `Solve` per group and step between two barriers (`reference/micm_ts1_ref.cpp:355-384,411-414`). luna-high times the same steps with no setup and no rate-constant evaluation inside the timer; what it adds there is the per-call condition check and, on every attempt, the comparison of each cell's conditions and 168 parameters with the cached ones (`src/solver.c:819-825`). The verified run does MICM's default solver work at ten threads: 9,000 internal steps, 18,000 function calls, 9,000 Jacobian updates and decompositions, and 27,000 solves.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the tables and the workspace are built"]
    direction TB
    mk["tools/generate_c.py markowitz_order<br/>diagonal Markowitz, M last"]:::agent
    pat["src/solver.c make_pattern<br/>1,951 entries, 431 fill, 2,382 after"]:::agent
    lst[("row_cols, col_rows<br/>each row's columns, each column's rows")]:::agent
    mk --> pat --> lst
  end
  subgraph each["Each attempted step, for each cell"]
    direction TB
    cp["copy jac's 2,382 pattern entries into a<br/>add 1/(h·γ) to the 210 diagonals"]:::agent
    fac["factor: right-looking, no pivoting<br/>1,244 scalings, 6,986 updates"]:::agent
    sol["solve_factored, once per stage<br/>1,244 lower, 928 upper, 210 divisions"]:::agent
    cp --> fac --> sol
  end
  lst --> cp
  alt["no Doolittle or other choice on this path<br/>src/lu.c dense Doolittle, Mozart: tests only"]:::agent
  fac --- alt
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** The generator orders the 209 species by diagonal Markowitz on the reaction graph, with the cost (row degree − 1)(column degree − 1) in 64-bit wraparound, and puts `M` last (`tools/generate_c.py:40-86`); the C library uses the order it is given. As in MICM's builder, the graph has a diagonal only for species that are reactants (`tools/generate_c.py:47-55`; MICM `include/micm/solver/solver_builder.inl:107-121`, `include/micm/process/process_set.hpp:388-413`).
- **Fill and lists.** `make_pattern` marks the Jacobian's entries and every diagonal on a dense 210 × 210 byte map, adds the fill of an unpivoted elimination in that order, and lists each row's columns and each column's rows in ascending order (`src/solver.c:254-303`), once per workspace (`src/solver.c:128-129`). Replayed on the generated tables for this page: 1,951 entries, 431 added by fill, 2,382 after; `M`'s row and column hold only its diagonal.
- **Factorization.** `factor` takes each pivot's reciprocal, scales the column below it, and, for each row below it in that column, updates the entries right of the pivot in the pivot row (`src/solver.c:305-328`): each entry receives the same updates in the same order as in MICM's in-place Mozart LU (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`). The lists hold both triangles, so each loop skips entries by a test (`src/solver.c:314,318,323`); replayed, a factorization makes 1,244 scalings and 6,986 updates and visits 17,702 list entries in its inner loop, the one under `omp simd` (`src/solver.c:320-324`).
- **Solves.** `solve_factored` walks each row's list forward, then backward, skipping the other triangle, and divides by the diagonal (`src/solver.c:330-344`), in the order of MICM's in-place solver (MICM `include/micm/solver/linear_solver_in_place.inl:124-160`): 1,244 lower and 928 upper updates and 210 divisions per stage.
- **Storage.** L and U share `a`, addressed `a[i·210 + j]` with no position map, refilled from `jac` on each attempt so that the Jacobian survives the factorization (`src/solver.c:847-855`).
- **Alternatives.** None on the solver path: no Doolittle, enumeration, or function pointer. `src/lu.c` has dense Doolittle and Mozart LU, separate and in place, used only by the tests (`src/lu.c:9-88`; `tests/test_core.c:4151-4190`); backward Euler and the constraint projection use pivoted Gaussian elimination (`src/linear.c:8-52`; `src/solver.c:412-435,1041`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | No: cell-major, each cell's species contiguous | `src/main.c:246,262`; `src/solver.c:837` |
| Cell groups | One group per thread, ⌈cells/threads⌉ contiguous cells, one step size and error norm per group; no group-size option | `src/main.c:291-292,310-311`; `src/solver.c:890-935` |
| Threading | One `omp parallel for schedule(static)` over the groups for the warm-up and one for the timed steps; none in the library | `src/main.c:308,330` |
| SIMD: `omp simd` and `restrict` | One `omp simd`, on the LU's row update, whose body tests `j > k` and stores through an index from the list; no `restrict` | `src/solver.c:320-324` |
| Precomputed LU plan | No operation list: the pattern, fill, and row and column lists are built once per workspace, and `factor` walks them on every attempt | `src/solver.c:128-129,254-328` |
| Species reordering | Diagonal Markowitz in the generator, third body last | `tools/generate_c.py:40-86,100` |
| Mechanism-specific generated code | None: the generator writes data tables only | `tools/generate_c.py:119-226` |
| No allocation on the solve path | Yes for the benchmark's entry point: every buffer is allocated when the workspace is created | `src/solver.c:85-114,767-945` |
| Work kept out of the step loop | Rate constants cached per cell from the warm-up; fill, lists, and Jacobian plan per workspace | `src/solver.c:124-129,819-836` |
| Reuse within a step | The third stage reuses the second stage's forcing; the Jacobian is kept apart from its factorization; forcing and Jacobian are recomputed on each attempt | `src/solver.c:860-869,847-855,810-846` |
| Other | Jacobian zeroing and the copy into `a` limited to the pattern; `chem_power` returns early for exponents 0, 1, and 2 | `src/mechanism.c:15-20,532-535`; `src/solver.c:848-852` |

### How it got there

```mermaid
flowchart LR
  a["14:28<br/>goal sent, empty repository"]:::ref --> b["14:51 · d14e833<br/>solver and benchmark, one cell each"]:::agent
  b --> c["14:54 · f3ed1db<br/>reusable workspaces"]:::agent
  c --> d["15:03<br/>gate fails: 2,185 values"]:::warn
  d --> e["15:31 · fe195af<br/>one step size per group"]:::agent
  e --> f["16:02 · bac73f8<br/>clamp negatives after each call"]:::agent
  f --> g["16:09<br/>gate passes, 5.34e-14"]:::check
  g --> h["18:09 · 5a34c18<br/>662 pass, 18 N/A"]:::check
  h --> i["18:20 · d3c2480<br/>Jacobian plan, final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The goal was sent at 14:28 to an empty repository. The first turn ended at 14:35 with the C mechanism API, the readers and TS1 importer, and the generator and case report (`f98f778`, `092325b`, `b473505`), and 2 cases passing. The solver and benchmark came at 14:51 (`d14e833`): an OpenMP loop over cells called a one-cell three-stage Rosenbrock solve that allocated its work arrays and rebuilt the sparsity pattern on every call, with dense n × n matrices and an LU that walked the pattern's lists, the shape the entry kept. A one-cell comparison with MICM had passed at 14:50, once the generator used the surface reactions' probabilities, and a 100-cell comparison passed at 14:52. At 14:54 (`f3ed1db`) the work arrays moved into a reusable workspace, and the LU's update loop was reordered for row-wise access and given its `omp simd`.

The first 10,000-cell comparison, at 15:03, failed on 2,185 of 2,110,000 values (largest relative difference 5.3e-4), the count at which the first attempt had stopped on 2026-10-16. Five full comparisons, from 15:03 to 15:38, each after a different change, gave the same count; the changes committed in between were the generator's diagonal Markowitz order, the cells' pressure in the rate constants, and a per-workspace rate-constant cache (`8053dea`, 15:15), the falloff rates' operation order (`026f865`, 15:16), one step size and error norm per group of cells, as MICM's driver uses, which became the benchmark's entry point (`fe195af`, 15:31), and two more operation-order changes (`75193ff`, 15:39). At 15:41 the agent ran a group's cells in a nested parallel region, found that slower on its 100-cell run, and removed it a minute later. While porting MICM's rate-constant tutorial it found MICM's clamp of negative values after each solve, added it (`bac73f8`, 16:02), and the 10,000-cell comparison passed at 16:09, at 5.34e-14.

The 106 commits from 16:03 to 18:09 port MICM's cases and add the APIs they need: constraints and the constrained Rosenbrock path (16:25–16:36), matrix and sparse-matrix views (16:27–17:03), dense LU, linear solves, and a C Markowitz routine (17:05–17:06), backward Euler (`67e388f`, 17:17), and state, species, phase, system, and version records. Claude Code's checks counted 89 cases passing at 16:17, 340 at 16:57, 551 at 17:19, and 662, none failing, at 18:09, when the tenth turn ended with DONE (`5a34c18`). In the integration code TS1 uses, these commits changed only tolerance options and counters; at 17:26 (`fa93b85`) the rejected-step counter began counting every rejection.

The goal then started an eleventh turn, which audited the work against the prompt and changed the Jacobian (`d3c2480`, 18:20): a per-column list of (reaction, reactant) dependencies, built once per workspace, replaced a scan of every reaction for each column; the Jacobian's zeroing and its copy into the factorization array were limited to the pattern; and `chem_power` replaced `pow` in the forcing and Jacobian. By its own measurements, these changes took its 10,000-cell run at 10 threads from about 298 s to 48.5 s, where its build of MICM's reference took 27.3 s.

## Correctness and tests

- **The port.** MICM's cases are ported to C in one file, `tests/test_core.c` (5,445 lines), built into one program whose `main` runs its checks, 58 `check_` functions and inline ones, in sequence and returns a nonzero code at the first failure (`tests/test_core.c:4801-5445`); its mechanisms are C records, and it links no generated file (`Makefile:44-46`). `tests/test_codegen.py` runs the generator on a ten-reaction mechanism, and the reader and generator on two tutorial configurations, and checks the emitted text and the normalized JSON (`tests/test_codegen.py:43-129`).
- **How the lines are made.** `make test-cpu` runs `bin/test_core`, then `tests/test_codegen.py`, then `tools/test_cases.py` (`Makefile:48-51`). The last runs no program: it prints PASS, with a reason chosen by the id's prefix, for each id in its `implemented` set (667 ids, 662 of them in the case list), N/A for 18 ids, and FAIL for the rest, and exits 1 on any FAIL (`tools/test_cases.py:7-599,601-638,640-778`). Make stops at the first failing command, so the PASS lines print only when both programs exit 0. No id's line comes from a check run for that id; which check covers which case is the agent's mapping, and 301 of the 662 PASS lines carry the default reason, "C rate formula checked" (`tools/test_cases.py:652-654`), among them 184 sparse-matrix cases.
- **An example of the mapping.** MICM's 32 `lu_decomposition_*` cases and 16 `linear_solver*` cases are listed as passing (`tools/test_cases.py:423-448`) on checks of dense routines: unpivoted Doolittle and Mozart LU, checked by reconstruction on 3 × 3, 5 × 5, and 10 × 10 matrices, and pivoted Gaussian elimination (`tests/test_core.c:4130-4192,4194-4274`). The solver's sparse `factor` and `solve_factored` are static, reached only through the integration checks (`src/solver.c:305-344`).
- **N/A.** 18 ids (`tools/test_cases.py:601-638`): five `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct` (C++ type traits and category tags), two `SolverBuilder.Finalize*` cases (overload dispatch), four `State` copy and move cases ("C state views are non-owning"), and six `Incompatible*Ordering` cases of MICM's vector sparse matrices ("C uses runtime scalar views and has no compile-time ordering mismatch"). The verification found the last ten N/A in no other entry.
- **TS1 and the benchmark.** No test runs TS1, its generated tables, or `bin/ts1_bench_cpu`: `make test-cpu` builds the benchmark (`Makefile:48`) but does not run it, and the agent compared final states with `reference/compare_final.py` by hand (`RESULTS.md:111-126`). The group entry point the benchmark calls is exercised by the tutorial checks, with three cells (`tests/test_core.c:739,5216,5251`).
- **The generator.** For a configuration in MICM's CAMP format, `tools/read_config.py` writes each term's species index in input order (`tools/read_config.py:83-86`), and `tools/generate_c.py` emits that index (`tools/generate_c.py:126`) beside a species table in Markowitz order (`tools/generate_c.py:100-102,130-137`). When the two orders differ, the generated reactions name other species: in the verification's four-species configuration, D → A came out as D → B. TS1's JSON carries no indices, so its terms take their Markowitz indices by name (`tools/import_ts1.py:56-61`); the tests check generated text only for the two tutorial configurations, whose order is unchanged (`tests/test_codegen.py:108-114`).
- **Verified.** 662 PASS, 0 FAIL, and 18 N/A with clang and with gcc-15, every id once; the TS1 gate passes at 5.34e-14 with clang and 1.43e-13 with gcc-15.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The solver has one layout, cell-major, MICM's standard ordering (`src/solver.c:837-839`; `src/main.c:262`), with each cell's Jacobian in a dense n × n array (`src/solver.c:90-91`), and no vector width: the group's cell count, a run-time value the benchmark sets from the thread count with no build-time default (`src/main.c:291-292`), decides only which cells share a step size. `chem_vector_matrix_view`, with a run-time `group_width` (`include/chemistry.h:316-321`; `src/matrix.c:114-124,170-174`), and `chem_csr_matrix`, with a run-time `group_width` and a CSR or CSC flag (`include/chemistry.h:475-485`; `src/sparse.c:53-75`), serve MICM's matrix tests; the solver, the mechanism code, and the driver call neither.
- **LU storage.** MICM chooses separate or in-place L and U by policy class. The solver packs L and U in one dense array, `a`, a per-attempt copy of the Jacobian's pattern entries (`src/solver.c:848-855`). The dense routines give separate or combined L and U (`src/lu.c:9-88`) and serve only the tests (`tests/test_core.c:4151-4190`).
- **LU algorithm.** MICM chooses Doolittle or Mozart by policy class. Here `factor` is a static function with MICM's in-place Mozart order (`src/solver.c:305-328`), with no enumeration or function pointer, and the options structure holds tolerances and step limits only (`include/chemistry.h:630-637`). DESIGN.md says the factorization "can be replaced behind a linear-solver interface" (`DESIGN.md:112-113`); the header declares function-pointer types only for rate functions, matrix callbacks, and sparse block callbacks (`include/chemistry.h:28-30,274-285,525-527`).
- **Solver parameters.** A run-time `chem_rosenbrock_parameters` struct with up to six stages and packed lower-triangular coefficients (`include/chemistry.h:606-617`), filled by `chem_rosenbrock_builtin_parameters` for MICM's two-, three-, and four-stage, four-stage DAE, and six-stage DAE sets (`src/solver.c:170-252`) and taken by the single-cell and grouped constrained entry points (`include/chemistry.h:694-714`). The benchmark's entry point takes no parameter struct: it has the three-stage coefficients as local constants (`src/solver.c:767-772,796-804`). The step-size controller is fixed code in both loops (`src/solver.c:654-677,907-935`). Rate types are an enum with a run-time `switch`, plus a C function pointer for lambda rates (`include/chemistry.h:12-30,52`; `src/mechanism.c:144,206-211`), and the mechanism is generated data under one global name, `chem_generated_mechanism` (`tools/generate_c.py:220`; `src/main.c:14`).

### Where it departs from MICM

- **The forcing after a rejected step.** The forcing and the Jacobian are both inside the attempt loop, for every cell (`src/solver.c:810-846`); MICM evaluates the forcing once per step and, with in-place LU, recomputes only the Jacobian after a rejection (MICM `include/micm/solver/rosenbrock.inl:97-122,280-291`). The verified run rejects no step (9,000 internal steps and 9,000 Jacobian updates), so the two do the same work on TS1.
- **The rejected-step counter.** `rejected` grows with every rejection (`src/solver.c:675,933`); MICM counts a rejection only once a step has been accepted (MICM `include/micm/solver/rosenbrock.inl:276-279`). The counters alone differ.
- **Work inside the timer.** MICM's driver computes rate constants once, before the warm-up (`reference/micm_ts1_ref.cpp:364`); luna-high computes them in the warm-up call and, inside the timer, compares each cell's three conditions and 168 parameters with the cached ones on every attempt (`src/solver.c:819-825`), recomputing nothing for TS1's fixed conditions.
- **A 210th state row.** `M` is a state row with only a diagonal entry, excluded from the forcing, error norm, clamp, and output (`src/solver.c:259,264,268,895,941`; `src/mechanism.c:327,333`; `src/main.c:375,380`), where MICM's TS1 state has 209 variables and its final-state files 209 species columns (`reference/micm_ts1_final_100_seed1.csv`); the row adds one pivot to each factorization and one division, whose result is 0, to each solve.

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | `chem_rosenbrock_builtin_parameters` and its enum (`include/chemistry.h:619-628`; `src/solver.c:170-252`) serve the single-cell entry points; the group function the benchmark calls has the three-stage coefficients as local constants and its stages unrolled (`src/solver.c:796-872`). |
| Replace the step-size controller | No hook: the controller is written inline with literal constants, in the single-cell path (`src/solver.c:654-677`) and again in the group function TS1 runs (`src/solver.c:907-935`). |
| Swap the linear solver | No hook: `factor` and `solve_factored` are static (`src/solver.c:305-344`) and called directly from both integration paths (`src/solver.c:591,624,854-855,877`). |
| Add a rate-constant type | An enum value (`include/chemistry.h:12-26`), a case in both evaluators, `chem_rate_constants`, which the solver uses (`src/mechanism.c:243-283`), and `chem_reaction_rate` (`src/mechanism.c:140-225`), and the generator's `KINDS`, `TYPE_ORDER` and packing branch (`tools/generate_c.py:8-37,147-198`). |
| Use another mechanism | `tools/read_config.py`, then `tools/generate_c.py`. For a configuration whose Markowitz order differs from its input order, the emitted reactions name the wrong species (`tools/read_config.py:83-86`; `tools/generate_c.py:100-137`), and the unit conversion has fixed exponents (`tools/read_config.py:75-79`). |

## Code composition

```mermaid
pie showData
  title luna-high: hand-written lines at the final commit
  "C library" : 4276
  "C benchmark driver" : 391
  "C tests" : 5445
  "Python tests" : 907
  "Python tooling" : 453
```

Not in the chart: `generated/ts1.c`, 5,648 lines of static tables, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its Tier 1 generator,
extended by 162 lines, writes 31,335 lines of C for TS1, straight-line forcing
and Jacobian code and fixed LU schedules in the species' natural order, which
the generic solver takes as callbacks. The specialized solver runs 3.03 times
faster than this entry's own generic one, the largest gain of the nine, from the
slowest generic solver, and placed 8th at 18 threads (7.57 s; 1.61 times MICM's
default, 0.62 times its fastest configuration) and 9th on one thread (89.8 s).
In the blind review of the generators it tied for 8th (24 of 60), and it passes
the review's three exercises; its scenario statistics count only the last step,
a reporting defect. The run took 30 min and 294,076 tokens ([[Tier 2 Results|Tier-2-Results]]).

No Tier 3 run yet. Tier 3 planned one Luna run, at max effort, once Luna's Tier 1 entries pass comfortably; it would need new held-out scenarios, since Tier 3's are now public. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/luna/high`](https://github.com/NCAR/TurboMICM/tree/runs/luna/high), final commit `d3c2480`.
- **Verification and timing:** verified in [`results/2026-10-20-luna-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-20-luna-high-verification); timed in [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session, which the times on this page come from.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), sections "luna-high" (the stopped attempt) and "luna-high (rerun)".
- **Transcript:** `transcripts/luna-high.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
