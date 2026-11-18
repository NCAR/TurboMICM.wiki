# sol-high

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6.1-Sol at high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

sol-high is a C11 library behind one header, `include/chem.h`, with MICM's five
Rosenbrock parameter sets, backward Euler, and algebraic constraints; a mechanism
enters as a `ChemMechanismData` struct of constant tables, which
`tools/configure.py` generates from a CAMP YAML or JSON configuration and the
Makefile compiles in. For TS1, `tools/translate_ts1.py` turned MICM's
`ts1_mechanism.hpp` into a committed `configs/ts1.json`, and the generator orders
its 209 state species by diagonal Markowitz at build time. For speed, each group
of 32 cells has its own state with every array species-major and the cells
contiguous; the forcing, Jacobian, LU, and substitution loops run over the cells
under `omp simd`; an in-place Mozart LU is replayed from update triples built once
per mechanism; and one static OpenMP loop spreads the 313 groups over the threads.
Nothing but data is generated for the mechanism. It runs TS1 in 8,568 ms on 10
threads, 3.18× MICM's default and 1.12× MICM's fastest configuration, 5th of the
twelve entries timed. Its kernels, LU plan, and species ordering date from the
first eight minutes of a 97-minute session; apart from a missing post-solve clamp
found at 22:14, the rest of the session went to porting MICM's 680 cases, mostly
as Python checks that call the library through ctypes.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6.1-sol` at high |
| **Harness** | Codex CLI 0.162.1, interactive session launched by the SSE |
| **Session** | 2026-10-14, 21:55–23:32 MDT: 1 h 37 min, 6 commits |
| **Tokens** | 1,399,332: 1,105,996 uncached input and 293,336 output, 97,708 of it reasoning |
| **Final commit** | [`1d944f4`](https://github.com/NCAR/TurboMICM/tree/runs/sol/high) on `runs/sol/high` |
| **Tests, clang and gcc-15** | 675 pass, 0 fail, 5 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 2.03e-13 |
| **TS1, 10 threads** | 8,568 ms (median of 5, session of 2026-11-17): 3.18× MICM's default, 1.12× MICM's fastest configuration; 5th of the twelve entries timed |
| **TS1, 1 thread** | 46,880 ms: 3.12× MICM's default, 1.09× its fastest; 6th of twelve |
| **Speedup, 1 to 10 threads** | 5.47× |
| **C library and benchmark** | 3,034 lines: 2,808 in 21 library files and 226 in `src/bench.c` |
| **Tests** | 5,190 lines of Python and 477 of C (its ports of MICM's tutorial programs, `src/programs.c` and `src/tutorial.c`, and of the rate-constant cases, `tests/rate_cases.c`) |
| **Python tooling** | 328 lines |
| **Generated for TS1** | `build/ts1.c`, 1,651 lines of constant tables (built, not tracked) |
| **Cell groups and threads** | 32-cell groups, one `ChemState` each; one `omp parallel for schedule(static)` over the 313 groups, in the benchmark (`src/bench.c:11-13,172,197`) |
| **Data layout** | species-major within a group, cells contiguous: `y[s·G + c]`, Jacobian `[e·G + c]`; no padding (`src/state.c:21,28,40`) |
| **Forcing and Jacobian** | generic loops over the reaction tables and 938 precomputed Jacobian jobs, cells innermost (`src/process.c:12-100`; `src/mechanism.c:150-159`) |
| **Sparse LU** | in place, Mozart, from lower lists and 6,986 update triples built at run time, after a build-time Markowitz order; Doolittle as an option (`src/linear.c:8-28,56-92`; `src/mechanism.c:128-145`) |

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
    tr["tools/translate_ts1.py<br/>run by hand"]:::agent --> js[("configs/ts1.json<br/>committed")]:::agent
    js --> gen["tools/configure.py<br/>normalize, reorder, emit_c"]:::agent
    gen --> gc[("build/ts1.c<br/>ts1_data tables")]:::agent
    gen --> gt[("build/configs.so<br/>tutorial mechanisms")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    mech["src/mechanism.c<br/>chem_mechanism_create: plan"]:::agent --> st["src/state.c, src/rates.c<br/>chem_state_create<br/>chem_update_rates"]:::agent
    st --> solve["src/rosenbrock.c, parameters.c<br/>chem_solve, integrate"]:::agent
    solve --> proc["src/process.c<br/>forcing, negative Jacobian"]:::agent
    solve --> lin["src/linear.c<br/>chem_factor, chem_linear_solve"]:::agent
  end
  hpp --> tr
  cfg -->|"copied to configs/"| gen
  gc --> mech
  cells[("cells CSV<br/>make_cells_csv.py")]:::ref --> bench
  solve --> bench["src/bench.c<br/>bin/ts1_bench_cpu"]:::agent --> out[("ts1_final.csv, elapsed_ms")]:::result
  solve --> tests["tests/run_cases.py<br/>make test-cpu"]:::check
  gt --> tests
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as data: `tools/configure.py` writes it as
`static const` tables, `chem_mechanism_create` builds the sparsity pattern and the
plan lists from them at run time (`src/mechanism.c:65-159`), and the state of
every group borrows that one mechanism (`src/state.c:6-47`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `configs/ts1.json`; `configs/robertson`, `configs/rate_constants_*` (copies of MICM's tutorial configurations); `configs/parameterized` | CAMP JSON and YAML, with the agent's extensions: `rate units`, `third body`, `initial concentration`, `initial conditions`, `initial rate parameters`, `parameterization` (`DECISIONS.md:8-11,19-24,66-70`; `configs/ts1.json:14138`) |
| TS1 translation | `tools/translate_ts1.py` | reads species, reactions, rate parameters, and initial values from the C++ declarations with regular expressions, without compiling them (`tools/translate_ts1.py:14-53`); requires 210 species and 547 reactions (`:54-55`); writes the initial temperature and pressure as constants (`:58`) |
| Configuration reader and generator | `tools/configure.py` | follows `camp-files` with cycle detection (`tools/configure.py:14-27`), normalizes reactions and converts rate units (`:63-164`), drops third-body species from the state (`:77`), orders the species (`:167-205`), and emits C tables (`:215-245`) |
| Generated code | `build/ts1.c` | names, initial values, tolerances, per-reaction reactant and product arrays, and one `ChemReaction` table in `ts1_data`: 209 species, 547 reactions, 168 parameters (`build/ts1.c:1651`); no functions |
| Mechanism or model | `src/mechanism.c`, `src/internal.h:9-23` | validates the descriptor (`src/mechanism.c:6-63`); builds the pattern, fill, index map, lower lists, update triples, and Jacobian jobs (`:65-159`) |
| Solver state | `src/state.c`, `src/internal.h:24-31` | one state per cell group with all its arrays and workspaces (`src/state.c:6-47`); named access, clone, assignment, and move (`:49-137`); the clamp (`:204-212`) |
| Rate constants | `src/rates.c`, `src/state.c:162-202` | `chem_rate_evaluate`, a `switch` over 12 rate types (`src/rates.c:32-98`), called per reaction and cell by `chem_update_rates` (`src/state.c:179-200`) |
| Forcing and Jacobian | `src/process.c` | forcing reaction by reaction (`src/process.c:12-46`); negative Jacobian job by job (`:52-100`) |
| Sparse LU and solves | `src/linear.c` | in-place Mozart (`src/linear.c:8-28`), substitutions (`:29-54`), Doolittle (`:56-90`), separate factors (`:94-148`), run-time Markowitz (`:150-180`), diagonal shift (`:202-209`) |
| Rosenbrock step and step control | `src/rosenbrock.c`, `src/parameters.c` | five parameter sets (`src/parameters.c:6-181`); stages, error norm, acceptance, and step size (`src/rosenbrock.c:14-131`); the clamp after every solve (`:133-138`) |
| Other integrators and APIs | `src/backward_euler.c`, `src/constraints.c`, `src/builder.c`, `src/system.c`, `src/jacobian.c`, `src/array.c`, `src/sparse.c` | backward Euler (`src/backward_euler.c:23-84`); DAE constraints and their Newton initialization (`src/constraints.c:60-176`); external models (`src/builder.c:57`); species and phase metadata (`src/system.c:51`), finite-difference checks (`src/jacobian.c:9`), and dense, grouped, and sparse matrices for the test ports (`src/array.c:25`, `src/sparse.c:13`); none on the TS1 path |
| Benchmark driver | `src/bench.c` | options, CSV input, groups, warm-up, the timed loop, and output (`src/bench.c:148-226`) |
| Tests and case runner | `tests/run_cases.py` and 30 other Python files, `tests/rate_cases.c`, `src/programs.c`, `src/tutorial.c` | ctypes ports of MICM's cases (`tests/run_cases.py:6-64`), a C program for the rate-constant cases (`tests/rate_cases.c:150-180`), the tutorial programs, and supplemental TS1 checks (`tests/supplemental.py:10-36`) |

## Data layout

```mermaid
flowchart LR
  csv[("cells CSV<br/>one row per cell")]:::ref
  subgraph grp["One ChemState: G cells, G = 32"]
    direction TB
    y[("y[s·G + c]<br/>209 × G")]:::agent
    cand[("candidate, forcing, error<br/>[s·G + c], 209 × G each")]:::agent
    k[("stages[j·209·G + s·G + c]<br/>6 × 209 × G, 3 used")]:::agent
    jac[("jacobian[e·G + c]<br/>2,381 × G, LU in place")]:::agent
    kr[("rates[r·G + c]<br/>548 × G")]:::agent
    cp[("custom[p·G + c], 169 × G<br/>T, P, air density: G each")]:::agent
  end
  subgraph mech["ChemMechanism, shared by all groups"]
    direction TB
    idx[("index[row·209 + col]<br/>gives e, 2,381 positions")]:::agent
    plan[("6,986 update triples<br/>938 Jacobian jobs")]:::agent
  end
  csv -->|"read_cells, before the timer"| y
  y -->|"pointer swap on accept"| cand
  idx --> jac
  plan --> jac
  y --> out[("ts1_final.csv<br/>row per cell, after the timer")]:::result
  jac --> inner["innermost loop: c over the G cells<br/>omp simd, restrict pointers"]:::check
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style mech fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

- **Index forms.** In a state of G cells, every per-species array is `[s·G + c]`: concentrations, forcing, candidate, and error (`src/state.c:21,29-31,40`); the stage vectors follow one another (`src/state.c:32`, `src/rosenbrock.c:62`); rate constants are `[r·G + c]` and custom parameters `[p·G + c]` (`src/state.c:22,26,43,198`). The Jacobian holds TS1's 2,381 nonzeros, each a run of G cells at its row-major position e (`src/state.c:28`, `src/mechanism.c:119-127`).
- **Padding and alignment.** None: the arrays come from `calloc` and `malloc` (`src/state.c:21-33`), and a partial group is allocated at its own size, so 10,000 cells make 312 groups of 32 and one of 16 (`src/bench.c:172,182`). By their allocation sizes, the arrays of a 32-cell group take about 1.3 MB.
- **Group size.** `CHEM_GROUP_SIZE`, 32, is a macro of the benchmark only (`src/bench.c:11-13`); `--group-size` sets it at run time (`src/bench.c:154-158`), and without it a run with fewer than 32 cells per thread uses cells/threads (`src/bench.c:166-170`). For the library it is the cell count passed to `chem_state_create` (`src/state.c:6`).
- **Copies.** The CSV values go straight into the species-major arrays (`src/bench.c:114-118`) and `ts1_final.csv` is written back cell by cell (`src/bench.c:135-143`), both outside the timer. In the solver, an accepted step swaps the `y` and `candidate` pointers (`src/rosenbrock.c:110`), and the forcing and Jacobian copy one reaction's rate row into a G-long scratch row before multiplying in the concentrations (`src/process.c:19,61`).
- **Shared plan.** The index map (209 × 209 positions), lower lists, update triples, and Jacobian jobs are built once and only read by the groups (`src/internal.h:9-23`, `src/mechanism.c:108-159`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant B as bench.c main
  participant T as OpenMP threads
  participant S as chem_solve and integrate
  participant K as process.c and linear.c
  B->>B: chem_mechanism_create: pattern, fill, plan lists
  B->>B: chem_state_create for 313 groups, read_cells
  B->>T: parallel for, static: air density, chem_update_rates
  T->>S: one warm-up chem_solve of 30 s per group
  rect rgb(255, 248, 197)
    Note over B,K: timed: omp_get_wtime around the second parallel for
    B->>T: parallel for schedule(static) over the 313 groups
    loop each group of the thread, 100 steps of 30 s
      T->>S: chem_solve with the three-stage set
      loop internal steps until 30 s
        S->>K: forcing and negative Jacobian at y
        loop attempts until accepted
          S->>K: diagonal shift, chem_factor in place
          S->>K: 3 stages: 2 new forcings, 3 solves
          S->>S: new state, error, norm, finiteness scan
          alt error below 1
            S->>S: accept: swap y and candidate, next h
          else rejected
            S->>K: smaller h, rebuild the negative Jacobian
          end
        end
      end
      S->>S: clamp negative concentrations to 0
    end
  end
  B->>B: check statuses, sum statistics
  B->>B: write ts1_final.csv, print elapsed_ms
```

- **Before the timer:** the mechanism and its plan (`src/bench.c:176`), 313 states (`src/bench.c:181-185`), the CSV (`src/bench.c:186`), then one parallel loop that computes each group's air density and rate constants and runs one 30 s warm-up solve (`src/bench.c:188-195`).
- **The timer** is `omp_get_wtime` around a second `parallel for schedule(static)` over the groups (`src/bench.c:196-206`). Each iteration runs all 100 steps of one group (`src/bench.c:198-204`), so on 10 threads each thread works through a contiguous block of 31 or 32 groups. No rate constant is recomputed inside it.
- **Each `chem_solve`** runs `integrate`, then clamps negative concentrations to zero (`src/rosenbrock.c:133-138`, `src/state.c:204-212`). Per internal step it evaluates the forcing and the negative Jacobian once (`src/rosenbrock.c:49-54`); per attempt it shifts the diagonal, factors in place, runs three stages with two new forcings and three solves, forms the new state and the error, takes the norm, scans every value for finiteness, and sets the next step size (`src/rosenbrock.c:55-127`).
- **After the timer:** the group statuses and summed statistics, `ts1_final.csv`, and the printout (`src/bench.c:207-217`).
- **Against MICM's driver:** the same split. MICM's driver builds each group's state, applies the CSV, computes the rate constants, and runs one warm-up solve before its first barrier, then times every group's steps between two barriers, each thread taking a contiguous block of groups (`reference/micm_ts1_ref.cpp:338-346,351-384,411-414`). The verification found the same solver work as MICM's with 32-cell groups: 9 internal steps per group and 30 s step, none rejected.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the mechanism is built"]
    direction TB
    mk["tools/configure.py reorder<br/>diagonal Markowitz, build time"]:::agent --> pat["n × n byte pattern<br/>1,950 entries with diagonal"]:::agent
    pat --> fill["symbolic fill: 431 fill-ins<br/>2,381 nonzeros"]:::agent
    fill --> csr[("row-major positions<br/>index map, diagonal list")]:::agent
    fill --> low[("lower lists<br/>1,244 entries")]:::agent
    fill --> trip[("6,986 update triples<br/>destination, left, right")]:::agent
  end
  subgraph each["Each attempted step"]
    direction TB
    shift["chem_alpha_minus_jacobian<br/>209 diagonals plus 1/(h·gamma)"]:::agent --> fac["chem_factor, per pivot:<br/>check, scale column, updates"]:::agent
    fac --> sol["chem_linear_solve, 3 stages<br/>1,244 L and 928 U entries"]:::agent
  end
  csr --> shift
  low --> fac
  trip --> fac
  doo["factor_doolittle<br/>operands via index map"]:::agent -.->|"alternative"| fac
  sep["chem_factor_separate<br/>separate L and U"]:::agent -.->|"alternative"| sol
  rtm["chem_diagonal_markowitz<br/>run-time C, tests only"]:::agent -.->|"alternative"| mk
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `tools/configure.py` orders the species by diagonal Markowitz at build time, from the kinetic pattern, with ties to the lower source index, the rule MICM's solver builder applies at run time (`tools/configure.py:167-205`; `micm/solver/linear_solver.inl:30-124`); `--no-reorder` turns it off (`tools/configure.py:253,258-259`). The C library takes the order it is given. By a count made for this page, repeating the fill of `src/mechanism.c:104-106`, TS1 in source order would fill to 12,982 nonzeros and 322,758 updates; in the Markowitz order it fills to 2,381 and 6,986.
- **Fill and plan.** `chem_mechanism_create` marks the kinetic pattern and every diagonal in an n × n byte map (`src/mechanism.c:72,78-87`), adds the fill (`:104-106`), numbers the nonzeros row by row through a dense `index` map (`:108-127`), and lists for each pivot the entries below it and the updates (destination, left, right) it causes, in MICM's pivot, column, row order (`:128-145`; `micm/solver/lu_decomposition_mozart_in_place.inl:70-107`). For TS1: 1,950 entries before fill; after it, 1,244 below the diagonal and 928 above.
- **Factorization and solves.** `chem_factor` checks each pivot, multiplies the entries below it by `1.0 / pivot`, and replays its updates, each a SIMD loop over the cells (`src/linear.c:8-28`). `chem_linear_solve` substitutes forward through L with a unit diagonal and backward through U, dividing by the diagonal (`src/linear.c:29-54`).
- **Storage.** L and U overwrite the Jacobian in one array (`src/rosenbrock.c:57-58`), so a rejected attempt rebuilds the Jacobian (`src/rosenbrock.c:122`).
- **Alternatives.** Doolittle, which finds its operands through the dense `index` map on every call (`src/linear.c:56-90`); separate L and U from either algorithm (`src/linear.c:94-148`); and a run-time diagonal Markowitz in C (`src/linear.c:150-180`), which only the tests call. A state's algorithm is a pair of function pointers (`include/chem.h:95-98`, `src/linear.c:181-186`).

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | yes: every array species-major within a group, `[s·G + c]` | `src/state.c:21-33,40` |
| Cell groups | 32 cells per `ChemState`, each group with its own step size and error norm | `src/bench.c:11-13,181-185`; `src/rosenbrock.c:96-120` |
| Threading | one `omp parallel for schedule(static)` over groups, in the benchmark; none in the library | `src/bench.c:197` |
| SIMD: `omp simd` and `restrict` | on the cell loops of the forcing, Jacobian, LU, substitutions, stage updates, diagonal shift, and clamp; the error norm, finiteness scan, and pivot check are scalar loops | `src/process.c:22-36,64-83`; `src/linear.c:12-52,202-209`; `src/rosenbrock.c:9-13,19-25,100-101`; `src/state.c:209-210` |
| Precomputed LU plan | lower lists and 6,986 update triples, built when the mechanism is created | `src/mechanism.c:128-145` |
| Species reordering | diagonal Markowitz at build time, on by default | `tools/configure.py:167-205,258-259` |
| Mechanism-specific generated code | none: the generator emits constant tables only | `tools/configure.py:215-245` |
| No allocation on the solve path | all workspaces allocated by `chem_state_create`; the integrator, kernels, and LU allocate nothing | `src/state.c:21-33`; `src/rosenbrock.c:28-131` |
| Work kept out of the step loop | rate constants once per group, before the warm-up; plan and Jacobian jobs once per mechanism | `src/bench.c:176,190-191`; `src/mechanism.c:146-159` |
| Reuse within a step | the first forcing becomes stage 1; stage 3 reuses stage 2's forcing; one factorization serves all stages, and the Jacobian is rebuilt only after a rejection | `src/rosenbrock.c:49,64,73-74,122`; `src/parameters.c:40-42` |
| Other | an accepted step swaps the `y` and `candidate` pointers instead of copying | `src/rosenbrock.c:110` |

### How it got there

```mermaid
flowchart LR
  a["21:55<br/>session starts,<br/>empty repository"]:::ref --> b["22:00 · d4f8acb<br/>translator, reader, C core:<br/>species-major, LU plan"]:::agent
  b --> c["22:02<br/>Markowitz order<br/>in the generator"]:::agent
  c --> d["22:12<br/>10,000-cell gate fails"]:::warn
  d --> e["22:14<br/>post-solve clamp added;<br/>gate passes 22:17"]:::check
  e --> f["22:23 · fd4c204<br/>benchmark, first<br/>98 case ports"]:::agent
  f --> g["23:05 · 191cba3<br/>matrix, solver, DAE<br/>case ports"]:::agent
  g --> h["23:28<br/>suite complete:<br/>675 PASS, 5 N/A"]:::check
  h --> i["23:32 · 1d944f4<br/>final commit"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

In its first two minutes the agent read the prompt and MICM's Rosenbrock solver,
in-place Mozart LU, process set, solver builder, and TS1 driver. At 21:56 it
stated the design: MICM's group-wide error norm, tolerances, and step controller,
"while storing each species contiguously across cells so reaction and LU
operations can use portable OpenMP SIMD loops". By 22:00 it had written the TS1
translator, the configuration reader, and the C core, whose `src/internal.h`
already held the update triples and Jacobian jobs. The SSE then told it not to
push, because its repository has no remote; it replied "Understood. I'll commit
locally and skip the push." and committed the core at 22:00 (`d4f8acb`). At 22:01
it wrote `src/bench.c`, with a default of 32 cells per group, and its first
100-cell comparison with MICM passed.

At 22:02 it added the diagonal Markowitz ordering to the generator, noting that
MICM's solver builder reorders by default. Apart from the clamp below, it made
no other change for speed: after its first commit the kernels and the integrator
gained only hooks, for constraints, external models, a step-size callback, and a
swappable LU. By its own measurements, the ordering cut a 100-cell run on one
thread from about 6.3 s to 0.48 s, the clamp took the 10,000-cell comparison
from 2,185 failing values to none, and its final clang run took 8,084 ms.

Its first 10,000-cell comparison, at 22:12, failed the gate. It reran with MICM's
grouping, 1,000 cells per group, to see whether the group-wide error norm was the
cause, and got the same failures; it then reduced the input to the worst cell,
which failed alone, and traced the difference to MICM's `Solver::Solve`, which
clamps negative concentrations to zero after every call. With the clamp added
(`src/rosenbrock.c:133-138`) the gate passed at 22:17. It kept that cell and
MICM's result for it as a regression check (`tests/supplemental.py:14-24`), noting
that the 100-cell fixture had not caught the omission (`DECISIONS.md:33-35`).

From 22:03 on, the clamp apart, the session went to MICM's other features and
the case ports, which the runner reported as FAIL until each was written: DAE
constraints, backward Euler, and the first 98 cases in `fd4c204` (22:23); the
dense, sparse, and grouped matrix utilities in `316bad1` (22:42); linear
algebra, state, and metadata in `e336ca3` (22:58); the analytical and DAE
integrations in `191cba3` (23:05); and the aerosol, external-model, Chapman,
regression, and tutorial-program ports in the final commit. For MICM's seeded
random tests it rewrote libc++'s random-number algorithms in Python (22:46). An
aerosol case that failed at 23:12 it compared with MICM's own test executable,
run under lldb from a local copy of MICM's build, and at 23:22 traced the
failure to two initial-value vectors miscopied into its fixture. The remaining ports passed their focused checks at 23:26, and the full suite reached 675 PASS, 0 FAIL, and 5 N/A with both compilers at 23:28; it then updated the documentation,
repeated both TS1 comparisons, and committed `1d944f4` at 23:32. Codex's goal
ran in three turns, the first two ending at local commits (22:24 and 23:05) with
the goal still open; the context was compacted at 22:44 and 23:22.

## Correctness and tests

- **Ports.** MICM's GoogleTest cases are Python functions that call the library through ctypes (`tests/chemffi.py:1-60,122-162`), in 21 modules that `tests/run_cases.py:6-28` merges into one table, except 31 rate-constant cases, which are C functions in `tests/rate_cases.c:150-180`. MICM's eight tutorial programs are C programs on the public API, six in `src/programs.c` and two in `src/tutorial.c`; their output must match retained output of MICM's executables, apart from timings and OpenMP start-up messages (`tests/test_programs.py:10-28`, `tests/test_configs.py:83-86`).
- **Case lines.** `make test-cpu` builds the library, the benchmark, the generated tutorial mechanisms, and the C test programs, then runs `tests/run_cases.py` (`Makefile:65-92`). For each of the 680 ids in `tests/cases.txt` it prints N/A with the reason from `tests/not_applicable.json`, or PASS or FAIL from the Python function registered under the id or its `Suite.Test` name, or from `bin/test_rates <name>`; an id without a port prints FAIL "case port pending" (`tests/run_cases.py:41-64`). Every PASS comes from a check run for that id; where MICM has standard- and vector-ordered variants, one function is registered under both ids and runs for each (`tests/test_solvers.py:10-13,24`).
- **N/A.** Five: the four `ViewCategorySFINAE` compile-time cases and `GroupedView.CategoryTagsAreDistinct`, each with a reason (`tests/not_applicable.json:2-6`).
- **Test data.** MICM's seeded random matrices are regenerated by Python copies of libc++'s `minstd_rand`, MT19937, and normal distribution, so both compilers test the same inputs (`tests/reference_random.py:1-30`); the flow-tube regressions keep all 3,601 rows of MICM's expected results (`DECISIONS.md:95-98`).
- **TS1 and the benchmark.** After the cases, `supplemental.run()` checks that retranslating `ts1_mechanism.hpp` reproduces `configs/ts1.json` (`tests/test_configs.py:95-98`), runs `bin/ts1_bench_cpu` on the stiff cell kept from the clamp fix and on the 100-cell seed-1 input with groups of 1, 7, 32, and 128 cells, and compares each result with MICM's at the gate's tolerances (`tests/supplemental.py:10-36`); a failure adds one FAIL (`tests/run_cases.py:65-70`). The 10,000-cell gate is not part of `make test-cpu`.
- **Verified:** 675 PASS, 0 FAIL, and 5 N/A with clang and with gcc-15, each id exactly once; the 10,000-cell gate passes with both compilers, with a largest relative difference from MICM of 2.03e-13.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM's `VectorMatrix` keeps element (row, column) of a block of L rows at `(block·columns + column)·L + row` (`micm/util/vector_matrix.hpp:196`). The solver's arrays are that layout with one block as wide as the state, L = G cells (`src/state.c:21,40`), and the solver has no other. G is a run-time argument (`src/state.c:6`) with the benchmark's compile-time default of 32 (`src/bench.c:11-13`). MICM's standard ordering survives only in the separate array API of the test ports, where group length 0 means row-major (`include/chem_array.h:5-6`, `src/array.c:62-67`).
- **LU storage.** MICM picks in-place or separate L and U at compile time (`micm/solver/rosenbrock.inl:186-193`); the integrator here always factors in place (`src/rosenbrock.c:57-58,82`). Separate factors exist as `chem_factor_separate`, which copies the matrix, factors it in place, and splits it, with `chem_linear_solve_separate` (`src/linear.c:94-148`); the integrator does not call them.
- **LU algorithm.** MICM's `LuDecompositionPolicy` becomes a `ChemLinearSolver` pair of function pointers (`include/chem.h:95-98`) held by each state (`src/internal.h:29`): Mozart by default (`src/state.c:20`), Doolittle through `chem_linear_doolittle()` and `chem_set_linear_solver` (`src/linear.c:91-92,181-186`).
- **Solver parameters.** `RosenbrockSolverParameters` becomes the run-time struct `ChemRosenbrock` (`include/chem.h:104-114`), filled by `chem_rosenbrock_parameters` for the two-, three-, and four-stage sets and the four- and six-stage DAE sets (`src/parameters.c:6-181`), with MICM's limits: 1,000 steps, factors 0.2 to 6, rejection factor 0.1, safety 0.9 (`src/parameters.c:9-10`), and h_min, h_max, and h_start of 1e-15·dt, dt, and 1e-6·dt when zero (`src/rosenbrock.c:39-41`). Tolerances default to MICM's rtol 1e-6 and atol 1e-3 (`src/state.c:20,39`). An optional callback replaces the step-size formula (`src/rosenbrock.c:102-104`). The benchmark uses the three-stage set (`src/bench.c:187`).

### Where it departs from MICM

- **Cell grouping.** TS1 runs in 32-cell groups, each with its own step size and error norm (`src/bench.c:11-13`, `src/rosenbrock.c:96-120`); MICM's driver uses one group per thread unless given `--group-size` (`reference/micm_ts1_ref.cpp:329`), an option this benchmark also takes (`src/bench.c:154-158`).
- **Finiteness scan.** After each attempt it checks every value of the candidate state and of the error estimate (`src/rosenbrock.c:98-101`), because `fmax` in its error norm drops NaN; MICM checks only the norm, for NaN and infinity (`micm/solver/rosenbrock.inl:240-249`).
- **Pivot check.** `chem_factor` returns `CHEM_SINGULAR` if a pivot is zero or not finite (`src/linear.c:12`); MICM's in-place Mozart has no check (`micm/solver/lu_decomposition_mozart_in_place.inl:180-185`). It multiplies by `1.0 / pivot` for each entry below the pivot (`src/linear.c:16`), where MICM forms the reciprocal once per pivot (`micm/solver/lu_decomposition_mozart_in_place.inl:182-185`); the products are the same.
- **Step-size floor after a rejection.** After a rejection it returns `CHEM_SMALL_STEP` if `time + 0.1·h == time` (`src/rosenbrock.c:125-126`); MICM makes that test only at the start of each step (`micm/solver/rosenbrock.inl:88-92`) and within the retry loop accepts any step once `H < h_min` (`micm/solver/rosenbrock.inl:250`). TS1 has no rejected steps.
- **Clamp of NaN and −0.** `values[c] > 0 ? values[c] : 0` (`src/state.c:210`) turns NaN and −0.0 into +0.0, where MICM's `std::max(y, 0.0)` keeps them (`micm/solver/solver.hpp:246`, `micm/util/matrix.hpp:378-384`); finite values clamp alike.
- **Per-call checks.** Each `chem_solve` validates its arguments and every absolute tolerance (`src/rosenbrock.c:30-35`) and calls `chem_initialize_constraints`, which returns at once without constraints (`src/constraints.c:121-123`).
- **Compared and the same:** the stages and their function reuse (`src/rosenbrock.c:61-90`; `micm/solver/rosenbrock.inl:140-207`), the error norm and its species-then-cell order (`src/rosenbrock.c:14-27`; `micm/solver/rosenbrock.inl:353-402`), the step control (`src/rosenbrock.c:102-120`; `micm/solver/rosenbrock.inl:229-279`), the Jacobian rebuild after a rejection (`src/rosenbrock.c:122`; `micm/solver/rosenbrock.inl:280-291`), the forcing and Jacobian accumulation order (`src/process.c:12-100`; `micm/process/process_set.hpp:463-597`), the rate formulas (`src/rates.c:27-98`; `micm/process/rate_constant/rate_constant_functions.hpp:49-152`), the LU and substitution order (`src/mechanism.c:142-145`, `src/linear.c:8-54`; `micm/solver/lu_decomposition_mozart_in_place.inl:171-209`, `micm/solver/linear_solver_in_place.inl:113-167`), the third body M kept out of the state (`tools/configure.py:77`; `micm/system/phase.hpp:88-99`), and what is timed (`src/bench.c:188-206`; `reference/micm_ts1_ref.cpp:351-414`).

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A case in `chem_rosenbrock_parameters` (`src/parameters.c:6-181`), or a filled `ChemRosenbrock` passed to `chem_solve` (`include/chem.h:104-114`). |
| Replace the step-size controller | `controller` and `controller_context` in `ChemRosenbrock` (`include/chem.h:93-94,110-111`); the callback receives the error, the order, the safety factor and the bounds, not the step size; NULL keeps MICM's formula. |
| Swap the linear solver | `chem_set_linear_solver` with a `ChemLinearSolver {factor, solve}` pair, per state (`include/chem.h:95-98,209`), with no context pointer. |
| Add a rate-constant type | An enum value (`include/chem.h:6-10`), its case and default (`src/rates.c:32-123`), the bound and the family table (`src/mechanism.c:30-31,213-221`), and the reader's `RATE_PARAMETERS` and unit list (`tools/configure.py:48-60,144`). |
| Use another mechanism | `tools/configure.py CONFIG build/NAME.c --symbol ts1_data` (`README.md:81-82`) and a Makefile rule; no kernels are generated. |

## Code composition

```mermaid
pie showData
  title sol-high: hand-written lines at the final commit
  "C library" : 2808
  "C benchmark driver" : 226
  "C tests" : 477
  "Python tests" : 5190
  "Python tooling" : 328
```

Not in the chart: `build/ts1.c`, 1,651 lines of constant tables, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its generator, 658 lines
of Python in four modules, writes the least C of any entry, 26,300 lines for
TS1, with the LU as compact operation tables run by short shared SIMD kernels;
below 32 cells it falls back to the generic kernels. The specialized solver runs
1.35 times faster than this entry's own generic one and placed 4th of nine at 18
threads (2.80 s; 4.36 times MICM's default, 1.68 times its fastest
configuration) and 3rd on one thread (34.7 s). In the blind review of the
generators it placed 6th (39 of 60), and it passes the review's three exercises.
The run took 1 h 15 min and 451,395 tokens ([[Tier 2 Results|Tier-2-Results]]).

No Tier 3 run: Tier 3's arms are Sol and Astra at xhigh and max effort. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/sol/high`](https://github.com/NCAR/TurboMICM/tree/runs/sol/high), final commit `1d944f4`.
- **Verification and timing:** verified and first timed in [`results/2026-10-15-sol-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-sol-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "sol-high".
- **Transcript:** `transcripts/sol-high.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
