# Tier 2 Design: Specialization for a Frozen Mechanism

Tier 1 asks for a mechanism-generic port of MICM that keeps MICM's numerical
methods; Tier 3 frees the methods. Tier 2 sits between them: keep MICM's methods,
and specialize the solver as far as it will go for one frozen mechanism, TS1.

**Status:** adopted by the SSE on 2026-10-16. The prompt is drafted, with its
choices settled the same day ([[Tier 2 Prompt|Tier-2-Prompt]]); the arms and the
run setup remain, and no runs are scheduled. Background is in
[[Appendix: the agent as a compiler|Appendix-The-Agent-as-a-Compiler]].

## Why

- **The fastest entries already lean this way.** The two fastest Tier 1 entries
  generate C specific to TS1 for their forcing and Jacobian, through generators
  that work for any mechanism
  ([[Tier 1 Implementations|Tier-1-Implementations]]).
- **Reference mechanisms are frozen in production.** TS1 has been CAM-chem's
  default mechanism since CESM2.0, revised only occasionally, as TS1.1 and TS1.2
  ([[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]]). For such a mechanism,
  run-time configurability buys little, and one specialization run, a few hours
  and one or two million tokens, costs little against years of production use.
  Developing new mechanisms still needs a configurable library; Tier 2 is not
  about that.
- **Neither the gain nor the cost of trusting it has been measured.** How fast a
  fully specialized solver gets, and how much verification it then needs, are
  open questions.

## Design

| Decision | Choice |
|---|---|
| Starting point | Each agent's own Tier 1 solution, cloned with its history. The generic path stays, and the Tier 1 gate must still pass. |
| Task | Write a Python generator that emits C specialized to a mechanism, and make TS1 as fast as possible with it. What the generator knows may become code: indices, stoichiometry, the sparsity pattern and ordering, the LU steps, rate formulas with their fixed parameters, the shape of every loop. What varies at run time stays data: temperature, pressure, concentrations, every rate parameter a cell file or scenario sets (photolysis included), the step length, and the tolerances. |
| Method | MICM's three-stage Rosenbrock, with its parameters, error estimate, and step-size control. The linear algebra is free: any exact factorization or direct solve of the same linear systems, with any ordering or pivoting. No approximate Jacobians, reused factorizations, or reduced precision: those belong to Tier 3. |
| Generator | The specialized C must come from a generator the agent keeps, which handles any mechanism, and the tests run it on other mechanisms, such as MICM's tutorial mechanisms. A revised mechanism then costs a regeneration, not a new run, and the work carries over to TS1's successors, such as TS2 and T4S. Generated C is a build product, never edited by hand: the generator is what is reviewed. |
| Portability | Tier 1's rules: ISO C11 with libm and OpenMP, no intrinsics or target flags, and both clang and GCC. |
| Verification | The Tier 1 gate; the specialized TS1 benchmark agreeing with MICM to 1e-10, as in Tier 1; the generator's tests; and day–night runs, below. |
| Day–night runs | Every day–night scenario, disclosed and held out, at relative tolerance 1e-6 and absolute tolerance 1e-15 mol m⁻³, with 32-cell groups: no NaN, infinity, or value below −1e-20, and agreement with MICM at the same settings to 10 digits overall and 9 for every species. MICM's default absolute tolerance, 1e-3, fails three of the five disclosed scenarios; the 32-cell groups match MICM's grouping, since each group's error norm steers its steps. MICM agrees with itself across compilers on these scenarios to 14 digits, with identical step sequences ([calibration](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-16-tier2-day-night-calibration)). |
| Measurement | Two benchmarks: the specialized TS1 benchmark, which is ranked, and the entry's Tier 1 benchmark, timed alongside it and MICM. Also the 1-thread time, the clean-build time with each compiler, the size of the generated C, and tokens. No cap on build time, unless builds start to grow without bound. |
| Literature | No web search, as in Tier 1. |
| Arms | To be chosen; for example sol-max and astra-xhigh, which already generate kernels, and an entry that does not. |

## Evaluation

- **Gate,** with clang and with gcc-15: the Tier 1 gate; the specialized TS1
  benchmark's final state within 1e-10 of MICM's; the generator's tests on TS1 and
  the other mechanisms; the day–night runs above; and the portability rules,
  generated C included.
- **Primary ranking:** the wall time of the specialized TS1 benchmark, built with
  clang, on 10,000 cells, 100 steps of 30 s, from an undisclosed input seed
  (median of 5, idle machine), with the entry's Tier 1 benchmark and MICM timed
  in the same session.
- **Secondary ranking:** a blind review of the generator's readability,
  maintainability, and extensibility. Reviewers will add a reaction to TS1 and
  regenerate, change a rate parameter, and run the generator on another
  mechanism.
