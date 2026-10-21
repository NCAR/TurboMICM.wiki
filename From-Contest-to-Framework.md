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
- **Tier 2:** generators that specialize the solver for a frozen mechanism such as
  TS1, and how much that buys ([[Tier 2 Design|Tier-2-Design]]).
- **Tier 3:** new numerical methods, with their accuracy measured on day–night
  scenarios ([[Tier 3 Design|Tier-3-Design]]).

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
- **What it is worth.** The first step is to measure how much generated kernels
  add over generic ones, within the same entries, in the planned analysis of
  every entry. The integration options will be written up here once measured.

Background: [[Appendix: the agent as a compiler|Appendix-The-Agent-as-a-Compiler]].
