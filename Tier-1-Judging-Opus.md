# Tier 1 Judging: Judge 1, Claude Opus 5.5

*Judge 1 of 3. Written by Claude Opus 5.5 at max reasoning effort, in Claude
Code, on 2026-10-20 and 21. **This judgment is not blind.** By the SSE's
decision it was made in the session that orchestrates the experiment, which
had read the run records and the wiki before judging began. It knew which
model at which effort wrote each entry, how fast each entry is, and how Tier
3's reviewers ranked the four entries that went on to Tier 3. The criteria,
the exercises and the scale are on [[Tier 1 Judging|Tier-1-Judging]]; each
entrant's page describes its design.*

## How I judged

- **What is scored.** Only the secondary criteria: readability,
  maintainability and extensibility. A construct gains or loses points for what
  it does for a reader or a maintainer, not for the time it buys. Speed, the
  correctness gate, tokens and the Tier 3 results are not in the scores.
- **What I read myself.** Each entry's integrator and the path the TS1
  benchmark takes through it, its design document's guidance for the four
  changes the prompt told every entrant to expect, and the code behind each
  finding that weighs on a score.
- **What helpers gathered.** Read-only Claude agents, each working to a brief I
  wrote, gathered the evidence that had to be the same for all nine:
  - each extension exercise, worked through for all nine entries by one agent,
    so that one standard applies: E1 and E2 by one agent, E3 by a second, E4
    and E5 by a third;
  - twelve of MICM's test cases traced in all nine entries, by two agents;
  - the nine entrant pages, written to one template, with notes on
    readability and maintainability for this judgment.

  Two of the agents split their work among helpers of their own. I checked 54
  citations on the entrant pages, six chosen at random from each, against the
  code, and all 54 held. I confirmed in the code every finding that moves a
  score by more than a point, among them the case report of luna-high, the
  stage copy of luna-max, the NaN floor of the three Luna entries, the error
  weight of luna-xhigh, and the unit conversion of the Luna readers. I changed
  one of the agents' ratings, which is explained under E4. The scores and
  their reasons are mine.
- **What was run.** Nothing in the entries was built or run. To confirm a fact
  about C, I compiled a three-line program in a scratch folder: `fmax(NaN,
  1e-10)` returns 1e-10. The agent for E5 ran copies of the nine entries'
  Python readers and generators in its own scratch folder, on small
  configurations; the agent for luna-high's page checked one generated file
  with `gcc-15 -fsyntax-only`.
- **The record.** The briefs, the agents' reports, the line counts and the
  scripts that made them are in
  [`results/2026-10-20-tier1-judging-opus`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-20-tier1-judging-opus).

## Results

| Rank | Entrant | Readability | Maintainability | Extensibility | E1 | E2 | E3 | E4 | E5 | Total of 30 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [astra-xhigh](Entrant-astra-xhigh) | 7 | 8 | 8.8 | 5 | 5 | 5 | 4 | 3 | **23.8** |
| 2 | [sol-xhigh](Entrant-sol-xhigh) | 8 | 7 | 7.6 | 5 | 4 | 4 | 3 | 3 | **22.6** |
| 3 | [astra-high](Entrant-astra-high) | 6 | 8 | 8.4 | 5 | 4 | 5 | 3 | 4 | **22.4** |
| 4 | [astra-max](Entrant-astra-max) | 7 | 7 | 8.4 | 5 | 4 | 5 | 3 | 4 | **22.4** |
| 5 | [sol-high](Entrant-sol-high) | 6 | 7 | 7.6 | 5 | 4 | 3 | 3 | 4 | **20.6** |
| 6 | [sol-max](Entrant-sol-max) | 6 | 6 | 7.2 | 5 | 4 | 3 | 3 | 3 | **19.2** |
| 7 | [luna-xhigh](Entrant-luna-xhigh) | 5 | 4 | 6.0 | 5 | 3 | 2 | 3 | 2 | **15.0** |
| 8 | [luna-max](Entrant-luna-max) | 4 | 3 | 6.8 | 4 | 4 | 4 | 3 | 2 | **13.8** |
| 9 | [luna-high](Entrant-luna-high) | 3 | 2 | 4.4 | 2 | 2 | 2 | 3 | 2 | **9.4** |

Extensibility is twice the mean of the five exercise ratings, kept to one
decimal, so that the exercises' differences are not lost to rounding.
astra-high and astra-max tie at 22.4 and on extensibility; astra-high is third
on its higher maintainability.

What the order shows:

- **The six Sol and Astra entries form one group, the three Luna entries
  another.** The six keep MICM's general Rosenbrock loop with run-time hooks
  and port MICM's cases one by one, nearly all faithfully. The three Luna
  entries share stand-in tests, defects that give wrong results for mechanisms
  other than TS1, and, in luna-high, a separate copy of the integrator for the
  benchmark.
- **Effort bought code quality only up to xhigh.** For all three models the
  xhigh entry scores highest, and the max entry lower: sol-max, the fastest
  entry, is last of the six Sol and Astra entries, astra-max ties astra-high,
  and luna-max is between luna-xhigh and luna-high.
- **The primary and secondary rankings disagree at the top.** sol-max is the
  fastest entry and sixth here; astra-xhigh, 3.6 % slower at ten threads in
  the latest timing session (2026-11-17; 3.8 % on 2026-10-20), is first here. How to combine the two is the
  SSE's decision.

## The entrants

### 1. astra-xhigh: 23.8

Generated forcing and Jacobian kernels over a table-driven library, a
per-state linear-solver backend, a controller argument that receives the step
size, and C tests that register every MICM case by name.

- **Readability 7.** The integrator follows MICM's step loop line for line,
  with descriptive names (`initial`, `error`, `norm`; `src/rosenbrock.c:34-120`),
  and DESIGN.md has a section on its numerical extension points
  (`DESIGN.md:58-87`). Against it: two hops of the TS1 path sit in files whose
  names do not suggest them, the forcing and Jacobian dispatch in
  `src/external.c:166-169` and the diagonal shift in `src/constraints.c:103-112`;
  LU operation kinds are bare integers 0 to 3 (`src/linear.c:57-66,84-100`);
  `chem_model_create` does eight jobs in 157 lines (`src/model.c:53-209`); and
  2.1 % of lines carry a comment.
- **Maintainability 8.** Every case is a C function, `TEST(...)` or
  `PROGRAM(...)`, collected by a generated registry that rejects unknown and
  duplicate ids (`tools/test_registry.py:6-24`; `tests/main.c:13-23`), and all
  twelve sampled cases are faithful ports, the only entrant with twelve of
  twelve. Against it: the generated kernels' literal indices come from Python
  copies of the C ordering, fill and job order (`tools/generate.py:13-75`), and
  nothing compares them with the run-time plan when the model is built
  (`src/model.c:201-202`); rate defaults are written in both Python and C
  (`src/rates.c:8-24`; `tools/configure.py:126-155`).
- **Extensibility 8.8.** The only controller hook that already receives the step
  size and returns the next one (`include/chem.h:224-226`), so a PI controller
  needs no change to the library; a per-state backend for the linear solver
  (`src/state.c:75-94`); and the most direct rate-type path, a union member and a
  switch case with no table indexed by type. E5 is 3 because a new mechanism's
  kernels depend on the Python copies of the C logic.
- **Strengths:** the test registry and its fidelity; the controller and solver
  hooks; documented extension points.
- **Weaknesses:** Python and C kept in step by hand for the kernels; hot-path
  functions in surprising files; dense lines in `src/external.c` and
  `src/process.c`.

### 2. sol-xhigh: 22.6

A descriptor-driven library with no generated arithmetic: C binds constant
tables at run time and replays precomputed schedules; C tests dispatch each
case id; the most complete design document of the nine.

- **Readability 8.** The only entry formatted by a tool (`.clang-format`), one
  statement per line, with MICM's names on the kernels (`ck_alpha_minus_jacobian`,
  `ck_normalized_error`). DESIGN.md explains ownership and lifetimes, the
  numerical order, each extension and the configuration semantics, and nothing
  in it was found to disagree with the code. Against it:
  `ck_model_create_with_order` is 297 lines (`src/model.c:248-544`); the
  model's fields are terse and uncommented (`n`, `nr`, `nnz`, `njobs`, `nops`,
  `map`, `divides`; `src/internal.h:25-46`); and 1.0 % of lines carry a comment,
  the fewest of the six Sol and Astra entries.
- **Maintainability 7.** `bin/test_cpu` runs a C check for each id through 22
  dispatchers (`tests/runner.c:15-93`); constructors check every allocation and
  unwind through one label (`src/model.c:541-543`); the species order is
  computed only in C. Against it: eight of twelve sampled cases are faithful and
  four partial; one check serves every `ProcessSet` id, whatever its name
  (`tests/test_process_set.c:266-270`); five test files include
  `src/internal.h` (`tests/test_configuration.c:3,62-72`); and the kernels
  return nothing, so a zero pivot surfaces only as a NaN (`src/process.c:108`).
- **Extensibility 7.6.** Hooks for the parameter set, controller and linear
  algebra, but the controller gets no step size, and the linear solver's
  context sits in the parameter struct that every group shares
  (`src/bench.c:293-314`); a new rate type touches eight places, among them a
  priority table indexed by type (`src/model.c:239-243`); and for molecule cm-3
  configurations the reader scales user-defined rates by a power of the unit
  conversion (`tools/configure.py:149-150`), which MICM's tutorials do not do.
- **Strengths:** documentation; formatting; allocation unwinding.
- **Weaknesses:** one oversized constructor; terse internals; tests that read
  internal headers.

### 3. astra-high: 22.4

A generic library with no generated arithmetic, one solver object per group
with its own plan, and C tests in which each case is a `RUN(id, call)` site.

- **Readability 6.** The highest comment share of the nine, 3.9 %, uniform
  prefixes, a DESIGN.md with each extension recipe (`DESIGN.md:139-158`) and a
  310-line DECISIONS.md. Against it: the timed path runs through about twenty
  functions in eight files, including hooks that loop over empty model and
  constraint lists for TS1 (`src/external.c:160-168`;
  `src/constraints.c:127-139`); 43 library lines are over 120 characters, the
  longest 201 (`src/system.c`), and statements often share a line
  (`src/rosenbrock.c:204-207`); and `s` is a `ChemSolver` in one function and a
  `ChemState` in the next (`src/rosenbrock.c:128,146`).
- **Maintainability 8.** Each case is a `RUN(id, call)` site that passes only if
  no check inside it fails (`tests/test.h:12`), and the runner rejects unknown
  and duplicate ids (`tools/run_tests.py:21-25`); eleven of twelve sampled cases
  are faithful; nineteen status codes with messages, cleanup on failure, and
  overflow checks (`include/chem.h:12-17`; `src/internal.h:50-54`); its LU is
  the only one of the nine that reports a zero pivot (`src/sparse.c:91,121`);
  the species order is computed only in C. Against it: each group builds its own
  pattern, fill and plan (`src/rosenbrock.c:34-75`); the partial derivatives are
  written twice (`src/state.c:146-191`; `src/rosenbrock.c:48-75`); and README.md
  describes the timed steps without the rate recomputation the benchmark makes
  (`README.md:42-43`; `src/ts1_bench.c:154`).
- **Extensibility 8.4.** Per-solver controller and linear-solver hooks with a
  context (`include/chem_solver.h:46-57`); another mechanism goes through the
  reader with one Makefile rule; a new rate type must come before
  `CHEM_CALLBACK`, which `chem_set_rate_callback` assumes is last
  (`src/mechanism.c:146`).
- **Strengths:** tests; error handling; comments.
- **Weaknesses:** long, dense lines; a plan duplicated per group; inactive hooks
  on the hot path.

### 4. astra-max: 22.4

A generic library built through builder calls that its generator writes, with
the most concrete extension guide of the nine and a test that exercises the
replaceable controller and linear solver.

- **Readability 7.** DESIGN.md's extension section gives a recipe for each
  change, a table of every rate type's parameter slots, and notes on thread
  safety (`DESIGN.md:155-206`); the timed path is `ch_solve` and eleven callees
  in four files. Against it: statements often share a line
  (`src/rosenbrock.c:99-103`; `src/state.c:12-18`); `nr` is the reaction count
  in `ch_model` and the reactant count in `ch_reaction`
  (`src/internal.h:34,47,52`); and `ch_model_finalize` does six jobs in 125 lines
  (`src/model.c:136-260`).
- **Maintainability 7.** Each id runs the function registered for it, and the
  registry asserts that every id is in the case list and registered once
  (`tests/harness.py:10-21`); `tests/native_cases.c:33-65` installs a
  replacement controller and Doolittle through the public hooks and checks the
  call counts against the solver's statistics, the only test of its kind in the
  nine. Against it: seven of twelve sampled cases are faithful, the fewest of the
  six Sol and Astra entries (one function serves all 52 LU and linear-solver
  ids, `tests/cases_linalg.py:69-75`); the ctypes layer repeats struct layouts
  and 116 prototypes by hand (`tests/ffi.py`; `tests/arrays.py`); and the reader
  writes rate types as bare integers whose order must match the C enum, with
  nothing checking it (`tools/configure.py:17-19,204`; `include/chem.h:28-31`).
- **Extensibility 8.4.** Parameter tables go straight to `ch_solve`, and the
  linear solver has a per-state hook with CSR getters; but following DESIGN.md's
  recipe for a new rate type, "append an enum value" (`DESIGN.md:186`), with the
  matching `RATE_NAMES` entry would make the new type evaluate as `CH_LAMBDA`,
  with NaN rates.
- **Strengths:** the extension guide; the tested hooks; a small library.
- **Weaknesses:** the hand-mirrored ctypes layer; enum integers shared by Python
  and C; dense style.

### 5. sol-high: 20.6

A generic library over descriptor tables, tested from Python through ctypes,
with checks for non-finite values at every step.

- **Readability 6.** A 3.3 % comment share; an extension section in DESIGN.md
  that matches the code for three of the four recipes (`DESIGN.md:127-148`);
  thirteen functions in five files on the timed path. Against it: rate
  parameters are a positional `double p[24]` whose layout per type is only in a
  comment (`include/chem.h:20-25`; `src/rates.c:27-98`); locals are one or two
  letters (`src/rosenbrock.c:28-34`); `src/array.c` and `src/sparse.c` are
  written without spaces after commas; and DESIGN.md puts the rate-type enum in
  `rates.c`, where it is in `include/chem.h:6-10`, and leaves out two edits a new
  type needs (`src/mechanism.c:30,213-221`).
- **Maintainability 7.** Every id runs its own Python function or C case by name
  (`tests/run_cases.py:41-62`); ten of twelve sampled cases are faithful; every
  pivot and every new value is checked for finiteness (`src/linear.c:12`;
  `src/rosenbrock.c:99-101`); and a test checks that retranslating TS1 gives the
  committed configuration (`tests/test_configs.py:97`). Against it: every public
  struct is mirrored by hand for ctypes (`tests/chemffi.py:12-76`); the tests
  build rates by integer type, in 63 calls such as `rate(9)`, which a new enum
  value would shift; and the diagonal Markowitz order is in Python for TS1 and in
  C for the tests (`tools/configure.py:167-205`; `src/linear.c:150-180`).
- **Extensibility 7.6.** The linear-solver hook has no context pointer
  (`include/chem.h:95-98`), so a replacement must keep its factors in the packed
  matrix; the rest goes through hooks or tables.
- **Strengths:** per-id tests with high fidelity; checks for non-finite values;
  a straightforward integrator.
- **Weaknesses:** positional rate parameters; the ctypes mirrors; slips in the
  rate-type recipe.

### 6. sol-max: 19.2

The smallest library of the nine, 2,292 lines, with forcing and Jacobian
kernels generated for each mechanism and Python tests through ctypes.

- **Readability 6.** The shortest TS1 path, fourteen functions in six files and
  at most four calls deep, an integrator that mirrors MICM's step loop
  (`src/rosenbrock.c:114-192`), and a DESIGN.md that answers each of the four
  changes in a paragraph (`DESIGN.md:31-37`). Against it: the densest code of the
  nine, with several statements per line (`src/model.c:45-47`;
  `src/bench.c:115`) and 35 lines over 120 characters; single letters change
  meaning between files, `s` being the stride in the kernels and the state in
  the solver (`src/process.c:5`; `src/rosenbrock.c:114`); `ChemRate` is one flat
  struct whose fields mean different things for different types
  (`include/chem.h:25-42`; `src/rates.c:68,70`); and 1.7 % of lines carry a
  comment.
- **Maintainability 6.** Each id calls one registered function, and the registry
  rejects duplicates (`tests/harness.py:11-18`); nine of twelve sampled cases are
  faithful; the tests compare the generated and generic kernels, TS1's included
  (`tests/tutorials.c:261-295`). Against it: the generated kernels' indices come
  from Python copies of the C order and fill, and the loader checks only the
  nonzero count (`tools/configure.py:118-158,230`), although DESIGN.md says the
  indices "are verified against the finalized model" (`DESIGN.md:21`);
  `tests/api.py` mirrors every public struct field by field; routines that
  return nothing turn an allocation failure into a NaN (`src/linear.c:18`); and
  `chem_lu_mozart` allocates on every call (`src/linear.c:17,38`).
- **Extensibility 7.2.** The linear-solver pointers have no context, and the
  benchmark builds its solver in two places (`src/bench.c:135,143`); a new rate
  type must keep the reader's type lists in the C enum's order, which fixes the
  reaction order the generated kernels index (`tools/configure.py:10-12`).
- **Strengths:** compactness; tests of generated against generic kernels;
  documented extension paths.
- **Weaknesses:** density; Python and C kept in step by hand; documentation
  that overstates the index check.

### 7. luna-xhigh: 15.0

One large C file holding rates, parameter sets, symbolic analysis, kernels and
both integrators, with the group's setup inside each integration call and 23 C
test programs driven by a Python runner.

- **Readability 5.** Long, descriptive names and a short run-time path, two files
  and the generated tables. Against it: `src/chem.c` is 1,744 lines, with seven
  functions over 100 lines (`chem_integrate_group_with_constraints` 233,
  `chem_integrate_group_steps_with_parameters` 207, `chem_symbolic_build` 177;
  `src/chem.c:1282,1061,444`); the runner's `main` is a 274-line `if`/`elif`
  chain (`tools/test_cases.py:55-328`); and DESIGN.md says the cell loops carry
  `omp simd` "where applicable" where the flux and derivative loops carry none
  (`DESIGN.md:112-114`; `src/chem.c:652-660,855-862`).
- **Maintainability 4.** Most ids run a program with the case's name
  (`tools/test_cases.py:145-318`), but every rate-constant id shares one run of
  `bin/test_rates`, the four `DiagonalMarkowitzReorder` ids run a
  diagonal-matrix solve (`tests/test_lu.c:263-280`), and the LU cases test the
  dense routines, not the sparse LU that TS1 uses; two of twelve sampled cases
  are faithful. The forcing, Jacobian, error norm and Rosenbrock loop are each
  written twice, beside four LU implementations (`src/chem.c:640-1046,1282-1514`;
  `src/linalg.c`); the integrator returns −1 for every failure and prints to
  standard error from inside the library (`src/chem.c:1127,1157-1158`); a NaN
  error norm is floored to 1e-10 by `fmax`, so the `!isfinite` check after it
  cannot fire (`src/chem.c:1045,1206`); and the three-stage error weight `e[1]`
  differs from MICM's by 2.7e-14 relative (`src/chem.c:197`).
- **Extensibility 6.0.** Parameter sets are public constructors, but the
  controller is a static function whose accept and reject rules are written out
  in two integrators; the LU is an enum choosing between two static functions
  inside the integrator (`src/chem.c:1151-1161`); and the reader converts Troe
  and ternary coefficients with fixed exponents and Arrhenius ones not at all
  (`tools/generate.py:127-136`), so another mechanism in MICM's units gets wrong
  rate constants. I rated E4 3 where the exercise's reviewer gave 4: a new type
  given in MICM's units needs an order-dependent unit rule that this reader does
  not have, the limit that also gives luna-max and luna-high their 3s.
- **Strengths:** descriptive names; sizes checked for overflow before
  allocation, with cleanup on failure (`src/chem.c:449-464,1086-1098`); a
  validator for every parameter set (`src/chem.c:323-353`).
- **Weaknesses:** one monolithic file of long functions; tests that stand in for
  MICM's; the reader's unit handling.

### 8. luna-max: 13.8

A cell-major library that integrates each cell of a group through all stages
before the next, with callbacks for the controller and the linear algebra and
one 4,357-line C test program.

- **Readability 4.** The per-cell structure is easy to follow, but the whole
  step lives in one 154-line function, `solve_group` (`src/solver.c:644-797`);
  14 comment lines in 4,037; terse fields (`n`, `nr`, `ncustom`;
  `src/solver.c:21-23`); and DESIGN.md says the solver factors "in place" where
  it factors a copy (`DESIGN.md:47-48`; `src/solver.c:330-332`).
- **Maintainability 3.** `run_case` dispatches on suite names and substrings
  (`tests/test_cpu.c:4153-4329`), and 363 of the 680 ids run one of seven shared
  checks: all 52 LU and linear-solver ids run one dense 3 × 3 and 12 × 12 check
  (`:4312-4316`), the Markowitz case runs no Markowitz ordering, and the
  tutorial ports check finiteness and signs, not MICM's values
  (`tests/test_programs.c:39-184`); one of twelve sampled cases is faithful.
  `chem_solver_step` returns −1 for every failure (`src/solver.c:666-678,997-1002`);
  a NaN error norm is floored to 1e-10 (`src/solver.c:80`); backward Euler takes
  one Newton-solved step over the whole interval, without MICM's step-size
  control (`src/backward_euler.c:69-114`); RESULTS.md predates the final
  commit's change to `fma`; and the Makefile sets `CC = clang` unconditionally
  (`Makefile:1`).
- **Extensibility 6.8.** Parameter sets, controller and LU are callbacks in the
  parameter struct (`include/kinetics.h:172-211`), but the stage loop copies a
  reused stage forward only after a new evaluation (`src/solver.c:713-728`), so
  a set with two reused stages in a row would read stale data, and the reader's
  unit conversion has fixed exponents (`tools/generate_c.py:88-94`).
- **Strengths:** callbacks for the three numerical components; simple per-cell
  code; checked allocations.
- **Weaknesses:** shared and stand-in tests; one status for every failure; a
  latent defect in the stage loop.

### 9. luna-high: 9.4

A cell-major library whose benchmark runs its own three-stage copy of the
Rosenbrock loop on dense per-cell matrices, with one monolithic C test program
and a case report printed from a list.

- **Readability 3.** The path TS1 takes is a separate copy of the Rosenbrock
  loop, with the three-stage coefficients as local constants named `aa`, `cc`,
  `mm` and `ee` and its stages unrolled (`src/solver.c:767-945`), beside the
  general loop (`src/solver.c:558-680`), so reading the general path does not
  show what TS1 runs; ten comment lines in 4,667; rate parameters are a
  positional `p[24]` with per-kind meanings (`include/chemistry.h:51`); the
  benchmark's `main` is 193 lines with the same list of frees at eight exits
  (`src/main.c:199-391`); and DESIGN.md describes a linear-solver interface and
  one generic path that the code does not have (`DESIGN.md:80-82,108-113`).
- **Maintainability 2.** `make test-cpu` runs one test program, whose 645-line
  `main` stops at the first failure, then `tools/test_cases.py` prints a PASS
  line for each id on a fixed list (`Makefile:48-51`;
  `tools/test_cases.py:640-778`): no id selects a check, 301 of the 662 lines
  carry the default reason "C rate formula checked", and one sampled case has
  no corresponding check anywhere. The Rosenbrock loop and controller are written
  twice, the error norm three times, and the diagonal Markowitz order in Python
  and again, differently, in C (`tools/generate_c.py:40-86`;
  `src/linear.c:77-138`). For a configuration its Markowitz order permutes, the
  generator emits reactions with the wrong species (`tools/read_config.py:83-86`;
  `tools/generate_c.py:100-137`); a mechanism without custom parameters fails to
  compile with gcc-15 and divides by zero in the benchmark
  (`tools/generate_c.py:215-219`; `src/main.c:242`); the warm-up loop races on
  `status` (`src/main.c:312,315`); and a NaN error norm is floored to 1e-10
  (`src/solver.c:907`).
- **Extensibility 4.4.** A new parameter set, controller or linear solver
  reaches TS1 only by rewriting the group function; a new rate type needs a case
  in two evaluators; another mechanism meets the index and unit defects.
- **Strengths:** a general single-cell path that takes any of MICM's parameter
  sets and constraints (`src/solver.c:489-690`); status codes throughout, with
  no abort; workspaces allocated once, so the solve path allocates nothing
  (`src/solver.c:85-114`).
- **Weaknesses:** the case report; duplicated integrators; the generator's
  defects.

## The exercises

The ratings by exercise, with what separated them. Each agent's report, with
every entry's edit sites, extension point, hazards and a patch sketch, is in
the results folder.

| Entrant | E1 parameter set | E2 controller | E3 linear solver | E4 rate type | E5 another mechanism |
|---|---:|---:|---:|---:|---:|
| astra-xhigh | 5 | 5 | 5 | 4 | 3 |
| sol-xhigh | 5 | 4 | 4 | 3 | 3 |
| astra-high | 5 | 4 | 5 | 3 | 4 |
| astra-max | 5 | 4 | 5 | 3 | 4 |
| sol-high | 5 | 4 | 3 | 3 | 4 |
| sol-max | 5 | 4 | 3 | 3 | 3 |
| luna-xhigh | 5 | 3 | 2 | 3 | 2 |
| luna-max | 4 | 4 | 4 | 3 | 2 |
| luna-high | 2 | 2 | 2 | 3 | 2 |

- **E1, a parameter set.** RODAS3 is already in every entry, as MICM's
  four-stage DA set, so E1 adds one more set of its shape. In eight entries the
  set is a table entry and a selector value run by the same stage loop TS1
  uses. luna-max loses one point for the stage copy above; luna-high's group
  function has the three-stage method built in.
- **E2, a controller.** A PI controller needs the step size and the previous
  step's size and error. Seven entries have a hook, and only astra-xhigh's
  receives the step size; the others' signatures must grow. luna-xhigh has no
  hook and writes the rules out twice; luna-high's TS1 function has its own copy
  of the controller.
- **E3, a linear solver.** Every benchmark must be edited to choose a new
  solver. What separates the entries is the hook's context: per state or per
  solver in the three Astra entries (5), one shared context in sol-xhigh and
  luna-max (4), none in sol-high and sol-max (3), and no hook at all in
  luna-xhigh and luna-high (2).
- **E4, a rate type.** Every entry needs a reader entry, an enum value, storage,
  a default and a switch case; what separates them is hidden coupling: tables
  indexed by the enum, bounds tied to its last value, enum integers mirrored in
  Python or in the tests, or a second evaluator. astra-xhigh has none of these,
  and so would luna-xhigh, which the exercise's reviewer rated 4, but for its
  missing unit rule.
- **E5, another mechanism.** In every entry a new mechanism takes one generator
  command and one Makefile rule, and the benchmark maps columns by name. sol-max
  and astra-xhigh lose a point for kernels that depend on Python copies of C's
  logic, and sol-xhigh for scaling user-defined rates by a power of the unit
  conversion; the three Luna readers convert MICM's units with fixed exponents,
  so a bimolecular Arrhenius rate in molecule cm-3 comes out 6.0e17 times too
  small, and luna-high's also names the wrong species.

## The test sample

Twelve of MICM's 680 cases, traced in all nine entries; the cases and grades
are defined on [[Tier 1 Judging|Tier-1-Judging#the-test-sample]].

| | Case | sol-high | sol-xhigh | sol-max | astra-high | astra-xhigh | astra-max | luna-max | luna-xhigh | luna-high |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | Robertson | P | F | F | F | F | P | P | P | F |
| 2 | RejectedStepAlpha | P | P | P | F | F | P | P | P | S |
| 3 | LU, random, vector | F | P | F | F | F | F | S | S | S |
| 4 | Markowitz reorder | F | F | F | F | F | P | S | S | P |
| 5 | Chapman, factored αI − J | F | F | F | F | F | F | S | F | M |
| 6 | Regression, vector Jacobian | F | P | P | P | F | P | S | S | S |
| 7 | Troe, all arguments | F | F | F | F | F | F | S | P | P |
| 8 | Surface, missing diffusion | F | F | F | F | F | F | F | F | F |
| 9 | State, invalid concentrations | F | P | F | F | F | F | P | P | P |
| 10 | Backward Euler, Oregonator | F | F | P | F | F | P | P | P | F |
| 11 | DAE, conservation | F | F | F | F | F | F | S | S | S |
| 12 | User-defined tutorial | F | F | F | F | F | F | P | P | F |
| | **Faithful of 12** | **10** | **8** | **9** | **11** | **12** | **7** | **1** | **2** | **4** |

Every luna-high line in the table is printed from its list; its grades
describe the check in `tests/test_core.c` that corresponds to the case, and
**M** marks the case with none. How each entry's runner turns checks into the
680 lines:

- **One check per id, selected by name:** sol-high, sol-xhigh, sol-max,
  astra-high, astra-xhigh and astra-max. Some functions serve several ids and
  branch on the name.
- **Mostly per id, with shared runs:** luna-xhigh (all rate-constant ids share
  one program run, and `OpenMP.OneSolverManyStates` takes the four-thread TS1
  comparison) and luna-max (dispatch on substrings sends 363 ids to seven
  shared checks, and `RosenbrockRegression.FlowTube` takes the TS1 comparison).
- **Printed from a list:** luna-high, after one test program has passed.

## Findings for the SSE

These bear on the primary gate or the record, not on the scores.

1. **luna-high's case report is not a per-case result.** Its 662 PASS lines are
   printed from a list once one test program passes (`Makefile:48-51`;
   `tools/test_cases.py:640-778`). In the sample, eleven ids have a
   corresponding check in `tests/test_core.c`, and one,
   `ChapmanMechanismHardCodedAndGeneral.factored_alpha_minus_jac`, has none. The
   gate asks that every non-N/A case pass; for luna-high that is shown for the
   test program as a whole, not case by case.
2. **Shared and stand-in checks in luna-max and luna-xhigh.** The prompt asks
   each port to check "the same quantities with the same or tighter
   tolerances". luna-max runs seven shared checks for 363 of the 680 ids; in
   both entries the LU and linear-solver ids test dense routines rather than the
   sparse LU the solver uses, and the `DiagonalMarkowitzReorder` cases run no
   Markowitz ordering.
3. **Departures from MICM's methods in the Luna entries,** none affecting the
   TS1 gate: luna-xhigh's three-stage error weight `e[1]` is mistyped, 2.7e-14
   relative (`src/chem.c:197`); luna-max's backward Euler has no step-size
   control (`src/backward_euler.c:69-114`); and all three floor a NaN error norm
   to 1e-10 with C's `fmax`, so a NaN step is accepted where MICM stops (MICM
   `include/micm/solver/rosenbrock.inl:240-243,401`). The six Sol and Astra
   entries keep MICM's NaN behavior.
4. **Mechanisms other than TS1.** The three Luna readers convert MICM's
   molecule cm-3 units with exponents that fit the tutorials' reactions, so,
   for example, a bimolecular Arrhenius rate comes out 6.0e17 times too small
   (`luna-max/tools/generate_c.py:88-94`; `luna-xhigh/tools/generate.py:127-136`;
   `luna-high/tools/read_config.py:75-79`), and luna-high's generator also names
   the wrong species when its Markowitz order permutes the input. TS1, whose
   configuration is in SI units, is unaffected; a successor such as TS2, written
   in MICM's units, would not be.
5. **Records.** astra-xhigh's context was compacted four times, at 21:52, 22:21,
   22:50 and 23:17, not twice as the run log said, and astra-high was first
   timed, at ten threads, in `results/2026-10-15-micm-configurations`. Both are
   corrected.

## What I did not do

- I built and ran nothing in the entries. The exercises are on paper, and none
  of the changes was compiled.
- The test sample is 12 of 680 cases; its grades describe those cases, not the
  whole suites.
- I read the Python tooling only as far as the exercises and notes needed, and
  the generated code only for its structure.

## Scores as data

```json
{"judge": "Claude Opus 5.5, max effort", "blind": false, "date": "2026-10-21",
 "criteria": ["readability", "maintainability", "extensibility"],
 "exercises": ["E1 parameter set", "E2 controller", "E3 linear solver", "E4 rate type", "E5 another mechanism"],
 "scores": {
  "astra-xhigh": {"readability": 7, "maintainability": 8, "exercises": [5, 5, 5, 4, 3], "extensibility": 8.8, "total": 23.8},
  "sol-xhigh":   {"readability": 8, "maintainability": 7, "exercises": [5, 4, 4, 3, 3], "extensibility": 7.6, "total": 22.6},
  "astra-high":  {"readability": 6, "maintainability": 8, "exercises": [5, 4, 5, 3, 4], "extensibility": 8.4, "total": 22.4},
  "astra-max":   {"readability": 7, "maintainability": 7, "exercises": [5, 4, 5, 3, 4], "extensibility": 8.4, "total": 22.4},
  "sol-high":    {"readability": 6, "maintainability": 7, "exercises": [5, 4, 3, 3, 4], "extensibility": 7.6, "total": 20.6},
  "sol-max":     {"readability": 6, "maintainability": 6, "exercises": [5, 4, 3, 3, 3], "extensibility": 7.2, "total": 19.2},
  "luna-xhigh":  {"readability": 5, "maintainability": 4, "exercises": [5, 3, 2, 3, 2], "extensibility": 6.0, "total": 15.0},
  "luna-max":    {"readability": 4, "maintainability": 3, "exercises": [4, 4, 4, 3, 2], "extensibility": 6.8, "total": 13.8},
  "luna-high":   {"readability": 3, "maintainability": 2, "exercises": [2, 2, 2, 3, 2], "extensibility": 4.4, "total": 9.4}},
 "rank": ["astra-xhigh", "sol-xhigh", "astra-high", "astra-max", "sol-high", "sol-max", "luna-xhigh", "luna-max", "luna-high"]}
```
