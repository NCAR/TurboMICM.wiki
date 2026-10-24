# From Contest to Framework

The contest among OpenAI's coding agents is a means to an end: chemistry solver
code that NCAR's models can use. When the contest is done, Anthropic's Claude Opus
and Claude Fable, at max reasoning effort, will build on its results a framework
usable from MUSICA, CheMPAS-A, CAM-chem, and other host models. The SSE directs
that work, as it directs the contest
([[Role of Claude in the Design|Role-of-Claude-in-the-Design]]).

## What the contest feeds in

- **Tier 1:** verified, portable C ports of MICM's CPU solver, timed against all
  of MICM's configurations, with an account of how each is built
  ([[Tier 1 Results|Tier-1-Results]], [[Tier 1 Implementations|Tier-1-Implementations]],
  [[Leaderboard]]).
- **Tier 2:** generators that specialize the solver for a frozen mechanism such
  as TS1, and how much that buys: 1.2 to 1.5 times on the six fast Tier 1
  solvers and about 3 times on the two slowest ([[Tier 2 Results|Tier-2-Results]]).
- **Tier 3:** new numerical methods, with their accuracy measured on day–night
  scenarios: a step carried across intervals in a new integration loop takes
  13.4 times less time than MICM's at 2 digits and 7.3 at 3, and Fable's
  reference solution 18.9 and 11.2 ([[Tier 3 Results|Tier-3-Results]]).

## REAPER: the run-time path

The framework's run-time path is named REAPER: **R**un-time: **E**mit,
**A**ssemble, **P**lug in, **E**xecute, **R**euse. One verb per step, in the
order the host model takes them:

- **Emit.** From the mechanism the host model loaded, the solver builder makes
  its plans (the species order, the sparsity pattern, the LU fill, and a
  fingerprint of them), and the generator expands the plans into straight-line
  C: the mechanism's tables and its kernels for the forcing, the Jacobian, the
  LU factorization, and the solves, with every index and fill position a
  literal.
- **Assemble.** The system compiler builds that C into a shared library, once.
- **Plug in.** The host model loads the library (`dlopen`) and registers its
  kernels through the solver's function pointers, after checking that their
  fingerprint matches the mechanism that was loaded. The generic kernels stay
  as the fallback.
- **Execute.** The solver runs with the kernels attached.
- **Reuse.** The library is cached under a hash of the mechanism, the
  compiler, and the flags. The next run with the same hash skips Emit and
  Assemble.

The name is an analogy. A reaper cuts a field into straight rows; REAPER cuts
a mechanism's reaction graph into straight-line code. It harvests straight-line
kernels from the mechanism at run time, and the generic loops stand in wherever
nothing has been harvested.

The [[Fable reference entry|Fable-Reference-Entry]] emits these kernels when
it is built, and ran TS1 2.15 times faster than MICM's fastest configuration
at 10 threads. REAPER moves the emission to the host model's run time, so the
mechanism need not be frozen when the model is built. The SSE adopted the
name on 2026-10-21, from Fable's proposals.

### REAPER and a JIT

REAPER compiles after the host model has loaded its mechanism, as a
just-in-time (JIT) compiler does, so it can specialize as far: every index a
literal, the LU fill unrolled. It is just in time in when it compiles, and
ahead of time in how: a compile done once, at first use, and remembered. It
differs from a JIT in where the compiler runs and how long the code lasts.

| | Embedded JIT | REAPER |
|---|---|---|
| Compiler | A library linked into the host model, such as LLVM ORC in MICM's removed JIT | The system C compiler, run as a separate process |
| Output | Machine code in the host's memory | C source and a shared library, on disk |
| Lifetime | The process, by default | The cache, under a hash of mechanism, compiler, and flags, for later runs |
| Loading | None; the code is already in the process | `dlopen`, then registration through the solver's function pointers |
| Dependencies | A compiler library, such as LLVM, whose API changes between versions | A C compiler on the machine |

The JIT vocabulary maps onto REAPER's steps:

- **The fingerprint check is a specialization guard.** The kernels run only
  while the mechanism they were generated for is the one loaded.
- **The generic kernels are the fallback tier.** Where a JIT deoptimizes to
  slower code when a guard fails, REAPER keeps the generic solver, which runs
  any mechanism.
- **Reuse is a persistent code cache.** A JIT's code lasts, by default, as
  long as its process. Numba's cache option and Julia's package images are
  among the JITs that also keep it on disk.

What REAPER gives up is an in-process compiler. A first run on a new
mechanism waits for the system compiler. TS1's generated kernels run to 16,000 to 21,000 lines of C in the Tier 1 entries that generate them, and the Tier 2 generators' fully specialized solvers to 26,000 to 114,000 lines; regenerating and rebuilding one took 3 to 69 s on the M5 Pro ([[Tier 2 Results|Tier-2-Results]]). The machine also needs a C compiler; where it has
none, the ahead-of-time path generates and links the kernels when the host
model is built. What REAPER gains is release from the costs that made MICM
remove its JIT: no LLVM version to pin, no compiler API to keep in step with
the solver's interfaces, and an artifact that can be read, compared, tested,
and shipped like any other C.

REAPER has a close precedent in PyTorch. Its compiler, TorchInductor,
generates C++ with OpenMP for CPUs, and its C++ code cache "compiles and
caches C++ libraries". The cache's key "hashes the source and build command",
and the library is loaded with `cdll.LoadLibrary`, which is `dlopen` on Linux
and macOS (`torch/_inductor/codecache.py`, read on 2026-10-21).

### The lineage: independently compiled subprograms

Plug in is the latest form of an idea as old as programming languages. Peter
Wegner's survey "Programming Languages: The First 25 Years" (IEEE
Transactions on Computers, vol. C-25, no. 12, December 1976) traces it
through four of its thirty milestones:

- **M2, the book by Wilkes, Wheeler, and Gill (1951),** "discusses
  subroutines and subroutine linkage". Its "initial orders", for EDSAC, "act
  like a sophisticated loader".
- **M3, assemblers (1950–1960).** "The term 'assembler' was introduced by
  Wilkes, Wheeler, and Gill to denote a program which assembles a master
  program with several subroutines into a single run-time program." Only
  later did the word narrow to a translator of symbolic machine code.
- **M5, Fortran (1954–1958),** introduced "independently compiled
  (nonrecursive) subroutines". Its storage was laid out so that "relative
  addresses of entities in all subroutines and COMMON data blocks could be
  assigned at compile-time and converted to absolute addresses at load
  time." The compiler never sees the other subprogram; the loader joins
  them.
- **M8, PL/I (1964–1969),** lists "external (independently compiled)
  procedures" among its features.

REAPER continues that line in three ways:

- **Plug in is load-time linking, done later.** Fortran's loader bound an
  external subprogram when the program was loaded. `dlopen` binds one, by
  name, into a process that is already running.
- **The fingerprint check is the interface check that separate compilation
  lacked.** A Fortran caller and a separately compiled subprogram could
  disagree about their arguments, and neither compiler would notice, until
  Fortran 90 gave procedures explicit interfaces. A C header checks the
  kernels' signatures. The fingerprint checks what no header can express,
  the mechanism the kernels were generated for.
- **Assemble keeps its 1951 meaning.** The host model, with its generic
  solver, is the master program, and the mechanism's kernels are its
  subroutines, joined into one run-time program. What is new is that a
  program writes the subroutines, from the mechanism, just before they are
  assembled.

Wegner draws a lesson from Fortran: "the model of implementation in the mind
of the language designers may strongly affect the design of the language."
Fortran's model fixed every address before the program ran, and it "required
the exclusion from the language of arrays with dynamic bounds and recursive
subroutines." A chemistry solver makes the same choice about its mechanism:

- **The generic solver keeps the mechanism as data,** the counterpart of
  arrays with dynamic bounds. It runs any mechanism, read at run time,
  through index tables.
- **KPP-based models take Fortran's side.** They fix the mechanism when the
  model is built, and in return get code written for that mechanism.
- **REAPER takes both.** It has the build-time knowledge of the second
  without freezing the mechanism, because it moves compile time to after the
  mechanism is loaded.

## Questions for the framework

- **How mechanism-specific code reaches a host model.** It can be generated when
  the model is built, as KPP-based models do; generated, compiled, and cached at
  run time (REAPER, above); or compiled by an embedded JIT. MICM removed its own LLVM JIT in
  December 2025 ([NCAR/micm#886](https://github.com/NCAR/micm/issues/886)), as
  unused and costly to keep in step with its interfaces.
- **What any design needs:** the generic solver as a fallback, a fingerprint
  check so generated kernels match the mechanism that was loaded, kernels
  registered through function pointers, and one implementation of the species
  ordering.
- **What it is worth.** Tier 2 measured it within each entry: a generator
  specialized to TS1 gained 1.22 to 1.46 times over the entry's own generic
  solver for the six Sol and Astra entries, and 2.8 to 3.0 times for luna-max
  and luna-high, whose generic solvers were the slowest
  ([[Tier 2 Results|Tier-2-Results]]); in Fable's Tier 3 solution the generated
  kernels run 5.3 to 5.9 times faster than its generic ones at the same steps
  ([[Fable's Tier 3 reference solution|Fable-Tier-3-Reference-Solution]]). The
  integration options are still to be written up.

Background: [[Appendix: the agent as a compiler|Appendix-The-Agent-as-a-Compiler]].
