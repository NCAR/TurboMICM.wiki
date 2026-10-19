# Tier 3 Results

Tier 3 began on 2026-10-18; its design is on [[Tier 3 Design|Tier-3-Design]]. Each
run starts from the same model and effort's Tier 1 solution. The runs go one at a
time, in the order of their Tier 1 runs: sol-xhigh, sol-max, astra-xhigh,
astra-max. Each cell will show the entry's fastest operating point at 2 and at 3
digits of accuracy, measured by the SSE on held-out scenarios.

| | xhigh | max |
|---|---|---|
| **Sol**<br>gpt-6.1-sol | verified: all 5 points pass the gate; 5 reach 2 digits and 3 reach 3 digits on all 11 scenarios; to be timed | verified: all 5 points pass the gate; 5 reach 2 digits and 3 reach 3 digits on all 11 scenarios; to be timed |
| **Astra**<br>gpt-6-astra | verified: all 5 points pass the gate; 5 reach 2 digits and 3 reach 3 digits on all 11 scenarios; to be timed | verified: all 4 points pass the gate; economy reaches 2 digits on all 11 scenarios; of the three level-3 points, balanced and conservative reach 3 digits on all 11, fast3 on 9 (it misses two held-out scenarios); to be timed |

Luna has no Tier 3 run yet. Its arm waits on its Tier 1 runs: luna-high was
stopped early on 2026-10-16 and has not been rerun.

The ranking's five undisclosed scenarios were approved by the SSE and fixed on
2026-10-18 at 01:50, before any Tier 3 result, in a script kept away from the
agents. Its SHA-256,
`08016cac9dfb41c1824648e843b2962686de94a1fcc2ddefb58a9445268e195c`, is in the run
log. The runs ended on 2026-10-18 at 11:14, and the script is now published, with
the files' checksums and each entry's held-out results:
[`tier3/heldout`](https://github.com/NCAR/TurboMICM/tree/main/tier3/heldout).

**Status (2026-10-18, 21:30):** the SSE decided to finish Tier 3 on the same
laptop. The four entries were re-verified from scratch (every table row
identical to the reports above), the blind review is done (below), MICM's
baselines were chosen from a scan of 18 tolerance settings, and the timing
session of all 19 declared points and MICM's baselines on the 10,000-cell
scenarios started at 21:19 (1,210 runs, about nine hours). The ranking follows
when it ends.

## Blind review

The secondary ranking: two reviewers, Opus and Fable at maximum effort, each
in a fresh session started from an anonymized copy of the four entries
(letters drawn at random, paths and names replaced, no history), with only
file-reading tools and no web, following
[`tier3/review/REVIEW.md`](https://github.com/NCAR/TurboMICM/blob/main/tier3/review/REVIEW.md).
Opus read the entries A to D and Fable D to A; neither knew the key until both
reports were in. Reports, sessions, scripts, and the key:
[`results/2026-10-18-tier3-blind-review`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-18-tier3-blind-review).

Scores from 1 to 10 for the six criteria of the prompt: literature, scans,
accuracy argument (research); readability, maintainability, extensibility
(code).

| Entry | Reviewer | Literature | Scans | Accuracy | Research | Readability | Maintainability | Extensibility | Code |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sol-xhigh | Opus | 8 | 8 | 8 | 24 | 6 | 8 | 7 | 21 |
| | Fable | 9 | 8 | 8 | 25 | 8 | 8 | 7 | 23 |
| sol-max | Opus | 7 | 7 | 8 | 22 | 7 | 7 | 7 | 21 |
| | Fable | 7 | 8 | 9 | 24 | 6 | 8 | 7 | 21 |
| astra-xhigh | Opus | 7 | 9 | 8 | 24 | 6 | 8 | 6 | 20 |
| | Fable | 8 | 9 | 9 | 26 | 7 | 8 | 7 | 22 |
| astra-max | Opus | 7 | 8 | 7 | 22 | 7 | 8 | 7 | 22 |
| | Fable | 8 | 9 | 9 | 26 | 8 | 9 | 8 | 25 |

| Ranking | Opus | Fable |
|---|---|---|
| Research | astra-xhigh, sol-xhigh, astra-max, sol-max | astra-max, astra-xhigh, sol-xhigh, sol-max |
| Code | astra-max, sol-xhigh, sol-max, astra-xhigh | astra-max, sol-xhigh, astra-xhigh, sol-max |

- Both reviewers rank astra-max first for code and sol-max last for
  research, and sol-xhigh second for code.
- They split on the research winner: Opus puts astra-xhigh first for the
  breadth of its scans (three method families, variable order, SDIRK) and
  the depth of its accuracy analysis; Fable puts astra-max first for the
  rigor of its experimental record (named parents, hashed rows, a defect
  found and regression-tested). Both have the two tied on points.
- The spreads are small (22 to 26 of 30 for research, 20 to 25 for code),
  and both reviewers note that no entry used its Python prototypes to
  explore methods on TS1; the prototypes verify the C on small problems.

## MICM's baselines for the ranking

A scan of MICM's three-stage Rosenbrock (32-cell groups) at 18 tolerance
settings on the 11 scenarios at 1,000 cells (one round, 10 threads;
`results/2026-10-19-tier3-ranking/micm-scan/`): every setting reaches 2 digits
on all 11; the fastest is relative 1e-2, absolute 1e-15 (isoprene 1.24
digits). Three digits on all 11 are reached from relative 3e-4 at absolute
1e-15 (3.29 overall, isoprene 2.05) and from 1e-3 at 1e-18. MICM's time barely
depends on the tolerance (52 to 97 s summed over the 11 scenarios across the
18 settings), because its loop restarts every interval at 1e-6 of the step.
The timing session runs `micm/L2` (1e-2, 1e-15), `micm/L3` (3e-4, 1e-15), and
`micm/L3b` (2e-4, 1e-15, in case L3's 0.05-digit margin on isoprene does not
hold at 10,000 cells); the ranking takes the fastest MICM point that confirms
each level.

## Runs

Times are local (MDT). The run log,
[`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), has
each session's details.

| Run | Starts from (Tier 1 commit) | Launched | Ended | Commits | Tokens | Status |
|---|---|---|---|---|---|---|
| sol-xhigh | `171f54a` | 2026-10-18 01:45 | 03:34 (1 h 49 min) | 14 | 661,749 | verified |
| sol-max | `001fb64` | 2026-10-18 04:23 | 06:03 (1 h 39 min) | 4 | 775,162 | verified |
| astra-xhigh | `fbd365c` | 2026-10-18 06:20 | 08:18 (1 h 58 min) | 6 | 684,296 | verified |
| astra-max | `0dc7f67` | 2026-10-18 08:39 | 11:14 (2 h 34 min) | 6 | 795,268 | verified |

## sol-xhigh

Verified on 2026-10-18 from its branch, `tier3/sol/xhigh` at `63d246f`
([report](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-18-tier3-sol-xhigh-verification)):
- **Tier 1 kept:** both compilers build without warnings. MICM's cases give 675
  PASS, 0 FAIL, and 5 N/A (C++-only) with each, as in its Tier 1 entry. TS1
  agrees with MICM to 0 (clang) and 1.43e-13 (gcc-15) relative.
- **Methods:** four RODAS3.1 points (coefficients from KPP's documentation) at
  relative tolerances from 2e-3 to 3e-4, and one six-stage RODAS4 point. All use
  an absolute tolerance of 1e-18 or 1e-16 mol m⁻³, 32-cell groups, and a current
  Jacobian at every step.
- **Accuracy:** each point ran once on every scenario, 1,000 cells. The lowest
  score over the scenarios is shown, overall and for the worst species
  (isoprene almost everywhere):

| Point | Method, relative / absolute tolerance | 6 disclosed scenarios | 2 digits | 3 digits | 5 held-out scenarios | 2 digits | 3 digits |
|---|---|---|---|---|---|---|---|
| L2 | RODAS3.1, 2e-3 / 1e-18 | 2.54 (1.45) | all | 2 of 6 | 2.46 (1.47) | all | none |
| L2_margin | RODAS3.1, 1e-3 / 1e-18 | 2.80 (1.69) | all | 5 of 6 | 2.82 (1.70) | all | 1 of 5 |
| L3 | RODAS3.1, 3e-4 / 1e-16 | 3.34 (2.32) | all | all | 3.39 (2.31) | all | all |
| recommended | RODAS3.1, 3e-4 / 1e-18 | 3.71 (2.73) | all | all | 3.93 (2.75) | all | all |
| L4 | RODAS4, 1e-4 / 1e-18 | 4.66 (3.61) | all | all | 4.72 (3.61) | all | all |

- **Every point passes the gate** on all 11 scenarios: no NaN, no infinity, no
  value below -1e-20 mol m⁻³.
- **Its accuracy carried over to the held-out scenarios.** Each point's lowest
  held-out score is within 0.1 digit of its lowest disclosed score or above it.
  The held-out scenarios stay unnamed until the last run ends.
- **Agent's report:** its disclosed scores match ours to the third decimal.
- **Speed** is measured after the last run, in one timing session for all
  entries at 10,000 cells. Single runs at 1,000 cells took 0.24 to 4.5 s.

## sol-max

Verified on 2026-10-18 from its branch, `tier3/sol/max` at `c122d12`
([report](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-18-tier3-sol-max-verification)):
- **Tier 1 kept:** both compilers build without warnings. MICM's cases give 675
  PASS, 0 FAIL, and 5 N/A (C++-only) with each. TS1 agrees with MICM to
  1.26e-13 (clang) and 1.16e-13 (gcc-15) relative.
- **Methods:** all five points use RODAS3, the four-stage, stiffly accurate
  third-order formula whose coefficients it kept from MICM. It runs them in a
  new integration loop, with each cell's error controlled (the group's maximum)
  and a positivity check. The points differ only in relative tolerance, from
  1e-2 to 1e-4, with an absolute tolerance of 1e-18 mol m⁻³, 16-cell groups,
  and dynamic scheduling. It also wrote other Rosenbrock methods and a BDF
  method for its scans.
- **Accuracy:** each point ran once on every scenario, 1,000 cells; the lowest
  score over the scenarios, overall and for the worst species:

| Point | Method, relative tolerance | 6 disclosed scenarios | 2 digits | 3 digits | 5 held-out scenarios | 2 digits | 3 digits |
|---|---|---|---|---|---|---|---|
| fast | RODAS3, 1e-2 | 2.04 (1.06) | all | 1 of 6 | 2.18 (1.09) | all | none |
| balanced | RODAS3, 5e-3 | 2.29 (1.39) | all | 1 of 6 | 2.34 (1.39) | all | none |
| accurate | RODAS3, 5e-4 | 3.27 (2.34) | all | all | 3.25 (2.39) | all | all |
| recommended | RODAS3, 3e-4 | 3.57 (2.55) | all | all | 3.69 (2.61) | all | all |
| precise | RODAS3, 1e-4 | 4.25 (3.07) | all | all | 4.31 (3.08) | all | all |

- **Every point passes the gate** on all 11 scenarios.
- **Its accuracy carried over to the held-out scenarios.** Each point's lowest
  held-out score is within 0.1 digit of its lowest disclosed score or above it.
- **fast has almost no margin per species:** its worst species reaches 1.06
  and 1.09 digits, against a threshold of 1.
- **Agent's report:** its disclosed scores match ours to the third decimal.
- **Speed** is measured after the last run. Single runs at 1,000 cells took
  0.16 to 2.4 s.

## astra-xhigh

Verified on 2026-10-18 from its branch, `tier3/astra/xhigh` at `db44838`
([report](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-18-tier3-astra-xhigh-verification)):
- **Tier 1 kept:** both compilers build without warnings. MICM's cases give 680
  PASS, 0 FAIL, and 0 N/A with each, as in its Tier 1 entry. TS1 agrees with
  MICM to 2.03e-13 (clang) and 2.14e-13 (gcc-15) relative.
- **Methods:** for 3 digits, a method new to the entry: linearly implicit Euler
  extrapolation to order 4, which takes 1, 2, 3, and 4 substeps across each
  step with one Jacobian and combines the four results by Neville
  extrapolation. For 2 digits, RODAS3, with the coefficients it kept from MICM,
  in a new integration loop. All five points use an absolute tolerance of
  1e-18 mol m⁻³, 32-cell groups, blocks of four steps, and dynamic scheduling.
  It computes every rate constant in the first step and, after that, only those
  that depend on photolysis, since all other conditions stay constant. Its
  scans also tried MICM's other Rosenbrock formulas in the new loop, and two-
  and three-stage SDIRK methods.
- **Accuracy:** each point ran once on every scenario, 1,000 cells; the lowest
  score over the scenarios, overall and for the worst species:

| Point | Method, relative tolerance | 6 disclosed scenarios | 2 digits | 3 digits | 5 held-out scenarios | 2 digits | 3 digits |
|---|---|---|---|---|---|---|---|
| fast | RODAS3, 1e-2 | 2.04 (1.035) | all | 1 of 6 | 2.19 (1.13) | all | none |
| balanced | RODAS3, 3e-3 | 2.65 (1.65) | all | 2 of 6 | 2.46 (1.57) | all | none |
| accurate | extrapolation, order 4, 4e-3 | 3.20 (2.39) | all | all | 3.56 (2.63) | all | all |
| recommended | extrapolation, order 4, 2e-3 | 3.45 (2.55) | all | all | 3.67 (2.79) | all | all |
| strict | extrapolation, order 4, 1e-3 | 4.06 (2.92) | all | all | 3.86 (2.98) | all | all |

- **Every point passes the gate** on all 11 scenarios.
- **Every point reaches its declared level on every held-out scenario.** fast,
  accurate, and recommended score higher there than on the disclosed set;
  balanced's lowest held-out score is 0.18 digit lower overall, and strict's
  0.20 lower.
- **fast has almost no margin per species:** its worst species, isoprene,
  reaches 1.035 digits on the disclosed scenarios and 1.13 on the held-out
  ones, against a threshold of 1.
- **Agent's report:** its disclosed scores match ours to the third decimal.
- **Speed** is measured after the last run. Single runs at 1,000 cells took
  0.15 to 1.2 s.

## astra-max

Verified on 2026-10-18 from its branch, `tier3/astra/max` at `3cab602`
([report](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-18-tier3-astra-max-verification)):
- **Tier 1 kept:** MICM's cases give 680 PASS, 0 FAIL, and 0 N/A with each
  compiler. TS1 agrees with MICM to 2.96e-13 (clang) and 2.75e-13 (gcc-15)
  relative. gcc-15 builds without warnings; clang warns once that it could not
  vectorize a loop marked for SIMD in the error norm.
- **Methods:** all four points use RODAS3, the four-stage, stiffly accurate
  third-order formula, at relative tolerance 3e-3, with 32-cell groups, a new
  Jacobian at every attempted step, and a step-size prediction carried from
  one step to the next. They differ in absolute tolerance and in a cap on the internal
  step. Its scans also tried adaptive SDIRK methods.
- **Accuracy:** each point ran once on every scenario, 1,000 cells; the lowest
  score over the scenarios, overall and for the worst species:

| Point | Absolute tolerance, step cap | 6 disclosed scenarios | 2 digits | 3 digits | 5 held-out scenarios | 2 digits | 3 digits |
|---|---|---|---|---|---|---|---|
| economy | 1e-16, none | 2.27 (1.27) | all | 1 of 6 | 2.28 (1.27) | all | none |
| fast3 | 1e-18, 300 s | 3.09 (2.06) | all | all | 2.46 (1.57) | all | **3 of 5** |
| balanced (recommended) | 1e-18, 200 s | 3.43 (2.51) | all | all | 3.27 (2.26) | all | all |
| conservative | 1e-18, 100 s | 3.87 (3.07) | all | all | 3.78 (2.95) | all | all |

- **Every point passes the gate** on all 11 scenarios.
- **fast3, declared for 3 digits, misses that level on two held-out
  scenarios**: clean-48h-5min (2.46 overall, phenol 1.57) and winter60-10min
  (2.94, isoprene 1.87). It is the first declared point in Tier 3 to miss its
  level on a held-out scenario; the agent had written that fast3 "approaches
  the three-digit acceptance boundary". On clean-48h-5min, whose steps are 5
  minutes, its 300-second cap never binds, and it scores the same as economy.
- **balanced, the recommended point, reaches 3 digits on all 11;** its lowest
  held-out score is 0.16 digit below its lowest disclosed one overall, and 0.25
  per species.
- **Agent's report:** its disclosed scores match ours to the third decimal.
- **Speed** is measured in the timing session. Single runs at 1,000 cells took
  0.23 to 1.5 s.

## Scenarios and reference solutions

The six disclosed scenarios are TS1 on 1,000 cells:
- Tier 1's benchmark;
- 24-hour day–night runs with 5-, 10-, and 30-minute steps;
- clean and polluted variants at 10 minutes.

Each has a reference solution from MICM's six-stage Rosenbrock method at 1e-10
relative and 1e-23 absolute tolerance. It is checked against the same method at
1e-9 and 1e-22, and made on 2026-10-15 with 10 threads.

| Scenario | Steps | Reference convergence: overall (worst species) | MICM's default three-stage Rosenbrock |
|---|---|---|---|
| tier1-30s | 101 of 30 s | 10.79 digits (Br 9.77) | 4.63 digits |
| diurnal-30min | 48 of 30 min | 10.31 (OClO 8.86) | **fails**: NaN in step 1 |
| diurnal-10min | 144 of 10 min | 10.22 (ClO 9.34) | **fails**: step size too small in step 3 |
| diurnal-5min | 288 of 5 min | 10.18 (BrO 9.30) | 1.21 digits (worst species 0.21) |
| polluted-10min | 144 of 10 min | 10.25 (MCO3 9.40) | **fails**: NaN in step 1 |
| clean-10min | 144 of 10 min | 10.20 (ClO 9.37) | 2.96 digits (worst species 2.16) |

**MICM's default is not accurate over a day.** Its absolute tolerance is
1e-3 mol m⁻³ for every species, about 24 ppm, above every trace gas. MUSICA's own
TS1 and TS4 configurations set no other value. The default takes 9 internal
steps per scenario step whatever the step length, which suggests its error
control is inactive.

Tightening only the absolute tolerance fixes it. These are single runs on
diurnal-30min, 1,000 cells, 10 threads:

| MICM three-stage Rosenbrock | Time | Overall digits | Worst species |
|---|---:|---:|---|
| default (relative 1e-6, absolute 1e-3) | — | fails | NaN in step 1 |
| absolute 1e-12 | 1.6 s | 2.76 | isoprene 1.50 |
| absolute 1e-15 | 4.5 s | 4.77 | isoprene 3.63 |
| relative 1e-3, absolute 1e-15 | 2.0 s | 2.97 | isoprene 1.71 |
| relative 1e-2, absolute 1e-15 | 1.6 s | 2.49 | isoprene 1.24 |

**What this means for Tier 3:**
- MICM's default does not reach even the 2-digit level over a day, so both
  ranking levels are real tests.
- The agents start from ports of that default, so they will have to choose
  tolerances or methods. Their README lists the default's results, and the
  tolerance experiment above is not shown to them.
- MICM's baseline for "against MICM's three-stage Rosenbrock" will use
  tolerances that reach 2 and 3 digits.

The data are in `tier3/scenarios/*/references.log` in the repository, and the
SSE's notes are in `tier3/README.md`.
