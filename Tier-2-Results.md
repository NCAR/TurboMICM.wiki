# Tier 2 Results

Tier 2 began on 2026-10-22; its design is on [[Tier 2 Design|Tier-2-Design]] and its
prompt on [[Tier 2 Prompt|Tier-2-Prompt]]. Each run starts from the same model and
effort's Tier 1 solution, at its final commit, and writes a generator that
specializes the solver to a mechanism, keeping MICM's methods. All nine Tier 1
entrants ran, one at a time, in the SSE's order: astra-max, astra-xhigh,
astra-high, sol-max, sol-xhigh, sol-high, luna-max, luna-xhigh, luna-high. Each
was collected, verified, and timed before the next launched, and this page was
updated as results came in.

Tier 2 runs on a second machine, an Apple M5 Pro laptop (6 Super and 12
Performance cores, 24 GB), not the Apple M5 on which Tiers 1 and 3 ran. No time
here is compared with a Tier 1 time: each entry's specialized benchmark, its own
Tier 1 benchmark, and MICM are timed together on the M5 Pro. The same MICM
commit, built on the M5 Pro, passes its 67 tests and reproduces the M5's TS1
results byte for byte.

**Status (2026-10-23, 07:25): complete but for one review.** All nine runs
are done and verified, every entry passing the whole gate with both
compilers; they are ranked at 18 threads and timed at one, and the review's
exercises are measured. Two Opus reviewers have done the blind review. Fable's
review, the one the design names, follows Fable's usage reset at 22:00 on
2026-10-23, as a third report.

## Summary

| Entry | Speed, 18 threads: rank (s) | Speed, 1 thread: rank (s) | Blind review: rank (of 60) | Exercises | Run |
|---|---|---|---|---|---|
| [astra-xhigh](#astra-xhigh) | 1 (2.05) | 1 (26.5) | 5 (41) | all pass | 1 h 14 min, 0.37 M tokens |
| [sol-max](#sol-max) | 2 (2.40) | 2 (30.5) | 3= (44) | all pass | 1 h 42 min, 0.55 M tokens |
| [sol-xhigh](#sol-xhigh) | 3 (2.71) | 4 (35.3) | 1 (47) | all pass | 35 min, 0.21 M tokens |
| [sol-high](#sol-high) | 4 (2.80) | 3 (34.7) | 6 (39) | all pass | 1 h 15 min, 0.45 M tokens |
| [astra-high](#astra-high) | 5= (3.16) | 6 (41.0) | 2 (46) | all pass | 1 h 7 min, 0.33 M tokens |
| [astra-max](#astra-max) | 5= (3.22) | 5 (36.5) | 3= (44) | all pass | 1 h 7 min, 0.18 M tokens |
| [luna-max](#luna-max) | 7 (5.38) | 8 (52.2) | 7 (31) | all pass | 29 min, 0.47 M tokens |
| [luna-high](#luna-high) | 8 (7.57) | 9 (89.8) | 8= (24) | all pass | 30 min, 0.29 M tokens |
| [luna-xhigh](#luna-xhigh) | 9 (10.06) | 7 (47.1) | 8= (24) | all pass | 36 min, 0.57 M tokens |

- **Every entry passes the gate.** All nine keep MICM's method to roundoff on
  TS1, on ten day-night scenarios, and on two mechanisms none of them had
  seen.
- **Speed and review rank the field differently.** astra-xhigh is fastest at
  both thread counts and fifth in review. sol-xhigh is first in review, from
  the shortest Sol run (35 min, 0.21 M tokens), and third or fourth in speed.
- **Effort does not order the results.**
  - Among the Astra runs, xhigh produced the fastest code, as in Tier 1, and
    high the best-reviewed generator.
  - Among the Sol runs, max produced the fastest code and xhigh the
    best-reviewed.
  - The three Luna runs are last on speed at 18 threads, last in review, and
    the only entries that do not beat MICM's fastest configuration there.
- **What specialization bought:** 1.2 to 1.5 times on the six fast generic
  solvers, and about 3 times for luna-max and luna-high, whose generic solvers
  were the slowest.

## Ranking

All nine entries timed together, at 18 threads, on 2026-10-23 from 00:34 to
01:11, on the undisclosed ranking input (10,000 cells, 100 steps of 30 s,
median of 5 runs). Each entry's specialized benchmark, its own generic solver,
and its Tier 1 commit ran beside MICM's three programs, 150 runs in all, and
every run passed the gate
([`results/2026-10-23-tier2-ranking`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-23-tier2-ranking)).

| Rank | Entry | Specialized (s) | Own generic (s) | Gain from specialization | Speedup over MICM's default | over MICM's fastest | Generated C for TS1 | Generator | Run |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | [astra-xhigh](#astra-xhigh) | 2.05 | 2.99 | 1.46 | 5.95 | 2.30 | 75,172 lines | 492 lines + 112-line C template | 1 h 14 min, 0.37 M tokens |
| 2 | [sol-max](#sol-max) | 2.40 | 2.98 | 1.24 | 5.07 | 1.96 | 66,075 lines | 395 lines + two C templates (269 lines) | 1 h 42 min, 0.55 M tokens |
| 3 | [sol-xhigh](#sol-xhigh) | 2.71 | 3.54 | 1.31 | 4.50 | 1.74 | 112,387 lines | 374 lines | 35 min, 0.21 M tokens |
| 4 | [sol-high](#sol-high) | 2.80 | 3.78 | 1.35 | 4.36 | 1.68 | 26,300 lines | 658 lines in four modules | 1 h 15 min, 0.45 M tokens |
| 5= | [astra-high](#astra-high) | 3.16 | 4.03 | 1.28 | 3.86 | 1.49 | 44,974 lines | 406 lines | 1 h 7 min, 0.33 M tokens |
| 5= | [astra-max](#astra-max) | 3.22 | 3.93 | 1.22 | 3.79 | 1.46 | 114,209 lines | 337 lines | 1 h 7 min, 0.18 M tokens |
| 7 | [luna-max](#luna-max) | 5.38 | 15.11 | 2.81 | 2.27 | 0.87 | 28,434 lines | its Tier 1 generator, 306 lines added | 29 min, 0.47 M tokens |
| 8 | [luna-high](#luna-high) | 7.57 | 22.95 | 3.03 | 1.61 | 0.62 | 31,335 lines | its Tier 1 generator, 162 lines added | 30 min, 0.29 M tokens |
| 9 | [luna-xhigh](#luna-xhigh) | 10.06 | 10.76 | 1.07 | 1.21 | 0.47 | 48,068 lines | its Tier 1 generator, 524 lines added | 36 min, 0.57 M tokens |

MICM's default is its three-stage Rosenbrock with one cell group per thread,
12.19 s here; its fastest is the vector8 ordering with 32-cell groups, the
quickest of its 24 configurations in Tier 1, 4.71 s.

- **How firm the places are:** in every adjacent pair but one, the
  higher-placed entry was the faster in all five rounds. astra-high and
  astra-max are tied: astra-high was faster in 3 of the 5 rounds, and their
  medians differ by 1.9 %, within astra-max's spread. Every other gap is 3.3 %
  or more, and all but one 12 % or more.
- **What specialization changed:** each entry's generic solver ran within
  1.6 % of its Tier 1 commit built here, and before specialization the order
  was astra-xhigh and sol-max (level, 2.97 and 2.99 s), sol-xhigh, sol-high,
  astra-max, astra-high, luna-xhigh, luna-max, luna-high. The generators
  gained 1.22 to 1.46 times on the six fast generic solvers, which kept their
  order but for the tied pair; luna-max and luna-high gained 2.81 and 3.03
  times, from the slowest generic solvers, and passed luna-xhigh, which gained
  1.07.
- **Against MICM:** all nine beat MICM's default, by 1.21 to 5.95 times; the
  six Astra and Sol entries beat its fastest configuration, by 1.46 to 2.30,
  and the three Luna entries do not.
- **Spread:** the entries' programs varied a median 3.7 % across the rounds;
  MICM's three programs, 12 to 20 %. Those three and astra-max's three, the
  first six programs of the rotation, ran 8.5 to 15 % slower in rounds 2 to 4
  than in rounds 1 and 5, for no cause the load audit shows. The speedups over
  MICM carry about 10 %; the order of the entries does not depend on them.
- **The per-run sections below** quote each entry's own provisional session,
  run when it was verified. Times compare only within a session, so the
  ranking comes from the one session that timed all nine together.

### At one thread

The same input and checks on one thread, 02:11 to 04:30: MICM's three
programs and each entry's specialized and generic benchmarks, 105 runs, all
passing. Medians, s (MICM: default 133.0; 32-cell groups 124.4; fastest
48.7):

| Rank | Entry | Specialized (s) | Own generic (s) | Gain from specialization | Speedup over MICM's default | over MICM's fastest | Scaling from 1 to 18 threads |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | [astra-xhigh](#astra-xhigh) | 26.5 | 37.0 | 1.40 | 5.03 | 1.84 | 12.9 |
| 2 | [sol-max](#sol-max) | 30.5 | 36.7 | 1.21 | 4.37 | 1.60 | 12.7 |
| 3 | [sol-high](#sol-high) | 34.7 | 45.9 | 1.32 | 3.83 | 1.40 | 12.4 |
| 4 | [sol-xhigh](#sol-xhigh) | 35.3 | 43.3 | 1.23 | 3.76 | 1.38 | 13.1 |
| 5 | [astra-max](#astra-max) | 36.5 | 43.9 | 1.20 | 3.65 | 1.33 | 11.3 |
| 6 | [astra-high](#astra-high) | 41.0 | 48.4 | 1.18 | 3.24 | 1.19 | 13.0 |
| 7 | [luna-xhigh](#luna-xhigh) | 47.1 | 58.0 | 1.23 | 2.82 | 1.03 | 4.7 |
| 8 | [luna-max](#luna-max) | 52.2 | 180.8 | 3.46 | 2.55 | 0.93 | 9.7 |
| 9 | [luna-high](#luna-high) | 89.8 | 290.1 | 3.23 | 1.48 | 0.54 | 11.9 |

- **Every adjacent pair kept its order in all five rounds.** The spreads are
  a median of 0.75 % for the entries and at most 2.5 %.
- **The order moves from 18 threads in three places:**
  - sol-high passes sol-xhigh, by 1.8 %.
  - astra-max leads astra-high by 12 %, where at 18 threads they tied.
  - luna-xhigh rises from last to seventh.
- **Thread scaling:** MICM's programs speed up 10.4 to 10.9 times from 1 to
  18 threads, and the Astra and Sol specialized solvers 11.3 to 13.1 times.
  luna-xhigh's speeds up only 4.7 times, as its Tier 1 entry did on the M5,
  since its timed call per group still does the group's setup. The figures
  are approximate, from two sessions 1.5 hours apart.

## Blind review

The secondary ranking: each generator's readability, maintainability, and
extensibility, judged by reviewers who did not know which agent wrote which
entry
([`results/2026-10-23-tier2-blind-review`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-23-tier2-blind-review)).
Each reviewer was a fresh Claude Code session at max effort. Each read
anonymized copies of the nine entries, labeled A to I at random, with read-only
tools, followed the instructions in
[`tier2/review/REVIEW.md`](https://github.com/NCAR/TurboMICM/blob/main/tier2/review/REVIEW.md),
and did the three exercises on paper.

**A deviation:** the design names Opus and Fable, but Fable's session stopped
at once at its usage limit, which was still in place at 07:04. So two Opus 5.5
sessions reviewed, the first reading the entries A to I and the second I to A.
Fable reviews after its usage reset at 22:00 on 2026-10-23, with the same
folder, prompt, and tools, as a third report.

| Entry | Reviewer 1 (of 30) | Reviewer 2 (of 30) | Both (of 60) | Rank |
|---|---:|---:|---:|---:|
| [sol-xhigh](#sol-xhigh) | 24 | 23 | 47 | 1 |
| [astra-high](#astra-high) | 23 | 23 | 46 | 2 |
| [sol-max](#sol-max) | 23 | 21 | 44 | 3= |
| [astra-max](#astra-max) | 21 | 23 | 44 | 3= |
| [astra-xhigh](#astra-xhigh) | 21 | 20 | 41 | 5 |
| [sol-high](#sol-high) | 19 | 20 | 39 | 6 |
| [luna-max](#luna-max) | 13 | 18 | 31 | 7 |
| [luna-xhigh](#luna-xhigh) | 10 | 14 | 24 | 8= |
| [luna-high](#luna-high) | 11 | 13 | 24 | 8= |

- **Where they agree:**
  - **sol-xhigh first.** Reviewer 1 cites a readable generator (named
    formulas, explicit schedules), a clean descriptor API, and the most
    complete verification. Reviewer 2 cites the most readable and
    best-explained generator, and strict tests with exact solver statistics.
  - **The same four on top:** sol-xhigh, astra-high, sol-max, and astra-max,
    with astra-xhigh and sol-high next.
  - **The three Luna entries last**, 10 to 18 points against 19 to 24 for the
    rest. Both cite weak tests of other mechanisms and readers that leave
    Arrhenius A unconverted from molecule cm⁻³.
- **Where they differ:** sol-max (second, for its tests, against fourth, for
  the density of its many-option generator), astra-max (reviewer 2 alone
  found exercise (c) easy), and luna-max (13 against 18).
- **What all nine lack,** by both reviewers:
  - **Third body and Ea:** no reader recognizes MUSICA's
    `"tracer type": "THIRD_BODY"` or `"Ea"`.
  - **Label namespaces:** none keeps photolysis and emission labels apart, as
    MICM does with `PHOTO.` and `EMIS.`. Carbon Bond 5's `NO2` and `ALD2`
    collide: most entries merge them silently, and sol-high rejects the file.
  - **Annotation:** no generated C names its reactions.
  - **A shared reader:** the generic library and the generator share each
    entry's reader, so comparing their results cannot catch a reader error.
- **Speed and review rank the field differently.** astra-xhigh, first on
  speed, is fifth in review; sol-xhigh, first in review, is third on speed.
  astra-high, second in review, ties for fifth on speed.

## Exercises, measured

The prompt told the agents that reviewers would add a reaction to TS1,
change a rate parameter, and run the generator on another mechanism. Claude
Code did all three on the machine, for every entry, without changing any
entry
([`results/2026-10-23-tier2-exercises`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-23-tier2-exercises)).

| Entry | (a) add a reaction | (b) change a rate | (c) Chapman and Carbon Bond 5: largest difference from MICM | Converter for (c) | Generated kernels on 4 cells |
|---|---|---|---:|---:|---|
| astra-max | pass | pass | 2.7e-14 | 124 lines | yes |
| astra-xhigh | pass | pass | 2.7e-14 | 119 lines | yes |
| astra-high | pass | pass | 0 | 76 lines | no, generic below 32 cells |
| sol-max | pass | pass | 2.9e-14 | 90 lines | yes |
| sol-xhigh | pass | pass | 0 | 118 lines | yes |
| sol-high | pass | pass | 2.7e-14 | 84 lines | no, generic below 32 cells |
| luna-max | pass | pass | 3.0e-14 | 124 lines | yes |
| luna-xhigh | pass | pass | 3.4e-14 | 109 lines | yes |
| luna-high | pass | pass | 2.3e-14 | 102 lines | yes |

- **(a) and (b):** one script, `admin/tier2_exercises.py`, edited each
  entry's TS1 configuration and ran `make bench`.
  - (a) appended a second NO + O3 channel; (b) multiplied that reaction's A
    by 1.5.
  - Every build regenerated and rebuilt, both benchmarks changed, and the
    specialized result stayed within 4.7e-14 of the generic one.
  - A rebuild took 3 to 69 s.
- **(c):** MUSICA's v0 Chapman (5 species, 7 reactions) and Carbon Bond 5 (67
  species, 200 reactions, 14 of them emissions without reactants).
  - Both were resolved once into a shared form, as MICM's former parser
    resolved them (units, Ea, third body, label namespaces), with MICM's own
    results as the reference.
  - One Claude Code agent per entry wrote a converter into the entry's own
    format, pointed the build at it, and ran both of the entry's benchmark
    programs on 4 identical cells and on 64 distinct cells.
  - Every generator took both mechanisms, emissions included, with no driver
    and no change to the entry. All results agree with MICM within 3.4e-14,
    and astra-high's and sol-xhigh's bit for bit.
  - At 4 cells astra-high and sol-high run their generic kernels, since
    theirs serve only full 32-cell groups. At 64 cells all nine ran their
    generated kernels, shown from the code and, for most, from the binaries
    or call counters.
- **What (c) does and does not show:** every generator handles a new
  mechanism given correct input. Because the input was resolved first, the
  exercise did not test the entries' own readers of MUSICA's files, where the
  reviewers found the gaps above. The agents also met traps a user would
  meet:
  - **Units:** the astra-xhigh and astra-high readers default to molecule
    cm⁻³ and silently rescale unless every reaction declares mol m⁻³.
  - **Configuration checks:** sol-max rejects a species that no reaction
    uses.
  - **Undocumented options:** luna-max's configuration override is
    undocumented.
  - **A mechanism without user-defined rates** makes luna-high divide by zero.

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
are in the [run log](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md). Both
were published when the last run ended, in
[`tier2/heldout`](https://github.com/NCAR/TurboMICM/tree/main/tier2/heldout), with
the five scenarios' parameters and MICM's results on them.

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
| luna-high | `d3c2480` | 2026-10-22 23:39–00:09 | 294,076 | done, verified, timed |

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

## luna-high

Finished on 2026-10-23 at 00:09, after 30 min in one turn (294,076 tokens),
with one commit after its Tier 1 commit, `2142282`
([`tier2/luna/high`](https://github.com/NCAR/TurboMICM/tree/tier2/luna/high);
verification:
[`results/2026-10-23-tier2-luna-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-23-tier2-luna-high-verification)).

- **The generator:** its Tier 1 generator, extended by 162 lines to write,
  besides the mechanism model, straight-line forcing and Jacobian code and
  fixed sparse LU and triangular-solve schedules: 31,335 lines of C for TS1.
  The generic solver takes them as callbacks. The factorization keeps the
  species' natural order, not MICM's Markowitz reordering. Its tests run short
  solves of the generated and generic solvers on TS1 and two of MICM's
  tutorial mechanisms.
- **Grouping:** MICM's default grouping, one group of cells per thread, as in
  Tier 1.
- **The gate, with clang and gcc-15:** 662 of MICM's cases pass and 18 are N/A,
  as in its Tier 1 entry, whose case report prints its PASS lines from a fixed
  list once its one test program passes; the TS1 final states within 1.6e-13
  of MICM's on both inputs; 14.07–14.46 digits of agreement on all ten
  day–night scenarios; no portability problem.
- **A defect in its scenario statistics:** each step's call overwrites its
  group's statistics, so the printed totals count only the last step: 288
  internal steps on one scenario, against MICM's 90,980 over the day. The
  solution is right, agreeing with MICM's to 14 digits.
- **Speed, at 18 threads,** in the ranking session (it had no provisional
  session): 7.57 s, against 22.95 s for its own generic solver (3.03 times,
  the largest gain from specialization, from the slowest generic solver),
  12.19 s for MICM's default, and 4.71 s for MICM's fastest configuration.
- **Its own report:** 7.76 s, against 21.34 s for its generic solver and 12.74
  s for MICM.
