# Tier 2 Design: Specialization for a Frozen Mechanism

Tier 1 asks for a mechanism-generic port of MICM that keeps MICM's numerical
methods; Tier 3 frees the methods. Tier 2 sits between them: keep MICM's methods,
and specialize the solver as far as it will go for one frozen mechanism, TS1.

**Status:** adopted by the SSE on 2026-10-16. The prompt is not yet written, and
no runs are scheduled. Background is in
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
| Task | Make TS1 as fast as possible: literal indices and constants, a fully unrolled sparse LU, fused kernels, anything that keeps the method. |
| Method | MICM's three-stage Rosenbrock, with its parameters and tolerances, as in Tier 1. |
| Generator | The specialized C must come from a generator the agent keeps, which handles any mechanism, and the tests run it on other mechanisms, such as MICM's tutorial mechanisms. A revised mechanism then costs a regeneration, not a new run, and the work carries over to TS1's successors, such as TS2 and T4S. |
| Portability | Tier 1's rules: ISO C11 with libm and OpenMP, no intrinsics or target flags, and both clang and GCC. |
| Verification | Besides the Tier 1 gate, differential tests of the specialized solver against the entry's generic path and MICM at the same settings, on held-out input seeds and on day–night runs, at a tolerance that runs there. |
| Measurement | TS1 time against the entry's own generic and generated Tier 1 paths and MICM, plus generation time, compile time, and tokens. Optionally, a variant that keeps rate parameters as data, for ensembles and uncertainty studies. |
| Arms | To be chosen; for example sol-max and astra-xhigh, which already generate kernels, and an entry that does not. |

## Evaluation

To be settled with the prompt. The natural yardstick is Tier 1's: the Tier 1 gate
(every test case, and agreement with MICM on TS1 to 1e-10 relative), the
differential tests above, and TS1 wall time on an undisclosed input seed.
