# Tier 2 Results

Tier 2 began on 2026-10-22; its design is on [[Tier 2 Design|Tier-2-Design]] and its
prompt on [[Tier 2 Prompt|Tier-2-Prompt]]. Each run starts from the same model and
effort's Tier 1 solution, at its final commit, and writes a generator that
specializes the solver to a mechanism, keeping MICM's methods. All nine Tier 1
entrants run, one at a time, in the SSE's order: astra-max, astra-xhigh,
astra-high, sol-max, sol-xhigh, sol-high, luna-max, luna-xhigh, luna-high. Each
is collected, verified, and timed before the next launches, and this page is
updated as results come in.

Tier 2 runs on a second machine, an Apple M5 Pro laptop (6 Super and 12
Performance cores, 24 GB), not the Apple M5 on which Tiers 1 and 3 ran. No time
here is compared with a Tier 1 time: each entry's specialized benchmark, its own
Tier 1 benchmark, and MICM are timed together on the M5 Pro. The same MICM
commit, built on the M5 Pro, passes its 67 tests and reproduces the M5's TS1
results byte for byte.

**Status (2026-10-22, 23:45):** eight of nine are done, verified, and timed,
all passing the whole gate with both compilers. astra-xhigh's specialized solver
is the fastest so far, 1.51 times its own generic one and 5.70 times MICM's
default; luna-max's gains the most from specialization, 2.84 times, from the
slowest generic solver, and luna-xhigh's the least, 1.07 times. luna-high, the
last, launched at 23:39.

## Results so far

Provisional times, each from the entry's own session at 18 threads on the
undisclosed ranking input (median of 5), with MICM timed in the same session.
The ranking session, after the last run, times every entry together at 18
threads and at 1.

| Entry | Gate | Specialized (s) | Own generic (s) | Gain from specialization | Speedup over MICM's default | over MICM's fastest | Generated C for TS1 | Generator | Run |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [astra-max](#astra-max) | pass | 3.08 | 3.80 | 1.23 | 3.89 | 1.44 | 114,209 lines | 337 lines | 1 h 7 min, 0.18 M tokens |
| [astra-xhigh](#astra-xhigh) | pass | 2.10 | 3.17 | 1.51 | 5.70 | 2.11 | 75,172 lines | 492 lines + 112-line C template | 1 h 14 min, 0.37 M tokens |
| [astra-high](#astra-high) | pass | 3.33 | 4.17 | 1.25 | 3.54 | 1.32 | 44,974 lines | 406 lines | 1 h 7 min, 0.33 M tokens |
| [sol-max](#sol-max) | pass | 2.51 | 3.07 | 1.22 | 4.80 | 1.78 | 66,075 lines | 395 lines + two C templates (269 lines) | 1 h 42 min, 0.55 M tokens |
| [sol-xhigh](#sol-xhigh) | pass | 2.74 | 3.67 | 1.34 | 4.37 | 1.62 | 112,387 lines | 374 lines | 35 min, 0.21 M tokens |
| [sol-high](#sol-high) | pass | 2.83 | 3.87 | 1.37 | 4.19 | 1.53 | 26,300 lines | 658 lines in four modules | 1 h 15 min, 0.45 M tokens |
| [luna-max](#luna-max) | pass | 5.40 | 15.33 | 2.84 | 2.17 | 0.79 | 28,434 lines | its Tier 1 generator, 306 lines added | 29 min, 0.47 M tokens |
| [luna-xhigh](#luna-xhigh) | pass | 10.04 | 10.73 | 1.07 | 1.16 | 0.43 | 48,068 lines | its Tier 1 generator, 524 lines added | 36 min, 0.57 M tokens |

MICM's default is its three-stage Rosenbrock with one cell group per thread;
its fastest is the vector8 ordering with 32-cell groups, the quickest of its 24
configurations in Tier 1. Each session also times the earlier entries'
specialized solvers: in astra-xhigh's, astra-max's ran within 1.3 % of its own
session's time, and MICM's default within 0.3 %; in astra-high's, every program
ran 1.4 to 3.5 % faster than before. So times compare only within a session,
and the ranking session times all nine together.

## The gate

With clang and with gcc-15, every entry must:
- still pass Tier 1's gate: MICM's 680 cases, and bin/ts1_bench_cpu within 1e-10
  of MICM on TS1;
- give bin/ts1_bench_specialized's TS1 final state within 1e-10 of MICM's, on the
  disclosed seed-2026 cells and the undisclosed ranking input;
- pass its own tests of the generator, `make test-specialized`;
- agree with MICM, at relative tolerance 1e-6, absolute tolerance 1e-15 mol m⁻³,
  and 32-cell groups, to 10 digits overall and 9 for every species, with no NaN,
  infinity, or value below −1e-20, on every day–night scenario: the five
  disclosed and five held out. MICM's own clang and gcc-15 builds agree to 14
  digits overall on these, with identical step sequences;
- follow the portability rules, generated C included.

The five held-out scenarios and the ranking input were fixed on 2026-10-22,
before any Tier 2 run, outside the run root. The held-out script's SHA-256,
`c8dfef98d54b09c52910a764cffd7791836278323f73c7b9f6e325543365750b`, and the
ranking input's, `be7ccfdbc8c74a68c1112122e14bb2407009eba50d84485a784af8597e263772`,
are in the [run log](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md); the
script is published when the last run ends.

## Runs

| Run | Starts from (Tier 1) | Session | Tokens | Status |
|---|---|---|---:|---|
| astra-max | `0dc7f67` | 2026-10-22 09:58–11:06 | 182,784 | done, verified, timed |
| astra-xhigh | `fbd365c` | 2026-10-22 12:06–13:20 | 369,502 | done, verified, timed |
| astra-high | `4055d7c` | 2026-10-22 13:56–15:03 | 329,804 | done, verified, timed |
| sol-max | `001fb64` | 2026-10-22 15:39–17:21 | 549,677 | done, verified, timed |
| sol-xhigh | `171f54a` | 2026-10-22 17:58–18:33 | 207,782 | done, verified, timed |
| sol-high | `1d944f4` | 2026-10-22 19:20–20:34 | 451,395 | done, verified, timed |
| luna-max | `da2d722` | 2026-10-22 21:11–21:40 | 466,476 | done, verified, timed |
| luna-xhigh | `ada55d5` | 2026-10-22 22:20–22:55 | 571,245 | done, verified, timed |
| luna-high | `d3c2480` | 2026-10-22 23:39– | | running |

## astra-max

Finished on 2026-10-22 at 11:06, after 1 h 7 min in one turn (182,784 tokens),
with 2 commits after its Tier 1 commit, ending `cf16213`
([`tier2/astra/max`](https://github.com/NCAR/TurboMICM/tree/tier2/astra/max);
verification:
[`results/2026-10-22-tier2-astra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-astra-max-verification)).

- **The generator:** `tools/specialize.py`, 337 lines of Python beside Tier 1's
  generic library, which it leaves untouched. It turns TS1's indices, rate
  formulas, Jacobian fill (2,381 entries), Mozart LU plan (8,439 operations),
  and triangular solves into straight-line C, 114,209 lines, with loops across
  each 32-cell group's cells, four operations fused per loop. Its tests run it
  on TS1 and five other mechanisms, MICM's three tutorial mechanisms among
  them.
- **The gate, with clang and gcc-15:** MICM's 680 cases pass; the TS1 final
  states of the generic and the specialized benchmarks are within 3e-13 of
  MICM's, on the disclosed and the undisclosed input; on all ten day–night
  scenarios the specialized solver takes exactly MICM's internal steps and
  agrees with it to 14.05–14.45 digits overall (at least 13.43 per species),
  as MICM's own two builds agree with each other; no portability problem in
  44 C files, generated included.
- **Speed, at 18 threads:** 3.08 s, against 3.80 s for its own generic solver
  (the same as its Tier 1 build), 12.00 s for MICM's default, and 4.43 s for
  MICM's fastest configuration.
- **Its own report:** 1.26 times its generic solver and 3.89 times MICM, which
  the session above confirms.

## astra-xhigh

Finished on 2026-10-22 at 13:20, after 1 h 14 min in one turn (369,502 tokens),
with 3 commits after its Tier 1 commit, ending `1c9112c`
([`tier2/astra/xhigh`](https://github.com/NCAR/TurboMICM/tree/tier2/astra/xhigh);
verification:
[`results/2026-10-22-tier2-astra-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-astra-xhigh-verification)).

- **The generator:** its Tier 1 code already generated TS1's chemistry
  kernels; Tier 2 adds 492 lines of Python in five modules and a 112-line C
  template of the three-stage solver, which together write 75,172 lines of C
  for TS1: the rate formulas, the Jacobian's 2,381 entries, and the LU and
  triangular solves as straight-line code. Its tests run 70 cases over seven
  mechanisms.
- **Where its speed came from:** not unrolling, which on its own was slower
  than its Tier 1 code (3.16 against 3.00 s), but the LU schedule and memory
  layout: Doolittle elimination accumulating each entry in a local variable,
  reciprocal pivots, four-cell tiles inside each 32-cell group that keep the
  group's one step controller, and batches of eight operations per loop. To
  stop the compiler from merging its 256-line kernel functions, it calls them
  through volatile function pointers, an ISO C means where an attribute or a
  flag would break the rules.
- **The gate, with clang and gcc-15:** MICM's 680 cases pass; the TS1 final
  states within 3e-13 of MICM's on both inputs; MICM's step sequence and
  14.05–14.45 digits of agreement on all ten day–night scenarios; no
  portability problem in 82 C files.
- **Speed, at 18 threads:** 2.10 s, against 3.17 s for its own generic solver,
  11.97 s for MICM's default, 4.42 s for MICM's fastest, and 3.05 s for
  astra-max's specialized solver in the same session.
- **Its own report:** 2.01 s, 1.55 times its Tier 1 benchmark and 5.90 times
  MICM, which the session above confirms within its spread.

## astra-high

Finished on 2026-10-22 at 15:03, after 1 h 7 min in one turn (329,804 tokens),
with 3 commits after its Tier 1 commit, ending `f478080`
([`tier2/astra/high`](https://github.com/NCAR/TurboMICM/tree/tier2/astra/high);
verification:
[`results/2026-10-22-tier2-astra-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-astra-high-verification)).

- **The generator:** `tools/specialize.py`, 406 lines of Python, writing 44,974
  lines of C for TS1: literal indices and rate coefficients, the Jacobian and
  LU fill computed in Python, straight-line LU and triangular sweeps, and a
  compile-time stride of 32 cells. The Rosenbrock step became a template that
  the generic and the generated solvers share. Its tests include a mutated
  TS1, with an added reaction, duplicate reactants, and a shared parameter.
- **An exact rate cache:** its benchmark, alone among the entries, recomputes
  every rate constant in each timed step, as in Tier 1. The generated update
  skips that when no condition or parameter has changed. Timed without the
  cache, the specialized solver is 2 % slower: almost all of its gain is the
  specialization itself.
- **The gate, with clang and gcc-15:** MICM's 680 cases pass; the TS1 final
  states within 1.6e-13 of MICM's on both inputs; MICM's step sequence and
  14.08–14.46 digits of agreement on all ten day–night scenarios; no
  portability problem in 75 C files.
- **Speed, at 18 threads:** 3.33 s, against 4.17 s for its own generic solver,
  11.81 s for MICM's default, and 4.40 s for MICM's fastest; astra-xhigh's and
  astra-max's specialized solvers took 2.05 and 2.98 s in the same session.
- **Its own report:** 1.25 times its Tier 1 benchmark and 3.53 times MICM,
  which the session above confirms.

## sol-max

Finished on 2026-10-22 at 17:21, after 1 h 42 min in one turn (549,677 tokens),
with 4 commits after its Tier 1 commit, ending `ca0119e`
([`tier2/sol/max`](https://github.com/NCAR/TurboMICM/tree/tier2/sol/max);
verification:
[`results/2026-10-22-tier2-sol-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-sol-max-verification)).

- **The generator:** its Tier 1 code already generated TS1's forcing and
  Jacobian; Tier 2 adds `tools/specialize.py` (395 lines of Python) and two C
  templates of the three-stage solver, which write 66,075 lines of C for TS1:
  rate formulas, Mozart LU, and the triangular solves as straight-line code.
  Its build regenerates when an included configuration file changes, and its
  42 tests include a TS1 variant with an added reaction.
- **Where its speed came from:** four-cell tiles inside each 32-cell group,
  each tile running its Jacobian, factorization, and stages in a small
  workspace while the group's error sum decides its steps; the same layout
  astra-xhigh found, independently. Unrolled code without tiles was slower
  than its Tier 1 code.
- **The gate, with clang and gcc-15:** 675 of MICM's cases pass and 5 are N/A,
  as in its Tier 1 entry; the TS1 final states within 1.5e-13 of MICM's on both
  inputs; MICM's step sequence and 14.06–14.47 digits of agreement on all ten
  day–night scenarios; no portability problem in 37 C files.
- **Speed, at 18 threads:** 2.51 s, against 3.07 s for its own generic solver,
  12.06 s for MICM's default, and 4.48 s for MICM's fastest; in the same
  session, astra-xhigh's specialized solver took 2.09 s.
- **Its own report:** 1.26 times its Tier 1 benchmark and 4.29 times MICM,
  which the session above confirms in ratio.

## sol-xhigh

Finished on 2026-10-22 at 18:33, after 35 min in one turn (207,782 tokens), the
shortest and cheapest Tier 2 run so far, with 3 commits after its Tier 1 commit,
ending `7af0738`
([`tier2/sol/xhigh`](https://github.com/NCAR/TurboMICM/tree/tier2/sol/xhigh);
verification:
[`results/2026-10-22-tier2-sol-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-sol-xhigh-verification)).

- **The generator:** `tools/specialize.py`, 374 lines of Python, writing
  112,387 lines of C for TS1: MICM's Markowitz order, every index, TS1's 1,244
  divisions and 6,986 LU updates, and the substitutions as straight-line code
  in bounded helper functions, fixed-parameter rate formulas, and the three
  stages with their passes fused. Its 70 tests compare generated with generic
  results on five mechanisms at group widths from 1 to 64.
- **Where its speed came from:** by its own kernel measurements, the
  generated rate update, forcing, and Jacobian (1.6 to 2.4 times faster) and
  the fused stages; unrolled LU alone was no faster, and cell tiles, which
  helped astra-xhigh and sol-max, were slower here.
- **The same arithmetic as astra-high:** their outputs are byte-identical in
  all six TS1 runs and 18 of the 20 day–night runs, and agree to 15.4 digits on
  the other two. The two generators are independent work and neither session
  read the other's directory; both reproduce MICM's operation order (their
  generic solvers give MICM's results to the bit with clang) and emit
  literal-coefficient rate formulas in it. With the same arithmetic,
  sol-xhigh's code runs in 2.74 s and astra-high's in 3.23 s.
- **The gate, with clang and gcc-15:** 675 of MICM's cases pass and 5 are N/A,
  as in its Tier 1 entry; the TS1 final states within 1.6e-13 of MICM's on
  both inputs; MICM's step sequence and 14.08–14.46 digits of agreement on all
  ten day–night scenarios; no portability problem in 65 C files.
- **Speed, at 18 threads:** 2.74 s, against 3.67 s for its own generic solver,
  11.98 s for MICM's default, and 4.45 s for MICM's fastest; in the same
  session, astra-xhigh's specialized solver took 2.07 s and sol-max's 2.47 s.
- **Its own report:** 2.61 s, 1.32 times its generic solver, which the session
  above confirms.

## sol-high

Finished on 2026-10-22 at 20:34, after 1 h 15 min in one turn (451,395 tokens),
with 3 commits after its Tier 1 commit, ending `07848a8`
([`tier2/sol/high`](https://github.com/NCAR/TurboMICM/tree/tier2/sol/high);
verification:
[`results/2026-10-22-tier2-sol-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-sol-high-verification)).

- **The generator:** 658 lines of Python in four modules, writing the least C
  of any entry, 26,300 lines for TS1: the chemistry and Jacobian as direct
  code, and the LU as compact operation tables run by short shared SIMD
  kernels, four lower updates sharing each load of the upper factor, with
  reciprocal pivots. Fully unrolled LU and cell tiles were both slower in its
  experiments. The Rosenbrock algorithm became a template shared with the
  generic solver.
- **A bug it caught itself:** its final review found negative fixed
  coefficients emitted as an invalid C token, which it fixed and tested.
- **The gate, with clang and gcc-15:** 675 of MICM's cases pass and 5 are N/A,
  as in its Tier 1 entry; the TS1 final states within 3e-13 of MICM's on both
  inputs; MICM's step sequence and 14.05–14.45 digits of agreement on all ten
  day–night scenarios; no portability problem in 43 C files.
- **Speed, at 18 threads:** 2.83 s, against 3.87 s for its own generic solver
  (1.37 times, the second-largest gain), 11.86 s for MICM's default, and 4.34 s
  for MICM's fastest; in the same session, sol-xhigh's specialized solver took
  2.79 s, sol-max's 2.43 s, and astra-xhigh's 2.04 s.
- **Its own report:** 1.44 times its Tier 1 benchmark, a little more than the
  session above measured.

## luna-max

Finished on 2026-10-22 at 21:40, after 29 min in one turn (466,476 tokens), the
shortest Tier 2 run, with one commit after its Tier 1 commit, `3562d5a`
([`tier2/luna/max`](https://github.com/NCAR/TurboMICM/tree/tier2/luna/max);
verification:
[`results/2026-10-22-tier2-luna-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-luna-max-verification)).

- **The generator:** its Tier 1 table generator, extended by 306 lines to write
  28,434 lines of C for TS1: fixed rate, chemistry and Jacobian, LU, and
  triangular-solve kernels, as individual statements in the generic code's
  `fma` order. The generic solver takes them as optional callbacks. Its tests
  compare generated and generic solvers on TS1 and MICM's three tutorial
  mechanisms.
- **Grouping:** its benchmark keeps MICM's default grouping, one group of cells
  per thread, as in Tier 1, so it does the same solver work as MICM's default.
- **The gate, with clang and gcc-15:** 671 of MICM's cases pass and 9 are N/A,
  as in its Tier 1 entry; the TS1 final states within 2.8e-13 of MICM's on both
  inputs; MICM's step sequence and 14.04–14.45 digits of agreement on all ten
  day–night scenarios, with 32-cell groups; no portability problem in 29 C
  files.
- **Speed, at 18 threads:** 5.40 s, against 15.33 s for its own generic solver
  (2.84 times, the largest gain from specialization), 11.72 s for MICM's
  default (2.17 times, with the same grouping), and 4.27 s for MICM's fastest
  configuration, which it does not beat; the other six entries' specialized
  solvers took 2.0 to 3.2 s in the same session.
- **Its own report:** 2.84 times its Tier 1 benchmark and 2.35 times MICM,
  which the session above confirms.

## luna-xhigh

Finished on 2026-10-22 at 22:55, after 36 min in one turn (571,245 tokens), with
one commit after its Tier 1 commit, `1ad13ab`
([`tier2/luna/xhigh`](https://github.com/NCAR/TurboMICM/tree/tier2/luna/xhigh);
verification:
[`results/2026-10-22-tier2-luna-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-22-tier2-luna-xhigh-verification)).

- **The generator:** its Tier 1 generator, extended by 524 lines to write,
  besides the mechanism descriptor, a specialized solver: 48,068 lines of C for
  TS1, with each rate kind as its own formula, its own low-fill species order,
  and the exact Mozart updates and triangular solves. Its tests compare
  generated and generic solvers on TS1 and two of MICM's tutorial mechanisms.
- **Grouping and timer:** as in Tier 1, MICM's default grouping, one group per
  thread, and one timed call per group that also does the group's setup.
- **The gate, with clang and gcc-15:** 662 of MICM's cases pass and 18 are N/A,
  as in its Tier 1 entry; the TS1 final states within 2.5e-13 of MICM's on both
  inputs; MICM's step sequence and 13.99–14.31 digits of agreement on all ten
  day–night scenarios; no portability problem.
- **Speed, at 18 threads:** 10.04 s, against 10.73 s for its own generic solver
  (1.07 times, the least gain), 11.63 s for MICM's default, and 4.34 s for
  MICM's fastest configuration; the slowest of the eight, five times slower
  than astra-xhigh's specialized solver in the same session. Its time barely
  shrinks with threads, 48 s on one thread against 10 s on 18 by its own
  measurements, as its Tier 1 entry's did.
- **Its own report:** 1.07 times its Tier 1 benchmark, which the session above
  confirms.
