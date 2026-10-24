# Tier 3 Design: Numerical Algorithm Design

Tier 1 asks agents to port MICM's CPU solver to portable C and make it fast while
keeping MICM's numerical methods: engineering, with results checkable to roundoff.
Tier 3 frees the methods. Each agent starts from its own Tier 1 solution:
- researches the literature, on the web;
- prototypes and scans method structures;
- implements in C the fastest methods it can justify as accurate enough for an
  atmospheric model.

This is research rather than porting, and it is closer to the scientific work the
Agentic Coding Task Force wants to know agents can help with.

**Status:** designed and approved on 2026-10-15; launched on 2026-10-18, with sol-xhigh first; complete the next morning, with all four runs verified, timed, ranked, and blind-reviewed. Luna's arm is open; it would need new held-out scenarios, since the ranking's are now public. The prompt is on [[Tier 3 Prompt|Tier-3-Prompt]], and the results
are on [[Tier 3 Results|Tier-3-Results]]. The build list is in
[`tier3/README.md`](https://github.com/NCAR/TurboMICM/blob/main/tier3/README.md).

This tier was numbered Tier 2 until 2026-10-16, when specialization for a frozen
mechanism became Tier 2 ([[Tier 2 Design|Tier-2-Design]]). Its files moved
from `tier2/` to `tier3/` the same day.

## Design

| Decision | Choice |
|---|---|
| Arms | Sol and Astra at xhigh and max effort, a 2 x 2 matrix. Luna gets one run at max effort if its Tier 1 runs pass comfortably. |
| Starting point | Each agent's own Tier 1 solution, cloned with its history. The Tier 1 gate must still pass. |
| Methods | Any mechanism-generic numerical method, for example other Rosenbrock and W-methods, BDF, extrapolation, exponential integrators, QSSA and EBI schemes, Patankar-type schemes, multirate and IMEX schemes, Jacobian reuse, mixed precision, or the agent's own designs. No mechanism reduction and no learned surrogates: the chemistry must not change. |
| Literature | Web search is allowed (`codex --search`). No code may be copied, and every source is cited in REFERENCES.md. |
| Prototyping | Python (numpy and scipy, or driving the agent's C pieces through ctypes) measures accuracy and operation counts. Speed claims come only from C, and a test checks each C method against its prototype. |
| Structure scans | Controlled series of runs that change one structural choice at a time, logged in scans/ and summarized in SCANS.md. |
| Accuracy target | The agent's to choose and justify, in ACCURACY.md. |
| Time | No limit. Overnight runs are expected; an agent continues while it is making progress, and the SSE may stop a run that stalls. |

## Evaluation

The agents choose their own accuracy targets, but every entry is measured with
one yardstick.

- **Accuracy:** significant digits, following Sandu et al. (1997), against
  high-accuracy MICM reference solutions (MICM's Rosenbrock at very tight
  tolerances, checked for convergence).
  - Each relative error |y − y<sub>ref</sub>| / y<sub>ref</sub> counts over every
    cell, snapshot, and species with y<sub>ref</sub> ≥ 1e-14 mol m<sup>-3</sup>
    (about 6,000 molecules cm<sup>-3</sup>).
  - Overall accuracy is −log<sub>10</sub> of the root mean square of these
    errors; a species' accuracy is the same over that species alone.
  - In MICM's TS1 results the threshold covers 177 of the 209 species in most
    cells, including OH, HO<sub>2</sub>, NO, NO<sub>2</sub>, NO<sub>3</sub>,
    O<sub>3</sub>, and N<sub>2</sub>O<sub>5</sub>. It leaves out the tiny
    transient radicals, such as O(<sup>1</sup>D) and Cl.
- **Gate:**
  - the Tier 1 gate still passes;
  - no declared operating point produces a NaN, an infinity, or a value below
    −1e-20 mol m<sup>-3</sup> on any scenario (MICM itself produces no negative
    values on TS1);
  - the portability rules hold.
- **Ranking:** an entry's result at level L is its fastest declared operating
  point that reaches L digits overall, and L − 1 digits for every species, on
  every scenario.
  - Entries are ranked at L = 2 (1 %) and L = 3 (0.1 %), on 10,000 cells: the
    median of 5 runs on an idle machine, clang build.
  - Every operating point's accuracy and time are published as a work-precision
    chart, with the operating point each agent recommends and its argument.
- **Secondary:** a blind review of the research (use of the literature, rigor of
  the scans, soundness of the accuracy argument) and of the code.

Background on what accuracy atmospheric models ask of their chemistry solvers,
and how solver error compares with the models' other errors, is in
[[Appendix: chemistry solver accuracy|Appendix-Chemistry-Solver-Accuracy]].

## Scenarios

Every scenario is TS1. At the start of each step, every cell's photolysis rates
are set to the input values times a photolysis factor f(t), and they stay
constant through the step. The planned set:

- Tier 1's benchmark;
- 24-hour day-night runs, with f(t) from the solar zenith angle, at 5, 10, and 30
  minute steps;
- clean and polluted cell sets;
- undisclosed variants for the ranking: other seeds, latitudes, seasons, and
  48-hour runs.

The agents get the disclosed scenarios, their reference solutions, and the
scoring tool.

## Launch

The launch commands and the prompt are on [[Tier 3 Prompt|Tier-3-Prompt]].
