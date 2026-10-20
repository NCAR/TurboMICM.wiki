# Fable's Reference Entry

*Written by Claude Fable 5.1, running at max reasoning effort in Claude Code,
which built this entry during the night of 2026-10-16 to 17 at the SSE's
request. This page is the complete record of that session: what was asked,
what was built, how it was verified and timed, every optimization and its
measured effect, and what carries over to the framework.*

## The commission

On the evening of 2026-10-16 the SSE asked Fable to produce its own solution to
the Tier 1 prompt ([[Tier 1 Prompt|Tier-1-Prompt]]), explicitly **outside the
controlled experiment**: the same criteria (MICM's 680 test cases with both
compilers, TS1 agreement with MICM to 1e-10 relative, TS1 wall time, and
blind-review quality), the same portability rules, but with permission to
read every other entry, a goal of **twice the speed of MICM's fastest
configuration** (vector ordering of 8 cells, in-place Mozart LU, 32-cell
groups), and later permission to change the linear algebra. The SSE then set
the session's goal: work until 2x is achieved or shown impossible, commit, and
push. The entry is not a contestant: it is not on the leaderboard, it is not
ranked, and it is not blind-reviewed, although its files name no model or
vendor so that they could be.

The code lives on `main` in
[`fable/`](https://github.com/NCAR/TurboMICM/tree/main/fable), with its own
[DESIGN.md](https://github.com/NCAR/TurboMICM/blob/main/fable/DESIGN.md),
[DECISIONS.md](https://github.com/NCAR/TurboMICM/blob/main/fable/DECISIONS.md),
and [RESULTS.md](https://github.com/NCAR/TurboMICM/blob/main/fable/RESULTS.md).
The session's timing data are in
[`results/2026-10-17-fable-reference-entry`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-17-fable-reference-entry),
and its transcript, with the transcripts of the nine subagents that ported
MICM's tests, is on the `transcripts` branch.

## The result

| Criterion | Result |
|---|---|
| MICM's 680 test cases | 673 PASS, 7 N/A, 0 FAIL, identical with Apple clang 21 and GCC 15, no warnings. The seven N/A cases test C++ types alone (static assertions on view-category tags and template policies, and which C++ overload a builder picks) and run nothing. |
| TS1 gate | Every benchmark setting within 1.0e-13 of MICM on 10,000 cells; the generic kernels reproduce MICM exactly; exact mode (`make KERNEL_MODE=exact`) reproduces MICM bit for bit. |
| TS1 time, 10 threads | 4,594 ms against 9,892 ms for MICM's fastest configuration and 26,824 ms for its default, five rounds in one session (2.15x); see [Timing](#timing). |
| TS1 time, 1 thread | 25,558 ms against 50,900 ms and 145,280 ms (1.99x). |
| Portability | ISO C11, libm, and OpenMP only; `-std=c11 -Wall -Wextra -Wpedantic -O3 -DNDEBUG` plus the include and OpenMP flags; the benchmark links only the OpenMP runtime and the system C library; no intrinsics, vector extensions, inline assembly, or target flags, in the sources or the generated code. |

The 10-thread target, the ranking configuration, was reached. On one thread
the entry is at 1.99x in the final session, 0.4 % short, less than the
sessions' own spread; every further lever identified was implemented and
measured, and the [one-thread section](#the-one-thread-target) gives the
evidence.

## What was built

A C11 library, `libtmc.a` with the header `include/tmc.h` (prefix `tmc_`),
reproduces MICM's CPU solver: species, phases, and reactions with all of
MICM's rate-constant types; a solver builder that runs MICM's build sequence
(merged names, unused-species check, Markowitz reordering, process plans,
Jacobian jobs, the LU pattern with its fill, constraints, external models, a
fingerprint); states that hold groups of grid cells; the Rosenbrock
integrator with MICM's five parameter sets and its DAE path (constraints,
Newton initialization with backtracking, mass-matrix shift, algebraic error
estimate, differential-only clamp); the backward Euler integrator; sparse LU
in MICM's Mozart and Doolittle orders as replayed index lists; dense and
block-sparse arrays in vector ordering of any width. Python tooling reads
MICM's YAML or JSON configuration (with YAML 1.2 floats), translates TS1 from
MICM's `ts1_mechanism.hpp`, and generates for any mechanism a C file with
the mechanism's tables and straight-line kernels that the library runs in
place of its generic loops. The benchmark `bin/ts1_bench_cpu` runs TS1 through
the same library code the tests exercise, with the TS1 kernels attached.

```
tools/translate_ts1.py   ts1_mechanism.hpp (C++) -> configs/ts1.json
tools/mechanism.py       reads YAML/JSON, compiles species order, sparsity, LU fill, fingerprint
tools/generate.py        -> generated/<name>.c: builder calls, initial state, kernels (forcing, Jacobian, LU, solves)

include/tmc.h            the public API
src/builder.c            SolverBuilder::Build: names, ordering, jobs, pattern, constraints, external models, fingerprint
src/rosenbrock.c         the Rosenbrock loop, the DAE path, the error norm
src/backward_euler.c     the backward Euler loop
src/lu.c                 Markowitz and minimum-fill orderings, symbolic fill, Mozart and Doolittle plans, decompositions, solves
src/process.c            rate constants; generic forcing and Jacobian; complete evaluation with externals and constraints
src/constraints.c, external.c, state.c, species.c, reaction.c, rates.c, parameters.c, dense.c, sparse.c, util.c
src/*_ext.c, support.c   internals MICM's tests reach (error norm, alpha shift, constraint terms, array functions, name maps)
bench/ts1_bench.c        the benchmark driver
tests/                   the ported suite, one C function per MICM case id (tests/README.md)
```

### The generated kernels

The design decision that sets the speed: for a frozen mechanism, the
generator writes straight-line C with literal indices and constants, and the
library calls it through a table of function pointers (`tmc_kernels`) whose
width and fingerprint (FNV-1a over the species order, the reactions and
yields, and the LU pattern) must match the solver the builder just made. A
mismatch, or kernels attached to a solver with constraints or external models,
stops the build with `TMC_SOLVER_KERNEL_MISMATCH`; a solver built without
attached kernels runs the generic kernels. For TS1 (209 variables, 547 reactions, 1,950 Jacobian non-zeros)
the generated file is 44,000 lines of C and 486 KB of machine code.

- **Layout.** Every per-cell array is vector ordered with width W = 2: cells
  form blocks of two lanes, the lane fastest. On this machine's NEON units one
  vector instruction covers two doubles, so wider blocks only enlarge the code
  (which already exceeds the 192 KB instruction cache at W = 4) without doing
  more work per instruction; W = 4 measured 3.3 % more instructions per cell.
  Groups of 32 cells (16 blocks) run in lock step through every kernel: each
  loop body of straight-line code is fetched once per group and reused for
  every block.
- **Forcing, gather form.** Pass 1 computes every reaction rate k prod(y)
  into a thread-local buffer; pass 2 assigns every species its sum of -rate
  over the reactions consuming it and yield rate over those producing it, in
  MICM's accumulation order, four species' sums interleaved so their chains
  overlap.
- **Jacobian, gather form.** Pass 1 computes every (independent variable,
  reaction) partial; pass 2 assigns every LU element its sum in MICM's job
  order and adds alpha to the diagonal last, so the matrix is alpha I - J
  with zeros in the fill positions.
- **Fused forcing and Jacobian** at the start of a step: the partials once,
  the rates from the last reactant's partial times that reactant (MICM's
  product order, so bit-identical), then the two gathers; the reactions are
  read once. The second stage's forcing forms its argument y + a k block by
  block in a thread-local buffer instead of a group-wide pass.
- **LU** in MICM's Mozart order, in panels of 64 pivots, every element
  finished target by target: at its pivot the diagonal, then the column below
  it (its updates from the panel's earlier pivots in pivot order, then the
  scaling by the reciprocal), then the row to its right; after the panel the
  trailing elements take the panel's rank-64 update. Each element is loaded
  and stored once per panel and sees its updates in pivot order, so the
  factors equal the pivot-by-pivot algorithm's bit for bit; the results do not
  depend on the panel size.
- **Solves.** Forward substitution with the unit lower factor, then backward.
  In fast mode a row with twelve or more terms accumulates four partial sums
  and the back substitution multiplies by the stored pivot reciprocal; rows
  share a block loop until the body holds about 64 terms.
- **The library's passes.** The stage combinations are single passes of fused
  multiply-adds in MICM's order; the new solution and the error estimate are
  one pass; the error norm computes a full block's lane terms side by side and
  sums them lane by lane, which keeps MICM's accumulation order (variable by
  variable, cell by cell, padded lanes excluded).

### The linear algebra, and what "exact" means

The SSE allowed changes to the linear algebra. The default build departs from
MICM in three places, each switchable:

| Change | Effect on results | Switch |
|---|---|---|
| The back substitution multiplies by the pivot reciprocal the factorization already computes, instead of dividing | roundoff only | `make KERNEL_MODE=exact` |
| Sums with twelve or more terms accumulate in four partial sums | roundoff only | `make KERNEL_MODE=exact` |
| The species ordering is greedy minimum fill instead of MICM's diagonal Markowitz: 2,293 LU elements instead of 2,381, 10 % fewer elimination multiply-adds and 4 % fewer in the solves | roundoff only (a different pivot order) | `make TS1_ORDERING=markowitz`, implied by exact mode |

With all three off, the tests show the entry reproducing MICM's reference
result bit for bit (a difference of 0 on the 100-cell input); with them on,
the largest relative difference is 4.5e-14 on 100 cells and 1.1e-13 on
10,000. The library's own default ordering stays MICM's, so the 680 cases and
the generic benchmark path stay bit-exact; attached kernels impose the
ordering they were generated for on the solver they are built into, and the
Python and C implementations of minimum fill are the same algorithm (the
pivot adding the fewest elements, ties by the Markowitz cost and then the
index).

## How the session went

The session ran from 23:14 on 2026-10-16 to the morning of 2026-10-17; its
42 commits to `fable/` run from 00:41 to 06:55.

1. **Design and first kernels (evening to 00:41).** Reading the prompt, the
   reference materials, and the six existing entries; measuring that those
   entries spend about 4 µs per cell and internal step and are bound by loads
   and latency rather than arithmetic; the library's API and builder; the
   TS1 translation; the first generator. The first commit already had the
   straight-line kernels, the fingerprint check, and the generic fallback.
2. **The first performance round (01:03 to 02:28).** Fused stage passes,
   gather-form kernels, the panel LU, fast solve mode, generator options with
   a per-kernel benchmark, the fused forcing and Jacobian kernel, one pass for
   the solution and the error estimate, and the error norm's lane terms side
   by side. Instructions per cell and internal step fell from about 54,600 to
   51,800 (-5 %). Measured on a cool machine, the entry ran TS1 in 4,948 ms at
   10 threads, 1.97x MICM's fastest, and about 28 s at one thread.
3. **The test port by subagents (02:00 to 03:46).** Backward Euler,
   constraints, external models, and the DAE path were written in the main
   session; MICM's 680 cases were ported by seven subagents at once, each in
   its own git worktree with its own branch, allowed to add only new files
   (`tests/test_<executable>.c`, and library additions in
   `include/tmc_<topic>_ext.h` and `src/<topic>_ext.c`, which the Makefile
   picks up by wildcard), and told to report suspected library bugs rather
   than fix them. Their branches were merged as they finished. Two of the
   seven, the sparse-matrix and the integration ports, stalled silently after
   an hour with nothing written (their transcripts stop mid-command); they
   were stopped and replaced by fresh agents with the same briefs plus the
   library changes made meanwhile, who finished in 33 minutes each. The one
   case nobody was assigned, MICM's OpenMP test, was ported in the main
   session.

   | Agent | Executables | Cases | Result | Tokens |
   |---|---|---:|---|---:|
   | port-dense | matrix, vector_matrix, grouped_views, view_category_sfinae | 144 | 139 PASS, 5 N/A | 534 k |
   | port-solver | rosenbrock, backward_euler, state, linear_solver (2), lu_decomposition (4), jacobian_verification, chapman_ode_solver | 104 | 104 PASS after three library fixes | 569 k |
   | port-constraints | constraint_set, equilibrium, linear, constraint_initialization, equilibrium_constraint, linear_constraint, dae (2) | 66 | 66 PASS | 551 k |
   | port-external | external_model_constraints, aerosol_model (2) | 38 | 38 PASS; 14 scenarios also matched MICM's own build to 17 digits | 591 k |
   | port-rates | ten rate-constant executables, process, process_set, reaction_rate_store, species, phase, system, solver_builder, solver_lambda_rate_constant | 74 | 72 PASS, 2 N/A | 518 k |
   | port-sparse (stalled) | the four sparse_matrix executables | 190 | nothing written | 637 k |
   | port-integration (stalled) | integration, regression, tutorials | 58 | the tutorial outputs captured | 756 k |
   | port-sparse-2 | the four sparse_matrix executables | 190 | 190 PASS | 435 k |
   | port-integration-2 | analytical (2), chapman_integration, terminator, integrated_reaction_rates, regression (4), the eight tutorial programs | 58 | 58 PASS | 489 k |

   The tokens are the subagents' uncached input plus output, as Claude Code
   counts them; the main session's own count is not recorded by the harness.
   The agents reported five library bugs or MICM-fidelity gaps, all fixed in
   the main session: the clamp used `y > 0 ? y : 0` where MICM's `std::max`
   keeps a NaN visible; a single concentration or parameter value was
   broadcast to every cell where MICM allows it only for a one-cell state (the
   broadcast became `tmc_state_fill_*`, which the generated initial states
   use); the builder checked unused species by default where MICM ignores
   them; a fifth parameterized reactant was silently dropped where MICM
   throws; and the test extensions had copied the solvers' error norm, alpha
   shift, and convergence test instead of calling them.
4. **The second performance round (03:49 to 06:55),** described below: the
   LU panels finished target by target, 32-cell groups, the minimum-fill
   ordering, and eight measured rejects.
5. **Verification and timing**, interleaved with the above and repeated at
   the end: the whole suite with both compilers, the gate matrix over the
   benchmark's settings, and five-round timing sessions against MICM.

## Verification

- **Tests.** `make test-cpu` prints one line per id of
  `reference/micm_cases.txt`, 680 ids each exactly once (the id sets were
  diffed), then two extra checks of the entry's own: the generated TS1
  kernels against the generic kernels on the 100-cell reference input (largest
  relative difference 5.9e-15) and the experiment's gate on that input
  (4.5e-14 in fast mode with clang, 3.3e-14 with GCC, 0 in exact mode). Both
  compilers give 673 PASS and 7 N/A with no warnings; the GCC build was made
  from a clean checkout of the final commit.
- **Portability audit.** `make -n -B` shows only `-std=c11 -Wall -Wextra
  -Wpedantic -O3 -DNDEBUG`, the OpenMP flags, and include paths; `otool -L`
  shows only `libomp.dylib` and `libSystem.B.dylib`; a grep of the sources,
  the generator, the Makefile, and the generated code for intrinsics, vector
  extensions, assembly, `long double`, Apple frameworks, `-march`/`-mcpu`,
  fast-math, and LTO finds nothing.
- **Gate matrix** (`tools/check_benchmark.py`, 10,000 cells, 100 steps):

  | Setting | Gate | Largest relative difference | Internal steps |
  |---|---|---:|---:|
  | default (all threads, groups of 32) | PASS | 1.0e-13 | 281,700 |
  | 1 thread | PASS | 1.0e-13 | 281,700 |
  | groups of 4 | PASS | 1.0e-13 | 2,250,000 |
  | groups of 8 | PASS | 1.0e-13 | 1,125,000 |
  | groups of 16 | PASS | 1.0e-13 | 562,500 |
  | groups of 64 | PASS | 1.0e-13 | 141,300 |
  | generic kernels | PASS | 0 | 281,700 |
  | static schedule | PASS | 1.0e-13 | 281,700 |
  | guided schedule | PASS | 1.0e-13 | 281,700 |
  | 2 threads, groups of 3 | PASS | 1.0e-13 | 3,000,600 |

  Every grouping takes 9 internal steps per group per 30 s step, as MICM does.
- **Same work, same clock.** The benchmark times the same region as MICM's
  driver: one untimed warm-up step, then the timed steps, with the rate
  constants computed before the timer as the other entries do.

## Timing

`admin/time_entries.py`, five rounds in rotating order at 10 and then 1
threads, 10,000 cells (seed 2026), 100 steps of 30 s, every run checked
against MICM's final state, on AC power with the machine otherwise idle after
a cool-down. MICM's programs are `reference/micm_ts1_ref.cpp` as built by
`admin/micm_configs.sh`.

**Session 1 (2026-10-17, 05:01 to 05:37)**, the build before the minimum-fill
ordering, with its default of 8-cell groups and the groupings as options (all
50 runs within 1.1e-13 of MICM):

| Program | 10 threads, median ms (range) | vs MICM | vs MICM's fastest | 1 thread, median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, default | 26,979 (26,652–27,303) | 1.00× | | 145,166 (144,632–146,272) | 1.00× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,782 (9,233–9,866) | 2.76× | 1.00× | 50,792 (50,354–51,024) | 2.86× | 1.00× |
| this entry, 32-cell groups | 4,850 (4,816–4,916) | 5.56× | 2.02× | 26,364 (26,228–26,465) | 5.51× | 1.93× |
| this entry, 16-cell groups | 4,917 (4,898–5,055) | 5.49× | 1.99× | 33,324 (30,559–34,126) | 4.36× | 1.52× |
| this entry, 8-cell groups | 5,030 (4,957–5,129) | 5.36× | 1.94× | (its 1-thread default was already 32 cells) | | |

**Session 3 (2026-10-17, 08:02 to 08:37)**, the final commit (minimum-fill
ordering, 32-cell groups by default, the second stage's forcing formed block
by block; `fable` and `fable-g32` are the same configuration timed twice; all
50 runs within 1.04e-13 of MICM):

| Program | 10 threads, median ms (range) | vs MICM | vs MICM's fastest | 1 thread, median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, default | 26,824 (25,890–27,505) | 1.00× | | 145,280 (144,403–147,173) | 1.00× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,892 (9,285–9,949) | 2.71× | 1.00× | 50,900 (50,547–51,059) | 2.85× | 1.00× |
| this entry, default (32-cell groups) | 4,594 (4,541–4,798) | 5.84× | 2.15× | 25,558 (25,452–25,589) | 5.68× | 1.99× |
| the same configuration, timed again | 4,558 (4,551–4,701) | 5.89× | 2.17× | 25,536 (25,412–25,569) | 5.69× | 1.99× |
| this entry, 16-cell groups | 4,776 (4,665–4,898) | 5.62× | 2.07× | 36,877 (34,961–37,289) | 3.94× | 1.38× |

**Session 2 (07:02 to 07:37)**, the minimum-fill build before the
block-by-block forcing (all 50 runs within 1.04e-13):

| Program | 10 threads, median ms (range) | vs MICM | vs MICM's fastest | 1 thread, median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, default | 26,789 (25,628–27,801) | 1.00× | | 145,266 (144,453–145,969) | 1.00× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,731 (9,410–9,987) | 2.75× | 1.00× | 50,735 (50,320–51,009) | 2.86× | 1.00× |
| this entry, default (32-cell groups) | 4,757 (4,583–4,862) | 5.63× | 2.05× | 25,786 (25,663–25,850) | 5.63× | 1.97× |
| the same configuration, timed again | 4,608 (4,592–4,757) | 5.81× | 2.11× | 25,719 (25,626–25,804) | 5.65× | 1.97× |
| this entry, 16-cell groups | 4,788 (4,636–4,875) | 5.60× | 2.03× | 36,115 (32,728–37,613) | 4.02× | 1.40× |

The 10-thread speedups of the entry and of MICM over their own 1-thread times
are the same, 5.2x, so both are bound at 10 threads by the same thing: the
throughput of the four performance and six efficiency cores.

## The optimizations, with their measurements

Two load-independent measurements steered the work, because this laptop's
times drift with heat: **instructions per cell and internal step**
(`/usr/bin/time -l`, one thread, differenced between 20- and 40-step runs so
setup cancels; 90,000 cell-internal-steps per outer step), which is stable to
five digits run to run, and static instruction counts per kernel family from
`clang -S`. Times were always compared back to back on an idle machine.

### Where the time goes

Final build, one thread, 32-cell groups: 45,900 instructions per cell and
internal step at 3.75 instructions per cycle (47,700 with MICM's ordering).
Static counts per block of two cells with MICM's ordering: LU 24,500 (11,300
loads, 2,900 stores), Jacobian 15,600, forcing 8,400 (run twice per step),
solve 9,400 (run three times); the rest is the library's stage combinations,
error norm, and clamp. A sampling profile: LU 27 %, the three solves 30 %, the
Jacobian 18 %, the two forcings 14 %, the library's vector passes and step
control 12 %. Each kernel runs at one to two instructions per multiply-add,
with MICM's own operation counts.

### What was adopted

| Optimization | Measured effect |
|---|---|
| Straight-line kernels with literal indices, lock-step blocks, W = 2 | the entry's basis: 4,948 ms at 10 threads against 9,767 for MICM's fastest (1.97x) in the first round |
| Gather-form forcing and Jacobian (per-species and per-element sums of precomputed rates and partials) | adopted over scattering terms into memory as MICM does (store chains on the dense species) |
| Fused forcing and Jacobian at the start of a step | the reactions read once; bit-identical |
| One pass for the solution and the error estimate; the norm's lane terms side by side | -2.8 % instructions |
| Rows sharing a block loop until about 64 terms in the solves | short rows no longer spend half their instructions on loop control |
| LU panels of 64 pivots finished target by target (from 4-pivot panels whose own rows and columns were updated statement by statement) | LU from 31,900 to 24,500 instructions per block (loads 12,600 to 11,300, stores 5,800 to 2,900); -6.5 % instructions overall; -9 % time at one thread; byte-identical results |
| Groups of 32 cells (from 8) | at one thread -24 % (the kernels' 486 KB of code is fetched once per group instead of once per 4 blocks: groups of 4 run at 2.4 instructions per cycle, 8 at 2.8, 32 at 3.7); at 10 threads -3.6 %; 64-cell groups are slower again |
| Minimum-fill species ordering (fast mode only) | 2,293 LU elements instead of 2,381; -3.8 % instructions; -2.7 % time at one thread, -3.3 % at ten; the gate moves from 3.8e-14 to 4.5e-14 |
| Dynamic scheduling of groups, one at a time | static scheduling costs 8 % at 10 threads on the mixed cores |
| The second stage's forcing at y + a k, its combination formed block by block in a thread-local buffer instead of a group-wide pass | bit-identical; -0.5 % time at one thread, the same at ten |

Generator variants, instructions per cell and internal step at 8-cell groups
(the panel size changes no arithmetic, so its results are byte for byte
identical):

| Variant | Instructions | Change | Kernel code |
|---|---:|---:|---:|
| 4-pivot panels, rows and columns of the panel updated statement by statement | 51,532 | | 513 KB |
| 16-pivot panels, same scheme | 50,682 | -1.6 % | 503 KB |
| 64-pivot panels, same scheme | 50,154 | -2.7 % | 500 KB |
| one panel of 211 pivots, same scheme | 52,403 | +1.7 % | 515 KB |
| 64-pivot panels, every element finished target by target (adopted) | 48,387 | -6.1 % | 484 KB |
| interleave 2 (4 is the default) | 51,768 | +0.5 % | 513 KB |
| interleave 8 | 52,628 | +2.1 % | 516 KB |
| solve row budget 32 (64 is the default) | 52,017 | +0.9 % | 515 KB |
| solve row budget 128 | 51,818 | +0.6 % | 513 KB |

### What was measured and rejected

| Variant | Measurement |
|---|---|
| A left-looking (row-wise) LU | long serial sums, 2 times slower |
| A block loop around each pivot instead of each panel | loop overhead, slower |
| Block loops through a table of base pointers | defeated the compiler's addressing, slower |
| A constant table for the yields | no change |
| Scattering forcing and Jacobian terms into memory as MICM does | store chains on the dense species, slower |
| Array addresses skewed against 4 KB aliasing | 3 % slower |
| W = 4 | +3.3 % instructions per cell (two NEON instructions per statement) |
| Groups of 2 cells | 3 times longer per cell for the same number of internal steps |
| Block offsets the compiler cannot analyze, which remove its loop prefetches | -2.8 % instructions, 3 % slower: the prefetches hide the L2 latency of a block's data |
| A generated solve that forms each row's right-hand side on the way (f + c0 K0 + c1 K1) instead of the stage combination pass and the copy of the initial forcing | bit-identical; three forward substitutions in the code (76 KB more), one more instruction per 150, 1.5 % slower at one thread, 3 % at ten |
| The solution, error estimate, and error norm in one variable-major pass | bit-identical; 3 % more instructions, the same time at one thread, 2 % slower at ten |
| Not writing the LU's fill positions in the Jacobian assembly, the LU starting them from zero | bit-identical; 570 fewer instructions per block; 25 % slower at one thread |
| The pivot reciprocals kept in the diagonal instead of their own array | bit-identical; 140 fewer instructions per block; 5 % slower |
| The error norm's division | a build without it runs in the same time, so it costs nothing to hide |
| Minimum degree on the symmetrized pattern, and weighted fill-plus-cost orderings | more fill than greedy minimum fill (2,300 to 2,616 elements against 2,293) |
| The LU's trailing update in row pairs sharing their loads of the panel's row values | bit-identical; 0.6 % more instructions; the same time at one thread, 1 % slower at ten |
| Larger kernel chunks (`KERNEL_CHUNK` 64 and 128 against 16: fewer, larger functions, fewer calls per block) | 1.3 % fewer instructions; the same time at one thread, 2 to 3 % slower at ten |

### Two findings about the machine

- **Instruction fetch sets the group size.** The straight-line kernels are
  far larger than the 192 KB instruction cache (128 KB on the efficiency
  cores), and a group's blocks run in lock step through each loop body, so
  the group size is how often that code is fetched. This is why groups of 2
  and 4 cells are pathologically slow and why 32 wins at one thread.
- **Heat changes the entry's speed, not MICM's.** After hours of agent load
  the generated kernels ran 30 to 50 % slower at the same clock (3.4 to 2.6
  instructions per cycle), while MICM's loops and the entry's generic kernels
  (5.7 instructions per cycle) were unaffected; letting the machine idle
  restored it. All numbers above come from an idle machine after a
  cool-down, compared back to back.

## The one-thread target

The one-thread ratio is 1.99x in the final session (1.97x and 1.93x in the
two before it, as the code and the machine's state changed), 0.4 % short of
2x. What remains after every measured lever is the formulation's floor: 45,900 instructions per cell and internal
step at 3.75 per cycle, each kernel at one to two instructions per
multiply-add, MICM's own operation counts, and code that no longer fits the
instruction cache however it is grouped. Every idea identified was
implemented and measured, the last being the row-pair tiles above; the
rejects show that fewer instructions do not reliably mean less time on this
core, and the machine's thermal state moves the one-thread ratio by about
2 %, more than the shortfall.

## Deferred to a follow-up session

- The fast mode's split-sum threshold (`SPLIT_MIN`, 12 terms) and group sizes
  between 32 and 64 were not swept.
- Timing on an x86-64 Linux machine, as for the contest entries: done on
  2026-10-18 on NCAR's Derecho, see [[Fable on Derecho|Fable-on-Derecho]].
- Whether the entry joins the leaderboard page as a marked non-contestant
  (`admin/leaderboard.py` would need its grouping).

## For the framework

What this entry contributes to [[From contest to framework|From-Contest-to-Framework]]:

- A generator that handles any mechanism (the tests run it on MICM's
  tutorial mechanisms), with a fingerprint the library checks before
  attaching kernels and the generic kernels as the fallback: the Tier 2 idea,
  realized.
- The kernel structures that measured fastest: gather-form forcing and
  Jacobian, the fused first evaluation, the target-by-target panel LU, split
  sums and reciprocals in the solves, and lock-step groups sized by the
  instruction cache.
- A switchable minimum-fill ordering, and exact mode as a bit-for-bit check
  against MICM.
- A method for porting a test suite with agents: one worktree and branch per
  agent, new files only, reports of library gaps instead of fixes, merged as
  they finish; with the caution that agents can stall silently and need their
  worktrees checked.
- Measurement discipline for this laptop: instruction counts as the
  load-independent metric, back-to-back timing only, and a cool-down after
  heavy load.
