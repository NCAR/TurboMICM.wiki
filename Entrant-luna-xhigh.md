# luna-xhigh

*This page names the model behind the entry. A blind reviewer should not read it.*

**GPT-6-Luna at extra-high effort.** One of the twelve entrants in
Tier 1 of TurboMICM, which asks each agent to port MICM's CPU chemistry solver
to portable C and make it fast while keeping MICM's numerical methods.
[[Tier 1 Design|Tier-1-Design]] has the rules, [[Tier 1 Results|Tier-1-Results]]
the verified results, and [[Tier 1 Judging|Tier-1-Judging]] the judges' review
of the secondary criteria.

luna-xhigh is a C11 library, `include/chem.h`, with MICM's Rosenbrock integrator and its five parameter sets, a constrained Rosenbrock (DAE) integrator, backward Euler, and the dense and sparse LU, state, object, view, and matrix routines that its C ports of MICM's tests call. A mechanism enters as MICM's YAML or JSON configuration, or in the entry's own JSON schema, from which `tools/generate.py` writes static C tables; TS1 reaches that schema through `tools/translate_ts1.py`, a regular-expression translation of `ts1_mechanism.hpp`. For speed, each library call copies its group of cells into species-major arrays with the cells contiguous, orders the species by MICM's diagonal Markowitz procedure, and replays a precomputed LU update list, in `omp simd` loops over the cells; the benchmark keeps MICM's default of one group per thread, 1,000 cells at ten threads. On the verified numbers it is 1.24× MICM's default at ten threads and 2.43× on one thread, 0.43× and 0.84× MICM's fastest configuration, eighth of the twelve entries timed, and it gains the least from threads of any program timed (2.74×). Its timed loop is one library call per group that, inside the timer, also builds the group's sparse structure, allocates its work arrays, transposes the group in and out, and computes the rate constants. At the end of each 30 s step it zeroes only the negative values within each species' absolute tolerance, where MICM zeroes every negative value.

## At a glance

| | |
|---|---|
| **Model and effort** | `gpt-6-luna` at xhigh |
| **Harness** | Codex CLI 0.163.0, interactive session launched by Claude Code with `admin/launch_codex_run.sh` |
| **Session** | 2026-10-20, 09:31–12:20 MDT: 2 h 49 min, 28 commits, three turns |
| **Tokens** | 4,278,572: 3,223,268 uncached input and 1,055,304 output, 563,811 of it reasoning |
| **Final commit** | [`ada55d5`](https://github.com/NCAR/TurboMICM/tree/runs/luna/xhigh) on `runs/luna/xhigh` |
| **Tests, clang and gcc-15** | 662 pass, 0 fail, 18 N/A |
| **TS1 gate** | passes with both compilers; largest relative difference from MICM 1.77e-13 with clang and 2.33e-13 with gcc-15 |
| **TS1, 10 threads** | 22,057 ms (median of 5, session of 2026-11-17): 1.24× MICM's default, 0.43× MICM's fastest configuration; 8th of the twelve entries timed |
| **TS1, 1 thread** | 60,338 ms: 2.43× MICM's default, 0.84× its fastest; 8th of twelve |
| **Speedup, 1 to 10 threads** | 2.74×, the least of any program timed |
| **C library and benchmark** | 5,267 lines: 4,873 in 15 library files and 394 in `src/ts1_bench.c` |
| **Tests** | 7,050 lines of C and 332 of Python (the case runner, `tools/test_cases.py`) |
| **Python tooling** | 504 lines |
| **Generated for TS1** | `build/generated/ts1.c`, 3,328 lines of static tables (built, not tracked) |
| **Cell groups and threads** | one group per thread, in balanced contiguous ranges: 1,000 cells at 10 threads, 10,000 on one; a static OpenMP loop in the benchmark (`src/ts1_bench.c:328,338-340,357`) |
| **Data layout** | cell-major in the API; each call copies its group to species-major with the cells contiguous, `y[s·G + c]`, in Markowitz order (`src/chem.c:1099-1101`) |
| **Forcing and Jacobian** | generic loops over the reaction tables and 938 precomputed Jacobian jobs, each running over the group's cells (`src/chem.c:640-677,841-880`) |
| **Sparse LU** | in place, Mozart, from a precomputed update list, after a Markowitz order computed on every call (`src/chem.c:376-442,586-618,882-919`) |

## Architecture

```mermaid
flowchart TB
  subgraph inputs["Inputs from MICM"]
    direction LR
    hpp[("test/benchmark/ts1_mechanism.hpp")]:::ref
    cfg[("test/tutorial/configs<br/>two rate-constant examples")]:::ref
  end
  subgraph build["Build time: Python"]
    direction LR
    tr["tools/translate_ts1.py<br/>run by hand"]:::agent --> js[("config/ts1.json<br/>checked in")]:::agent
    js --> gen["tools/generate.py<br/>normalized, emit"]:::agent --> gc[("build/generated/ts1.c<br/>static tables")]:::agent
    cp[("config/rate_constants_<br/>no_user_defined, user_defined")]:::agent --> gen
    gen --> gt[("build/generated/<br/>two tutorial descriptors")]:::agent
  end
  subgraph run["Run time: C"]
    direction LR
    integ["src/chem.c<br/>chem_integrate_group_steps"]:::agent --> sym["src/chem.c<br/>chem_symbolic_build:<br/>order, fill, LU list"]:::agent
    integ --> kern["src/chem.c<br/>chem_add_forcing, chem_build_jacobian,<br/>chem_factor, chem_solve"]:::agent
  end
  bench["src/ts1_bench.c<br/>bin/ts1_bench_cpu"]:::agent
  tests["tests: 23 C programs<br/>tools/test_cases.py<br/>make test-cpu"]:::check
  hpp --> tr
  cfg --> cp
  gc --> integ
  gt --> tests
  integ --> bench --> out[("ts1_final.csv, elapsed_ms")]:::result
  integ --> tests
  style inputs fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

A mechanism reaches the solver as data: `tools/generate.py` turns a configuration into `static const` C tables behind `chem_generated_mechanism()`, which the benchmark passes to every library call (`tools/generate.py:227-303`; `src/ts1_bench.c:280,364`).

| Part | Files | What it does |
|---|---|---|
| Configuration | `config/ts1.json`; `config/rate_constants_no_user_defined/`, `config/rate_constants_user_defined/` | TS1 in the entry's JSON schema: 210 species with `M` marked as a third body, 547 reactions, 168 parameters, and `InitState`'s values (`tools/translate_ts1.py:66,166-178`); MICM's two tutorial configurations, copied, which Make also generates (`Makefile:15-18`). An identical copy in `config/tutorials/` is not used. |
| TS1 translation | `tools/translate_ts1.py` | Regular expressions and bracket matching over `ts1_mechanism.hpp`: species (`:55-77`), reactions and rate parameters (`:80-148`), `InitState` (`:151-158`); checks the 210 and 547 counts (`:75-76,146-147`). Run by hand: Make has no rule for it, only for the generator (`Makefile:47-49`). |
| Configuration reader and generator | `tools/generate.py` | Takes the JSON schema directly, or MICM's `camp-files` YAML or JSON through `from_camp`, which maps reaction types and converts the tutorials' Troe and ternary units (`:42-163`); `emit` turns third bodies into an air-density power, expands integer reactant quantities, and writes the tables (`:170-304`). |
| Generated code | `build/generated/ts1.c` | `static const` arrays of 209 species, 938 reactant and 1,438 product terms, 168 parameters, and 547 reactions, then the mechanism and its accessor (`build/generated/ts1.c:3,215,1156,2597,2768,3318-3328`). No arithmetic. |
| Mechanism or model | `include/chem.h` | `chem_species`, `chem_term`, `chem_rate`, `chem_reaction`, and `chem_mechanism`, an immutable descriptor (`include/chem.h:64-71,181-232`), returned by `chem_generated_mechanism` (`:327`). |
| Solver state | `src/chem.c` | None kept between calls: each integration call builds its `chem_symbolic` (`src/chem.c:14-50,1080`) and allocates and frees its work arrays (`:1082-1098,1253-1265`). An owning `chem_state` serves MICM's state cases (`include/chem.h:252-297`; `src/state.c`); the benchmark does not use it. |
| Rate constants | `src/chem.c` | `chem_rate_value`, a `switch` on 11 kinds, then the air-density power (`:65-151`); `chem_calculate_rates`, per reaction and cell, once per call (`:622-638,1113`). |
| Forcing and Jacobian | `src/chem.c` | `chem_add_forcing`: each reaction's flux over the cells, then scatter to reactant and product rows (`:640-677`); `chem_build_jacobian`: replays the jobs, one per reactant occurrence (`:523-548,841-880`). |
| Sparse LU and solves | `src/chem.c` | `chem_markowitz_order` (`:376-442`), `chem_symbolic_build` (`:444-620`), `chem_factor` (`:882-919`), `chem_factor_doolittle` (`:921-979`), `chem_solve` (`:981-1009`). |
| Rosenbrock step and step control | `src/chem.c` | `chem_integrate_group_steps_with_parameters`: intervals, internal steps, stages, accept or reject (`:1061-1267`); error norm (`:1023-1046`); step factor (`:1048-1051`); five parameter sets (`:184-321`). |
| Other integrators and APIs | `src/chem.c`, `src/constraints.c`, `src/backward_euler.c`, `src/linalg.c`, `src/state.c`, `src/objects.c`, `src/views.c`, `src/matrix.c`, `src/sparse_matrix.c` | Constrained Rosenbrock (DAE) on dense per-cell matrices (`src/chem.c:1282-1514`) after damped Newton initialization (`src/constraints.c:319-517`); backward Euler (`src/backward_euler.c:83-251`); dense and coordinate sparse LU (`src/linalg.c:12-203`); finite-difference Jacobian checks (`src/chem.c:1559-1744`); state, species, phase, view, and matrix APIs. The benchmark calls none of them. |
| Benchmark driver | `src/ts1_bench.c` | CSV reader (`:89-199`), cell-major arrays (`:290-325`), groups (`:328`), warm-up and timed OpenMP loops (`:335-369`), statistics and `ts1_final.csv` (`:377-391`). |
| Tests and case runner | `tests/` (22 files), `tools/test_cases.py` | 23 programs (`Makefile:246`), run by `tools/test_cases.py`, which prints the 680 case lines and two TS1 checks (`tools/test_cases.py:139-328`). |

## Data layout

```mermaid
flowchart LR
  subgraph api["Caller arrays, cell-major"]
    direction TB
    ye[("y[c·209 + s]<br/>mechanism order, G × 209")]:::agent
    pe[("parameters[c·168 + p]<br/>G × 168")]:::agent
  end
  subgraph grp["One call, one group of G cells"]
    direction TB
    y[("y, ynew, two forcings,<br/>error, k0–k2: [s·G + c]<br/>Markowitz order, 209 × G each")]:::agent
    p[("parameters[p·G + c]<br/>168 × G")]:::agent
    r[("rates[r·G + c]<br/>547 × G")]:::agent
    j[("jacobian[k·G + c]<br/>k = position[i·209 + j]<br/>2,359 × G")]:::agent
    ix[("position, lower, upper,<br/>row lists: 209 × 209<br/>size_t each")]:::agent
  end
  api -->|"copy in: permute, transpose"| grp
  grp -->|"copy back at the end"| back[("y[c·209 + s]<br/>after the last interval")]:::agent
  grp --> inner["innermost loop: the G cells<br/>omp simd: scatter, LU,<br/>solves, shift, clip<br/>no pragma: flux, error norm"]:::check
  style api fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style grp fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
```

- **The API is cell-major,** in the mechanism's species order: `y[c·209 + s]` and `parameters[c·168 + p]`, which the benchmark fills from the CSV (`include/chem.h:434-436`; `src/ts1_bench.c:290-325`).
- **Inside each call** the group is copied, with the species permuted into Markowitz order, into species-major arrays with the cells contiguous: `y[s·G + c]` (`src/chem.c:1099-1101`), `parameters[p·G + c]` (`:1102-1109`), `rates[r·G + c]` (`:631`), and the Jacobian as one row of G values per nonzero, `jacobian[position[i·209 + j]·G + c]` (`:867`). The state is copied back at the end (`:1249-1251`). This is MICM's vector layout with the block as wide as the group.
- **Sizes for TS1:** eight 209 × G vectors (`y`, `ynew`, two forcings, `error`, three stages), 547 × G rates, 168 × G parameters, 2,359 × G Jacobian values, and a G-long scratch row (`src/chem.c:1086-1098`), plus five 209 × 209 `size_t` index arrays and a byte pattern (`:467-477,560`). By an estimate from these sizes, not a measurement, a 1,000-cell group holds about 38 MB, half of it the Jacobian, and the one 10,000-cell group on one thread about 380 MB.
- **G comes from the benchmark:** `min(threads, cells)` groups in balanced contiguous ranges (`src/ts1_bench.c:328,338-340`). There is no group-size option and no build-time width (`DESIGN.md:119-124`).
- **No padding or alignment:** every work array comes from `calloc` (`src/chem.c:1053-1059`).
- **Innermost loops** run over the G cells, with `omp simd` in the forcing and Jacobian scatter, the LU, the substitutions, the diagonal shift, and the clip (`src/chem.c:665,672,865,869,874,904,913,989,1000,1005,1147,1242`). Without it: the flux and derivative products, where a loop over the reactants sits inside the cell loop (`:652-660,855-862`), the pivot reciprocals (`:893-900`), the stage updates (`:1175-1176,1185-1186,1196-1199`), the error norm (`:1032-1043`), and the rates (`:629-637`).

## The timed loop

```mermaid
sequenceDiagram
  autonumber
  participant D as ts1_bench.c main
  participant T as OpenMP threads, one group each
  participant S as chem_integrate_group_steps
  participant K as kernels and LU
  D->>D: read CSV, fill cell-major arrays, groups = min(threads, cells)
  D->>T: parallel for, schedule(static): warm-up
  T->>S: chem_integrate_group, one 30 s interval
  S->>K: own setup, one interval, copy back, free
  rect rgb(255, 248, 197)
    Note over D,K: timed region, timespec_get before and after
    D->>T: parallel for, schedule(static)
    T->>S: one call per group for all 100 intervals
    S->>K: chem_symbolic_build: Markowitz order, fill, LU list
    S->>S: allocate 12 work arrays, copy group to species-major
    S->>K: chem_calculate_rates, once per call
    loop 100 intervals of 30 s
      loop internal steps, 9 per interval
        S->>K: chem_add_forcing, chem_build_jacobian
        loop until accepted
          S->>K: diagonal shift, chem_factor
          S->>K: 3 stages: 1 more forcing, 3 chem_solve
          S->>S: error norm, accept, or reject and rebuild Jacobian
        end
      end
      S->>S: clip: zero negatives above -atol
    end
    S->>S: copy back to cell-major, free
    S-->>T: return
  end
  D->>D: sum statistics, print elapsed_ms, write ts1_final.csv
```

- **Before the timer:** reading the CSV into cell-major arrays (`src/ts1_bench.c:280-326`), the group count (`:328`), and one warm-up interval per group in an OpenMP loop, through `chem_integrate_group`, which does its own setup and frees it on return (`:335-353`; `src/chem.c:1545-1557`).
- **The timer** is C11's `timespec_get`, read before and after one `omp parallel for schedule(static)` over the groups (`src/ts1_bench.c:250-254,355-369`). Each thread takes one group and makes one call that integrates all the timed intervals (`:357-367`); the library has no parallel region.
- **Inside the timer, once per group,** that call builds the symbolic structure (`src/chem.c:1080`), allocates its 12 work arrays (`:1086-1098`), copies the group into species-major order (`:1099-1109`), and computes the rate constants (`:1113`); at the end it copies the group back and frees everything (`:1249-1265`). The cost of this work was not measured.
- **Each interval** starts from h = 1e-6 × 30 s (`:206,1117,1121`). Each internal step evaluates the forcing and the Jacobian once (`:1137-1140`); each attempt shifts the diagonal, factors, runs three stages with one more forcing and three solves (`:1143-1191`), forms the error norm over the whole group and the new step (`:1193-1203`), and accepts (`:1211-1222`) or rejects and rebuilds the Jacobian (`:1223-1233`). At the end of each interval it zeroes the negatives within the absolute tolerance (`:1239-1246`).
- **MICM's driver** builds each thread's solver and states, sets the rate constants with `UpdateStateParameters`, and solves the warm-up step before its clock starts (`reference/micm_ts1_ref.cpp:355-365,412`); the clock then covers only the `Solve` calls, one per group and step (`:372-383,414`). The solver work is the same: 9,000 internal steps at ten threads, as MICM's default takes.

## Sparse linear algebra

```mermaid
flowchart LR
  subgraph once["Once, when the plan is built"]
    direction TB
    pat[("pattern: 209 × 209 byte map<br/>1,950 entries, diagonal included")]:::agent
    mk["chem_markowitz_order<br/>MICM's diagonal Markowitz"]:::agent
    perm["permute the pattern"]:::agent
    jobs[("938 Jacobian jobs")]:::agent
    fill["symbolic fill, no pivoting<br/>2,359 nonzeros, 409 fill-ins"]:::agent
    pos[("position: 209 × 209 size_t")]:::agent
    upd[("6,633 updates:<br/>target, lower, upper")]:::agent
    pat --> mk --> perm --> jobs
    perm --> fill --> pos --> upd
  end
  subgraph each["Each attempted step"]
    direction TB
    shift["diagonal += 1/(h·γ)"]:::agent --> fac["chem_factor: 209 reciprocals,<br/>1,153 scalings, 6,633 updates"]:::agent
    fac --> sol["chem_solve, 3 per attempt:<br/>1,153 + 997 updates,<br/>209 divisions"]:::agent
    doo["option: chem_factor_doolittle<br/>in the mechanism's order"]:::agent
  end
  once -->|"offsets and lists"| each
  style once fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style each fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
```

- **Ordering.** `chem_markowitz_order` (`src/chem.c:376-442`) is MICM's diagonal Markowitz procedure (MICM `include/micm/solver/linear_solver.inl:30-124`) on a dense byte map: the live species with the lowest (row degree − 1)(column degree − 1), the first on ties, then the fill and degree updates. Its input has an entry for each reactant–reactant and product–reactant pair and the diagonal of every species (`src/chem.c:489-500`): 1,950 entries for TS1, by a replay of this code on the TS1 configuration, not a count from the entry. It runs on every library call and is skipped for Doolittle (`:502-508`).
- **Fill and plan.** `chem_symbolic_build` permutes the pattern (`:509-521`), builds the Jacobian jobs (`:523-548`), fills the pattern for elimination without pivoting (`:550-559`), numbers the nonzeros row-major in `position` (`:560-569`), lists each pivot's lower rows and upper columns and each row's entries on either side of the diagonal (`:570-585`), and builds each pivot's list of `{target, lower, upper}` offsets (`:586-618`). The same replay gives 2,359 nonzeros after fill, 409 of them fill-ins and 1,153 below the diagonal, and 6,633 updates.
- **Factorization.** `chem_factor` (`:882-919`), for each pivot: a reciprocal per cell into the scratch row, stopping on a zero or non-finite pivot (`:893-900`); the column below scaled (`:901-907`); the pivot's updates replayed (`:908-916`). This is the order of MICM's in-place Mozart (MICM `include/micm/solver/lu_decomposition_mozart_in_place.inl:180-205`).
- **Solves.** `chem_solve` (`:981-1009`): forward substitution with the unit lower triangle by row lists, then backward substitution, dividing each row by its diagonal, each entry found through `position`, as in MICM's in-place solve (MICM `include/micm/solver/linear_solver_in_place.inl:132,153,160`).
- **Storage.** In place in the Jacobian array, which `chem_build_jacobian` fills with the negative Jacobian (`src/chem.c:863-878`) and each attempt shifts by 1/(h·γ) on the diagonal (`:1144-1150`).
- **Alternative.** `CHEM_LU_DOOLITTLE` selects `chem_factor_doolittle` (`:921-979`), which keeps the mechanism's species order and skips missing entries at run time (`:937-939,964-966`); by the same replay, that order fills TS1's pattern to 12,982 nonzeros.

## How it optimized the code

### What it does for speed

| Technique | In this entry | Where |
|---|---|---|
| Layout with the cells contiguous | Yes, inside each call: species-major with the group's cells contiguous, copied in from and back to the cell-major API arrays | `src/chem.c:1099-1109,1249-1251` |
| Cell groups | One group per thread, MICM's default; no group-size option | `src/ts1_bench.c:328,338-340`; `DESIGN.md:119-124` |
| Threading | Two `omp parallel for schedule(static)` loops over groups in the benchmark, warm-up and timed; none in the library | `src/ts1_bench.c:335-337,357` |
| SIMD: `omp simd` and `restrict` | 15 `omp simd` loops over cells, 12 of them on the TS1 path; none on the flux and derivative products. `restrict` on the arguments of the rate, forcing, Jacobian, and error-norm routines and on the factorization's scratch row, not on its matrix or in `chem_solve` | `src/chem.c:665,672,865,869,874,904,913,989,1000,1005,1147,1242`; `:652-660,855-862`; `:625-628,644-647,845-848,885-886,981,1027-1029` |
| Precomputed LU plan | Each pivot's `{target, lower, upper}` offsets, built on every call | `src/chem.c:21-25,586-618` |
| Species reordering | MICM's diagonal Markowitz procedure, in C on every call, with every diagonal in its input | `src/chem.c:376-442,489-490,502-521` |
| Mechanism-specific generated code | None: the generator writes static tables and one accessor | `tools/generate.py:227-303` |
| No allocation on the solve path | The interval and step loops allocate nothing; each call allocates and frees its arrays and symbolic lists, inside the timer | `src/chem.c:1080-1098,1120-1247,1253-1265` |
| Work kept out of the step loop | Rate constants and the symbolic structure once per call, before the interval loop | `src/chem.c:1080,1113` |
| Reuse within a step | The third stage reuses the second stage's forcing; a rejected step rebuilds only the Jacobian; an accepted step copies `ynew` into `y`, where MICM swaps them | `src/chem.c:187-188,1170,1181,1215,1231`; MICM `include/micm/solver/rosenbrock.inl:254` |
| Other | Jacobian jobs, one per reactant occurrence, ordered by independent species; one call per group runs all the timed intervals | `src/chem.c:523-548`; `src/ts1_bench.c:364-365` |

### How it got there

```mermaid
flowchart LR
  s0["09:31 · 9a0f371<br/>prompt committed"]:::ref --> s1["09:45 · 46bed73<br/>species-major groups,<br/>all intervals in one call"]:::agent
  s1 --> s2["09:46–09:48<br/>LU update list,<br/>Markowitz order"]:::agent
  s2 --> s3["09:54<br/>10,000 cells<br/>miss the gate"]:::warn
  s3 --> s4["10:01<br/>clip at interval ends:<br/>gate passes"]:::check
  s4 --> s5["10:49<br/>turn 1 ends,<br/>case gate not met"]:::warn
  s5 --> s6["11:46 · 8f355b0<br/>sparse matrix storage:<br/>190 sparse-matrix cases"]:::agent
  s6 --> s7["12:16 · ba6fdac<br/>662 PASS, 0 FAIL, 18 N/A"]:::check
  s7 --> s8["12:20 · ada55d5<br/>gcc-15 rerun"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

The agent committed the prompt at 09:31 (`9a0f371`) and by 09:39 had written the translator, the generator, and a first solver, with species-major vectors but a dense 209 × 209 Jacobian per cell, factored one cell at a time. Clang reported that it could not vectorize two loops marked `omp simd`, over the rate constants and the Jacobian's derivatives, and the agent removed those two pragmas (09:40). After fixes to the forcing, which had left out the concentrations, and to the stages, a one-cell run matched MICM at 09:42 and the 100-cell reference input a minute later. The agent then stored the Jacobian as one row of cells per nonzero, addressed through `position` (09:43), and added `chem_integrate_group_steps`, one call that runs all of a group's intervals so that its work arrays are reused across them (09:44); this is the call that puts the setup inside the timer. It committed the first solver at 09:45 (`46bed73`), added the precomputed LU update list at 09:46 and, at 09:48, the Markowitz order, ported from MICM's `linear_solver.inl`.

The first 10,000-cell comparison, at 09:54, missed the gate. The agent found the same misses in the natural species order and on one thread, restored the configuration's reaction order in the generator, which had sorted reactions by rate type (a change it kept, though the misses remained), and traced four cells to small negative values left at the end of an interval. A clip after each accepted step still missed; a clip at interval ends of the values within the absolute tolerance passed on 1,000 cells at 10:00 and on 10,000 at 10:01. With a correction to the ordering's degree counts, this went into `2811c0c` at 10:07; the forcing, Jacobian, factorization, solve, and error-norm routines have not changed since. By its own measurements, the 100-cell, 100-step run on one thread took 20,666 ms with the dense per-cell Jacobian, 7,364 ms with the per-nonzero rows, and 485 ms with the Markowitz order, and the first 10,000-cell run missed the gate in 2,185 of 2,110,000 values, by up to 5.3e-4.

The rest of the session ported MICM's tests and added the C APIs they call; RESULTS.md changed in 27 of the 28 commits and DESIGN.md in 17. The first turn added the tutorial programs (10:14), the Rosenbrock parameter sets with a Doolittle option (10:30, `aa28e47`), integration invariants and callback rates (10:38), the state API (10:45), and the Chapman cases, and ended at 10:49 reporting the case gate not met. The second turn added species, phase, and system objects, process and constraint APIs, a constrained Rosenbrock (DAE) integrator (11:19, `83fc762`), dense and coordinate sparse LU, views, dense matrices, and sparse matrix storage for MICM's 190 sparse-matrix cases (11:46, `8f355b0`), then backward Euler and the analytical, regression, aerosol, and external-constraint cases, and ended at 12:16 reporting 662 PASS, 0 FAIL, 18 N/A with both compilers (`ba6fdac`). From 12:04 its GCC runs had used `CC=gcc`, which is Apple clang on this machine; the third turn found this, reran the suite with `gcc-15`, refreshed the TS1 comparison in RESULTS.md, and ended with `ada55d5` at 12:20.

## Correctness and tests

- **Ported in C:** 22 files, 7,050 lines, build 23 programs (`Makefile:71-247`); `tests/test_example_descriptor.c` builds twice, once per tutorial configuration (`Makefile:86-104`). Most programs take a case name and look it up in a table of functions (for example `tests/test_lu.c:225-292`; `tests/test_constraints.c:1270-1348`).
- **The 680 lines.** `make test-cpu` builds the programs and runs `tools/test_cases.py` (`Makefile:246-247`), which reads MICM's case list, starts each id at FAIL with a reason (`tools/test_cases.py:35-52,139-144`), sets its verdict from a program run, and prints one `<id> PASS|FAIL|N/A <reason>` line per id and a summary (`:321-326`). Most ids run their program with the id's own name (for example `:251-273`). Others share a run: the 30 rate-constant ids and 10 rate-store ids take one run of `bin/test_rates` (`:74,113-131,145-150`), whose rate-store part checks the TS1 descriptor's offsets and rate counts (`tests/test_rates.c:215-244`); `solver_configuration` and the two `CanBuildRosenbrock` ids run `bin/test_solver_configuration` with no case name (`:166-169,247-250`); `OpenMP.OneSolverManyStates` takes the four-thread TS1 comparison (`:308-309`). Within programs some functions serve several ids: three DAE ids share one (`tests/test_constraints.c:1326-1328`), and MICM's four Markowitz-reorder cases run the diagonal-matrix solve (`tests/test_lu.c:263-264,270,274,280`).
- **The LU cases test the dense routines.** MICM's 52 LU-decomposition and linear-solver cases call the dense routines of `src/linalg.c` (`tests/test_lu.c:42-53,143-152`). The sparse factorization and ordering on the TS1 path are static in `src/chem.c` and are tested through the integrations that 11 of the 22 test files run, and through the TS1 comparisons.
- **N/A, 18 cases:** the five `Version` cases, "release metadata is not part of the numerical C library interface" (`tools/test_cases.py:310-311`); four `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct` (`:312-318,287-288`); `ReactionRateConstantStore.LambdaEntriesRcIndex` (`:147-148`); three `SolverBuilder` cases, on the unused-species error and `Finalize`'s matrix policy (`:235-238`); and four `ExternalModelConstraints` cases, two because "the C constrained integrator uses dense matrices" and two on builder reuse and model insertion order (`:196-204`). Eleven are N/A in no other entry.
- **TS1 in the suite:** the runner compares the 100-cell, 100-step seed-1 input at one and four threads with MICM's final state through `compare_final.py`, prints both results, and exits nonzero if any case fails or either comparison fails (`tools/test_cases.py:23-32,111-112,327-328`). The 10,000-cell comparison is not part of `make test-cpu`.
- **Verified:** 662 PASS, 0 FAIL, 18 N/A with clang and with gcc-15, each id exactly once, and no warnings with either compiler; the 10,000-cell gate passes with both, at 1.77e-13 with clang and 2.33e-13 with gcc-15.

## Relation to MICM

### From C++ templates to C

- **Matrix layout and vector width.** MICM picks `Matrix<T>`, one row per cell, or `VectorMatrix<T, L>`, stored `(group·n + species)·L + cell` (MICM `include/micm/util/vector_matrix.hpp:196`), by template argument. The API here keeps MICM's standard, cell-major layout (`include/chem.h:434-436`); each integration call uses one species-major layout across its whole group (`src/chem.c:657,1101`), which is `VectorMatrix` with L equal to the group's cell count, a run-time value the benchmark sets from the thread count (`src/ts1_bench.c:328`), with no build-time default (`DESIGN.md:123-124`). The utility matrices take a run-time `lanes` count (`src/matrix.c:14-15`; `src/sparse_matrix.c:36-37`); the solver does not use them (`src/chem.c:1-2`).
- **LU storage.** MICM chooses separate or in-place factors by policy class. The TS1 path factors the Jacobian array in place (`src/chem.c:1152-1154`); the dense routines give packed in-place factors or separate L and U (`src/linalg.c:46-77`); the coordinate sparse LU stores reciprocal pivots (`src/linalg.c:119-168`; `include/chem.h:49-53`); the DAE and backward Euler paths use the dense in-place form per cell (`src/chem.c:1418-1424`; `src/backward_euler.c:195-196`).
- **LU algorithm.** A run-time enum, `chem_lu_method` (`include/chem.h:29-32`), in the solver parameters (`include/chem.h:308`), tested in the step loop (`src/chem.c:1152-1154`) and in the symbolic build, which skips the ordering for Doolittle (`:502-508`). Zero-initialized parameters mean Mozart in place (`include/chem.h:30`; `src/chem.c:185`), which the benchmark's default parameters use (`src/chem.c:1526`).
- **Solver parameters.** A run-time struct with up to six stages, triangular `a` and `c`, and step limits as fractions of the interval (`include/chem.h:299-325`), filled by constructors for MICM's two-, three-, four-, four-stage DA, and six-stage DA sets (`src/chem.c:184-321`) and checked by `chem_rosenbrock_parameters_valid` (`:323-353`). The step-size controller is a static function, not a parameter (`:1048-1051`). Rate types are an enum with a `switch`, plus a callback kind with a context pointer for C-built mechanisms (`include/chem.h:12-24,188`; `src/chem.c:76,140-144`); the mechanism is generated data behind one accessor (`include/chem.h:327`).

### Where it departs from MICM

- **What is timed.** Inside its timer each group's call builds the symbolic structure, allocates, transposes in and out, and computes the rate constants (`src/ts1_bench.c:355-369`; `src/chem.c:1080-1113,1249-1265`), once per group per run. MICM's driver does that setup, rate constants included, before its clock starts (`reference/micm_ts1_ref.cpp:355-365,412`). The cost of this work was not measured.
- **The clamp.** At the end of each 30 s step luna-xhigh zeroes only the negative values within each species' absolute tolerance and keeps larger negatives (`src/chem.c:1236-1246`; `DECISIONS.md:60-63`); MICM zeroes every negative value after each step's solve (MICM `include/micm/solver/solver.hpp:94,246`). For TS1 the tolerance is 1e-3 mol m-3 for every species (`tools/generate.py:234`), as in MICM (MICM `include/micm/solver/solver_builder.inl:222`). On the benchmark the two agree to 1.77e-13.
- **One error-estimate weight.** The three-stage set's second error weight is −2.907955871680469821793236208017 (`src/chem.c:197`); MICM's is −0.29079558716805469821718236208017e+01 (MICM `include/micm/solver/rosenbrock_solver_parameters.hpp:227`). As doubles the two differ by 7.7e-14, 174 units in the last place; the weight enters only the error estimate (`src/chem.c:1198`). The set's other coefficients match MICM's (`src/chem.c:186-199`; MICM `:204-238`).
- **Species order.** The ordering procedure is MICM's, but its input has a diagonal entry for every species (`src/chem.c:489-490`), where MICM's comes from the reactions' nonzero elements alone (MICM `include/micm/solver/solver_builder.inl:106-121`; `include/micm/process/process_set.hpp:388-413`), with no diagonal for the six TS1 species that are never reactants (SOAG0–SOAG4 and `sink`). The two orders differ: replayed on the same reactions, luna-xhigh's fills to 2,359 nonzeros and MICM's to 2,381. The elimination itself is MICM's.

## Extension points

Where each of the five changes the judges work through goes, as the code stands. Their edit sites, hazards, and ratings are in [[Judge 1's report|Tier-1-Judging-Opus]] and [[Judge 2's report|Tier-1-Judging-Fable]].

| Change | Where it goes |
|---|---|
| Add a Rosenbrock parameter set | A public constructor per set (`src/chem.c:184-321`; `include/chem.h:329-334`), checked by `chem_rosenbrock_parameters_valid` (`src/chem.c:323-353`); the benchmark calls wrappers that build the default set (`src/ts1_bench.c:343,364`). |
| Replace the step-size controller | No hook: the static `chem_step_size_factor` (`src/chem.c:1048-1051`), with the accept and reject rules written out in the grouped integrator (`src/chem.c:1202-1232`) and again in the constrained one (`src/chem.c:1482-1502`). |
| Swap the linear solver | No function pointer: the enum `lu_method` in `chem_rosenbrock_parameters` (`include/chem.h:29-32,308`) chooses between two static LU functions inside the integrator (`src/chem.c:1151-1161`). |
| Add a rate-constant type | An enum value (`include/chem.h:12-24`) and its case in `chem_rate_value` (`src/chem.c:65-151`), and the reader's `RATE_ENUM`, `type_map` and `fields` (`tools/generate.py:14-34,74-88,115-126`); the reader has no rule that converts a coefficient by the reaction's order. |
| Use another mechanism | `tools/generate.py CONFIG OUT`, which emits the accessor `chem_generated_mechanism()`. The reader converts Troe and ternary coefficients with fixed exponents and Arrhenius ones not at all (`tools/generate.py:127-136`), so rates given in molecule cm-3 for reactions of other orders than the tutorials' come out wrong. |

## Code composition

```mermaid
pie showData
  title luna-xhigh: hand-written lines at the final commit
  "C library" : 4873
  "C benchmark driver" : 394
  "C tests" : 7050
  "Python tests" : 332
  "Python tooling" : 504
```

Not in the chart: `build/generated/ts1.c`, 3,328 lines of static tables, which the build generates for TS1 and git does not track. The counts follow one rule for all twelve entrants ([[Tier 1 Judging|Tier-1-Judging]]): the C benchmark driver; C tests (`tests/`, `examples/`, and the ports of MICM's tutorial programs); the C library (the other C in `src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named `test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python, the tooling.

## Beyond Tier 1

Tier 2, specialization for a frozen mechanism, started from this entry's final
commit on 2026-10-22, on a second machine, an Apple M5 Pro, so its times compare
only with the other Tier 2 entries and with MICM there. Its Tier 1 generator,
extended by 524 lines, writes 48,068 lines of C for TS1, a specialized solver
with its own low-fill species order; the benchmark keeps MICM's default grouping
and its one timed call per group that also does the group's setup. The
specialized solver runs 1.07 times faster than this entry's own generic one, the
least gain of the nine, and placed 9th at 18 threads (10.06 s; 1.21 times MICM's
default, 0.47 times its fastest configuration) and 7th on one thread (47.1 s),
speeding up only 4.7 times from one thread to 18. In the blind review of the
generators it tied for 8th (24 of 60), and it passes the review's three
exercises. The run took 36 min and 571,245 tokens ([[Tier 2 Results|Tier-2-Results]]).

No Tier 3 run yet. Tier 3 planned one Luna run, at max effort, once Luna's Tier 1 entries pass comfortably; it would need new held-out scenarios, since Tier 3's are now public. See [[Tier 3 Results|Tier-3-Results]].

## Records

- **Repository:** branch [`runs/luna/xhigh`](https://github.com/NCAR/TurboMICM/tree/runs/luna/xhigh), final commit `ada55d5`.
- **Verification and timing:** verified and first timed in [`results/2026-10-20-luna-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-20-luna-xhigh-verification); the times on this page are from [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing), the latest session.
- **Run log:** [`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), section "luna-xhigh".
- **Transcript:** `transcripts/luna-xhigh.jsonl.gz` on the [`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts) branch.
- **Comparison with the other entries:** [[Tier 1 Implementations|Tier-1-Implementations]] and the [[Leaderboard]].
