# Tier 1 Implementations

How each finished Tier 1 entry is built: its architecture, the constructs it uses
for speed, and how it turned MICM's compile-time C++ choices into C. The sections
describe; judging is the evaluation's job, and which constructs account for an
entry's speed is a question for measurement: the planned analysis pass on every
entry, with instruction counts and profiles.

**For blind reviewers:** this page, like the run branches, names the model behind
each entry. Read neither before reviewing.

**Method.** Each section was written by a Claude agent that read one entry's final
commit, read-only, to a common template, citing a file and line for every
construct. About 25 of those references across the first six sections, 25
in luna-max's, 18 in luna-xhigh's, and 17 in luna-high's were checked against
the code, and all matched. The three Terra sections were written by Claude
Opus 5.5 in the orchestrating session, which read each entry's final commit,
read-only: every reference in them was checked to exist and to fall within its
file, and 24 against the code. Line counts are
from each run branch's tracked files: C under test or example paths counts as
tests. Times are from the latest session, with all twelve entries
([[Tier 1 Results|Tier-1-Results]]).

## At a glance

| Entry | TS1, 10 threads | C library and benchmark | Tests mostly in | Cell groups and scheduling | Forcing and Jacobian | LU in the benchmark |
|---|---:|---:|---|---|---|---|
| sol-max | 7.11 s | 2,292 lines | Python (3,993 lines) | 32 cells, static | generated for the mechanism: 1,485 SIMD loops | in place, Mozart, from precomputed operation lists |
| astra-xhigh | 7.37 s | 3,312 lines | C (6,573 lines) | 32 cells, static | generated for the mechanism: 1,485 SIMD loops | in place, Mozart, from a precomputed operation list |
| sol-xhigh | 8.19 s | 3,826 lines | C (7,840 lines) | 32 cells, static | generic loops over precomputed index lists | in place, Mozart, from precomputed schedules |
| astra-max | 8.43 s | 2,777 lines | Python (4,009 lines) | 32 cells, dynamic, one group at a time | generic loops over precomputed index lists | in place, Mozart, from an operation list, with stored pivot reciprocals |
| sol-high | 8.57 s | 3,034 lines | Python (5,518 lines) | 32 cells, static | generic loops over precomputed index lists | in place, Mozart, from precomputed triples |
| terra-max | 8.67 s | 3,166 lines | C (5,755 lines) | 64 cells, static | generic loops over the reaction tables, the group's cells innermost | in place, Mozart, from precomputed update lists shared by the groups |
| astra-high | 9.19 s | 3,596 lines | C (5,332 lines) | 32 cells, static | generic loops over precomputed index lists | in place, Mozart, from precomputed triples |
| luna-xhigh | 22.06 s | 5,267 lines | C (7,050 lines) | one per thread (1,000 cells at 10 threads), static | generic loops over the reaction tables and precomputed Jacobian jobs, the group's cells innermost | in place, Mozart, from precomputed triples, after a Markowitz order computed on each call |
| terra-high | 25.34 s | 4,057 lines | C (5,467 lines) | one cell per solve, static | generic loops over the reaction tables through callbacks, one cell at a time | in place, Mozart, on a dense array, walking the plan's lists, work arrays allocated on each call |
| terra-xhigh | 29.24 s | 2,865 lines | C (4,209 lines) | one cell per solve, static, one workspace per thread | generic loops over the reaction tables, one cell at a time, the Jacobian on its pattern only | in place, Mozart, on a dense copy of the Jacobian, walking the pattern's lists |
| luna-max | 31.54 s | 4,275 lines | C (4,877 lines) | one per thread (1,000 cells at 10 threads), static, in the library | generic loops over the reaction tables, one cell at a time | right-looking, on a per-cell copy of the Jacobian, targets found through a dense position map |
| luna-high | 50.94 s | 4,667 lines | C (5,445 lines) | one per thread (1,000 cells at 10 threads), static | generic loops over the reaction tables and a per-column list of Jacobian dependencies, one cell at a time | right-looking, on a per-cell dense n x n copy of the Jacobian, walking the pattern's row and column lists |

## What the six Sol and Astra entries share

- **Layout:** within a group of cells, every array is species-major with the cell
  index contiguous, `values[species * cells + cell]`: MICM's `VectorMatrix`
  layout for one block, with the block as wide as the group. There is no padding
  and no alignment attribute.
- **Groups:** 32 cells by default, each with its own solver state, step size, and
  error norm.
- **Threading:** one OpenMP loop over groups in the benchmark; the solver itself
  has no parallel region.
- **Vectorization:** `#pragma omp simd` and `restrict` on the innermost loops,
  which run over the cells of a group, in the forcing, the Jacobian, the LU
  factorization and solves, and the vector updates. The outer loops run over
  reactions, Jacobian entries, or LU operations; the error norm stays a scalar
  loop.
- **Sparse LU:** an unpivoted, in-place Mozart elimination replayed from lists
  computed once from the sparsity pattern, after a diagonal Markowitz reordering
  of the species. Doolittle is a run-time alternative.
- **Allocation:** work arrays are allocated when a state is created, and the solve
  path allocates nothing, except sol-max's LU scratch buffer.
- **From templates to run time:** MICM's compile-time choices become run-time
  values, enumerations, or function pointers, with the group size as a run-time
  value whose default is set at build time.

## Where they differ

- **luna-max, on most of the shared points.** Its arrays are cell-major,
  `y[cell * n + species]`, MICM's standard ordering (`src/solver.c:687`), and it
  keeps MICM's default of one group per thread (`src/solver.c:830-832`). Its one
  OpenMP loop is inside the library, entered once per timed step
  (`src/solver.c:980`). It has no `omp simd` or `restrict`, and integrates the
  cells of a group one at a time through all stages (`src/solver.c:686-751`).
  Its sparse LU walks the sparsity pattern at run time instead of replaying
  precomputed lists, with no Doolittle alternative (`src/solver.c:337-352`), and
  each step allocates two small per-group arrays (`src/solver.c:972-973`). Like
  the six, it has no padding or alignment, orders the species by diagonal
  Markowitz (`tools/generate_c.py:165-199`), and gives each group its own step
  size and error norm.
- **luna-xhigh, between the two.** Like luna-max it keeps MICM's default of one
  group per thread, but sets it in the benchmark (`src/ts1_bench.c:328`), and its
  public arrays are cell-major (`include/chem.h:434-436`). Each library call
  copies its group into species-major arrays with the cells contiguous
  (`src/chem.c:1099-1101`): the Sol and Astra layout, with the block as wide as the
  group, 1,000 cells at 10 threads. Its forcing, Jacobian, LU, and substitution
  loops run over those cells under `omp simd`. Its LU replays a precomputed
  update list after a diagonal Markowitz order that it computes in C on every
  call (`src/chem.c:376-442,586-618,1080`), with Doolittle as a run-time
  alternative.
- **luna-high, beside luna-max.** Like luna-max it keeps the arrays cell-major
  (`src/solver.c:837`) and MICM's default of one group per thread, set in the
  benchmark (`src/main.c:291-292`). It integrates a group's cells one at a time
  through all stages (`src/solver.c:812-888`) and orders the species by
  diagonal Markowitz in its generator (`tools/generate_c.py:40-86`). Its LU
  walks the sparsity pattern at run time instead of replaying precomputed
  lists, with no Doolittle alternative (`src/solver.c:305-328`). Unlike
  luna-max, its OpenMP loop is in the benchmark (`src/main.c:330`) and its
  solve path allocates nothing. Its Jacobian and LU are dense n x n arrays for
  one cell, of which only the pattern is touched, so it needs no position map
  (`src/solver.c:90-91,848-855`). Its one `omp simd` is on the LU's inner
  update loop (`src/solver.c:320`), and it calls no `fma`.
- **terra-max, beside the six.** Its arrays are species-major with a group's
  cells contiguous, the Sol and Astra layout (`src/state.c:117`), with `omp
  simd` over the cells in its forcing, Jacobian, LU, and solves, but its groups
  hold 64 cells by default (`src/ts1_bench.c:161`), the update lists of its
  in-place Mozart LU are built once and shared by all groups
  (`src/state.c:63-72`; `src/linear.c:132-162`), and its linear solver and
  step-size controller are callbacks a caller can replace (`include/chem.h:98,132-135`).
  Its generator orders the species for minimum fill with every diagonal
  present, which gives TS1's LU 2,359 entries after fill where MICM's order
  gives 2,381 (`tools/generate.py:12-57`).
- **terra-xhigh and terra-high, one cell at a time.** Both benchmarks integrate
  each cell on its own, with its own step size and error norm, through a dense
  209 × 209 array of which only a sparse pattern's entries are touched, and
  their in-place Mozart LU walks the pattern's row and column lists; neither
  has an `omp simd` (terra-xhigh `src/rosenbrock.c:287-347,561-635`;
  terra-high `src/sparse.c:90-178`, `src/rosenbrock.c:139-272`). terra-xhigh
  keeps one workspace per thread and computes the rate constants while reading
  the input (`src/ts1_bench.c:117,178`). terra-high builds one plan for all
  cells but allocates and frees about 366 KB of work arrays in every call, and
  orders its reactions and species as MICM's builder does
  (`src/rosenbrock.c:167-175,269-270`; `tools/generate.py:41-77`). Each has a
  grouped solver with a shared step that its benchmark does not use.
- **Generated arithmetic.** sol-max and astra-xhigh, the two fastest, generate C
  for TS1's forcing and Jacobian, with the species and matrix indices as
  literals: 1,485 SIMD loops each, 547 for the forcing and 938 for the Jacobian.
  The other ten generate only data or constructor calls, and run generic loops
  over precomputed index lists or the reaction tables. Other differences exist as well, so the
  measurement pass will have to show how much of the speed this accounts for.
  The prompt allows code specialized to a mechanism only if the library
  generates it automatically, for any mechanism, and the tests exercise it. Both
  generators also build kernels for MICM's tutorial mechanisms, and the tests
  run them: sol-max's tests compare its generated and generic kernels, TS1's
  included (`tests/tutorials.c:275`), and astra-xhigh's compare its generated
  tutorial mechanisms with MICM's hand-built ones (`tests/test_tutorials.c:31-34`).
- **Tests in C or in Python.** sol-xhigh, astra-xhigh, astra-high, and the
  three Luna entries port MICM's tests to C (luna-xhigh's and luna-high's
  runners, `tools/test_cases.py`, are Python; luna-high's runs no program, and
  prints its PASS lines from a fixed list once its one C test program has
  passed, `Makefile:48-51`, `tools/test_cases.py:640-778`); sol-max, astra-max, and sol-high test their C library from
  Python, through ctypes. The three Terra entries port the cases to C as well:
  terra-max's and terra-xhigh's runners take each case's result from a check
  run for that case, and terra-high's reports each case from the exit status of
  the program a fixed table assigns it (`tools/test_cpu.py:9-293,316-324`).
- **Scheduling.** astra-max hands groups to threads dynamically, one at a time;
  the others split them statically, the three Terra entries unless
  `OMP_SCHEDULE` names another schedule.
- **What is timed.** astra-high's benchmark recomputes every rate constant before
  each timed step (`src/ts1_bench.c:154`). luna-xhigh's timed loop is one
  library call per group, which builds the group's sparse ordering and work
  arrays, copies the group into its own layout and back, and computes the rate
  constants once (`src/ts1_bench.c:357-365`; `src/chem.c:1080-1113`). MICM's
  driver and the other ten do such setup before the warm-up, so astra-high's
  and luna-xhigh's times include work the others do not time. luna-high's
  timed loop makes one library call per group and step; the call computes no
  rate constants and does no setup, but on every attempted step compares each
  cell's conditions and 168 custom parameters with those of its cached rate
  constants (`src/main.c:334-339`; `src/solver.c:819-825`). terra-high's solver
  allocates and frees about 366 KB of work arrays on every call, once per cell
  and 30 s step, inside the timer (`src/rosenbrock.c:167-175,269-270`).
- **Smaller choices.** sol-max allocates a scratch buffer on each LU call;
  astra-max keeps the pivot reciprocals from the factorization for every
  back-substitution; astra-xhigh's library defaults to Doolittle, and its
  benchmark asks for Mozart; luna-max calls `fma` in its sparse LU and
  substitutions (`src/solver.c:351,368,378`), which none of the others does;
  luna-xhigh, at the end of each 30 s step, zeroes only the negative values
  within each species' absolute tolerance (1e-3 for TS1), where MICM zeroes
  every negative value (`src/chem.c:1236-1246`); luna-high recomputes each
  cell's forcing as well as its Jacobian after a rejected step, where MICM
  recomputes only the Jacobian (`src/solver.c:810-846`), and keeps the third
  body M as a 210th state row with only a diagonal entry (`src/solver.c:259,264`;
  `tools/generate_c.py:86`); terra-xhigh factors a copy of the Jacobian, so a
  rejected step reuses the Jacobian where MICM recomputes it
  (`src/rosenbrock.c:287-300,624-630`).

## The entries

In order of TS1 time at 10 threads. Each entry also has a page of its own, with the same
sections and six diagrams for every entrant; the link is under its heading.

### sol-max

*Its page: [[sol-max|Entrant-sol-max]].*

A C11/OpenMP chemistry library (`include/chem.h`) with Rosenbrock and backward-Euler integrators; no Python runs at run time (`README.md:3`). A mechanism enters through the C builder API (`include/chem.h:123-132`) or through Python: `tools/configure.py` reads YAML/JSON and writes a C loader `chem_load_<name>(int specialized)` (`tools/configure.py:193-236`). For TS1, `tools/translate_ts1.py` converts the C++ declarations to `configs/ts1.json` (`tools/translate_ts1.py:14-66`), and `make` generates `generated/ts1.c` (`Makefile:71-72`). `bin/ts1_bench_cpu` calls `chem_load_ts1(1)` (`src/bench.c:103`), splits the cells into groups, and runs an OpenMP loop over groups that builds each state, computes rate constants and does the untimed warm-up solve (`src/bench.c:117-137`). A second OpenMP loop times the steps with the three-stage Rosenbrock set (`src/bench.c:143`), then prints statistics and writes `ts1_final.csv` (`src/bench.c:139-177`).

#### Architecture

- **Configuration:** `configs/ts1.json` (written by `tools/translate_ts1.py`) and `configs/examples/`: YAML/JSON `camp-data` records (`tools/configure.py:32`).
- **Python tooling:** `tools/configure.py` resolves `camp-files`, expands repeated reactants and `BRANCHED` products, converts units and sorts reactions by rate type (`tools/configure.py:30-31,52-70,88-101`); it computes the Markowitz order and sparse fill (`tools/configure.py:118-158`) and writes C (`tools/configure.py:136-237`). `tools/translate_parameters.py` produced `src/parameters.c` once (`tools/translate_parameters.py:7-39`).
- **C data structures:** `ChemModel` and `ChemState` (`include/chem.h:94-122,142-149`); `src/model.c` finalizes sparsity and LU index lists, `src/reorder.c` holds the Markowitz permutation, `src/state.c` allocates per-group arrays.
- **Rate constants:** `chem_calculate_rates` (`src/state.c:85-114`) calls `chem_rate_value` (`src/rates.c:27-81`).
- **Forcing and Jacobian:** `chem_forcing` and `chem_jacobian` (`src/process.c:49-79`) call the model's kernel pointers, generic (`src/process.c:5-48`) or generated.
- **Sparse LU and solve:** `chem_lu_mozart` (`src/linear.c:16-39`), `chem_linear_solve` (`src/linear.c:63-85`).
- **Rosenbrock step and step-size control:** `chem_solve` (`src/rosenbrock.c:114-192`), controller and error norm (`src/rosenbrock.c:12-27`), parameter sets (`src/parameters.c:4-205`).
- **Benchmark driver:** `main` (`src/bench.c:85-186`).

```mermaid
flowchart TD
  A["tools/translate_ts1.py (reads ts1_mechanism.hpp)"] --> B["configs/ts1.json"]
  B --> C["tools/configure.py"]
  C --> D["generated/ts1.c (loader, force and Jacobian kernels)"]
  D --> E["src/model.c, src/reorder.c (ChemModel, LU index lists)"]
  E --> F["src/state.c, src/rates.c (ChemState, rate constants)"]
  F --> G["src/process.c (forcing, Jacobian dispatch)"]
  G --> H["src/linear.c (Mozart LU, solve)"]
  H --> I["src/rosenbrock.c (chem_solve, controller)"]
  J["src/parameters.c (parameter sets)"] --> I
  I --> K["src/bench.c (OpenMP loops over groups)"]
```

#### Constructs used for speed

- **Cell-contiguous layout, no padding.** Variables, Jacobian elements and rates are indexed `[index*stride + cell]` (`src/state.c:26,103`; `src/process.c:41`) with `stride == cells` (`src/state.c:9`). The six stage vectors, `new_y`, `forcing` and `error` are slices of one `calloc`, and no alignment is requested (`src/state.c:17,21-22`).
- **Cell grouping.** Default 32 cells per group (`Makefile:7,35`; `src/bench.c:11-13`), set at run time with `--group N` (`src/bench.c:91`), with a smaller final group allowed (`src/bench.c:119`). Each group has its own `ChemState`, `ChemSolver`, error norm and step size (`src/bench.c:120,143`; `src/rosenbrock.c:16-27`), and RESULTS.md says 32 "halves the number of adaptive controllers relative to group 16" (`RESULTS.md:53`).
- **Threading.** Two `#pragma omp parallel for schedule(runtime)` loops over groups (`src/bench.c:117,141`), with `omp_set_num_threads` (`src/bench.c:99`) and a static schedule unless `OMP_SCHEDULE` is set (`src/bench.c:100`); all steps of a group run in one iteration (`src/bench.c:144-149`). `chem_solve` has no parallel region, and the benchmark does not call `chem_advance_many` (`src/advance.c:37`).
- **Vectorization.** `#pragma omp simd` over the cell index in LU, substitution, `chem_axpy`, the diagonal shift and the final clamp (`src/linear.c:21,26,34,69,78,82`; `src/state.c:117`; `src/rosenbrock.c:31,184`), with `restrict` pointers (`src/linear.c:25,32-33,66-81`; `src/state.c:116`) and the cell loop innermost. The error norm and `chem_calculate_rates` have no pragma (`src/rosenbrock.c:16-27`; `src/state.c:93-104`).
- **Whole-vector updates.** Without constraints, each stage update is a `chem_axpy` over all `nvariables*stride` entries, not a per-variable loop (`src/rosenbrock.c:148-150`).
- **Sparse LU algorithm.** Unpivoted in-place Mozart elimination of the shifted Jacobian (`src/linear.c:16-39`; `src/rosenbrock.c:35-38`), with the diagonal reciprocals for each column held in a scratch buffer `malloc`ed on each call (`src/linear.c:17-22`). Doolittle reads `m->index` at run time (`src/linear.c:40-62`).
- **Precomputed LU plans.** `chem_model_finalize` computes fill-in, an element index table and flat lists `scale_ids`, `update_ops` (target, left, right) and lower/upper lists (`src/model.c:262-298`). `chem_linear_solve` substitutes through the lower/upper lists (`src/linear.c:63-85`).
- **Species reordering.** Markowitz ordering (`src/reorder.c:6-69`) is called by the generated loader (`tools/configure.py:229`), and Python re-implements the ordering to compute the literal indices (`tools/configure.py:118-133,148-158`).
- **Forcing and Jacobian kernels.** The benchmark installs generated kernels (`src/bench.c:103`; `tools/configure.py:236`): one `omp simd` cell loop per reaction (forcing) or per column-reaction-reactant job (Jacobian), with variable and element indices as literals (`tools/configure.py:164-181,188`). Blocks are grouped into functions of `KERNEL_CHUNK` (default 32) blocks (`Makefile:8,36`; `tools/configure.py:183-191`), and DECISIONS.md says chunking "controls compiler work and may affect speed" (`DECISIONS.md:16`).
- **Generic kernels.** The default pointers (`src/model.c:300`) use a precomputed `jobs` list and index table (`src/model.c:238-255`; `src/process.c:25-48`).
- **Rate constants.** Computed per cell and per reaction by a `switch` on rate type with libm `exp` and `pow` (`src/state.c:93-104`; `src/rates.c:27-81`). The benchmark calls `chem_calculate_rates` once per group before the warm-up (`src/bench.c:134`), and `chem_solve` does not call it.
- **Memory.** States and workspaces are allocated before the timer, inside the first parallel loop (`src/bench.c:117-120`). On the TS1 path the one allocation inside `chem_solve` is the `inverse` buffer in `chem_lu_mozart` (`src/linear.c:17,38`).
- **Code generation.** Python emits per-mechanism C: species and reaction construction, the force and Jacobian kernels, and an `nnz` check (`tools/configure.py:193-236`; `Makefile:63-72`). Rate evaluation, LU, controller, stages and state storage remain library code (`DESIGN.md:21`); `generated/` is git-ignored (`.gitignore:5`).

#### From C++ templates to C

- **Matrix layout and vector width.** The solver has one layout, `variable*stride + cell` (`src/state.c:26`), whose width is the group size: a build-time macro default (`Makefile:7,35`; `src/bench.c:11-13`) overridden by the run-time `--group` (`src/bench.c:91`); DESIGN.md lists SIMD width as "compiler chosen" (`DESIGN.md:15`). A layout interleaving `group` cells, padded to a multiple of `group`, exists in the utility `ChemArray` with a run-time `group` field (`include/chem_array.h:5-13`; `src/array.c:8,50-53`), and the solver does not use it.
- **LU storage.** In place: `ChemFactor` and `ChemSolve` pointers take one matrix (`include/chem.h:190-191`; `src/linear.c:16-39,63-85`). Separate L and U arrays are standalone functions (`src/linear.c:86-118`), not wired into `ChemSolver`.
- **LU algorithm.** A function pointer, `ChemSolver.factor`, defaulting to `chem_lu_mozart` (`src/rosenbrock.c:9`) and assigned `chem_lu_doolittle` for the other algorithm (`DESIGN.md:35`; `tests/solver_cases.py:79`). The benchmark uses the default (`src/bench.c:143`).
- **Solver parameters.** Run-time values: `chem_rosenbrock_parameters(method)` returns a `ChemRosenbrock` by value (`src/parameters.c:4`), the controller is a `ChemController` pointer (`include/chem.h:189`), and the benchmark requests method 3 (`src/bench.c:143`). Mechanism-specific forcing and Jacobian are generated code behind `ChemKernel` pointers (`include/chem.h:86,112`).

### astra-xhigh

*Its page: [[astra-xhigh|Entrant-astra-xhigh]].*

`chem` is a C11 library (`include/chem.h`) with Rosenbrock and backward Euler integrators and sparse LU; a mechanism is an immutable `chem_mechanism` description, built in C or emitted by `tools/generate.py` from CAMP-style JSON/YAML with forcing and Jacobian kernels (`README.md:3-4,78-86`; `DESIGN.md:3-5`). For TS1, `configs/ts1.json` is the retained output of `tools/translate_ts1.py` (`README.md:90-94`), which transcribes the text of MICM's `ts1_mechanism.hpp` (210 species, 547 reactions; `tools/translate_ts1.py:54`); Make generates and compiles `generated/ts1.c` from it (`Makefile:61-66`). `bin/ts1_bench_cpu` (`src/bench.c`; `Makefile:75-77`) builds one model with `CHEM_LU_MOZART` (`src/bench.c:174`), splits the cells into groups (default 32) with one `chem_state` each (`src/bench.c:177-187`), and reads the CSV (`src/bench.c:65-113`). After an untimed warm-up pass per group (`chem_calculate_rates`, then `chem_ros_solve` with ROS3; `src/bench.c:189-195`), an OpenMP loop over groups times `STEPS` calls of `chem_ros_solve` plus `chem_state_clamp` (`src/bench.c:200-210`), then writes `ts1_final.csv` (`src/bench.c:220`).

#### Architecture

- **Configuration:** `configs/ts1.json`; other `configs/` entries serve tests (`Makefile:68-73,103-122`).
- **Python tooling** (`tools/`; conda environment from `environment.yml`, `Makefile:32-34`): `translate_ts1.py` (`tools/translate_ts1.py:13-63`); `configure.py` (`read()` resolves `camp-files`, expands branches, converts units, `tools/configure.py:23-110`); `generate.py` (`emit()` writes the C source, `tools/generate.py:8-109`).
- **C data structures:** types in `include/chem.h`; `chem_model_create` (species map, Markowitz order, Jacobian jobs, LU plan; `src/model.c:53-209`); `chem_state_create` (`src/state.c:14-45`). The array, sparse, factor, process, solver and verify modules serve the wider API and tests.
- **Rates, forcing, Jacobian:** `chem_rate_calculate` (`src/rates.c:50-100`), `chem_calculate_rates` (`src/state.c:167-188`), third-body `chem_species_evaluate` (`src/system.c:105-110`), and generic `chem_forcing`/`chem_jacobian` (`src/model.c:211-252`) or generated kernels, reached through `chem_state_forcing`/`chem_state_jacobian` (`src/external.c:166-169`).
- **Sparse LU:** `chem_markowitz`, `chem_lu_create`, `chem_lu_factor`, `chem_lu_solve` (`src/linear.c:25-155`).
- **Rosenbrock:** `chem_ros_solve`, `chem_ros_controller`, `chem_normalized_error` (`src/rosenbrock.c:14-120`), parameter sets (`src/parameters.c:6-179`), `chem_alpha_minus_jacobian` (`src/constraints.c:103-112`).
- **Driver:** `src/bench.c`.

```mermaid
flowchart TD
    A["MICM ts1_mechanism.hpp"] --> B["tools/translate_ts1.py"]
    B --> C["configs/ts1.json"]
    C --> D["tools/configure.py, generate.py"]
    D --> E["generated/ts1.c: tables, forcing, jacobian"]
    E --> F["src/model.c: chem_model_create"]
    F --> G["src/linear.c: Markowitz, LU plan"]
    F --> H["src/state.c, rates.c: state, rate constants"]
    G --> I["src/linear.c: LU factor, solve"]
    H --> J["src/rosenbrock.c: chem_ros_solve"]
    I --> J
    E -->|kernels| J
    J --> K["src/bench.c: groups, OpenMP loop, CSV"]
```

#### Constructs used for speed

- **Cell-contiguous layout.** Concentrations, rates, Jacobian elements and work vectors are `[item][cell]` arrays: `y[species*cells+c]`, `rates[r*cells+c]`, `jacobian[element*cells+c]` (`src/state.c:32,183`; `src/linear.c:82-83`). The stride is the group's actual cell count (`src/bench.c:183-185`); there is no padding or alignment control (plain `calloc`, `src/state.c:20-24`). Per-cell conditions are an array of structs (`include/chem.h:18,168`).
- **Cell groups.** `CHEM_GROUP_SIZE` defaults to 32 (`src/bench.c:13-15`); `--group-size` overrides it (`src/bench.c:162`). Each group has one step size and one error norm (`src/rosenbrock.c:47,96`).
- **Threading.** The only parallel regions are `#pragma omp parallel for schedule(runtime)` over groups, in the warm-up and timed loops (`src/bench.c:190,201`). Defaults are `omp_get_num_procs()` threads and a static schedule (`src/bench.c:146-148`); `--threads`, `--schedule`, `--chunk` call `omp_set_num_threads` and `omp_set_schedule` (`src/bench.c:171-172`).
- **Vectorization.** `#pragma omp simd` loops run over the cell index in LU factor (`src/linear.c:86-98`), LU solve (`src/linear.c:111,119,123`), `axpy` (`src/rosenbrock.c:8-12`), the diagonal shift (`src/constraints.c:109`) and each generated kernel loop (`tools/generate.py:80`). `restrict` appears on `axpy`, `chem_lu_solve` and the generic and generated kernels (`src/rosenbrock.c:8`; `src/linear.c:105`; `src/model.c:211-212,234-235`; `tools/generate.py:77-78`). The rate-constant, error-norm and clamp loops carry no pragma (`src/state.c:157-185`; `src/rosenbrock.c:14-26`). Make passes `-O3 -DNDEBUG` (`Makefile:5,27`); DESIGN.md:101-102 says there are no target-specific flags, intrinsics or vector extensions.
- **Sparse LU.** Species are reordered by diagonal Markowitz (`src/linear.c:128-155`, applied at `src/model.c:122-137`); `chem_lu_create` computes symbolic fill, numbers nonzeros row-major in `map`, and precomputes an operation list of `{target,left,right,kind}` flat indices (`src/linear.c:30-69`; `include/chem.h:125`). `chem_lu_factor` interprets that list in place on the Jacobian array, with one `omp simd` loop over cells per operation and a per-state `scratch` row for the pivot reciprocal (`src/linear.c:78-103`; `src/state.c:86`). The solve uses `row_start`, `column` and `diagonal` (`src/linear.c:105-126`).
- **Forcing and Jacobian.** Generic `chem_jacobian` uses one `chem_jac_job` per (reaction, reactant occurrence) with precomputed flat sparse indices and yields (`src/model.c:170-200,237-251`); generic `chem_forcing` looks up `spec_to_var` inside its loops (`src/model.c:214-228`). `chem_model_create` selects the generated kernels when the mechanism supplies them and has no constraints (`src/model.c:201-202`); `--generic` restores the generic pair (`src/bench.c:176`).
- **Rate constants.** `chem_rate_calculate` is a type switch calling libm (`exp`, `pow`, `log10`), evaluated per (reaction, cell) (`src/rates.c:50-100`; `src/state.c:171-185`). `chem_rate_prepare` precomputes branched and surface terms once at model creation (`src/rates.c:26-43`; `src/model.c:86`). The benchmark calls `chem_calculate_rates` once per group in the warm-up loop (`src/bench.c:192`), not in the timed loop (`src/bench.c:201-209`).
- **Memory.** `chem_state_create` allocates all arrays, including nine solver work vectors (`9*n*cells`) (`src/state.c:20-24`). `chem_ros_solve`, the LU routines and the kernels do not allocate; buffers are reset or copied with `memset` and `memcpy` (`src/rosenbrock.c:59-62,73-81`).
- **Code generation.** `tools/generate.py` emits, per mechanism, species, reaction and default tables; `forcing` and `jacobian` functions with literal species and sparse indices, one loop per reaction or Jacobian job; and the `chem_mechanism` (`tools/generate.py:35-108`). Its indices come from Python re-implementations of the Markowitz order and fill (`tools/generate.py:13-34,61-75`), and the kernels ignore `model` (`tools/generate.py:78`). The Make-built `generated/ts1.c` has 547 forcing loops and 938 Jacobian loops. Rate constants are table initializers read by `chem_rate_calculate`, not generated code (`tools/configure.py:120-158`).

#### From C++ templates to C

- **Matrix layout and vector width.** The solver arrays have one fixed layout (cell index contiguous); the width is a run-time value, the cell count passed to `chem_state_create` (`src/state.c:14`), with a build-time default macro (`CHEM_GROUP_SIZE`, `src/bench.c:13-15`). `chem_array` takes a run-time `vector_length` (0 for row-major, positive for padded lanes; `src/array.c:15-29,51-55`) and `chem_sparse` a run-time CSR/CSC order (`src/sparse.c:20-41`); the TS1 path uses neither.
- **LU storage.** The solver factors `state->jacobian` in place (`src/state.c:86`). `chem_factor.h` offers combined or separate L/U by which function is called (`src/factor.c:71-74`); both copy through a temporary buffer and call `chem_lu_factor` (`src/factor.c:39-70`). Per-state function pointers `factor` and `solve_linear` can replace the LU (`include/chem.h:171-172`; `src/state.c:75-94`).
- **LU algorithm.** A run-time enum `chem_lu_algorithm` (`include/chem.h:124`) selects which operation list `chem_lu_create` writes (`src/linear.c:56-68`); one executor runs either (`src/linear.c:84-101`). `chem_solver_options_default` selects Doolittle (`src/solver.c:7`); TS1 passes Mozart (`src/bench.c:174`).
- **Solver parameters.** `chem_ros_parameters` is a run-time struct filled from a method enum (`src/parameters.c:6-179`), with up to six stages (`src/rosenbrock.c:38,42`) and the step controller a function pointer (`include/chem.h:225`). Forcing and Jacobian kernels are also function pointers, `chem_kernel` (`include/chem.h:106,152`).

### sol-xhigh

*Its page: [[sol-xhigh|Entrant-sol-xhigh]].*

An ISO C11 chemistry library with Rosenbrock and backward Euler integrators and analytic sparse Jacobians (README.md:3-5). `tools/configure.py` turns CAMP-style YAML/JSON into constant C descriptor tables, which `ck_model_create` binds at run time (src/model.c:244). TS1 comes from the committed `mechanisms/ts1.json`, a one-time translation of MICM's `ts1_mechanism.hpp` (tools/import_ts1.py:14), which Make turns into `generated/ts1.c` (Makefile:47-48). `bin/ts1_bench_cpu` (src/bench.c:215) splits the cells into groups, one `ck_state` each, reads the CSV, evaluates rates once (src/bench.c:178-180), runs an untimed warm-up solve, then times `STEPS` three-stage Rosenbrock solves per group in an OpenMP loop (src/bench.c:293-320) and writes `ts1_final.csv`.

#### Architecture

- **Configuration:** `mechanisms/ts1.json` (210 species, 547 reactions; tools/import_ts1.py:55-57) and `mechanisms/tutorial/`.
- **Python tooling:** `import_ts1.py` converts MICM's C++ source text to JSON (tools/import_ts1.py:14); `configure.py` reads CAMP files, validates, converts units, expands branched reactions and emits C (tools/configure.py:40, 69, 186); `import_parameters.py` and `import_testdata.py` are one-time translations.
- **C data structures:** `include/chem.h` (descriptors, `ck_state`), `src/internal.h` (model schedules, workspace), `src/model.c` (binding, reordering, sparse pattern, LU and Jacobian schedules), `src/state.c` (allocation).
- **Rates, forcing, Jacobian:** `ck_rate_calculate` (src/rates.c:66), `ck_update_rates` (src/state.c:145), `ck_add_forcing` and `ck_subtract_jacobian` (src/process.c:5, 55).
- **Sparse LU and solve:** `ck_factor`, `ck_linear_solve`, `ck_alpha_minus_jacobian` (src/process.c:108, 181, 273).
- **Rosenbrock step and control:** `ck_solve_raw` (src/solver.c:44), `ck_normalized_error` (src/solver.c:23), `ck_next_step_factor` (src/solver.c:40), tables (src/parameters.c:6).
- **Driver:** `src/bench.c`.
- Not called for TS1: `backward_euler.c`, `matrix.c`, `system.c`, `verify.c`. Constraint and external-model hooks have nothing to do (src/constraints.c:155).

```mermaid
flowchart TD
  A["tools/import_ts1.py"] --> B["mechanisms/ts1.json"]
  B --> C["tools/configure.py"]
  C --> D["generated/ts1.c: const descriptors"]
  D --> E["src/model.c: ck_model_create"]
  E --> F["src/state.c, src/rates.c: state, rate constants"]
  F --> G["src/process.c: forcing, Jacobian"]
  G --> H["src/process.c: sparse LU, solve"]
  H --> I["src/solver.c: Rosenbrock step, step control"]
  I -->|"next internal step"| G
  I --> J["src/bench.c: groups, OpenMP, timing"]
  J --> K["ts1_final.csv, elapsed_ms"]
```

#### Constructs used for speed

- **Data layout.** Species-major arrays, `y[variable * cells + cell]`, so the cell index is contiguous (include/chem.h:208-209; src/state.c:40-41); rates, custom parameters and the packed Jacobian follow the same scheme (src/state.c:171, 158; src/process.c:76). `cells` is the group's exact size: no padding or alignment attributes; memory comes from `calloc` (src/model.c:8; src/bench.c:281-284).
- **Cell grouping.** Default 32 cells: `CK_DEFAULT_GROUP_SIZE` (src/bench.c:11-13), set from `GROUP_SIZE ?= 32` (Makefile:53, 56); `CK_GROUP_SIZE` or `--group-size` override it (src/bench.c:220-236). Unless set explicitly, groups shrink to at most ceil(cells/threads) (src/bench.c:254-259). A group is one `ck_state` with one step size and one error norm over its cells (include/chem.h:208; src/solver.c:23-39, 61).
- **Threading.** Two `#pragma omp parallel for schedule(runtime)` loops over groups, for warm-up and timing (src/bench.c:295, 308); each iteration runs all steps of one group (src/bench.c:311-318). The schedule is static unless `OMP_SCHEDULE` is set; threads are capped at the group count (src/bench.c:252-265). The library itself has no parallel regions.
- **Vectorization.** `#pragma omp simd` on the innermost cell loops of forcing, Jacobian, LU, solves, diagonal shift, axpy and clamp (src/process.c:16-279; src/solver.c:19, 184), with `restrict` pointers (src/process.c:5, 9, 15); outer loops run over reactions, jobs, LU operations or nonzeros, with no indirect scatter inside SIMD loops (src/process.c:3-4). The error norm is an ordered scalar loop (src/solver.c:28-35). DESIGN.md says "there is no fast-math reassociation" (DESIGN.md:70); default flags are `-O3 -DNDEBUG` (Makefile:4, 23).
- **Sparse LU.** In place on the packed Jacobian, unpivoted. `symbolic()` computes fill on a dense n x n pattern (src/model.c:123-128), keeps nonzeros in row order with an offset map `map` plus `row_start`, `columns`, `diagonal` (src/model.c:132-157), and builds flat schedules `divides` and `ops` of (target, left, right) offsets (src/model.c:158-185; src/internal.h:9-12). Mozart, the default, replays them (src/process.c:110-133); Doolittle looks entries up in `map` as it loops (src/process.c:134-179). A Markowitz species permutation is applied at model creation (src/model.c:246, 313-380, 598-643).
- **Forcing and Jacobian.** Forcing walks per-reaction reactant and product index lists, sorted by rate type (src/model.c:381-422; src/process.c:5-40). The Jacobian uses precomputed `ck_derivative` jobs, one per reactant occurrence, holding the other reactants, products and packed target offsets (src/model.c:189-238; src/process.c:55-92). DESIGN.md says "There is no TS1 branch or handwritten mechanism-specific kernel" (DESIGN.md:16-17).
- **Rate constants.** `ck_update_rates` loops reactions, then cells, calling scalar `ck_rate_calculate` (src/state.c:150-173; src/rates.c:66-122). The benchmark calls it once per group, before the warm-up and timer (src/bench.c:178-180, 307); solves read the stored rates (src/process.c:12, 63).
- **Memory.** The workspace (scratch, initial, next, error, Jacobian, six stage arrays) is allocated once per state (src/state.c:46-62). The solve path calls no allocator (`ck_factor_separate`, src/process.c:216, is not on it); accepted steps swap the `y` and `next` pointers (src/solver.c:148-150).
- **Code generation.** Python emits only constant data: `static const` species, product and reaction arrays and one `ck_mechanism` (tools/configure.py:186-226; `generated/` is git-ignored, .gitignore:5). No per-mechanism C code exists; ordering, LU schedules and Jacobian jobs are built in `ck_model_create` before timing (src/bench.c:268, 307).

#### From C++ templates to C

- **Matrix layout and vector width** (MICM: `VectorMatrix<T, L>`, util/vector_matrix.hpp:196). A single solver layout, `variable * cells + cell` (include/chem.h:208-209), the index form `VectorMatrix` uses inside one block of L cells. `cells` is a run-time property of each `ck_state`; the macro `CK_DEFAULT_GROUP_SIZE` supplies its default (src/bench.c:11-13). The `ck_matrix` utility, not called by the solver, takes `width` at run time (src/matrix.c:12, 52-53).
- **LU storage** (MICM: Doolittle and Mozart classes, separate or in place, solver/lu_decomposition.hpp:5-8). Different C functions: the solver reaches in-place `ck_factor` and `ck_linear_solve` through dispatchers (src/solver.c:88, 116; src/process.c:285-300); `ck_factor_separate` (src/process.c:211) factors a copy and splits it.
- **LU algorithm.** A run-time enum, `ck_lu_algorithm` (include/chem.h:252-256), held in the solver parameters (include/chem.h:285) and tested in `ck_factor` (src/process.c:110); zero-initialised parameters give Mozart (src/parameters.c:10). Optional `ck_linear_operations` function pointers replace factor and solve (include/chem.h:268-273).
- **Solver parameters and mechanism.** Rosenbrock tables are run-time data from `ck_rosenbrock_parameters_init` for methods 2, 3, 4, 43 and 6 (src/parameters.c:6-197); TS1 passes 3 (src/bench.c:294). The step-factor rule is an optional function pointer (include/chem.h:281). The mechanism is descriptor data, not a template argument.

### astra-max

*Its page: [[astra-max|Entrant-astra-max]].*

A C11 port of MICM's CPU chemistry that links only libc, libm and OpenMP (README.md:3-6). A mechanism enters as `camp-data` YAML/JSON: `tools/configure.py` converts it at build time into generated C made of `ch_model_*` calls (Makefile:62-63), and `tools/translate_ts1.py` converted the supplied TS1 C++ header into the committed `configs/ts1.json` (README.md:99-103). `tools/ts1_bench.c` builds the model, splits the cells into groups (default 32), creates one `ch_state` per group, runs one untimed `ch_update_rates` plus `ch_solve` per group, then times `STEPS` consecutive `ch_solve` calls per group in an OpenMP loop over groups (tools/ts1_bench.c:138-171).

#### Architecture

- **Configuration:** `configs/ts1.json` (210 species, 547 reactions, initial state; tools/translate_ts1.py:54-67).
- **Python tooling:** `tools/translate_ts1.py` (regex extraction, no C++ compiled; tools/translate_ts1.py:1-4, 20-53); `tools/configure.py` (`read_config` normalizes, `generate` writes C; tools/configure.py:69, 184); `tools/import_parameters.py` (maintainer tool for `src/parameters.c`; tools/import_parameters.py:1-4).
- **C data structures:** `src/internal.h:10-74`; `ch_model_finalize` (src/model.c:136) builds species order, sparsity, LU plan and derivative plan; `ch_state_create` (src/state.c:4) allocates a group.
- **Rates, forcing, Jacobian:** `ch_update_rates`, `ch_rate_calculate` (src/state.c:129; src/rates.c:40); `ch_force`, `ch_jacobian`, `ch_alpha_minus_jacobian` (src/state.c:150, 182, 84).
- **Sparse LU and solve:** `ch_markowitz`, `ch_sparse_create`, `ch_lu_factor_work`, `ch_lu_solve_work` (src/sparse.c:7, 34, 130, 189).
- **Rosenbrock step:** `ch_solve`, `ch_normalized_error`, `ch_default_controller` (src/rosenbrock.c:34, 10, 24); tables in `src/parameters.c:7`; `ch_post_solve` clamps negatives (src/constraints.c:212).
- **Driver:** `tools/ts1_bench.c`, which does not call backward Euler, `src/array.c` or `ch_solve_many` (src/parallel.c:6).

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/translate_ts1.py"]
  B --> C["configs/ts1.json"]
  C --> D["tools/configure.py"]
  D --> E["build/generated/ts1.c"]
  E --> F["src/model.c finalize"]
  F --> G["src/state.c rates"]
  G --> H["src/state.c force, Jacobian"]
  F -->|derivative plan| H
  F -->|LU op list| I["src/sparse.c LU, solve"]
  H --> I
  I --> J["src/rosenbrock.c ch_solve"]
  J --> K["tools/ts1_bench.c"]
```

#### Constructs used for speed

- **Data layout.** State, rate, forcing and Jacobian arrays are `[index][cell]` (`values[species*cells + cell]`), so the cell index is contiguous (DESIGN.md:32-33; src/state.c:18, 96). Solver states have no padding and the last group may be shorter (DESIGN.md:34-35; tools/ts1_bench.c:143-144).
- **Cell grouping.** Each group is one `ch_state` with one step size and one RMS error over its species and cells (src/rosenbrock.c:21, 43). The default 32 is the Makefile's `GROUP_SIZE` passed as `-DCH_DEFAULT_GROUP_SIZE`, overridden by `CH_GROUP_SIZE` or `--group-size` (Makefile:5, 28; tools/ts1_bench.c:12-14, 115-122); DESIGN.md says "The measured 16/32/64/128/256 sweep favored 32" (DESIGN.md:151).
- **Threading.** `#pragma omp parallel for schedule(runtime)` over groups in both the warm-up and timed loops, with the schedule set to `dynamic,1` unless `OMP_SCHEDULE` is set (tools/ts1_bench.c:137, 154, 162). One thread runs all timed steps of a group, and `ch_solve` contains no parallel region (tools/ts1_bench.c:164-169; src/rosenbrock.c:34-119).
- **Vectorization.** Innermost loops run over the cell index with `#pragma omp simd` (and `restrict` row pointers, except in the Doolittle branch) in forcing, Jacobian, diagonal shift, LU, solves and a whole-state `axpy` over `nv*cells` elements (src/state.c:86-88, 153-174, 185-208; src/sparse.c:135-147, 160-178, 192-215; src/rosenbrock.c:6-9). Outer loops walk reactions, derivative entries, LU operations or CSR rows, and the error sum is an ordered serial loop (src/rosenbrock.c:10-23; DESIGN.md:74-75).
- **Sparse LU.** `ch_sparse_create` precomputes symbolic fill, CSR index tables and a flat `ch_lu_op` list of pivot-reciprocal, column-scale and outer-product-update records (src/sparse.c:41-81; src/internal.h:39); the Mozart branch runs the list in place on the Jacobian buffer, while the Doolittle branch is row-wise with run-time `index[]` lookups (src/sparse.c:132-181; src/state.c:76-79). Pivot reciprocals are stored during factorization and reused by each stage's back-substitution (src/sparse.c:137, 208-211; DESIGN.md:53-54), and a diagonal Markowitz pass reorders species (src/sparse.c:7-32; src/model.c:180).
- **Forcing and Jacobian.** Forcing loops over reactions using reactant, product and yield arrays (src/state.c:155-176). The Jacobian loops over a `ch_derivative` list, one entry per reaction-reactant pair, with destination sparse indices fixed at finalization (src/model.c:234-255; src/state.c:187-210).
- **Rate constants.** `ch_update_rates` loops over cells, then reactions, calling `ch_rate_calculate` and multiplying in third-body species values (src/state.c:137-146; src/rates.c:40-84). The driver calls it once per group before the warm-up, not in the timed loop (tools/ts1_bench.c:157); DESIGN.md gives the reason: the inputs "remain fixed during the benchmark" (DESIGN.md:48-49).
- **Memory.** Each state allocates its work arrays once with `calloc`, one `cells`-long scratch row serves forcing, Jacobian and LU, and the solve path calls no allocator (src/state.c:11-18, 78, 153, 185; src/model.c:5-8; src/rosenbrock.c:34-119; src/sparse.c:130-217). An accepted step swaps the `y` and `new_y` pointers (src/rosenbrock.c:100); no aligned allocation or alignment attribute appears in `src/` or `tools/ts1_bench.c`.
- **Code generation.** `tools/configure.py` emits `ch_build_<name>` (species, parameters, reactions, then `ch_model_finalize(m,1,1)` with reordering on) and `ch_init_<name>` (initial values), compiled with the same compiler and flags (tools/configure.py:184-217; Makefile:62-66).
- **Other.** A stage whose `new_function` flag is 0 reuses the previous stage's function value instead of calling `ch_force` (src/rosenbrock.c:72-78). The Makefile adds no `-march` or fast-math flag (Makefile:29).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM selects `Matrix<T>` or `VectorMatrix<T, L>` by template argument (MICM `include/micm/solver/solver_builder.hpp:41-50`; `include/micm/util/vector_matrix.hpp:31, 196`). The C has one solver layout, `[index][cell]`, which matches `VectorMatrix` indexing for a single group; the width is the run-time `cells` argument of `ch_state_create` (src/state.c:4), with a build-time default macro `CH_DEFAULT_GROUP_SIZE` (Makefile:28; tools/ts1_bench.c:12-14). A separate `ch_array` module takes a run-time group width (src/array.c:45-49).
- **LU storage.** MICM chooses separate or in-place LU by policy class (MICM `include/micm/solver/solver_builder.hpp:268-299`). The C solver has one fixed choice: factorization overwrites the state's Jacobian buffer, with pivot reciprocals in a second array (src/state.c:17, 76-79; src/sparse.c:130-149).
- **LU algorithm.** MICM names Mozart or Doolittle in the policy class (MICM `include/micm/solver/lu_decomposition_mozart_in_place.hpp:36`). The C uses a run-time integer in the state, 0 for Mozart and 1 for Doolittle, tested in `ch_lu_factor_work` (src/internal.h:70; src/state.c:67-71; src/sparse.c:132); a function-pointer pair can replace factor and solve (include/chem.h:204-207; src/state.c:72-83), and TS1 uses the default 0 (src/state.c:8).
- **Solver parameters.** MICM takes the parameter type as a template argument (MICM `include/micm/solver/solver_builder.hpp:42`). The C passes a run-time `ch_rosenbrock_parameters` struct, with a function-pointer step controller, to `ch_solve` (include/chem.h:169-184), filled by `ch_rosenbrock_default(3)` for TS1 (src/parameters.c:14-57; tools/ts1_bench.c:153); backward Euler is a separate function (include/chem.h:200).

### sol-high

*Its page: [[sol-high|Entrant-sol-high]].*

sol-high (gpt-6.1-sol, high) is a C11 library whose public API is `include/chem.h`. It integrates gas-phase chemistry with Rosenbrock methods (`src/rosenbrock.c:133`). It also contains a backward Euler solver (`src/backward_euler.c:79`) and test-support modules (`README.md:27-45`). A mechanism is a `ChemMechanismData` struct (`include/chem.h:70-83`), built by the caller or generated. `tools/configure.py` reads CAMP-style YAML/JSON and writes constant C tables that the Makefile compiles in (`Makefile:45-50`). For TS1, `tools/translate_ts1.py` converted MICM's `ts1_mechanism.hpp` into `configs/ts1.json` (`README.md:82-84`). `bin/ts1_bench_cpu` creates one `ChemState` per group of CSV cells and runs one untimed warm-up solve. It then times STEPS solves of DT seconds with OpenMP over groups (`src/bench.c:181-206`), prints elapsed milliseconds and solver counters, and writes `ts1_final.csv` (`src/bench.c:128-147,215-217`).

#### Architecture

- **Configuration:** `configs/ts1.json`, extended CAMP JSON (`tools/translate_ts1.py:1`), 210 species and 547 reactions in `mol m-3` units (`tools/translate_ts1.py:54-55`, `configs/ts1.json:14138`).
- **Python tooling:** `tools/translate_ts1.py` (regex reader of the C++ declarations, run by hand, `README.md:83`); `tools/configure.py` (reader, unit conversion, Markowitz reordering, C emission).
- **C data structures:** `src/internal.h:9-31` (`ChemMechanism` plan, `ChemState` arrays); `src/mechanism.c` (validation, fill pattern, index lists); `src/state.c` (allocation).
- **Rates, forcing, Jacobian:** `src/rates.c` (formulas), `src/state.c:162` (`chem_update_rates`), `src/process.c` (forcing, negative Jacobian).
- **Sparse LU and solve:** `src/linear.c` (Mozart and Doolittle factorization, substitutions).
- **Rosenbrock step:** `src/parameters.c` (method tables), `src/rosenbrock.c` (stages, error norm, step size).
- **Driver:** `src/bench.c`. Not on the TS1 path: `src/backward_euler.c`, `src/constraints.c` (`:123`), `src/builder.c`, `src/system.c`, `src/jacobian.c`, `src/array.c`, `src/sparse.c`.

```mermaid
flowchart TD
    A["ts1_mechanism.hpp (MICM)"] --> B["tools/translate_ts1.py"]
    B --> C["configs/ts1.json"]
    C --> D["tools/configure.py"]
    D --> E["build/ts1.c (data only)"]
    E --> F["src/mechanism.c, src/state.c"]
    F --> G["src/rates.c"]
    G --> H["src/process.c"]
    H --> I["src/linear.c"]
    I --> J["src/rosenbrock.c"]
    J -->|"next step"| H
    J --> K["src/bench.c"]
```

#### Constructs used for speed

- **Data layout.** One `ChemState` is one cell group. Arrays are species-major with cells contiguous: concentrations (`src/state.c:21`), Jacobian and LU entries (`src/state.c:28`), rates (`src/state.c:26`), six stage vectors (`src/state.c:32`). There is no padding; a partial last group allocates its actual count (`src/bench.c:182`). Allocation uses `calloc`/`malloc` (`src/state.c:21-33`); `src/` and `include/` contain no alignment attributes or aligned allocation.
- **Cell grouping.** Group size is the `cells` argument of `chem_state_create` (`src/state.c:6`). The driver default is the macro `CHEM_GROUP_SIZE`, 32 (`src/bench.c:11-13`), overridden by `--group-size` (`src/bench.c:154-158`). Without an explicit size it is cut to `cells/threads` when smaller (`src/bench.c:166-170`). A group shares one step size and one error norm (`src/rosenbrock.c:96,106-120`).
- **Threading.** `#pragma omp parallel for schedule(static)` over groups, in the warm-up (`src/bench.c:188`) and the timed region, where each iteration runs all STEPS solves of one group (`src/bench.c:197-205`). Thread count is `omp_get_max_threads()` or `--threads` (`src/bench.c:150,158`), capped at the group count (`src/bench.c:173-174`). The solver has no OpenMP threading construct; the mechanism is shared read-only and each state owns its workspace (`src/state.c:21-33`).
- **Vectorization.** Cells are the innermost loop, with `#pragma omp simd` and `restrict` pointers, in forcing and Jacobian assembly (`src/process.c:22-36,64-83`), LU scaling, elimination and substitutions (`src/linear.c:15-24,37-52`), the stage `axpy` (`src/rosenbrock.c:9-13`) and the alpha shift (`src/linear.c:202-209`). Reactions, pivots and matrix entries are outer loops. The error norm is a serial species-then-cell loop (`src/rosenbrock.c:19-26`). Default flags are `-O3 -DNDEBUG`, with no architecture or fast-math options (`Makefile:5,23`).
- **Sparse LU.** In-place right-looking Mozart elimination, no pivoting (`src/linear.c:8-28`). Mechanism creation computes fill on a dense byte map (`src/mechanism.c:72,104-106`), stores entries row-major (`:119-127`), and precomputes sub-diagonal entries per pivot (`:129-137`) and `{destination,left,right}` elimination triples (`src/internal.h:6`, `src/mechanism.c:139-145`). Scaling multiplies by `1.0/pivot` (`src/linear.c:16`). Doolittle instead looks entries up in a dense `index` map on every call (`src/linear.c:61,65,75,79`). Species are Markowitz-reordered by the Python tool, on by default (`tools/configure.py:167-205,258-259`). The C library uses the order it is given, and `chem_diagonal_markowitz` (`src/linear.c:150`) is called only from tests.
- **Forcing and Jacobian.** Forcing walks the reaction descriptors: copy the rate vector, multiply in reactant columns, subtract from reactants, add yields to products (`src/process.c:17-37`). The Jacobian uses a precomputed list of `{reaction, independent species, skipped reactant}` jobs, ordered by independent species then reaction (`src/internal.h:8`, `src/mechanism.c:146-159`). Destinations come from the `index` map and `diagonal` array (`src/process.c:69,73,80`). Stage evaluations follow the method's `new_function` flags (`src/rosenbrock.c:65,73-74`); the Jacobian is rebuilt after a rejected step (`src/rosenbrock.c:122`).
- **Rate constants.** `chem_update_rates` calls `chem_rate_evaluate`, a `switch` on rate type, per reaction and cell (`src/state.c:179-200`, `src/rates.c:36`). The driver calls it once per group before the warm-up (`src/bench.c:190-191`); `chem_solve` does not.
- **Memory and code generation.** All workspace is allocated in `chem_state_create`. The integrator, forcing, Jacobian and in-place LU routines allocate nothing, and an accepted step swaps the `y` and `candidate` pointers (`src/rosenbrock.c:110`). `tools/configure.py` emits constant tables and one `ChemMechanismData`, no functions (`tools/configure.py:215-245`). The plan lists are built in C at run time (`src/mechanism.c:65-159`).

#### From C++ templates to C

- **Matrix layout and vector width.** The layout is a single fixed choice, species-major with cells contiguous: `VectorMatrix`'s index arithmetic (`micm/util/vector_matrix.hpp:196`) with one group whose L is the state's `cells` (`src/state.c:6,21`). The width is a run-time value, with a build-time macro default in the driver (`src/bench.c:11-13,154-158`). The separate array/sparse API takes a run-time `group_length`, 0 meaning row-major (`include/chem_array.h:5-6,21`, `src/array.c:62-67`, `include/chem_sparse.h:8`); solver sources do not include it (`src/internal.h:3`).
- **LU storage.** Both forms are run-time functions over one plan: the integrator calls in-place factor and solve (`src/rosenbrock.c:58,82`), and `chem_factor_separate` copies, factors in place, then splits L and U (`src/linear.c:94-120`).
- **LU algorithm.** A function-pointer pair, `ChemLinearSolver` (`include/chem.h:95-98`), stored in each state (`src/internal.h:29`) and set by `chem_linear_mozart()` or `chem_linear_doolittle()` (`src/linear.c:91-92`, `src/linear.c:181`). The default is Mozart (`src/state.c:20`).
- **Solver parameters.** A run-time `ChemRosenbrock` struct of stage tables, limits and an optional step-size controller callback (`include/chem.h:93-94,104-114`), returned by `chem_rosenbrock_parameters(int)` for five methods (`src/parameters.c:6`); the benchmark passes 3 (`src/bench.c:187`). Rate types are an enum with a run-time `switch` (`include/chem.h:6-10`, `src/rates.c:36`); the mechanism is generated data.

### terra-max

*Its page: [[terra-max|Entrant-terra-max]].*

A C11 library (`include/chem.h`, with matrix, sparse, system, and Jacobian-check headers) with five Rosenbrock parameter sets, backward Euler, linear and equilibrium constraints, and external-model callbacks; Python serves only the build and the tests (`README.md:3-6,53-55`; `DESIGN.md:57-62`). A mechanism enters as CAMP-style JSON or YAML: `tools/config.py` follows `camp-files` and normalizes the configuration (`tools/config.py:10-49,62-217`), and `tools/generate.py` writes it as static C tables in the library's `ChemMechanism` form, after an optional minimum-fill species ordering (`tools/generate.py:12-57,136-183`; `include/chem.h:70-79`). For TS1, `tools/import_ts1.py` converted MICM's `ts1_mechanism.hpp` into `mechanisms/ts1.json` (210 species, 547 reactions; `tools/import_ts1.py:45-46,78-79`), and Make generates `build/ts1.c` from it with `--reorder` (`Makefile:50-51`). `bin/ts1_bench_cpu` splits the cells into 64-cell groups, each with its own `ChemState`, the later ones sharing the first one's symbolic LU plan, and reads the CSV into them (`src/ts1_bench.c:161,181-192`). An OpenMP loop over groups computes the rate constants and runs one untimed step (`src/ts1_bench.c:196-202`); a second loop, timed with `omp_get_wtime`, makes each group's `STEPS` calls of `chem_solve` (`src/ts1_bench.c:206-215`); the program then writes `ts1_final.csv` and prints the summed statistics (`src/ts1_bench.c:216-225`).

Its TS1 path took shape in its first 45 minutes. The first solver commit, at 23:09, already had the species-major group layout with 64-cell groups, the reaction-table forcing and Jacobian, and the precomputed in-place LU plan (`0f3de98`); its 100-cell comparison with MICM had passed at 23:06. At 23:29, by its own measurement, a minimum-fill species ordering in the generator took its 100-cell, four-thread run from about 2.0 s to 0.15 s; the 10,000-cell comparison passed at 23:31, and the ordering was committed at 23:36 with the step-controller and linear-solver callbacks (`86e2abf`). The 18 commits from 23:41 to 01:25 port MICM's cases and add the APIs they need: constrained integration, analytical and stiff trajectories, state, dense, grouped and compressed sparse matrices, external models, species and system metadata, and the Chapman and tutorial programs. They also extend `chem_solve` and the kernels for constraints, external models, and partial progress at the step limit; the final 10,000-cell comparison, at 01:24, gave the same largest difference as the first (2.51e-13).

#### Architecture

- **Configuration:** `mechanisms/ts1.json`, in which `M` is a species with `parameterization: air density` (`tools/import_ts1.py:35-36`; `DECISIONS.md:8-9`) that becomes an air-density power on each reaction rather than a state species (`tools/config.py:128-130`; `src/rates.c:189`), leaving 209 integrated species, and `rate units: mol m-3` marks coefficients already in molar units (`tools/import_ts1.py:87`; `DECISIONS.md:23-27`); `tests/fixtures/` holds the tutorial configurations and Robertson.
- **Python tooling:** `tools/import_ts1.py` (regular expressions over the C++ header, with the species and reaction counts checked; `tools/import_ts1.py:27-88`); `tools/config.py` (`read_config` follows `camp-files`; `normalize` maps species, reactions, parameters, and constraints; `tools/config.py:10-49,62-217`); `tools/generate.py` (`reorder_mechanism`, the unit conversion by reaction order in `fields`, and `generate`, which writes the tables; `tools/generate.py:12-57,69-133,136-183`); `environment.yml` pins Python and PyYAML.
- **C data structures:** `ChemSpecies`, `ChemRate`, `ChemReaction`, and `ChemMechanism` (`include/chem.h:24-27,43-79`); `ChemRosenbrock` (`include/chem.h:100-111`); `ChemLinearSystem` and `ChemLinearSolver` (`include/chem.h:125-135`); the private `ChemState`, which holds a group's values, rates, matrix, work vectors, and a pointer to the shared symbolic plan (`src/internal.h:14-37`).
- **Rates, forcing, Jacobian:** `chem_update_rates`, with `base_rate_value`, a `switch` on rate kind (`src/rates.c:61-104,162-195`); `chem_forcing` and `chem_negative_jacobian` (`src/rates.c:197-278`).
- **Sparse LU and solve:** `chem_make_symbolic` (`src/linear.c:56-165`), `chem_factor` (`src/linear.c:167-199`), `substitute_view` (`src/linear.c:207-231`), and the alternatives behind `ChemLinearSolver`, Doolittle and a Mozart that searches the index map (`src/linear.c:253-345`).
- **Rosenbrock step and control:** `chem_solve` (`src/rosenbrock.c:140-243`), `chem_rosenbrock_normalized_error` (`src/rosenbrock.c:103-120`), the parameter sets (`src/rosenbrock.c:8-95`).
- **Paths added for the tests:** constraint projection (`src/projection.c`), backward Euler (`src/backward_euler.c`), constraints (`src/constraints.c`), dense and sparse matrix utilities (`src/matrix.c`, `src/sparse.c`), finite-difference Jacobian checks (`src/jacobian.c`), species and system metadata (`src/system.c`), and mechanism composition (`src/model.c`). `chem_solve` enters the projection only for a state with constraints (`src/rosenbrock.c:151-154`).
- **Driver:** `src/ts1_bench.c`, linked with `build/ts1.o` and `build/libchem.a` (`Makefile:56-57`).
- **Tests:** 33 C files (5,755 lines) build 33 programs (`Makefile:59-186`). `tests/run_cases.py` (72 lines of Python) runs 27 of them and a Python ordering test, takes each case's line from the program that checks it, compares eight tutorial programs' output with MICM's, and prints the `<id> PASS|FAIL|N/A` lines (`tests/run_cases.py:16-72`). The library and benchmark are 3,166 lines (`src/`, `include/`).

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/import_ts1.py"]
  B --> C["mechanisms/ts1.json"]
  C --> D["tools/config.py, tools/generate.py --reorder: minimum-fill order"]
  D --> E["build/ts1.c: static tables"]
  F["src/ts1_bench.c: CSV, 64-cell groups, one state each"] --> G["chem_make_symbolic: fill, index map, LU update lists, shared by the groups"]
  E --> G
  G --> H["warm-up loop: chem_update_rates, one chem_solve per group"]
  H --> I["timed OpenMP loop over groups: STEPS calls of chem_solve"]
  I --> J["per step: chem_forcing, chem_negative_jacobian; per attempt: chem_factor, three stages"]
  J -->|"next internal step"| J
  J --> K["clamp negatives at the end of each call"]
  K --> I
```

#### Constructs used for speed

- **Layout with the cells contiguous.** Within a group every array is species-major with the cells contiguous: `values[species*cells + cell]`, `rates[reaction*cells + cell]`, and the matrix as `matrix[entry*cells + cell]` (`src/state.c:117,191-192`; `src/rates.c:191`; `src/linear.c:176`). This is the six Sol and Astra entries' layout. Buffers come from `calloc`, with no padding or alignment (`src/state.c:87-114`).
- **Cell grouping.** 64 cells per group by default, set by `--group-size` or `CHEM_GROUP_SIZE` (`src/ts1_bench.c:161-175`; `DESIGN.md:109-110`): 157 groups for 10,000 cells, the last with 16. Each group has its own state, step size, and error norm (`src/rosenbrock.c:103-128,159-164`).
- **A shared symbolic plan.** The first state builds the plan; `chem_state_create_like` gives the others the same index map, lists, and update list, with an atomic reference count (`src/state.c:63-72,150-151`; `src/ts1_bench.c:189`).
- **Threading.** `omp_set_dynamic(0)`, the thread count from `--threads` or the runtime, and two `#pragma omp parallel for schedule(runtime)` loops over groups, static unless `OMP_SCHEDULE` is set (`src/ts1_bench.c:193-197,207`). Each iteration runs all of a group's steps; the library has no parallel region.
- **Vectorization.** `#pragma omp simd` on the loops over a group's cells in the forcing (`src/rates.c:205-224`), the Jacobian (`src/rates.c:245-264`), the diagonal shift (`src/linear.c:48-49`), the pivot reciprocals, column scaling, and updates (`src/linear.c:179-194`), the substitutions (`src/linear.c:215-229`), and the stage updates' `axpy` (`src/rosenbrock.c:97-101`). `restrict` appears only in `axpy`. The pivot check, the error norm, and the rate constants carry no pragma (`src/linear.c:177-178`; `src/rosenbrock.c:110-116`; `src/rates.c:185-192`). There is no `fma`, alignment attribute, or intrinsic, and the Makefile adds no `-march` or fast-math flag (`Makefile:25`; `DESIGN.md:115-116`).
- **Sparse LU.** Unpivoted, in-place Mozart elimination on the shifted negative Jacobian. `chem_make_symbolic` marks the pattern and every diagonal on a dense n × n byte map, adds the fill, numbers the entries row-major in a dense n × n `int` map, `index`, and precomputes for each pivot its lower entries and, for each upper entry, its `{target, lower}` updates (`src/linear.c:56-165`; `src/internal.h:7-12`). `chem_factor` checks each pivot in every cell, takes its reciprocals, scales the column, then replays the updates (`src/linear.c:167-199`). For TS1 the ordering gives 2,359 entries after fill and 6,633 updates per factorization, the counts of sol-max's and luna-xhigh's orders; these come from replaying the pattern on the generated `build/ts1.c`, not from the entry. The substitutions walk the CSR rows (`src/linear.c:207-231`). A `ChemLinearSolver` pair of callbacks replaces the factorization and solve, and the library supplies Doolittle and a generic Mozart (`src/linear.c:239-345`; `include/chem.h:132-135`).
- **Species reordering.** `--reorder` applies `reorder_mechanism`, a minimum-fill ordering of the reaction graph: at each step the live species with the least (row count − 1)(column count − 1), ties to the lowest index, with every diagonal present, the graph then updated with the pivot's fill (`tools/generate.py:12-57`). MICM's builder makes the same selection on a graph that has no diagonal for species that are never reactants, in unsigned arithmetic (MICM `include/micm/solver/linear_solver.inl:30-123`, `include/micm/solver/solver_builder.inl:104-121`); replayed, MICM's order gives TS1 2,381 entries after fill and 6,986 updates.
- **Forcing and Jacobian.** `chem_forcing` zeroes the forcing, then for each reaction forms the flux over the group's cells in a scratch row, subtracts it from the reactant rows, and adds it with yields to the product rows (`src/rates.c:197-226`). `chem_negative_jacobian` zeroes the matrix and, for each reaction and reactant, forms the partial derivative over cells, adds it to the reactant rows, and subtracts it with yields from the product rows, at positions read from `index` (`src/rates.c:234-266`). The third stage reuses the second stage's forcing, as `new_function` sets (`src/rosenbrock.c:45,185-193`).
- **Step control.** MICM's three-stage method, controller, and limits: step factor 0.9 / err^(1/3) clamped to [0.2, 6], a tenfold cut from the third consecutive rejection on, no growth in the step after a rejection, a first step of 1e-6 of the interval, and at most 1,000 steps (`src/rosenbrock.c:8-17,30-48,159-170,217-239`). A rejected step recomputes the negative Jacobian, which the in-place factorization overwrote (`src/rosenbrock.c:237`). A `step_controller` callback can replace the step-size formula (`include/chem.h:98,109`; `src/rosenbrock.c:217-218`).
- **Clamping.** At the end of each `chem_solve`, every negative value outside algebraic rows is set to zero (`src/rosenbrock.c:132-138`), as MICM's solver does after each solve (MICM `include/micm/solver/solver.hpp:246`).
- **Rate constants.** Computed per reaction and cell by `chem_update_rates`, with the air density p/(R T) unless one is set, multiplied in once per third-body occurrence (`src/rates.c:162-195`); the benchmark calls it once per group in the warm-up loop, before the timer (`src/ts1_bench.c:200`).
- **Memory.** `create_state` allocates every array (`src/state.c:87-114`); `chem_solve` allocates nothing, and an accepted step swaps the value and candidate pointers instead of copying (`src/rosenbrock.c:225`). An estimate from the array sizes, not a measurement: per cell, 2,359 matrix entries, 547 rate constants, 168 parameters, and ten species vectors (values, candidate, forcing, error, and six stages), 5,164 doubles or about 41 KB; a 64-cell group then holds about 2.6 MB, 1.2 MB of it the matrix.
- **Code generation.** `generate` writes only `static const` tables (species, reactions with their rate parameters, the flat reactant and product arrays, parameter names and defaults, constraints) and one `const ChemMechanism` under a chosen symbol (`tools/generate.py:136-183`); DESIGN.md says "There is no mechanism-specific runtime code" (`DESIGN.md:22`).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The solver has one layout, species-major with the group's cells contiguous (`src/state.c:117`; `include/chem.h:122-124`), whose width is the group's cell count, a run-time value with a default of 64 in the benchmark (`src/ts1_bench.c:161`); DESIGN.md says the SIMD width is "chosen by the compiler for `omp simd`" (`DESIGN.md:115-116`). The utilities in `chem_matrix.h` and `chem_sparse.h` take a run-time `group_size`, row-major when it is zero (`include/chem_matrix.h:6-10`), and "the chemistry kernel keeps its own specialized species-major workspace" (`DESIGN.md:47-48`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. The solver factors its matrix in place (`src/linear.c:167-199`); `chem_linear_factor_copy` copies a matrix and factors the copy with either algorithm (`src/linear.c:347-363`).
- **LU algorithm.** A pair of function pointers, `ChemLinearSolver` (`include/chem.h:132-135`), installed per state by `chem_set_linear_solver` (`src/state.c:295-301`); with none installed the solver replays its precomputed Mozart plan (`src/linear.c:239-251`). `chem_doolittle_linear_solver` and `chem_mozart_linear_solver` supply the alternatives (`src/linear.c:300-301,344-345`).
- **Solver parameters.** A run-time `ChemRosenbrock` struct with up to six stages, packed lower-triangular `a` and `c` coefficients, tolerances, step limits, constraint-projection settings, and an optional controller callback (`include/chem.h:95-111`), filled by the five parameter-set constructors (`src/rosenbrock.c:19-95`). Rate types are an enum with a run-time `switch`, plus a callback kind (`include/chem.h:15-21`; `src/rates.c:65-104`). The mechanism is generated data under a chosen symbol, `chem_generated_mechanism` for TS1 (`tools/generate.py:166,190`; `src/ts1_bench.c:12`).

### astra-high

*Its page: [[astra-high|Entrant-astra-high]].*

A C11 library (`build/libchem.a`, `Makefile:46`) with OpenMP that reimplements MICM's CPU mechanism, state and solver API. A mechanism enters through a generated C builder: `tools/translate_ts1.py:13` extracts TS1 from the supplied C++ header into CAMP JSON (`mechanisms/ts1.json`), and `tools/configure.py:190` turns CAMP YAML or JSON into C (`build/ts1.c`, `Makefile:55-58`) that calls `chem_mechanism_create`. `src/ts1_bench.c` divides the cells into groups, creates a `ChemState` and `ChemSolver` per group (`:130-135`), reorders species once (`:129`), loads per-cell inputs from the CSV (`:54-99`), runs one untimed warm-up (`:140-147`), then times `STEPS` repetitions of `chem_update_rates` plus `chem_solve` (ROS3, `:139`) in an OpenMP loop over groups (`:148-160`), and writes `ts1_final.csv` (`:169-181`).

#### Architecture

- **Configuration:** `mechanisms/ts1.json` holds TS1 (210 species, 547 reactions, asserted at `tools/translate_ts1.py:62`); `mechanisms/tutorial/` holds three tutorial mechanisms used by the tests.
- **Python tooling:** `tools/translate_ts1.py` extracts TS1 declarations with regular expressions; `tools/configure.py` parses and validates CAMP files, converts units and emits C; `environment.yml` pins Python and PyYAML, neither needed at run time.
- **C data structures:** `include/chem.h` (public types), `src/internal.h:27` (`ChemMechanism`), `src/mechanism.c` (rate-type sort `:55-67`, sparsity pattern `:156`, Markowitz reorder `:181`), `src/state.c:11` (`ChemState`).
- **Rates, forcing, Jacobian:** `src/rates.c:73` (rate formulas), `src/state.c:82-145` (`chem_update_rates`, `chem_forcing`), `src/rosenbrock.c:82` (sparse negative Jacobian).
- **Sparse LU and solve:** `src/sparse.c` (symbolic fill, Mozart and Doolittle factorization, substitution, Markowitz ordering).
- **Rosenbrock step and control:** `src/rosenbrock.c:146` (`chem_solve`, stage loop `:173-190`, error norm `:128`, default controller `:141`); coefficient sets in `src/rosenbrock_parameters.c:8`.
- **Driver:** `src/ts1_bench.c`. Other `src/` files (builder, system, external, constraints, backward Euler, matrix utilities) serve the wider API and are not called or act on empty lists for TS1 (`src/constraint_initialization.c:48`, `src/rosenbrock.c:109`).

```mermaid
flowchart TD
    A["TS1 header (supplied C++)"] --> B["tools/translate_ts1.py"]
    B --> C["mechanisms/ts1.json (CAMP JSON)"]
    C --> D["tools/configure.py"]
    D --> E["build/ts1.c (ts1_create, ts1_initialize)"]
    E --> F["mechanism.c (ChemMechanism, Markowitz reorder)"]
    F --> G["state.c, rates.c (ChemState, rate constants)"]
    G --> H["state.c forcing, rosenbrock.c Jacobian plan"]
    H --> I["sparse.c (Mozart LU, solve)"]
    I --> J["rosenbrock.c (ROS3 stages, step control)"]
    J --> K["ts1_bench.c (OpenMP loop over groups)"]
    K --> L["ts1_final.csv"]
```

#### Constructs used for speed

- **Cell-contiguous layout.** `ChemState` arrays are `field[column*cells+cell]` (`include/chem.h:97-106`, `src/state.c:23-28`) and sparse values hold `cells` doubles per nonzero (`src/sparse.c:101-102`). Solver arrays are not padded and no aligned allocation or `aligned` clause appears in `src/`: the last group holds only its real cells (`src/ts1_bench.c:131-132`), and buffers come from `calloc` (`src/internal.h:50-54`).
- **Cell grouping.** Default 32 from macro `CHEM_GROUP_SIZE` (`src/ts1_bench.c:14-16`), overridden by the same-named environment variable and capped at the cell count (`:121-124`). Each group owns a solver, sparse plan, step size and error norm (`src/rosenbrock.c:34-75,128-140`).
- **Threading.** `#pragma omp parallel for schedule(runtime)` over groups in the warm-up and timed loops (`src/ts1_bench.c:140,149`), with `omp_set_schedule(omp_sched_static,0)` unless `OMP_SCHEDULE` is set (`:138`) and the thread count from `--threads` or `omp_get_max_threads` (`:108-113,137`). The library has no parallel regions; groups share only the read-only mechanism.
- **Vectorization.** `#pragma omp simd` covers cell loops in forcing (`src/state.c:117,123,130`), Jacobian (`src/rosenbrock.c:92,98,105`), LU and solve (`src/sparse.c:96,103,163,171,175`), vector updates over the flattened `cells*variables` array and the final clamp (`src/rosenbrock.c:125,221`), with structure or reaction loops outermost and cells innermost; `restrict` marks destination pointers (`src/sparse.c:95,101`) but not the `left` and `right` operands (`:102`). The error norm and rate loop carry no pragma (`src/rosenbrock.c:128-140`, `src/state.c:86-94`); flags are `-O3 -DNDEBUG` plus OpenMP (`Makefile:5,25`), and DESIGN.md lists SIMD width as "compiler-selected".
- **Sparse LU.** In-place Mozart on one `nnz*cells` buffer (`src/sparse.c:85-106`), using a dense index map (`:52,58-62`) and `{dst,left,right}` update triples bucketed per pivot (`:68-80`), both built by `chem_sparse_create` after symbolic fill (`:49-51`). Per pivot, scaling scans the map column and multiplies by `1.0/diag[c]` (`:92-98`) before the triple loop (`:99-105`); substitution walks CSR-style `row_start`, `columns` and `diagonal` arrays (`:157-178`); species are Markowitz-ordered once (`:179-200`, `src/mechanism.c:181-208`).
- **Forcing and Jacobian.** Forcing loops over reactions, forms the rate-times-reactants product in a scratch vector and updates reactant and product columns, reading `ChemProcess` data directly (`src/state.c:107-134`). The Jacobian applies `Derivative` records (`src/solver_internal.h:5-9`) holding other-reactant indices, target sparse indices and yields, built once per solver (`src/rosenbrock.c:48-75`, used `:87-108`); DESIGN.md says this avoids "name lookups during integration".
- **Rate constants.** `chem_rate_evaluate` is a `switch` on rate type (`src/rates.c:73-119`), called per reaction and cell (`src/state.c:86-94`); the driver calls `chem_update_rates` once before each `chem_solve`, so rates are not recomputed between internal steps (`src/ts1_bench.c:142,154`). Unit conversion is folded into coefficients at generation time (`tools/configure.py:135-148`), and `chem_rate_prepare` computes surface and branched constants once (`src/rates.c:45-63`).
- **Memory.** Solver buffers are allocated at creation (`src/rosenbrock.c:43-47`); `chem_solve` allocates nothing and swaps `state->values` with `next` when a step is accepted (`:204`). A rejected step recomputes the Jacobian into `matrix`, which the in-place factorization had overwritten (`:212`).
- **Code generation.** `tools/configure.py:196-240` writes species and reaction tables (index arrays, coefficient assignments) and an initializer, with no per-mechanism arithmetic. DESIGN.md says "Generated C currently supplies mechanism data, not specialized arithmetic."

#### From C++ templates to C

- **Layout and vector width.** One fixed layout, variable-major with cells contiguous (`include/chem.h:97-98`), where each group's run-time `cells` takes the place of `L` in `VectorMatrix<T, L>` (`micm/util/vector_matrix.hpp:31`). `ChemMatrix` has a run-time `group` field, 0 for row-major, with padded final groups (`include/chem_matrix.h:9-16`, `src/matrix.c:26-31,49-52`); within `src/` only `src/matrix.c:21` and `src/sparse_matrix.c:61` use it.
- **LU storage.** One in-place routine (`src/sparse.c:85`); `chem_lu_factor_copy` is `memcpy` plus that routine (`:139-145`), and the integrator factors `s->matrix` in place (`src/rosenbrock.c:170`), where MICM has separate classes (`micm/solver/lu_decomposition_mozart_in_place.hpp:36`, `lu_decomposition_mozart.hpp:56`).
- **LU algorithm.** Run-time enum `ChemLuAlgorithm` (`include/chem_solver.h:7`) selects between the Mozart branch (`src/sparse.c:88`) and a Doolittle branch that looks up `map` per term (`:107-135`); a `ChemLinearSolver` function-pointer pair (`include/chem_solver.h:48-52`) defaults to Mozart (`src/rosenbrock.c:9-12,77`), and `src/ts1_bench.c` does not replace it.
- **Solver parameters and policies.** Run-time `ChemRosenbrockParameters` filled from a method enum (`include/chem_solver.h:29-39`, `src/rosenbrock_parameters.c:8`; TS1 selects `CHEM_ROS3`, `src/ts1_bench.c:139`), a function-pointer step controller (`include/chem_solver.h:46`), a tagged-union rate type (`include/chem.h:42-58`), and generated C data in place of the `SolverBuilder` policy parameters (`micm/solver/solver_builder.hpp:41-49`).

### luna-xhigh

*Its page: [[luna-xhigh|Entrant-luna-xhigh]].*

A C11 library (`include/chem.h`) with Rosenbrock, constrained Rosenbrock (DAE) and backward Euler integrators, dense and sparse LU routines, and state, species, view and matrix utilities; Python runs only while building and testing (`README.md:3-6`). A mechanism enters as JSON or as MICM `camp-files` YAML/JSON: `tools/generate.py` writes static C tables and one accessor, `chem_generated_mechanism()` (`tools/generate.py:170-304`). For TS1, `tools/translate_ts1.py` converted MICM's `ts1_mechanism.hpp` into `config/ts1.json` (210 species, 547 reactions; `tools/translate_ts1.py:75-76,146-147`), and Make generates `build/generated/ts1.c` from it (`Makefile:47-49`). `bin/ts1_bench_cpu` reads the CSV into cell-major arrays (`src/ts1_bench.c:290-325`), makes one group per thread (`src/ts1_bench.c:328`), and runs one untimed interval per group in an OpenMP loop (`src/ts1_bench.c:336-346`). A second OpenMP loop, timed with C11's `timespec_get`, makes one library call per group that integrates all `STEPS` intervals (`src/ts1_bench.c:250-254,355-369`); it then prints the summed statistics and writes `ts1_final.csv` (`src/ts1_bench.c:387-391`).

Its solver took shape early. The first solver commit, at 09:45, already had
the species-major group layout, in the mechanism's species order, with an LU
that walked the sparsity pattern (`46bed73`). At 10:07 it added the Markowitz
ordering, the precomputed LU update list, and the clip of small negatives
(`2811c0c`); the forcing, Jacobian, factorization, solve, and error-norm
routines have not changed since. Most later commits port MICM's tests and add
the APIs they need: species, phase, and system objects; constraints and a DAE
integrator; dense and coordinate sparse LU; views and matrix storage; backward
Euler; and analytical, regression, aerosol, and external-model cases.

#### Architecture

- **Configuration:** `config/ts1.json`, with `M` marked as a third body (`tools/translate_ts1.py:66`) that becomes an air-density power on each reaction rather than a state species (`tools/generate.py:172,196-200`; `src/chem.c:148-149`), leaving 209 integrated species; `config/rate_constants_no_user_defined/` and `config/rate_constants_user_defined/` hold the two tutorial configurations, which Make also generates (`Makefile:15-18`).
- **Python tooling:** `tools/translate_ts1.py` (regular expressions over the C++ header; `tools/translate_ts1.py:55-77,151-158`); `tools/generate.py` (`from_camp` follows `camp-files`, maps reaction types and converts CAMP Troe and ternary units, `tools/generate.py:42-156`; `emit` expands integer reactant quantities and writes the tables, `:170-304`); `tools/test_cases.py`, the test runner; `environment.yml` pins Python and PyYAML (`environment.yml:5-6`).
- **C data structures:** `chem_species`, `chem_term`, `chem_rate`, `chem_reaction` and `chem_mechanism` (`include/chem.h:64-71,181-232`); `chem_rosenbrock_parameters` (`include/chem.h:299-325`); the private `chem_symbolic` (`src/chem.c:14-50`), which holds the Jacobian jobs, the permutation, a dense position map and the LU lists, and is built by `chem_symbolic_build` on every integration call (`src/chem.c:444-620,1080`).
- **Rates, forcing, Jacobian:** `chem_rate_value`, a `switch` on rate kind (`src/chem.c:65-151`), called by `chem_calculate_rates` (`src/chem.c:622-638`); `chem_add_forcing` (`src/chem.c:640-677`) and `chem_build_jacobian` (`src/chem.c:841-880`).
- **Sparse LU and solve:** `chem_markowitz_order` (`src/chem.c:376-442`), `chem_factor` (Mozart, `src/chem.c:882-919`), `chem_factor_doolittle` (`src/chem.c:921-979`), `chem_solve` (`src/chem.c:981-1009`).
- **Rosenbrock step and control:** `chem_integrate_group_steps_with_parameters` (`src/chem.c:1061-1267`), `chem_normalized_error` (`src/chem.c:1023-1046`), `chem_step_size_factor` (`src/chem.c:1048-1051`), parameter sets (`src/chem.c:184-321`).
- **Paths added for the tests:** `chem_integrate_group_with_constraints`, a Rosenbrock DAE integrator on dense per-cell matrices (`src/chem.c:1282-1514`), after a damped-Newton initialization of the algebraic species (`src/constraints.c:319-517`); `chem_integrate_group_backward_euler_with_parameters`, Newton iterations on dense per-cell Jacobians (`src/backward_euler.c:83-251`); dense and coordinate-sparse LU (`src/linalg.c:12-203`); and `src/state.c`, `objects.c`, `views.c`, `matrix.c` and `sparse_matrix.c` for MICM's state, species, view and matrix cases. The benchmark calls none of them.
- **Driver:** `src/ts1_bench.c`, linked with `libchem.a` and the generated mechanism (`Makefile:68-69`).
- **Tests:** 22 C files (7,050 lines) build 23 executables (`Makefile:246-247`). `tools/test_cases.py` (332 lines of Python) runs them, most with a case name as argument, maps each of MICM's 680 case ids to a result or an N/A reason, and prints the `<id> PASS|FAIL|N/A` lines (`tools/test_cases.py:139-322`); it also compares the 100-cell TS1 case with MICM at one and four threads (`tools/test_cases.py:23-32,111-112`). The library and benchmark are 5,267 lines (`src/`, `include/`).

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/translate_ts1.py"]
  B --> C["config/ts1.json"]
  C --> D["tools/generate.py"]
  D --> E["build/generated/ts1.c: static tables"]
  F["src/ts1_bench.c: CSV, cell-major state, OpenMP loop over groups"] -->|"one call per group"| G["src/chem.c: chem_integrate_group_steps_with_parameters"]
  E --> G
  G --> H["chem_symbolic_build: Markowitz order, fill, LU update list"]
  H --> I["transpose to species-major, chem_calculate_rates"]
  I --> J["per step: chem_add_forcing, chem_build_jacobian, chem_factor, chem_solve"]
  J -->|"next internal step"| J
  J --> K["clip small negatives at each interval end"]
  K --> L["transpose back, free"]
  L --> F
```

#### Constructs used for speed

- **Two layouts.** The public arrays are cell-major, `y[cell * species_count + species]` (`include/chem.h:434-436`; `src/ts1_bench.c:303,322`). Each integration call copies its group into species-major arrays with the cells contiguous, `y[species * cell_count + cell]`, in Markowitz order, and copies them back at the end (`src/chem.c:1099-1101,1249-1251`). Rates, parameters, the Jacobian and all work vectors follow the species-major scheme (`src/chem.c:631,657,867,1105`). This is the six Sol and Astra entries' layout, with the block as wide as the group: 1,000 cells at 10 threads. Buffers come from `calloc`, with no padding or alignment (`src/chem.c:1053-1059`).
- **Cell grouping.** One group per thread, `min(threads, cells)` balanced contiguous ranges, from `omp_get_max_threads()` or `--threads` (`src/ts1_bench.c:257-266,328,338-340`); there is no group-size option (`DESIGN.md:119-124`; `DECISIONS.md:25-27`). A group shares one step size and one error norm over all its species and cells (`src/chem.c:1121,1201-1203,1032-1044`).
- **Threading.** Two `#pragma omp parallel for schedule(static) num_threads(threads)` loops over groups in the benchmark, for the warm-up and the timed intervals, after `omp_set_dynamic(0)` (`src/ts1_bench.c:335-337,357`). Each iteration makes one library call that runs all of the group's intervals (`src/ts1_bench.c:364-365`); the library has no parallel region.
- **Vectorization.** Fifteen `#pragma omp simd` loops, all in `src/chem.c`, run over the cells of the group. On the TS1 path they cover the forcing updates (`:665,672`), the Jacobian updates (`:865,869,874`), the LU column scaling and updates (`:904,913`), the substitutions (`:989,1000,1005`), the diagonal shift (`:1147`) and the clipping (`:1242`). The flux and partial-derivative loops over cells, the pivot-reciprocal loop with its zero check, the stage vector updates, the error norm and the rate constants carry no pragma (`src/chem.c:652-660,855-862,893-900,1175-1176,1185-1186,1196-1199,1032-1043,629-637`). `restrict` marks the rate, forcing, Jacobian and error-norm arguments (`src/chem.c:625-628,644-647,845-848,1027-1029`) and the factorization's reciprocal row (`:886`), not the matrix in `chem_factor` or the arguments of `chem_solve` (`:885,981`). There is no `fma`, alignment attribute or intrinsic, and the Makefile adds no `-march` or fast-math flag (`Makefile:4,38`; `DESIGN.md:151-154`).
- **Sparse LU.** Unpivoted, in-place Mozart elimination on the shifted negative Jacobian (`src/chem.c:1145-1154`). `chem_symbolic_build` applies a diagonal Markowitz order computed in C (`src/chem.c:376-442,502-521`), fills the pattern on a dense n x n byte map (`:550-559`), numbers the nonzeros row-major in a dense n x n `size_t` map `position` (`:560-569`), and precomputes per-pivot lists of `{target, lower, upper}` offsets (`:586-618`; `:21-25`). `chem_factor` takes each pivot's reciprocal per cell into a one-row scratch, scales the column, then replays that pivot's updates (`src/chem.c:890-917`). For TS1 the ordering gives 2,359 nonzeros after fill and 6,633 update triples; these counts come from replaying `chem_symbolic_build` on the generated descriptor, not from the entry, and the 2,359 matches sol-max's generated check. The substitutions walk per-row lists and look up each entry in `position` (`src/chem.c:983-1008`). Doolittle, a run-time alternative, keeps the mechanism's species order and skips missing entries at run time (`src/chem.c:502-504,921-979`).
- **Forcing and Jacobian.** `chem_add_forcing` zeroes the forcing, then for each reaction forms the flux over cells and subtracts it from reactant rows and adds it with yields to product rows; species indices pass through the inverse permutation at each use (`src/chem.c:648-676`). `chem_build_jacobian` zeroes the Jacobian and replays precomputed jobs, one per reactant occurrence, ordered by independent species, with the other reactants' indices in a flat list (`src/chem.c:523-548,850-879`); targets come from `position` (`:867,871,876`). The third stage reuses the second stage's forcing, as the method's `new_function_evaluation` flags set (`src/chem.c:187-188,1170,1181`).
- **Step control.** MICM's three-stage method, controller and limits: step factor 0.9 / err^(1/3) clamped to [0.2, 6], a tenfold cut from the third consecutive rejection on, no growth in the step that follows an acceptance right after a rejection, and each interval starting at 1e-6 of its length (`include/chem.h:329`; `src/chem.c:184-215,1048-1051,1121,1211-1228`). A rejected step rebuilds the Jacobian, which the in-place factorization overwrote (`src/chem.c:1231`).
- **Clipping.** At the end of each interval, values between minus the species' absolute tolerance and zero are set to zero, and larger negatives are kept (`src/chem.c:1236-1246`; `DECISIONS.md:60-63`). TS1's configuration sets no absolute tolerance, so every species has the generator's default, 1e-3 mol m-3 (`tools/generate.py:234`). MICM's solver sets every negative value to zero after each solve (MICM `include/micm/solver/solver.hpp:246`).
- **Rate constants.** Computed per reaction and cell once per integration call, with libm `exp`, `pow` and `log10` (`src/chem.c:57-62,78,622-638,1113`). The benchmark's timed loop is one call per group, so one evaluation per cell falls inside the timer, as do the symbolic analysis, the allocations and the two transposes (`src/ts1_bench.c:355-368`; `src/chem.c:1080-1113,1249-1265`).
- **Memory.** Each call allocates its work arrays and symbolic lists and frees them at the end (`src/chem.c:1080,1086-1098,1253-1265`); the step loop allocates nothing (`src/chem.c:1120-1247`). An accepted step copies `ynew` into `y` (`src/chem.c:1215`). An estimate from the array sizes, not a measurement: per cell, eight species vectors (`y`, `ynew`, two forcings, `error` and three stages, 1,672 doubles), 547 rate constants, 168 custom parameters, 2,359 Jacobian entries and one scratch value, 4,747 doubles or about 38 KB. A 1,000-cell group at 10 threads then holds about 38 MB, half of it the Jacobian (18.9 MB), plus about 1.7 MB of n x n index arrays (`src/chem.c:470-475,560`); the one 10,000-cell group on one thread holds about 380 MB. Each internal step zeroes, fills, shifts and factors that Jacobian and reads it in three solves. A 32-cell group's Jacobian would be about 0.6 MB. The verification measured a 2.79-fold speed-up from 1 to 10 threads, the least of any program timed; whether the working set accounts for it is for the analysis pass to measure.
- **Code generation.** `emit` writes only `static const` tables (species, flat reactant and product terms, parameters, reactions, Taylor coefficients) and one function that returns the mechanism (`tools/generate.py:227-303`); DESIGN.md says there is "no parser or Python dependency at runtime" (`DESIGN.md:5-8`). The species order, LU lists and Jacobian jobs are computed in C on each call (`src/chem.c:444-620`).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The integrator has one internal layout, species-major with the cells contiguous (`src/chem.c:657,1101`), whose width is the group's cell count, a run-time value with no build-time default; the benchmark sets it by the thread count (`src/ts1_bench.c:328`), and DESIGN.md says there is "no independently tunable group size or fixed SIMD width" (`DESIGN.md:123-124`). The public API is cell-major, MICM's standard ordering (`include/chem.h:434-436`). The utilities `chem_matrix` and `chem_sparse_matrix` take a run-time `lanes` count and interleave values by lane, padding the last group (`include/chem_matrix.h:27-34`; `src/matrix.c:14-15`; `src/sparse_matrix.c:36-37`); the solver does not include them (`src/chem.c:1-2`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. The TS1 path factors the Jacobian array in place (`src/chem.c:1152-1154`). The dense routines give packed in-place factors or separate L and U (`chem_lu_factor_dense_in_place`, `chem_lu_factor_dense`, `src/linalg.c:46-77`), and the coordinate sparse LU stores reciprocal pivots (`src/linalg.c:119-168`; `include/chem.h:49-53`); the DAE and backward Euler paths use the dense in-place form (`src/chem.c:1418-1424`; `src/backward_euler.c:195-196`).
- **LU algorithm.** A run-time enum, `chem_lu_method` (`include/chem.h:29-32`), stored in `chem_rosenbrock_parameters` (`include/chem.h:308`) and tested in the step loop (`src/chem.c:1152-1154`) and the symbolic build, which skips the Markowitz order for Doolittle (`src/chem.c:502-508`). Zero-initialized parameters give Mozart in place (`src/chem.c:185`; `include/chem.h:30`), which the benchmark uses (`src/chem.c:1526-1528`).
- **Solver parameters.** A run-time `chem_rosenbrock_parameters` struct with up to six stages, triangular `a` and `c` coefficients, tolerances and step limits (`include/chem.h:299-325`), filled by MICM's three-stage default or by two-, four-, four-stage DA and six-stage DA sets (`src/chem.c:184-321`) and checked by `chem_rosenbrock_parameters_valid` (`src/chem.c:323-353`). The step-size controller is a fixed static function, not a pointer (`src/chem.c:1048-1051`; `DESIGN.md:137-139`). Rate types are an enum with a run-time `switch`, plus a callback kind with a context pointer for C-built mechanisms (`include/chem.h:12-24,188`; `src/chem.c:76,140-144`). The mechanism is generated data behind one global accessor, `chem_generated_mechanism` (`include/chem.h:327`).

### terra-high

*Its page: [[terra-high|Entrant-terra-high]].*

A C11 library (`include/`, 22 headers) with five Rosenbrock parameter sets, backward Euler, constraints, external models, and state, species, matrix, and sparse-matrix utilities, its integrators written over forcing and Jacobian callbacks (`README.md:10-12,33-84`; `DESIGN.md:23-31`). A mechanism enters as a CAMP configuration: `tools/config.py` reads its JSON or YAML, and `tools/generate.py` writes static C tables for the reactions, rates, and species (`DESIGN.md:15-18`), in the order MICM's builder gives them by default (`Makefile:4`; `tools/generate.py:41-77`). For TS1, `tools/import_ts1.py` converted MICM's `ts1_mechanism.hpp` into `configs/ts1/` (210 species, 547 reactions; `tools/import_ts1.py:45,84-85`), and Make generates `build/ts1.c` from it (`Makefile:171-172`). `bin/ts1_bench_cpu` reads the CSV into one storage block per cell (`bench/ts1_bench.c:151-163`) and builds one sparse plan for all cells (`bench/ts1_bench.c:166-169`). An OpenMP loop over cells computes each cell's rate constants and runs one untimed 30 s step (`bench/ts1_bench.c:174-180`); a second loop, timed with `omp_get_wtime`, runs each cell's `STEPS` calls of `chem_rosenbrock_solve` (`bench/ts1_bench.c:181-190`); the program then writes `ts1_final.csv` and the summed statistics (`bench/ts1_bench.c:191-212`).

Its TS1 path took shape in the first 20 minutes, in short turns of one commit each. A single-cell Rosenbrock solver with dense matrices came at 04:49 (`ba836da`), the TS1 translation at 04:55 (`f04c83c`), and the benchmark at 04:59 (`6cef3fb`), whose 100-cell comparison passed with dense per-cell factorization in about 15.4 s. At 05:01 a sparse plan and a generated species ordering took that run to 0.42 s, and the 10,000-cell comparison passed at 05:04, at 42.0 s against 27.4 s for MICM in the agent's runs (`35b8553`). The next 49 turns, to 07:51, port MICM's cases and add the APIs they need, among them a grouped Rosenbrock solver with a shared step that the benchmark does not use (`c052e1b`, 06:41). Three later changes are on the TS1 path: Jacobian clearing and negation limited to the plan's entries (`98e4aae`, 06:51); precomputed row and column diagonal positions in the plan, which took the agent's one-thread, 1,000-cell run from 6.26 s to 4.13 s (`b4c053a`, 08:08); and, at 08:32, MICM's reaction and species order as the generator's default, which made its output on a stiff input with the default photolysis rates identical to MICM's with clang (`c73a27a`).

#### Architecture

- **Configuration:** `configs/ts1/config.json`, `species.json`, and `reactions.json`, in which `M` is a `third body` species whose concentration is air density and which has no state variable (`DECISIONS.md:12-18`; `tools/generate.py:82-93`), leaving 209 integrated species; `rate coefficient units: SI` marks coefficients already in mole-based units (`DECISIONS.md:13-15`). The tests read the tutorial configurations from the adjacent `micm` checkout (`README.md:4-6`).
- **Python tooling:** `tools/import_ts1.py`, the TS1 translation; `tools/config.py`, the CAMP reader; `tools/generate.py` (`markowitz_order` and `reference_markowitz_order`, the stable sort of reactions by rate type, unit conversion by reaction order, and the tables; `tools/generate.py:10-63,66-77`); `tools/test_cpu.py`, the case report, and `tools/test_tutorial_programs.py`; `environment.yml`.
- **C data structures:** `ChemMechanism`, `ChemReaction`, and `ChemProduct` (`include/chem.h`); `ChemRosenbrockMethod` and `ChemRosenbrockOptions`, with the sparse plan, the LU algorithm, and a factor-out-of-place flag (`src/rosenbrock.c:27-137`); the opaque `ChemSparsePlan`, row and column index lists with each row's and column's diagonal position (`src/sparse.c:7-12`).
- **Rates, forcing, Jacobian:** `chem_rates_parameterized` (`src/rates.c`); `chem_rhs` and `chem_accumulate_jacobian` (`src/chem.c:4-42`), reached through the benchmark's two callbacks (`bench/ts1_bench.c:111-118`).
- **Sparse LU and solve:** `chem_sparse_plan_create` and `chem_sparse_plan_from_pattern` (fill and lists, `src/sparse.c:39-88`), `chem_sparse_factor` (`src/sparse.c:90-110`), `chem_sparse_factor_doolittle` (`src/sparse.c:118-148`), `chem_sparse_solve` (`src/sparse.c:157-178`); dense alternatives in `src/linear.c`.
- **Rosenbrock step and control:** `chem_rosenbrock_solve`, one system of n variables through callbacks (`src/rosenbrock.c:139-272`); `chem_rosenbrock_normalized_error` (`src/rosenbrock.c:109-125`); the parameter sets and defaults (`src/rosenbrock.c:27-137`); the grouped solver, which forms a block-diagonal system over the cells (`src/rosenbrock_group.c`; `DECISIONS.md:59-65`).
- **Paths added for the tests:** backward Euler (`src/backward_euler.c`), constraints and their projection (`src/constraint.c`, `src/constraint_init.c`), runtime Markowitz reordering (`src/reorder.c`), state, species, process, model, rate-store, matrix, and sparse-matrix utilities (`src/state.c`, `src/species.c`, `src/process.c`, `src/matrix.c`, `src/sparse_matrix.c`, and others). The benchmark calls none of them.
- **Driver:** `bench/ts1_bench.c`, compiled with `build/ts1.c` and `build/libchem.a` (`Makefile:193-194`).
- **Tests:** 61 C files (5,467 lines, in `tests/` and `examples/`) build 57 programs, which `make test-cpu` builds before running `tools/test_cpu.py` (`Makefile:214-216`). The report maps each of MICM's case ids to one program in a fixed table and prints the id as PASS when that program exits 0 (`tools/test_cpu.py:9-293,316-324`): 675 ids share 47 exit statuses. `make check` adds focused tests, among them a 100-cell TS1 comparison with MICM (`Makefile:197-199`). The library and benchmark are 4,057 lines (`src/`, `include/`, `bench/`).

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/import_ts1.py"]
  B --> C["configs/ts1/*.json"]
  C --> D["tools/config.py, tools/generate.py --reference-order: MICM's order"]
  D --> E["build/ts1.c: static tables"]
  F["bench/ts1_bench.c: CSV, one storage block per cell"] --> G["chem_sparse_plan_create: fill, row and column lists, shared"]
  E --> G
  G --> H["omp parallel for over cells: rate constants, one untimed solve"]
  H --> I["timed omp parallel for over cells: STEPS calls of chem_rosenbrock_solve"]
  I --> J["each call: calloc work arrays; per step: rhs; per attempt: jac, negate, factor, three stages"]
  J -->|"next internal step"| J
  J --> K["clamp negatives, free work arrays"]
  K --> I
```

#### Constructs used for speed

- **One cell per solve.** Each cell has one storage block for its state, custom parameters, and rate constants, `storage[cell*(209 + 168 + 547) + ...]` (`bench/ts1_bench.c:152,156-158`), and each call of `chem_rosenbrock_solve` integrates one cell with its own step size and error norm through the benchmark's callbacks (`bench/ts1_bench.c:111-118,186`). DESIGN.md says "Each cell currently owns independent solver state and error control" (`DESIGN.md:45-47`).
- **Dense storage with a symbolic plan.** The Jacobian and the factorization share one dense n × n array, `a[row*n + column]`, 209 × 209 for TS1, in the call's work block; the plan holds each row's columns and each column's rows, with the diagonal positions (`src/rosenbrock.c:170-175`; `src/sparse.c:7-12,57-72`). Only the plan's entries are cleared, negated, and factored (`src/sparse.c:24-37,90-110`).
- **Allocation inside the timer.** Each call `calloc`s an n-byte mask and a work block of n² + 10n doubles, 45,771 for TS1 (about 366 KB), and frees both before returning (`src/rosenbrock.c:167-175,269-270`): one million pairs at 10,000 cells and 100 steps.
- **Threading.** Two `#pragma omp parallel for schedule(runtime)` loops over cells in the benchmark, for the warm-up and the timed steps, static unless `OMP_SCHEDULE` is set (`bench/ts1_bench.c:170-174,182`). Each iteration runs all of a cell's steps; the library has no parallel region.
- **Vectorization.** None explicit: no `omp simd`, `fma`, alignment attribute, or intrinsic; `restrict` marks the arguments of the forcing and Jacobian kernels (`src/chem.c:4-5,22-23`). The Makefile adds no `-march` or fast-math flag (`Makefile:2,5`).
- **Sparse LU.** Unpivoted, in-place Mozart elimination on the negated Jacobian with 1/(h γ) added to the diagonal (`src/rosenbrock.c:198-216`). `chem_sparse_plan_from_pattern` marks the Jacobian pattern and every diagonal on a dense n × n byte map, adds the fill for the generated order, and lists each row's columns and each column's rows (`src/sparse.c:39-77`), once for all cells. `chem_sparse_factor` takes each pivot's reciprocal, scales the column below the diagonal, then for each entry right of the diagonal updates every row below it, addressing the dense array directly (`src/sparse.c:90-110`); no operation list is precomputed. The substitutions walk each row's list on either side of its diagonal (`src/sparse.c:157-178`). For TS1, MICM's order gives 2,381 entries after fill and 6,986 updates per factorization, replayed from the generated `build/ts1.c`. Doolittle, by list intersection, and an out-of-place copy are run-time options (`src/sparse.c:111-155`; `src/rosenbrock.c:208-216`).
- **Species and reaction order.** `--reference-order`, the default (`Makefile:4`), sorts the reactions stably by rate type as MICM's process builder does, then applies MICM's diagonal Markowitz selection to the unshifted Jacobian, with no diagonal for species that are never reactants and MICM's unsigned arithmetic emulated (`tools/generate.py:41-77`): "The reference uses unsigned indices. A negative product wraps above every nonnegative cost" (`tools/generate.py:53-54`). `--reorder` applies the ordering with every diagonal present, as terra-max's and terra-xhigh's generators do (`tools/generate.py:10-38`; `DESIGN.md:55-61`).
- **Forcing and Jacobian.** `chem_rhs` zeroes the forcing, then for each reaction forms the flux, subtracts it from reactant rows, and adds it with yields to product rows (`src/chem.c:4-20`). The Jacobian callback clears the plan's entries and `chem_accumulate_jacobian` adds each reactant's partial derivative at `row*n + column` (`bench/ts1_bench.c:113-118`; `src/chem.c:22-42`). The forcing is evaluated once per step and the Jacobian once per attempt, as MICM recomputes it after a rejection (`src/rosenbrock.c:190,197-199`). The third stage reuses the second stage's forcing (`src/rosenbrock.c:53,230-231`).
- **Step control.** MICM's three-stage method, controller, and limits: factor 0.9 / err^(1/3) clamped to [0.2, 6], a tenfold cut from the third consecutive rejection on, no growth after a rejection, a first step of 1e-6 of the interval, and at most 1,000 steps (`src/rosenbrock.c:39-55,127-137,176-189,250-262`). A Jacobian update is counted once per step, as MICM counts it (`src/rosenbrock.c:193-195`; `DESIGN.md:199-201`).
- **Clamping.** At the end of each call, every negative value outside algebraic rows is set to zero (`src/rosenbrock.c:265-268`), as MICM's solver does (MICM `include/micm/solver/solver.hpp:246`).
- **Rate constants.** Computed per cell in the warm-up loop, before the timer, with the air density p/(R T) (`bench/ts1_bench.c:176-178`).
- **Code generation.** The generator writes only tables: species names and a catalog, custom labels and defaults, default conditions, initial values, air orders, rate multipliers, the reactant and product arrays, the reactions, and the rates (`tools/generate.py:212-234`). DESIGN.md calls the symbolic plan "mechanism-generic" (`DESIGN.md:47-49`).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The benchmark's solver works on one cell, with a dense n × n value array and no vector width (`src/rosenbrock.c:139-175`). The grouped solver forms a block-diagonal system over its cells and "allocates a dense global Jacobian, making it suitable for small groups" (`DECISIONS.md:59-65`). `ChemMatrix` takes a run-time group width, row-major when it is zero, and "the current solver keeps its existing per-cell layout" (`DESIGN.md:123-128`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. A run-time flag, `factor_out_of_place`, factors the assembled matrix in place or copies it to a separate buffer (`src/rosenbrock.c:173,208-216`; `DESIGN.md:175-177`); the benchmark uses the default, in place.
- **LU algorithm.** A run-time enum in the options, `CHEM_LU_MOZART` (the default) or `CHEM_LU_DOOLITTLE`, tested at each factorization, for the sparse plan and the dense path (`src/rosenbrock.c:132,157,208-216`). DESIGN.md says a replacement linear solver needs its own factor and solve for the plan, an enum value, and connections "at the factor/solve calls in both integrators" (`DESIGN.md:76-80`).
- **Solver parameters.** A run-time `ChemRosenbrockMethod` with up to six stages and packed coefficients, filled by the five parameter-set constructors (`src/rosenbrock.c:27-107`), and a `ChemRosenbrockOptions` struct with tolerances, step limits, the plan, the LU choice, and constraints (`src/rosenbrock.c:127-137`). The step-size controller is written into `chem_rosenbrock_solve` (`src/rosenbrock.c:250-262`; `DESIGN.md:186-191`). Rate types are an enum with a run-time switch, plus callback rates bound by label (`DESIGN.md:69-74`). The forcing and Jacobian reach the integrator as function pointers with a context (`src/rosenbrock.c:139-142`); the mechanism is generated data under one name, `generated_mechanism` (`bench/ts1_bench.c:13`).

### terra-xhigh

*Its page: [[terra-xhigh|Entrant-terra-xhigh]].*

A C11 library (`include/chem.h`, with matrix, sparse, state, constraint, and solver-builder headers) with five Rosenbrock parameter sets, backward Euler, constraints, and external-model callbacks; the runtime is C11 and loads neither Python nor MICM (`README.md:14-17`; `DESIGN.md:42-43,59`). A mechanism enters as a tutorial-style JSON or YAML configuration: `tools/mechanism.py` reads and validates it, and `tools/generate.py` writes immutable C tables after a minimum-degree species ordering (`DESIGN.md:7-16`; `tools/generate.py:17-45,141-174`). For TS1, `tools/import_ts1.py` converted MICM's `ts1_mechanism.hpp` into `configs/ts1/` (210 species, 547 reactions; `tools/import_ts1.py:31-37`), and Make generates `build/ts1.c` from it (`Makefile:36-37`). `bin/ts1_bench_cpu` reads the CSV into one record per cell, computing each cell's rate constants as it reads (`src/ts1_bench.c:98-122`), then opens one parallel region in which each thread creates a solver workspace and an `omp for` over the cells runs one untimed 30 s step (`src/ts1_bench.c:176-184`). After a barrier, a second `omp for`, timed with `omp_get_wtime`, runs each cell's `STEPS` calls of `chem_rosenbrock_solve` (`src/ts1_bench.c:185-198`); the program then writes `ts1_final.csv` and the summed statistics (`src/ts1_bench.c:201-204`).

Its TS1 path took shape in its first 45 minutes. The first commits, at 01:46 and 01:54, had the configuration pipeline, the rate, forcing, and Jacobian kernels, a single-cell three-stage Rosenbrock solver with a dense Jacobian and a symbolic sparse pattern, and the benchmark (`696a8fe`, `409e950`); the 100-cell comparison with MICM passed at 01:50, and at 01:54 a minimum-degree species ordering took the agent's 100-cell run from about 3.5 s to 0.78 s. The first 10,000-cell comparison passed at 02:19, at 86.5 s against 28.0 s for MICM in the agent's runs. At 02:20–02:22 (`19da347`) it precomputed the row and column lists for the substitutions and cleared only the pattern's Jacobian entries, and its next 10,000-cell run took 30.0 s. The commits from 02:27 to 04:12 port MICM's cases and add the APIs they need, including a grouped Rosenbrock solver with a shared step that the benchmark does not use (`ba962ca`, 03:35). The goal then started a second turn, which audited the coverage: it shared backward Euler's step control across a group's cells, ran three constraint-layout cases and the stiff analytical cases through grouped layouts, and moved the benchmark's default temperature and pressure into the generated configuration (`6da7385` to `1571c1f`, 04:17–04:25).

#### Architecture

- **Configuration:** `configs/ts1/config.json`, `species.json`, and `reactions.json`, in which `M` is a `third body` species that contributes air density to the rates and has no state variable (`DECISIONS.md:6-12`; `tools/generate.py:49,52`; `src/chem.c:158-161`), leaving 209 integrated species; `rate units: mol m-3` marks coefficients already in SI units (`DECISIONS.md:16-20`; `tools/generate.py:121-124`); the tutorial configurations are in `tests/tutorial_configs/`.
- **Python tooling:** `tools/import_ts1.py`, the TS1 translation; `tools/mechanism.py`, the reader and validator; `tools/generate.py` (`reorder_species`, `compile_mechanism`, which maps reaction types and converts units by reaction order, and `emit`, which writes the tables with every number as a hexadecimal floating literal; `tools/generate.py:10-14,17-45,48-142,145-174`); `tools/test_cpu.py`, the case report; `environment.yml`.
- **C data structures:** `ChemMechanism`, `ChemReaction`, `ChemTerm`, and `ChemConditions` (`include/chem.h:14-40`); `ChemRosenbrockParameters`, with an enum choosing the LU algorithm (`include/chem.h:67-77`); the opaque `ChemWorkspace`, which holds one cell's dense matrices, stage vectors, pattern, and index lists (`src/rosenbrock.c:23-36`).
- **Rates, forcing, Jacobian:** `chem_rate_constants_with_callbacks`, a `switch` on rate kind that folds third bodies and parameterized species into each rate (`src/chem.c:84-166`); `chem_forcing` (`src/chem.c:168-188`) and `chem_jacobian_add` (`src/chem.c:196-221`).
- **Sparse LU and solve:** `finalize_pattern` (fill and lists, `src/rosenbrock.c:158-179`), the static `factor` (Mozart or Doolittle, `src/rosenbrock.c:287-331`), and `substitute` (`src/rosenbrock.c:333-347`).
- **Rosenbrock step and control:** `chem_rosenbrock_solve`, the single-cell integrator the benchmark calls (`src/rosenbrock.c:561-635`); `chem_rosenbrock_solve_group`, the grouped one with a shared step (`src/rosenbrock.c:637-724`); `chem_rosenbrock_normalized_error` (`src/rosenbrock.c:116-131`); the parameter sets (`src/rosenbrock.c:38-114`).
- **Paths added for the tests:** backward Euler (`src/rosenbrock.c:726-860`), constraint projection (`src/rosenbrock.c:497-559`), constraint kernels and adapters (`src/constraint.c`, `src/constraint_matrix.c`), dense and sparse matrix utilities (`src/matrix.c`, `src/sparse.c`), state, rate store, solver builder, and Jacobian verification (`src/state.c`, `src/rate_store.c`, `src/solver.c`, `src/jacobian_verify.c`), and a C diagonal Markowitz routine (`src/rosenbrock.c:412-434`). The benchmark calls none of them.
- **Driver:** `src/ts1_bench.c`, linked with `build/ts1.o` and `build/libchem.a` (`Makefile:82-83`).
- **Tests:** 32 C files (4,209 lines) build 29 programs. `tools/test_cpu.py` (66 lines of Python) runs 25 of them, each printing `<id> 1|0` for its cases, ANDs one more program's exit status into `BackwardEuler.CanCallSolve`, compares eight tutorial programs' output with MICM's, and prints the `<id> PASS|FAIL|N/A` lines (`tools/test_cpu.py:10-66`). The library and benchmark are 2,865 lines (`src/`, `include/`).

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/import_ts1.py"]
  B --> C["configs/ts1/*.json"]
  C --> D["tools/mechanism.py, tools/generate.py: minimum-degree order"]
  D --> E["build/ts1.c: static tables"]
  F["src/ts1_bench.c: CSV, one record per cell, rate constants"] --> G["omp parallel: one chem_workspace_create per thread: pattern, fill, lists"]
  E --> G
  G --> H["omp for over cells: one untimed chem_rosenbrock_solve"]
  H --> I["timed omp for over cells: STEPS calls of chem_rosenbrock_solve"]
  I --> J["per step: chem_forcing, clear_jacobian, chem_jacobian_add; per attempt: factor, three stages"]
  J -->|"next internal step"| J
  J --> K["clamp negatives at the end of each call"]
  K --> I
```

#### Constructs used for speed

- **One cell per solve.** Each cell has its own record, with its state `y[cell*209 + species]`, rate constants `rates[cell*547 + reaction]`, and conditions (`src/ts1_bench.c:13,164-168`), and each call of `chem_rosenbrock_solve` integrates one cell with its own step size and error norm (`src/rosenbrock.c:561-635`). DECISIONS.md says this "allows parallel work without shared mutable solver state, at the cost of repeated scalar work" (`DECISIONS.md:21-24`). There is no group-size option (`DESIGN.md:90-92`).
- **Dense storage with a symbolic pattern.** The workspace's Jacobian and factorization array are dense n × n arrays, `a[row*n + column]`, 209 × 209 for TS1, with an n × n byte pattern and four n × n `size_t` lists, about 2.1 MB per workspace, one workspace per thread (`src/rosenbrock.c:133-156`; `src/ts1_bench.c:178`). Only the pattern's entries are cleared, copied, and factored (`src/rosenbrock.c:265-300`).
- **Threading.** One parallel region in the benchmark, with an `omp for schedule(runtime)` over cells for the warm-up and one for the timed steps, static unless `OMP_SCHEDULE` is set, and reductions for the statistics (`src/ts1_bench.c:174-198`). Each iteration runs all of a cell's steps; the library has no parallel region.
- **Vectorization.** None explicit: `src/` and `include/` have no `omp simd`, `restrict`, `fma`, alignment attribute, or intrinsic, and the Makefile adds no `-march` or fast-math flag. Innermost loops run over one cell's species or one pivot's lists (`src/rosenbrock.c:292-347,590-613`).
- **Sparse LU.** Unpivoted, in-place Mozart elimination on a copy of the negative Jacobian with 1/(h γ) added to the diagonal (`src/rosenbrock.c:287-300`; `src/internal.h:4-7`); the Jacobian stays in `jacobian`. `finalize_pattern` adds the fill for an unpivoted elimination in the generated order and lists each pivot's lower rows and upper columns, and each row's lower and upper columns (`src/rosenbrock.c:158-179`), once per workspace. `factor` takes each pivot's reciprocal, scales the column below it, then for each upper column updates every lower row, addressing the dense array directly (`src/rosenbrock.c:316-330`); no operation list is precomputed. The substitutions walk the row lists (`src/rosenbrock.c:333-347`). For TS1 the ordering gives 2,359 entries after fill and 6,633 updates per factorization, as for terra-max; these come from replaying the pattern on the generated `build/ts1.c`. Doolittle, a run-time alternative chosen by enum, tests the pattern for each product (`src/rosenbrock.c:301-315`).
- **Species reordering.** `reorder_species`, applied to every generated mechanism, is a minimum-degree ordering of the Jacobian graph with every diagonal present and ties to the lowest index, the graph updated with the pivot's fill (`tools/generate.py:17-45,141`); DESIGN.md calls it "a diagonal minimum-degree species ordering" (`DESIGN.md:14-16`).
- **Forcing and Jacobian.** `chem_forcing` zeroes the forcing, then for each reaction forms the flux, subtracts it from reactant rows, and adds it with yields to product rows (`src/chem.c:168-188`). Each step clears the pattern's Jacobian entries and `chem_jacobian_add` adds each reactant's partial derivative to the reactant and product rows at `row*n + column` (`src/rosenbrock.c:265-275,583`; `src/chem.c:196-221`). The third stage reuses the second stage's forcing (`src/rosenbrock.c:41,602`).
- **Step control.** MICM's three-stage method, controller, and limits: factor 0.9 / err^(1/3) clamped to [0.2, 6], a tenfold cut from the third consecutive rejection on, no growth after a rejection, a first step of 1e-6 of the interval, and at most 1,000 steps (`src/rosenbrock.c:38-56,572-579,617-630`). A rejected step keeps the Jacobian, since the factorization works on a copy, and counts a Jacobian update as MICM does (`src/rosenbrock.c:624-630`).
- **Clamping.** At the end of each call, every negative value outside algebraic rows is set to zero (`src/rosenbrock.c:633`), as MICM's solver does (MICM `include/micm/solver/solver.hpp:246`).
- **Rate constants.** Computed per cell while the CSV is read, before the parallel region and the timer, with libm `exp`, `pow`, and `log10` (`src/ts1_bench.c:117`; `src/chem.c:84-166`).
- **Memory.** Each thread's workspace is allocated once, before the warm-up (`src/ts1_bench.c:178`); `chem_rosenbrock_solve` allocates nothing, and an accepted step copies the trial state into `y` (`src/rosenbrock.c:620`). Per cell the benchmark holds 209 concentrations and 547 rate constants, about 6 KB (`src/ts1_bench.c:165-166`).
- **Code generation.** `emit` writes only `static const` tables (species and parameter names, parameterized species, initial values, reactant and product terms, reactions with their rate parameters) and two symbols, the mechanism and its initial conditions (`tools/generate.py:145-174`).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The benchmark's solver works on one cell, with a dense n × n Jacobian and no vector width (`src/rosenbrock.c:133-156`). The grouped integrator takes an array of per-cell workspaces and shares one step size across them (`src/rosenbrock.c:637-719`). The utilities in `matrix.h` and `sparse.h` take a run-time group width and pad partial groups (`DESIGN.md:18-23,90-95`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. The solver factors a copy of the Jacobian, so its LU is separate from the Jacobian and in place within its own array (`src/rosenbrock.c:287-300`); `chem_linear_factor` and `chem_linear_factor_in_place` expose both forms for the tests (`src/rosenbrock.c:365-395`).
- **LU algorithm.** A run-time enum in the solver parameters, `CHEM_LU_MOZART` or `CHEM_LU_DOOLITTLE`, tested in `factor` (`src/rosenbrock.c:287-331`); DESIGN.md says the variants are selected "by enum, rather than through a solver callback" (`DESIGN.md:87-88`).
- **Solver parameters.** A run-time `ChemRosenbrockParameters` struct with up to six stages, coefficients, tolerances, an optional per-species absolute tolerance array, and step limits, filled by the five parameter-set constructors (`src/rosenbrock.c:38-114`; `DESIGN.md:72-75`). The step-size controller is written into both integrators (`DESIGN.md:81-83`). Rate types are an enum with a run-time `switch`, plus callback rates (`src/chem.c:94-157`). The mechanism is generated data under a chosen symbol, `generated_mechanism` for TS1 (`tools/generate.py:171,181`; `src/ts1_bench.c:11-12`).

### luna-max

*Its page: [[luna-max|Entrant-luna-max]].*

A C11 library (`include/kinetics.h`) with Rosenbrock and backward Euler integrators, DAE constraints, and state, species and matrix utilities, linking only libc, libm and OpenMP (`README.md:3-6,53-56`). A mechanism enters as JSON or as MICM `camp-files` YAML/JSON: `tools/generate_c.py` writes static C tables that end in one `const chem_mechanism chem_model` (`tools/generate_c.py:43-151,293-339`). For TS1, `tools/translate_ts1.py` converted MICM's `ts1_mechanism.hpp` into `mechanisms/ts1.json` (210 species, 547 reactions; `tools/translate_ts1.py:43-44,101-102`), and `make cpu` generates `build/ts1_model.c` from it (`Makefile:43-44`). `bin/ts1_bench_cpu` reads the CSV into cell-major arrays (`src/benchmark.c:305-323`) and creates one `chem_solver` for all cells, which computes the rate constants (`src/benchmark.c:324-326`; `src/solver.c:844-853`). It runs one untimed `chem_solver_step` (`src/benchmark.c:331`), then times `STEPS` calls of it with `omp_get_wtime` (`src/benchmark.c:216,335-350`); each call runs an OpenMP loop over cell groups inside the library (`src/solver.c:980`). It then writes `ts1_final.csv` (`src/benchmark.c:351`).

#### Architecture

- **Configuration:** `mechanisms/ts1.json`, with `M` a third body that has no state column (`tools/translate_ts1.py:39`; `tools/generate_c.py:197`; `DECISIONS.md:7-10`); `examples/` holds the two tutorial configurations and Robertson (`README.md:45-47`).
- **Python tooling:** `tools/translate_ts1.py` (regular expressions over the C++ header, no MICM build; `tools/translate_ts1.py:1-6`); `tools/generate_c.py` (`read_config` follows `camp-files`, expands integer reactant quantities and branched reactions, and converts Troe and ternary units, `tools/generate_c.py:43-151`; `markowitz_order`, `:165-192`; `compile_model`, `:195-339`); `environment.yml` pins Python and PyYAML.
- **C data structures:** `chem_reaction`, `chem_mechanism` and `chem_sparse_pattern` (`include/kinetics.h:71-109,160-170`); the opaque `chem_solver` holds rates, work vectors and LU workspace for all cells (`src/solver.c:18-36`); `chem_make_pattern` builds the sparsity, fill, CSR and CSC indices and a dense position map (`src/solver.c:93-190`).
- **Rates, forcing, Jacobian:** `chem_rate_constant`, a `switch` on rate kind (`src/kinetics.c:24-114`), and `chem_effective_rate_constant`, which multiplies in air density once per third body (`src/kinetics.c:116-125`); `evaluate_rhs` computes forcing and negative Jacobian for one cell (`src/solver.c:247-324`).
- **Sparse LU and solve:** `factor` and `solve_lu` (`src/solver.c:326-382`), behind default callbacks (`src/solver.c:384-399`).
- **Rosenbrock step and control:** `solve_group` (`src/solver.c:644-797`), `chem_normalized_error` (`src/solver.c:50-81`), `default_step_factor` (`src/solver.c:401-406`), parameter sets (`src/solver.c:408-604`); `chem_solver_step` runs the groups, then clamps (`src/solver.c:939-1029`).
- **Driver:** `src/benchmark.c`, linked with `kinetics.o`, `matrix.o`, `constraint.o`, `solver.o` and the model only (`Makefile:33`); `state.c`, `species.c`, `system.c` and `backward_euler.c` serve the wider API and the tests.

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/translate_ts1.py"]
  B --> C["mechanisms/ts1.json"]
  C --> D["tools/generate_c.py (Markowitz order)"]
  D --> E["build/ts1_model.c: chem_model tables"]
  E --> F["src/solver.c chem_solver_create: pattern, fill, rates"]
  G["src/kinetics.c: rate formulas"] --> F
  F --> H["src/solver.c chem_solver_step: OpenMP loop over groups"]
  H --> I["solve_group: per cell evaluate_rhs, factor, solve_lu"]
  I -->|"next internal step"| I
  I --> J["chem_solver_step: serial clamp"]
  K["src/benchmark.c: CSV, timing, ts1_final.csv"] -->|"STEPS calls"| H
```

#### Constructs used for speed

- **Cell-major layout.** Concentrations are `y[cell * n + species]`, one row per cell, held by the caller (`src/benchmark.c:197,320`; `include/kinetics.h:230`); rates are `rates[cell * nr + reaction]`, and the nine work vectors are `[vector][cell][species]` (`src/solver.c:14,32-33,83-86,850`). This is MICM's standard ordering, not the species-major layout of the other six. Buffers come from `malloc`, with no padding or alignment (`src/solver.c:837-839`).
- **Cell grouping.** Without `--group-size` there is one group per thread, from `omp_get_max_threads()` or `--threads` (`src/solver.c:823,829-832`; `src/benchmark.c:297-298`), each a balanced contiguous range of cells (`src/solver.c:983-988`): 1,000 cells per group for 10,000 cells at 10 threads. `--group-size G` gives fixed groups (`src/benchmark.c:277-283`). A group shares one step size and one error norm (`src/solver.c:661,752-755`); DECISIONS.md says the default matches "the benchmark reference behavior" (`DECISIONS.md:32-34`).
- **Threading.** The only OpenMP loop is in the library: `#pragma omp parallel for schedule(static) num_threads(s->thread_count)` over groups in `chem_solver_step` (`src/solver.c:979-996`), so each of the benchmark's `STEPS` calls opens a parallel region (`src/benchmark.c:336-338`). Each thread takes its LU workspace by `omp_get_thread_num()` (`src/solver.c:655-656,839,991`). Statistics are summed and negative concentrations clamped serially after the loop (`src/solver.c:997-1025`).
- **No explicit vectorization.** `src/` and `include/` have no `omp simd`, `restrict`, alignment attribute or intrinsic, and the Makefile adds no `-march` or fast-math flag (`Makefile:2,26`). Innermost loops run within one cell: over a reaction's reactants and products (`src/solver.c:262-285`), a pivot row (`src/solver.c:345-352`), or the species of a stage update (`src/solver.c:714-735,739-750`); the error norm loops over cells, then species, as scalars (`src/solver.c:67-79`).
- **One cell at a time.** For each cell of a group, `solve_group` assembles forcing and Jacobian, factors, and runs every stage before moving to the next cell (`src/solver.c:686-751`); the Jacobian and LU occupy two `nnz`-long per-thread buffers reused for every cell (`src/solver.c:655-656`). Only the error norm and the step decision span the group (`src/solver.c:752-793`).
- **Sparse LU.** Unpivoted right-looking elimination after symbolic fill on a dense n x n byte map (`src/solver.c:102,118-127`). `factor` copies the negative Jacobian into the LU buffer and adds `alpha` to the diagonal (`src/solver.c:330-332`). For each pivot it walks the CSC column and the CSR row, skipping entries on the wrong side of the pivot, divides by the pivot, and finds every target through `position`, a dense n x n `size_t` map (`src/solver.c:136,178,337-352`); no operation list is precomputed. The substitutions walk each CSR row and skip the other triangle (`src/solver.c:363-381`).
- **Fused multiply-add.** The LU update and both substitutions call `fma` (`src/solver.c:350-351,368,378`), commented "Preserve small Schur complements when stiff reversible paths make the product and updated matrix entry nearly cancel" (`src/solver.c:348-349`); the agent's second turn made this change.
- **Species reordering.** `tools/generate_c.py` computes a diagonal Markowitz order from the reaction graph and emits the species in that order (`tools/generate_c.py:165-192,198-199`; `DECISIONS.md:28-31`); the C library uses the order it is given.
- **Forcing and Jacobian.** `evaluate_rhs` zeroes both outputs, then walks the reactions: the flux is the rate times the reactant concentrations, subtracted from reactants and added with yields to products, and each reactant's partial derivative is added through `position` lookups (`src/solver.c:255-287`). A stage whose `new_function_evaluation` flag is 0 copies the previous stage's forcing (`src/solver.c:703-704,726-727`).
- **Rate constants.** Computed per cell and reaction in `chem_solver_create` (`src/solver.c:844-853`), with libm `exp`, `pow` and `log10` (`src/kinetics.c:15-21,32-33`) and a `pow` of air density for third bodies (`src/kinetics.c:124`). The benchmark creates the solver before the warm-up, and `chem_solver_step` does not recompute them (`src/benchmark.c:325-331`; `DESIGN.md:8-10`).
- **Memory.** `chem_solver_create` allocates the rates, nine work vectors for all cells and the per-thread LU workspace (`src/solver.c:837-839`). Each `chem_solver_step` `calloc`s and frees two per-group arrays for statistics and status (`src/solver.c:972-973,1026-1027`); the per-cell code allocates nothing on the TS1 path (its `malloc` runs only with constraints, `src/solver.c:288-295`). An accepted step copies `ynew` back into `y` cell by cell (`src/solver.c:775-776`).
- **Code generation.** `compile_model` emits only `static const` tables (species, reactions, flat reactant, product and yield arrays, coefficients, custom parameters) and one `const chem_mechanism chem_model` (`tools/generate_c.py:293-339`); DESIGN.md says "generated files contain data only" (`DESIGN.md:100-101`).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` (standard ordering) or `VectorMatrix<T, L>` by template argument. The solver has one layout, cell-major, the standard ordering (`src/solver.c:32-33,687`; `include/kinetics.h:230`), and no vector width: the run-time `cell_group_size` (`src/solver.c:803,829-832`) sets only which cells share a step size, and it has no build-time default; 0, the benchmark's default, means one group per thread (`src/benchmark.c:261`). The utility `chem_sparse_matrix` takes a run-time `lanes` count and interleaves values by lane (`include/matrix.h:43-54`; `src/matrix.c:257-262`), and `chem_matrix_view` takes run-time row and column strides (`include/matrix.h:7-13`); the solver uses neither (`DESIGN.md:20-23`).
- **LU storage.** MICM chooses separate or in-place LU by policy class. The solver packs L and U in one array, apart from the Jacobian: `factor` copies the Jacobian before factoring it (`src/solver.c:326-332`). The dense utilities give separate L and U (`chem_lu_decompose_dense`, `src/matrix.c:524-556`) or an in-place factor (`chem_lu_factor_dense`, `src/matrix.c:558-577`), used by backward Euler and the constraint projection (`src/backward_euler.c:97-98`; `src/constraint.c:552-553`).
- **LU algorithm.** No enumeration and no Doolittle variant: a function-pointer pair, `factor` and `solve` in `chem_rosenbrock_parameters` (`include/kinetics.h:174-181,208-210`), defaults to the built-in elimination (`src/solver.c:448-449,657-658`), and a test replaces it (`tests/test_cpu.c:2273-2274`). MICM's `lu_decomposition_*`, `linear_solver` and `linear_solver_in_place` cases all run one dense-LU test (`tests/test_cpu.c:4313-4316`).
- **Solver parameters.** A run-time `chem_rosenbrock_parameters` struct with up to six stages, tolerances, step limits and a `controller` function pointer (`include/kinetics.h:172-173,183-211`), filled by `chem_rosenbrock_default`, MICM's three-stage method (`DESIGN.md:40`), or by two-, four- and six-stage variants (`src/solver.c:408-604`); the benchmark uses the default (`src/benchmark.c:324`). Rate types are an enum with a run-time `switch` (`include/kinetics.h:8-21`; `src/kinetics.c:30`), and the mechanism is generated data under one global name, `chem_model` (`include/kinetics.h:120-121`).

### luna-high

*Its page: [[luna-high|Entrant-luna-high]].*

A C11 library (`include/chemistry.h`) with Rosenbrock, constrained Rosenbrock (DAE) and backward Euler integrators, and state, species, matrix-view and sparse-matrix utilities; Python runs only at build time, and the executable links only the C library, libm and OpenMP (`README.md:3-6`). It is the run's second attempt; the first was stopped on 2026-10-16 ([[Tier 1 Results|Tier-1-Results]]). A mechanism enters as normalized JSON or as MICM `camp-files` JSON/YAML, which `tools/read_config.py` normalizes (`tools/read_config.py:21-90`); `tools/generate_c.py` writes static C tables that end in one `const chem_mechanism chem_generated_mechanism` (`tools/generate_c.py:119-226`). For TS1, `tools/import_ts1.py` converted MICM's `ts1_mechanism.hpp` into `mechanisms/ts1.json` (210 species, 547 reactions; `tools/import_ts1.py:51-52,88-89`), and Make generates `generated/ts1.c` from it (`Makefile:36-37`). `bin/ts1_bench_cpu` reads the CSV into cell-major arrays (`src/main.c:246-280`), makes one group per thread (`src/main.c:291-292`), creates one solver workspace per group (`src/main.c:294-307`), and runs one untimed interval per group in an OpenMP loop (`src/main.c:308-320`). A second OpenMP loop, timed with C11's `timespec_get`, calls `chem_rosenbrock3_solve_group_with_workspace` once per group and step (`src/main.c:187-191,329-349`); the program then prints the summed statistics and writes `ts1_final.csv` (`src/main.c:350-387`).

Its TS1 path took shape in the first two hours. The first solver commit, at
14:51, integrated each cell separately, with its own step size, in work arrays
allocated on every call, with dense n x n matrices and an LU that walked the
sparsity pattern (`d14e833`); reusable workspaces followed at 14:54
(`f3ed1db`). From 15:03 to 15:38, the run log records, its 10,000-cell
comparison with MICM failed on the same 2,185 of 2,110,000 values after each
of five changes, among them the generator's Markowitz species order and the
cells' pressure in the rate constants (`8053dea`), the operation order of the
falloff rates (`026f865`), and one step size and error norm per group
(`fe195af`). At 16:02 it added MICM's clamp of negative values at the end of
each call (`bac73f8`), and the comparison passed at 16:09. Later commits port
MICM's tests and add the APIs they need (constraints and a DAE integrator,
backward Euler, dense LU and linear solves, matrix and sparse-matrix views,
state, species, phase and system records), 662 cases passing by 18:09; in the
integration code TS1 uses they change only tolerance options and counters. After the agent
reported done, an eleventh turn changed the Jacobian (`d3c2480`): a
per-column list of reactant dependencies, built once per workspace, replaced a
scan of every reaction for each column; the Jacobian's zeroing and its copy
into the factorization array were limited to the sparsity pattern; and a
helper that returns early for exponents 0, 1 and 2 replaced `pow`.

#### Architecture

- **Configuration:** `mechanisms/ts1.json`, with `M` marked as a third body (`tools/import_ts1.py:48`) whose air-density factor is folded into each rate constant (`src/mechanism.c:284-292`). `M` keeps a row in the state, placed last by the generator (`tools/generate_c.py:86`), and the sparsity pattern, forcing, error norm and clamp skip it (`src/solver.c:264,268,895,941`; `src/mechanism.c:327,333`), so the solver's arrays have 210 rows where luna-max and luna-xhigh have 209; the CSV reader and writer skip it (`src/main.c:146,375,380`).
- **Python tooling:** `tools/import_ts1.py` (parenthesis matching and regular expressions over the C++ header; `tools/import_ts1.py:9-104`); `tools/read_config.py` (follows `camp-files`, maps reaction types, splits branched reactions, converts Troe and ternary units; `tools/read_config.py:21-90`); `tools/generate_c.py` (sorts reactions by rate type, orders species by diagonal Markowitz, writes the tables; `tools/generate_c.py:24-37,40-86,93-228`); `tools/test_cases.py`, the case report; `environment.yml` pins Python and PyYAML (`environment.yml:5-6`).
- **C data structures:** `chem_term`, `chem_reaction` (a 24-double parameter record and a rate-function pointer), `chem_species` and `chem_mechanism` (`include/chemistry.h:38-53,75-86,182-192`); `chem_rosenbrock_parameters` and `chem_solver_options` (`include/chemistry.h:606-637`); the opaque `chem_solver_workspace` (`include/chemistry.h:672-674`), whose private data holds one cell's dense matrices and stage vectors, the pattern's row and column lists, the Jacobian plan, and per-cell arrays for the group (`src/solver.c:29-42`); `chem_jacobian_plan` (`src/mechanism_internal.h:6-12`).
- **Rates, forcing, Jacobian:** `chem_rate_constants` (`src/mechanism.c:243-295`), with `chem_reaction_rate`, a `switch` on rate kind (`src/mechanism.c:140-225`), and `chem_surface_rate` (`src/mechanism.c:227-241`); `chem_forcing_with_constants` (`src/mechanism.c:297-354`); `chem_jacobian_plan_init` (`src/mechanism.c:433-486`) and `chem_negative_jacobian_with_plan_pattern` (`src/mechanism.c:516-580`).
- **Sparse LU and solve:** `make_pattern` (symbolic fill and the row and column lists, `src/solver.c:254-303`), `factor` (`src/solver.c:305-328`), `solve_factored` (`src/solver.c:330-344`).
- **Rosenbrock step and control:** `chem_rosenbrock3_solve_group_with_workspace`, the benchmark's entry point (`src/solver.c:767-945`); `rosenbrock_solve_impl`, the single-cell path for any parameter set and for constraints (`src/solver.c:489-690`); parameter sets (`src/solver.c:170-252`); defaults (`src/solver.c:140-146`).
- **Paths added for the tests:** the constrained (DAE) Rosenbrock path in `rosenbrock_solve_impl`, which adds the constraint pattern to the fill on each call, omits the diagonal shift and inter-stage terms on algebraic rows, and uses the algebraic step change in the error (`src/solver.c:276-286,525-526,590,621,649-650`), with a damped Newton projection of the algebraic species before integration and after each accepted step (`src/solver.c:353-487,545-549,636-641`), and a grouped constrained entry point that integrates the cells one after another, each with its own controller (`src/solver.c:716-753`); backward Euler, Newton iterations on a dense n x n matrix solved by pivoted Gaussian elimination (`src/solver.c:972-1095`; `src/linear.c:8-52`); dense Doolittle and Mozart LU (`src/lu.c:9-88`); a diagonal Markowitz routine in C (`src/linear.c:77-138`), called only from the tests (`tests/test_core.c:4282`); the constraint helpers (`src/constraints.c`); and `src/state.c`, `system.c`, `matrix.c` and `sparse.c` for MICM's state, species, matrix and sparse-matrix cases. The benchmark calls none of them; Make compiles it from all the library sources in one command, with no library archive (`Makefile:39-41`).
- **Driver:** `src/main.c`.
- **Tests:** one C file, `tests/test_core.c` (5,445 lines), builds one executable whose `main` runs every check in turn and returns a nonzero code at the first failure (`tests/test_core.c:4801`); its mechanisms are C records, and it links no generated file (`Makefile:44-46`). `tests/test_codegen.py` (129 lines) runs the generator on a ten-reaction mechanism, and the reader and generator on the two rate-constant tutorial configurations, and checks the emitted text and the normalized JSON (`tests/test_codegen.py:43-129`). `tools/test_cases.py` (778 lines of Python) runs no program: it prints PASS, with a reason, for each id in a fixed `implemented` set, N/A for 18 ids, and FAIL for the rest (`tools/test_cases.py:7-599,601-638,640-778`). `make test-cpu` runs it after `bin/test_core` and `tests/test_codegen.py` (`Makefile:48-51`), so its PASS lines print only when both exit 0. Ten of its N/A cases are N/A in no other entry: MICM's four `State` copy and move cases ("C state views are non-owning") and six sparse-matrix `Incompatible*Ordering` cases ("C uses runtime scalar views and has no compile-time ordering mismatch"; `tools/test_cases.py:606-613,624-635`). No test runs TS1 or the benchmark. The library and benchmark are 4,667 lines (`src/`, `include/`).

```mermaid
flowchart TD
  A["MICM ts1_mechanism.hpp"] --> B["tools/import_ts1.py"]
  B --> C["mechanisms/ts1.json"]
  C --> D["tools/generate_c.py: rate-type sort, Markowitz order"]
  D --> E["generated/ts1.c: static tables"]
  F["src/main.c: CSV, cell-major state"] --> G["chem_solver_workspace_init_group: fill, row and column lists, Jacobian plan"]
  E --> G
  G --> H["src/main.c: OpenMP loop over groups, one call per group and step"]
  H --> I["chem_rosenbrock3_solve_group_with_workspace"]
  I --> J["per cell: cached rate constants, forcing, Jacobian, factor, three stages"]
  J -->|"next cell"| J
  J --> K["group error norm, step decision"]
  K -->|"next internal step"| J
  K --> L["clamp negatives at the end of the call"]
  L --> H
```

#### Constructs used for speed

- **Cell-major layout, one cell at a time.** Concentrations are `states[c*n + species]`, held by the caller (`src/main.c:246,262`; `src/solver.c:837`); the group's `ynew`, `yerror`, rate constants and cached parameters are per-cell rows in the workspace (`src/solver.c:107-114,815-818,838-839`). For each cell, the group entry point evaluates the forcing and Jacobian, factors, and runs all three stages before moving to the next cell (`src/solver.c:812-888`); only the error norm and the step decision span the group (`src/solver.c:890-935`). DESIGN.md says "The current C implementation still factors each cell's matrix sequentially inside the group" (`DESIGN.md:101-102`). Buffers come from `calloc`, with no padding or alignment (`src/solver.c:85-114`).
- **Dense matrix storage.** The Jacobian and the factorization array are dense n x n arrays, `a[row*n + column]`, 210 x 210 for TS1, one pair per workspace reused for every cell (`src/solver.c:90-91,848-853`). Only the sparsity pattern's entries are zeroed, filled, copied and factored (`src/mechanism.c:532-535`; `src/solver.c:848-852,305-328`).
- **Cell grouping.** One group per thread: capacity `ceil(cells/threads)`, with balanced contiguous ranges (`src/main.c:291-292,310-311,332-333`), and the thread count from `omp_get_max_threads()` or `--threads` (`src/main.c:200-211`); there is no group-size option (`src/main.c:206-218`; `DESIGN.md:120-121`). For 10,000 cells at 10 threads a group holds 1,000 cells. A group shares one step size and one error norm over all its species and cells (`src/solver.c:790-795,890-907`); DECISIONS.md says this is "as in the reference benchmark" (`DECISIONS.md:32-35`).
- **Threading.** Two `#pragma omp parallel for schedule(static) num_threads(threads)` loops over groups in the benchmark, for the warm-up and the timed steps (`src/main.c:308,330`). Each timed iteration makes one library call per step (`src/main.c:334-339`); the library has no parallel region.
- **Vectorization.** One `#pragma omp simd`, on the LU's inner update loop, whose body tests `j > k` and stores through an index read from a list (`src/solver.c:320-324`). `src/` and `include/` have no other `omp simd` and no `restrict`, `fma`, alignment attribute or intrinsic. The Makefile adds `-std=c11 -Wall -Wextra -Wpedantic` to `OPTFLAGS` (default `-O3 -DNDEBUG`), with no `-march` or fast-math flag (`Makefile:3,8`; `DESIGN.md:122-124`).
- **Sparse LU.** Unpivoted right-looking elimination in the species order the generator emits, on `a`, a copy of the negative Jacobian with `1/(h*gamma)` added to the diagonal (`src/solver.c:847-855`); L and U share `a`, and the Jacobian stays in `jac`. `make_pattern` marks the pattern on a dense n x n byte map, adds the fill for that order (commented "Symbolic fill for the same natural-order, no-pivot factorization used below"), and lists each row's columns and each column's rows (`src/solver.c:254-303`), once per workspace (`src/solver.c:128-129`). For each pivot, `factor` takes the reciprocal, scales the column below the pivot by walking the column's list, then, for each row below the pivot in that column, walks the pivot row's list and updates the entries right of the pivot (`src/solver.c:308-326`); the lists hold entries on both sides of the pivot, skipped by a test (`src/solver.c:314,318,323`). No operation list is precomputed, and targets are addressed directly in the dense array, with no position map. The substitutions walk each row's list, skip the other triangle, and divide by the diagonal (`src/solver.c:330-344`). For TS1 the pattern has 2,382 entries after fill, 2,381 without `M`'s diagonal, and a factorization makes 6,986 updates while its inner update loop visits 17,702 list entries; these counts come from replaying `make_pattern` on the generated tables, not from the entry. With a diagonal entry for every species in its graph, the generator's ordering procedure gives 2,359, the count for sol-max's and luna-xhigh's orders; the graph has no diagonal for species that are never reactants, and the cost keeps MICM's unsigned arithmetic for them (`tools/generate_c.py:47-55,62-67`).
- **Species reordering.** `tools/generate_c.py` computes a diagonal Markowitz order from the reaction graph, cost (row degree - 1)(column degree - 1) with 64-bit wraparound, commented "MICM's Index is size_t; preserve its unsigned underflow for isolated or product-only variables" (`tools/generate_c.py:40-86`), and emits the species in that order, the third body last (`tools/generate_c.py:86,100,130-137`; `DECISIONS.md:12-14`). The C library uses the order it is given.
- **Forcing and Jacobian.** `chem_forcing_impl` zeroes the forcing, then for each reaction forms the rate constant times the reactant concentrations, subtracts it from reactant rows and adds it with yields to product rows, checking each term's species index (`src/mechanism.c:304-336`); powers go through `chem_power`, which returns early for exponents 0, 1 and 2 (`src/mechanism.c:15-20`). `chem_negative_jacobian_with_plan_pattern` walks the columns and, for each, the plan's (reaction, reactant term) pairs in reaction order, built once per workspace (`src/mechanism.c:433-486,541-578`; `src/solver.c:124`); each derivative is added to the reactant rows and the diagonal and subtracted from the product rows at `row*n + column` (`src/mechanism.c:552-576`), with the comment "MICM accumulates Jacobian terms by independent variable, preserving reaction order within each column" (`src/mechanism.c:539-540`). The third stage reuses the second stage's forcing (`src/solver.c:860-869`; `src/solver.c:247-248`).
- **Step control.** The group entry point has the three-stage coefficients as local constants (`src/solver.c:796-804`) and MICM's controller and limits: step factor 0.9 / err^(1/3) clamped to [0.2, 6], a tenfold cut from the third consecutive rejection on, no growth in the step that follows an acceptance right after a rejection, a first step of 1e-6 of the interval, and at most 1,000 steps (`src/solver.c:791-793,806,908,922-923,929-931`; `src/solver.c:140-146`). The error norm sums species by species over the group's cells, skipping `M`, commented "MICM reduces each species column across group rows before moving to the next species; preserve that summation order near controller limits" (`src/solver.c:890-907`). The benchmark uses the defaults, relative tolerance 1e-6 and absolute tolerance 1e-3 for every species (`src/main.c:293`; `src/solver.c:140-146`). A rejected step recomputes each cell's forcing as well as its Jacobian, since both are inside the attempt loop (`src/solver.c:810-846`); MICM computes the forcing once per step and recomputes only the Jacobian after a rejection (MICM `include/micm/solver/rosenbrock.inl:97-122,280-290`).
- **Clamping.** At the end of each call, every negative value outside `M`'s row is set to zero (`src/solver.c:939-942`), as MICM's solver does after each solve (MICM `include/micm/solver/solver.hpp:246`); the benchmark calls once per 30 s step. The single-cell path leaves algebraic rows unclamped (`src/solver.c:681-683`), as MICM's constrained branch clamps only rows with an identity mass-matrix diagonal (MICM `include/micm/solver/solver.hpp:236-238`).
- **Rate constants.** Computed per cell and cached in the workspace with the cell's temperature, pressure, density and custom parameters, and recomputed only when one of them differs (`src/solver.c:812-836`; `DESIGN.md:21-23`), with libm `exp`, `pow` and `log10` (`src/mechanism.c:155-163,262-264`). The warm-up call computes them; inside the timer, each attempted step compares each cell's three conditions and, with `memcmp`, its 168 custom parameters with the cached ones (`src/solver.c:819-825`). Each timed call also checks every cell's conditions once (`src/solver.c:783-787`). The fill, the row and column lists and the Jacobian plan are built when the workspace is created, before the warm-up (`src/solver.c:124-129`; `src/main.c:300-307`).
- **Memory.** `chem_solver_workspace_init_group` allocates all buffers (`src/solver.c:85-114`), before the timer (`src/main.c:300-307`); the group entry point allocates nothing (`src/solver.c:767-945`). An accepted step copies each cell's `ynew` into the state (`src/solver.c:920-921`). An estimate from the array sizes, not a measurement: each workspace holds two dense 210 x 210 double matrices (`jac`, `a`) and two 210 x 210 `size_t` lists (`row_cols`, `col_rows`), 0.35 MB each and 1.4 MB together (`src/solver.c:90-91,105-106`), of which a cell's factorization touches the 2,382 pattern entries of `a`, about 19 KB of values spread over its 210 rows. Per cell, the group's arrays and the caller's hold about 1,519 doubles, 12 KB: `ynew` and `yerror`, 547 rate constants, 168 cached parameters, three cached conditions, 210 concentrations, 168 custom parameters and three conditions (`src/solver.c:107-113`; `src/main.c:246-250`). A 1,000-cell group's arrays then hold about 12 MB, which each internal step reads in the cell loop and again in the error norm, the latter species by species with a stride of 210 doubles (`src/solver.c:894-906`).
- **Code generation.** The generator's `main` writes only `static const` tables (each reaction's reactant and product terms, the species with their metadata and initial values, the reactions with a 24-double parameter record, the custom-parameter labels and defaults) and one `const chem_mechanism chem_generated_mechanism` (`tools/generate_c.py:119-226`; `DECISIONS.md:22-23`); README.md calls the representation "mechanism-generic" (`README.md:39-41`). Terms that `tools/read_config.py` writes for a CAMP configuration carry each species' index in the input order (`tools/read_config.py:83-86`), and the generator emits that index (`tools/generate_c.py:126`) beside a species table in Markowitz order (`tools/generate_c.py:100-102,130-137`). In a four-species configuration that the order permutes, run for this page with copies of the two scripts, the emitted reactions name other species than the input's. TS1's JSON carries no indices (`tools/import_ts1.py:56-61`), and the tests check the generated text only for the two tutorial configurations (`tests/test_codegen.py:108-114`).

#### From C++ templates to C

- **Matrix layout and vector width.** MICM chooses `Matrix<T>` or `VectorMatrix<T, L>` by template argument. The solver has one layout, cell-major, the standard ordering (`src/solver.c:837-839`; `src/main.c:262`), with each cell's Jacobian in a dense n x n array (`src/solver.c:90-91`), and no vector width: the group's cell count, a run-time value that the benchmark sets from the thread count (`src/main.c:291-292`) with no build-time default, sets only which cells share a step size. The utilities `chem_vector_matrix_view`, with a run-time `group_width` that packs rows into lanes and pads the last group (`include/chemistry.h:316-321`; `src/matrix.c:114-124,170-174`), and `chem_csr_matrix`, with a run-time `group_width` and a CSR or CSC flag (`include/chemistry.h:475-485`; `src/sparse.c:53-75`), serve MICM's matrix tests; `src/solver.c`, `src/mechanism.c` and `src/main.c` call neither.
- **LU storage.** MICM chooses separate or in-place LU by policy class. The solver packs L and U in one dense array apart from the Jacobian: each attempt copies the Jacobian's pattern entries into `a` and factors that (`src/solver.c:848-855`). The dense routines give separate or combined L and U (`src/lu.c:9-88`) and serve only the tests (`tests/test_core.c:4151-4189`); backward Euler and the constraint projection solve dense systems by Gaussian elimination with partial pivoting (`src/solver.c:1041`; `src/linear.c:8-52`; `src/solver.c:412-435`).
- **LU algorithm.** No enumeration, no Doolittle alternative and no function pointer on the solver path: `factor` is a static function (`src/solver.c:305-328`), and the options structure holds tolerances and step limits only (`include/chemistry.h:630-637`). DESIGN.md says the factorization "can be replaced behind a linear-solver interface" (`DESIGN.md:112-113`); the header declares function-pointer types only for rate functions, matrix callbacks and sparse block callbacks (`include/chemistry.h:28-30,274-285,525-527`). MICM's `lu_decomposition_*` cases run against the dense routines (`tools/test_cases.py:423-436`; `tests/test_core.c:4151-4189`).
- **Solver parameters.** A run-time `chem_rosenbrock_parameters` struct with up to six stages and packed lower-triangular `a` and `c` coefficients (`include/chemistry.h:606-617`), filled by `chem_rosenbrock_builtin_parameters` for MICM's two-, three-, four-stage, four-stage DAE and six-stage DAE sets (`src/solver.c:170-252`) and taken by the single-cell entry points and the grouped constrained one (`include/chemistry.h:694-714`). The benchmark's group entry point takes no parameter struct and has the three-stage coefficients as local constants (`src/solver.c:767-772,796-804`). The step-size controller is fixed code, not a pointer (`src/solver.c:656,908`). Rate types are an enum with a run-time `switch`, plus a C function pointer for lambda rates (`include/chemistry.h:12-30,52`; `src/mechanism.c:144,206-211`). The mechanism is generated data under one global name, `chem_generated_mechanism` (`tools/generate_c.py:220`; `src/main.c:14`).
