# TurboMICM

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23618864.svg)](https://doi.org/10.5281/zenodo.23618864)

TurboMICM is a controlled experiment in which LLM coding agents each port the CPU
solver of [MICM](https://github.com/NCAR/micm), the Model Independent Chemistry
Module, to portable C and make it fast. Within each tier, every agent receives the
same prompt, works on the same machine from the same reference materials, and is
judged the same way:
MICM's own test suite for correctness, the MOZART-TS1 mechanism for speed, and a
review of the code.

## Citation

Please cite the archived TurboMICM release when using this software or experiment:

Fillmore, D. (2026). *NCAR/TurboMICM: v2026.10.001-beta* [Software]. Zenodo.
[https://doi.org/10.5281/zenodo.23618864](https://doi.org/10.5281/zenodo.23618864).

This DOI identifies release `v2026.10.001-beta`, published on 2026-10-24.
Machine-readable citation metadata is in
[CITATION.cff](https://github.com/NCAR/TurboMICM/blob/main/CITATION.cff).

## Motivation

TurboMICM is part of the **NSF NCAR Agentic Coding Task Force**, sponsored by the
[NCAR Community Software Facility](https://ncarprojects.ucar.edu/csf) and
[NCAR Strategic Projects](https://ncarprojects.ucar.edu/ai). Agentic coding tools
now take on multi-hour software projects with little supervision. Before relying on
them for scientific software, we want evidence of how well they do on real NCAR
code, how much that costs, and how the results differ between models and between
reasoning-effort levels.

We chose this problem for three reasons.

1. **It is well defined, well scoped, and verifiable.** The target is a real
   production solver: MICM, the chemistry module of NCAR's MUSICA infrastructure.
   The numerical methods are fixed, so the work is software engineering (porting,
   design, and performance) rather than open research. Results can be checked
   mechanically: MICM's 680 test cases, and agreement with MICM's TS1 solution to
   1e-10 relative in every cell and species. The speed ranking is a single wall
   time that the SSE measures. Only the code review needs judgment: Tier 2's
   and Tier 3's were blind, and Tier 1's is by three judges in turn
   ([[Tier 1 Judging|Tier-1-Judging]]).
2. **A run fits a practical budget.** The nine runs each used 1.0 to 4.5
   million tokens and took 1 h 35 min to 3 h 52 min of wall-clock time. That cost
   is small enough to run every model at every effort level, with repeats, on
   ordinary subscriptions, and short enough to adjust the experiment between runs.
3. **The agents get fast feedback.** The TS1 benchmark finishes in seconds
   (MICM about 28 s on all ten cores, the ported entries 7 to 32 s), and a
   100-cell check in about a second. An agent can measure, change its code, and
   measure again many times in one session, so its optimizations rest on
   measurement rather than guesswork.

The answers matter beyond the contest. A portable C solver with MICM's results
could run on CPUs anywhere, Linux clusters included, and be called from C or
Fortran host models. And how the agents organize, test, and document their work
shows how far agentic tools can be trusted with NCAR's scientific software.

## Three tiers

The experiment has three tiers, each with its own design, prompt, and results:
- **Tier 1, port and optimize:** port MICM's CPU solver to portable C and make it
  fast, keeping MICM's numerical methods. The results can be checked to roundoff.
- **Tier 2, specialization:** starting from its own Tier 1 solution, each agent
  specializes the solver as far as it will go for one frozen mechanism, TS1,
  through a generator that handles any mechanism, keeping MICM's methods.
- **Tier 3, algorithm design:** starting from its own Tier 1 solution, each agent
  researches, prototypes, and implements new numerical methods, and argues for the
  accuracy they need.

| Tier 1: port and optimize | |
|---|---|
| **Agents** | OpenAI's Luna, Sol, Astra, and Terra, in Codex CLI, at 3 reasoning-effort levels (high, xhigh, max) = 12 runs, with repeats as time permits. Terra (gpt-6.1-terra) joined on 2026-11-16. |
| **Task** | Port MICM's CPU functionality to ISO C11 with libm and OpenMP: rate constants, Rosenbrock and backward-Euler solvers, sparse LU, constraints. Read MICM configuration files. Optimize without chip-specific code. |
| **Correctness** | All 680 cases of MICM's test suite, built with both clang and GCC, and agreement with MICM on TS1 to within 1e-10 relative in every cell and species. |
| **Ranking** | Wall time on TS1 (10,000 cells, 100 steps of 30 s), timed by the SSE; then readability, maintainability, and extensibility, judged by three judges in turn ([Tier 1 Judging](Tier-1-Judging)). |
| **Status** | All twelve Tier 1 runs are finished and verified: Sol, Astra, Luna, and Terra at high, xhigh, and max, Terra's three on 2026-11-16 and 17, and all twelve were timed together on 2026-11-17. On TS1 the Sol and Astra entries run at 3.0 to 3.9 times the speed of MICM's default configuration, and 2.6 to 3.3 times with MICM given the same cell grouping. Against MICM's fastest of its 24 configurations (vector8 ordering, 32-cell groups, in-place LU), they are 1.07 to 1.37 times faster at 10 threads ([Leaderboard](Leaderboard)) and 1.03 to 1.35 times on one thread. The two fastest, sol-max and astra-xhigh, are 2.4 % apart. For Astra, max effort gave slower code than xhigh. terra-max, with 64-cell groups, places sixth at 10 threads, 3.2 times MICM's default and 1.13 times its fastest, and third on one thread; terra-high and terra-xhigh, which solve each cell alone, run at 1.10 and 0.95 times MICM's default at 10 threads. The Luna entries keep MICM's grouping and solver work: luna-xhigh runs at 1.3 times the speed of MICM's default at 10 threads and 2.4 times on one, but speeds up only 2.7 times from one thread to ten; luna-max is slower than MICM's default, 0.88 and 0.79 times its speed, and luna-high, a rerun of a first attempt stopped early, 0.54 and 0.46 times. See [Tier 1 Results](Tier-1-Results). The review of the secondary criteria is under way: Claude Opus 5.5 reported on 2026-10-21, and on the three Terra entries on 2026-11-18, ranking terra-max second of the twelve and terra-high and terra-xhigh eighth and ninth; Claude Fable 5.1 reported on the first nine on 2026-10-24; the SSE, the third judge, follows ([Tier 1 Judging](Tier-1-Judging)). Each entrant has a page of its own, with its design and six diagrams. |

| Tier 2: specialization | |
|---|---|
| **Agents** | All nine Tier 1 entrants, Astra, Sol, and Luna at high, xhigh, and max effort, each starting from its own Tier 1 solution, one at a time from astra-max down. |
| **Task** | Make TS1 as fast as possible with MICM's methods: literal indices and constants, unrolled LU, fused kernels, all produced by a generator that handles any mechanism. |
| **Correctness** | The Tier 1 gate; the specialized solver within 1e-10 of MICM on TS1, on a disclosed and an undisclosed input; the generator's own tests; and agreement with MICM to 10 digits on five disclosed and five held-out day–night scenarios. |
| **Status** | Complete but for Fable's review of the generators, still to come as a third report. Tier 2 ran on a second machine, an Apple M5 Pro laptop (Tiers 1 and 3 ran on an Apple M5), so its times are compared only with each other and with MICM on the M5 Pro. All nine runs are done, and every entry passes the whole gate with both compilers. Ranked at 18 threads, all nine in one session: astra-xhigh's specialized solver is the fastest, 1.46 times its own generic solver, 5.95 times MICM's default, and 2.30 times MICM's fastest configuration; sol-max, sol-xhigh, and sol-high follow, at 5.07, 4.50, and 4.36 times MICM's default, then astra-high and astra-max, tied. On one thread astra-xhigh is first again (5.03 times MICM's default). The Luna entries gain the most from specialization (about 3 times for luna-max and luna-high) but start from the slowest generic solvers. In the blind review of the generators, by two fresh Opus sessions, both reviewers put sol-xhigh first, then astra-high, sol-max and astra-max, astra-xhigh, sol-high, and the three Luna entries. Measured on the machine, all nine generators pass the review's three exercises, including Chapman and Carbon Bond 5 within 3.4e-14 of MICM. See [Tier 2 Results](Tier-2-Results). |

| Tier 3: algorithm design | |
|---|---|
| **Agents** | Sol and Astra at xhigh and max effort, a 2 × 2 matrix, each starting from its own Tier 1 solution. Luna gets one run at max if its Tier 1 runs pass comfortably. |
| **Task** | Find, design, and implement faster methods for TS1. Any mechanism-generic numerical method is allowed, with web search for the literature, Python prototypes, and logged structure scans. No mechanism reduction or learned surrogates. |
| **Accuracy** | Each agent justifies its own target. The SSE measures every entry in significant digits against converged MICM references, on disclosed and held-out scenarios. |
| **Ranking** | The fastest declared operating point at 2 and at 3 digits of accuracy; then a blind review of the research and the code. |
| **Status** | Complete. The four runs, sol-xhigh, sol-max, astra-xhigh, and astra-max, ran one at a time on 2026-10-18 and are verified: all 19 declared operating points pass the gate on all 11 scenarios (six disclosed, five held out), and every point reaches its declared level on all 11 but one, astra-max's fast3, which misses 3 digits on two held-out scenarios. The ranking ([Tier 3 Results](Tier-3-Results)), from one overnight timing session of every declared point on 10,000-cell scenarios: astra-xhigh first at both levels, its RODAS3 point at relative tolerance 1e-2 13.4 times faster than MICM's three-stage Rosenbrock at 2 digits and its order-4 extrapolation point 7.3 times faster at 3 digits; sol-max, sol-xhigh, and astra-max follow at 2 digits, and sol-xhigh, sol-max, and astra-max at 3. The held-out scenarios, published after the last run, changed no rank. In the blind review, Opus and Fable both rank astra-max first for code and sol-max last for research, and split the research winner between astra-xhigh and astra-max. MICM's own default fails on three of the five disclosed day-night scenarios; its baselines for the ranking were chosen from a scan of 18 tolerance settings. Luna's arm is open; it would need new held-out scenarios, since these are now public. |

## A reference entry outside the contest

On the night of 2026-10-16 to 17, Claude Fable built its own solution to the
Tier 1 prompt at the SSE's request, outside the controlled experiment: the same
criteria and portability rules, but allowed to read every entry and aiming at
twice the speed of MICM's fastest configuration. It passes 673 of MICM's cases
with 7 N/A (C++-only cases) under both compilers, reproduces MICM bit for bit in
its exact mode, and runs TS1 in 4,594 ms at 10 threads against 9,892 ms for
MICM's fastest configuration (2.15×) and 25,558 ms on one thread against 50,900
(1.99×). It is not ranked or reviewed. [[Fable's reference entry|Fable-Reference-Entry]]
has the complete record, every optimization with its measurement included.
On 2026-10-18 the entry was tuned for NCAR's Derecho (AMD EPYC 7763 nodes, gcc
14): there it runs 3.2x MICM's fastest configuration on one thread and 2.8x on a
whole node, each at its best thread count, and a follow-up adds 12 %, all merged
into `main` under `derecho/`; see [[Fable on Derecho|Fable-on-Derecho]].

On 2026-10-18 and 19 Fable also built its own answer to the Tier 3 prompt,
outside the contest, from that entry: Rosenbrock and extrapolation loops with
the step carried across intervals, Söderlind's H211b controller, a tight
absolute tolerance, and five declared operating points that reach two digits
at 21 times and three digits at 8.4 to 12.4 times the speed of MICM's
three-stage Rosenbrock on the six disclosed scenarios in its own session (branch
`tier3/fable/max`; [[Fable's Tier 3 reference solution|Fable-Tier-3-Reference-Solution]]).
Timed beside the contest's winners under the ranking's protocol on 2026-10-19
(10,000 cells, all 11 scenarios, one session), its points are 1.4 times faster
than the contest's fastest at two digits and 1.5 times at three, 18.9 and 11.2
times MICM. It is not ranked or reviewed.

## Pages

- [[Leaderboard]]: every program timed so far, the agents' C ports and MICM in all
  its CPU configurations, fastest first.
- [[Overview|Overview]]: the experiment in short slides, for presentations.


Tier 1:
- [[Tier 1 Design|Tier-1-Design]]: the question, rules, correctness gate, ranking,
  and reference materials.
- [[Tier 1 Prompt|Tier-1-Prompt]]: the full prompt, and how it evolved.
- [[Tier 1 Results|Tier-1-Results]]: the results matrices and their verification,
  updated as runs finish.
- [[Tier 1 Implementations|Tier-1-Implementations]]: how each entry is built,
  with architecture diagrams and the constructs it uses for speed.
- [[Tier 1 Judging|Tier-1-Judging]]: the review of readability, maintainability,
  and extensibility by three judges in turn, its criteria and exercises, and
  each judge's report.
- Entrant pages, one per entry, each with its architecture, how it optimized
  the code, and six diagrams: Sol at [[high|Entrant-sol-high]],
  [[xhigh|Entrant-sol-xhigh]], and [[max|Entrant-sol-max]]; Astra at
  [[high|Entrant-astra-high]], [[xhigh|Entrant-astra-xhigh]], and
  [[max|Entrant-astra-max]]; Luna at [[high|Entrant-luna-high]],
  [[xhigh|Entrant-luna-xhigh]], and [[max|Entrant-luna-max]]; Terra at
  [[high|Entrant-terra-high]], [[xhigh|Entrant-terra-xhigh]], and
  [[max|Entrant-terra-max]].
- [[MICM configurations|MICM-Configurations]]: MICM's 24 CPU solver
  configurations, and its own benchmarks of them.

Tier 2:
- [[Tier 2 Design|Tier-2-Design]]: specializing the solver for a frozen mechanism.
- [[Tier 2 Prompt|Tier-2-Prompt]]: the full prompt, its placeholders, and how runs
  are launched.
- [[Tier 2 Results|Tier-2-Results]]: the ranking, each run, and the gate.

Tier 3:
- [[Tier 3 Design|Tier-3-Design]]: the design, evaluation, and scenarios.
- [[Tier 3 Prompt|Tier-3-Prompt]]: the full prompt, its placeholders, and how runs
  are launched.
- [[Tier 3 Results|Tier-3-Results]]: the results matrix, the ranking, the blind review, and the scenarios.

For all tiers:
- [[Running the Experiment|Running-the-Experiment]]: launching and monitoring a
  run, recording it, collecting its solution, archiving its transcript, and
  verifying and timing it.
- [[Role of Claude in the Design|Role-of-Claude-in-the-Design]]: who decides, who
  competes, and what Claude, the designer and judge, does.
- [[From contest to framework|From-Contest-to-Framework]]: what the contest feeds into a framework for MUSICA,
  CheMPAS-A, and CAM-chem, and REAPER, the framework's run-time path.
- [[Fable's reference entry|Fable-Reference-Entry]]: Claude Fable's own solution to
  the Tier 1 prompt, outside the contest, with every optimization and its
  measurement.
- [[Fable on Derecho|Fable-on-Derecho]]: the reference entry tuned for Derecho's
  AMD EPYC nodes with gcc, against MICM's 24 configurations measured there.
- [[Fable's Tier 3 reference solution|Fable-Tier-3-Reference-Solution]]: Claude
  Fable's own answer to the Tier 3 prompt, outside the contest: the literature,
  fourteen scans, five operating points, and what carries over.

Appendices:
- [[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]]: the MOZART mechanisms behind TS1,
  and its successors TS2 and T4S.
- [[Appendix: LLM agents and scientific code|Appendix-LLM-Agents-and-Scientific-Code]]:
  related work on agents porting, optimizing, and inventing scientific code.
- [[Appendix: chemistry solver performance|Appendix-Chemistry-Solver-Performance]]:
  published speedups for atmospheric-chemistry solvers, and what produced them.
- [[Appendix: chemistry solver accuracy|Appendix-Chemistry-Solver-Accuracy]]:
  the tolerances production models use, and how solver error compares with other
  errors.
- [[Appendix: the agent as a compiler|Appendix-The-Agent-as-a-Compiler]]: Tier 1
  as compilation from C++ to C, what the measurements isolate, and where the
  analogy breaks.

## Repository

[NCAR/TurboMICM](https://github.com/NCAR/TurboMICM). `main` holds the prompt, the
reference tools, and the run log (`admin/runs.md`). Each finished run's repository
is kept, unchanged, on a branch `runs/<model>/<effort>`, for example
[`runs/sol/max`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max). The
sessions' transcripts are archived on the separate branch
[`transcripts`](https://github.com/NCAR/TurboMICM/tree/transcripts).

The experiment is run by the SSE, a scientific software engineer at NSF NCAR,
with Anthropic's Claude Opus and Claude Fable, at max reasoning effort in Claude
Code, as its designers, orchestrators, and judges; see
[[Role of Claude in the Design|Role-of-Claude-in-the-Design]]. When the contest is done, Opus and Fable will build on its
results a framework usable from MUSICA, CheMPAS-A, and CAM-chem; see
[[From contest to framework|From-Contest-to-Framework]].
