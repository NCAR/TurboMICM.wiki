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

## Questions for the framework

- **How mechanism-specific code reaches a host model.** It can be generated when
  the model is built, as KPP-based models do; generated, compiled, and cached at
  run time; or compiled by an embedded JIT. MICM removed its own LLVM JIT in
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
