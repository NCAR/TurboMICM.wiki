# Appendix: The agent as a compiler

Tier 1 asks each agent to take MICM's C++ and produce C that computes the same
results, faster. Read one way, that is compilation: a translation from a
higher-level language to a lower-level one that keeps the meaning and improves
the speed. This page asks how far that analogy holds, using the experiment's own
measurements.

## Lowering C++ to C

MICM makes its main choices at compile time, through templates:
- `SolverBuilder` takes the matrix types and the LU decomposition as template
  parameters (`micm/solver/solver_builder.hpp`);
- `VectorMatrix<T, L>` fixes the number of interleaved cells, `L`, at compile
  time (`micm/util/vector_matrix.hpp`).

Each of MICM's 24 CPU configurations is a separate instantiation, compiled into
its own program ([[MICM configurations|MICM-Configurations]]).

C has no templates. So each agent had to decide, for every compile-time choice
in MICM, what becomes a run-time value, what becomes a function pointer, and what
its Python tooling generates. Two examples from the latest entries' DESIGN.md:
- **astra-xhigh** has one array type whose vector length is a value: zero gives
  MICM's standard ordering, and any positive length gives interleaved groups of
  cells.
- **astra-max** makes the LU algorithm a per-state setting, Mozart or Doolittle,
  and a pair of callbacks can replace both.

What a C++ compiler does by instantiating templates, the agents did by design,
and they wrote C that the C compiler can still optimize. Every entry also reads
MICM's configuration format with its own Python tooling and generates what the C
library builds from, as the prompt requires.

## What the measurement isolates

Tier 1 holds fixed everything a comparison of compilers would hold fixed:
- **the algorithm:** every entry takes exactly the solver steps MICM takes with
  the same cell grouping (281,700 internal steps, 563,400 function calls, and
  845,100 linear solves on the benchmark);
- **the compiler and flags:** Apple clang 21 with `-O3 -DNDEBUG`, for the
  entries and MICM alike;
- **the machine, the input, and the timing.**

What differs is the source code the C compiler is given. So the speedups divide
into two parts ([[Leaderboard]]):
- **Against MICM's default, 3.0 to 3.9 times at 10 threads.** Most of this is
  configuration: MICM's own fastest configuration is 2.84 times faster than its
  default.
- **Against MICM's fastest configuration, 1.07 to 1.37 times at 10 threads and
  1.03 to 1.35 times on one thread.** This part measures the lowering itself:
  how much faster the agents' C runs than clang's compilation of MICM's
  best-configured templates, for the same arithmetic.

Where that second factor comes from is the subject of a planned analysis pass
on every entry: instruction counts, and where the time goes.

## Where the analogy breaks

- **Correctness is tested, not built in.** A compiler's transformations keep the
  program's meaning by construction, barring bugs or flags such as `-ffast-math`
  that give it up. An agent's translation is accepted because it passes MICM's
  680 test cases and agrees with MICM to 1e-10 relative on TS1. The entries'
  final states differ from MICM's by at most 3e-13, about what a compiler's
  reassociation produces: MICM itself moves by about 2e-14 under other compiler
  flags.
- **The same compiler gives different programs.** The six Sol and Astra runs
  produced six different C libraries, of 18 to 65 C source and header files,
  whose benchmark times range from 7.1 to 9.1 s; the three Luna runs, which
  keep MICM's grouping, range from 21 to 32 s. Repeats of a model and effort,
  run as time permits, will show how much one "compilation" varies.
- **Effort is not an optimization level.** Sol's code got faster from high to
  xhigh to max, as `-O1`, `-O2`, `-O3` usually do. Astra's was fastest at xhigh;
  astra-max took the shortest session and the fewest tokens of the three Astra
  runs, and gave slower code than astra-xhigh.
- **The agent profiles; the build may not.** The rules ban profile-guided and
  target-specific compiler flags. Yet every agent measured its code and changed
  it in a loop: profile-guided optimization at the source level, kept portable
  because the result must be ISO C for any compiler and CPU.
- **The output is meant to be read.** Nobody maintains a compiler's output. The
  agents' C is meant to be maintained, and the blind review judges its
  readability, maintainability, and extensibility. The agents also translated the
  test suite and wrote the documentation.
- **Compilation takes hours.** A Sol or Astra run took 1.6 to 2.3 hours and
  1.0 to 1.9 million tokens, and a Luna run up to 3.9 hours and 4.5 million,
  against seconds for clang. The cost is paid once per port.

## Precedents

**Chemistry compilers.** Atmospheric chemistry has compiled mechanisms into code
for decades:
- KPP, the Kinetic PreProcessor (Damian et al., 2002), generates Fortran or C for
  a mechanism's chemical source terms, Jacobian, and sparse LU; see
  [[Appendix: chemistry solver accuracy|Appendix-Chemistry-Solver-Accuracy]] and
  [[Appendix: chemistry solver performance|Appendix-Chemistry-Solver-Performance]].
- MICM's Mozart LU algorithm comes from MOZART's chemistry preprocessor
  ([[MICM configurations|MICM-Configurations]]).
- MICM itself once had an LLVM JIT, which generated code for a given mechanism
  at run time. It was removed
  ([NCAR/micm#886](https://github.com/NCAR/micm/issues/886)); an early draft of
  TurboMICM's prompt offered an LLVM IR option, which the SSE dropped.

**Language models and compilers.** Most of this work operates on compiler
intermediate code or on short programs, not on a whole library:
- **Pass selection** (Cummins et al., 2023,
  [arXiv:2309.07062](https://arxiv.org/abs/2309.07062)): a 7-billion-parameter
  model trained on LLVM assembly chose optimization passes for code size. It cut
  instruction counts by 3.01 % against `-Oz` without extra compilations, about 60
  % of what an autotuner gained with billions of them.
- **Meta's LLM Compiler** (Cummins et al., 2024,
  [arXiv:2407.02524](https://arxiv.org/abs/2407.02524)): models trained on 546
  billion tokens of LLVM IR and assembly reached 77 % of an autotuning search's
  code-size gains, and turned assembly back into IR in 45 % of round trips.
- **Performance-improving edits** (Shypula et al., ICLR 2024,
  [arXiv:2302.07867](https://arxiv.org/abs/2302.07867)): learning from more than
  77,000 pairs of C++ competitive-programming submissions, timed in the gem5
  simulator, the best setup made programs 6.86 times faster on average with eight
  attempts, against 3.66 times for the average human edit.
- **Translation between languages:** DARPA's
  [TRACTOR](https://www.darpa.mil/program/translating-all-c-to-rust) program,
  announced in July 2024, aims to translate legacy C into idiomatic Rust
  automatically, with language models among the tools, evaluated on benchmarks
  from MIT Lincoln Laboratory.
- **Agents building compilers,** rather than acting as one: see the C compiler in
  [[Appendix: LLM agents and scientific code|Appendix-LLM-Agents-and-Scientific-Code]].

## Hard-coding a frozen mechanism

The two fastest entries point to a further step. If generated C is the new
assembly, why keep any generality? Take the mechanism as fixed, and let an agent
specialize everything: the species and matrix indices, the yields, the rate
parameters, a fully unrolled sparse LU, fused kernels, measured and refined over
as many iterations as it takes. Neither fast entry went that far: both still
replay their LU from an operation list.

**Where it fits.** Not in developing mechanisms: chemists revising a mechanism
need to change it at run time, and a configurable library like MICM serves them.
But a mechanism that has been evaluated and adopted becomes a standard, run
unchanged in production for years. TS1 has been CAM-chem's default mechanism
since CESM2.0, revised only occasionally, as TS1.1 and TS1.2
([[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]]). For such a frozen mechanism,
run-time configurability buys little, and one specialization run, a few hours and
one or two million tokens, costs little against years of production use.
Production chemistry has long worked this way: KPP generates a mechanism's code
when a model is built.

**What it needs.** Writing specialized code has become cheap; trusting it has
not. So:
- **A generator, not a hand-written instance.** Frozen mechanisms are still
  revised now and then: a new rate recommendation, a corrected yield. If the agent
  keeps the generator that produces the specialized C, a revision costs a
  regeneration and a re-verification. If the agent wrote the C directly, it costs
  another multi-hour run, with a different result each time. The agent's effort
  belongs in the generator and its templates; the generated C needs to be correct,
  not readable. Tier 1's rule for mechanism-specific code already asks for this:
  generated automatically, for any mechanism, and exercised by the tests.
- **Verification by differential testing.** A solver specialized to one mechanism
  escapes most of MICM's test suite, which exercises many mechanisms. What remains
  is agreement with a slower, generic solver at the same settings, so it has to be
  checked widely: many input seeds, and conditions the benchmark never reaches,
  such as day–night cycles.
- **Parameters as data, where they vary.** Ensembles and uncertainty studies
  perturb rate parameters even in a frozen mechanism. A variant that hard-codes
  the structure (species, stoichiometry, sparsity) but keeps the parameters as
  data keeps most of the speed and that flexibility. Both fast entries already
  split it that way.

**How much it buys, Tier 2 measured** ([[Tier 2 Results|Tier-2-Results]]):
starting from each agent's Tier 1 solution, a generator specialized to TS1
gained 1.22 to 1.46 times for the six Sol and Astra entries and about 3 times
for the two slowest Luna entries, with the Tier 1 gate kept and agreement with
MICM to 14 digits on held-out day–night runs. The generator must handle any
mechanism, and its tests must run it on others, so the work carries over when
TS1's successors, such as TS2 and T4S, come into production.

## What this suggests

- **A test suite can serve as the contract.** Where a code has a test suite and
  reference results, an agent's port can be judged as a compiler is: by
  equivalence on the tests and by speed on a benchmark. NCAR codes with good
  tests are the natural candidates.
- **Compare with the best baseline.** Optimizers are judged against the best
  hand-tuned code, not the default. TurboMICM's Sol and Astra entries are 3 to 4 times faster than MICM's default and 1.0 to 1.4 times faster than its best configuration.
- **Measure the variance.** One run is one sample from a compiler that is not
  deterministic; repeat runs show how far to trust it.
- **Specialize what is frozen.** For a reference mechanism used unchanged for
  years, an agent-built generator of fully specialized code may pay for itself
  many times over, provided its output is verified as widely as it is used.
- **Tier 3 goes past compilation.** Choosing a different numerical method is no
  longer translation; see [[Tier 3 Design|Tier-3-Design]].
