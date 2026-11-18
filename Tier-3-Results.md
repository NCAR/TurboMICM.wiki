# Tier 3 Results

Tier 3 began on 2026-10-18; its design is on [[Tier 3 Design|Tier-3-Design]]. Each
run starts from the same model and effort's Tier 1 solution. The runs go one at a
time, in the order of their Tier 1 runs: sol-xhigh, sol-max, astra-xhigh,
astra-max. Each cell shows the entry's fastest declared operating point at 2 and at 3
digits of accuracy on all 11 scenarios (six disclosed, five held out) at 10,000
cells, its time summed over the scenarios (median of 5 rounds at 10 threads on
the SSE's Apple M5), and its speedup over MICM's three-stage Rosenbrock at the
same accuracy.

| | xhigh | max |
|---|---|---|
| **Sol**<br>gpt-6.1-sol | **2 digits:** L2, RODAS3.1 at relative 2e-3: 54.5 s, 8.5 times MICM (3rd)<br>**3 digits:** L3, RODAS3.1 at 3e-4: 93.7 s, 5.8 times MICM (2nd) | **2 digits:** fast, RODAS3 at 1e-2: 39.8 s, 11.7 times MICM (2nd)<br>**3 digits:** accurate, RODAS3 at 5e-4: 106.6 s, 5.1 times MICM (3rd) |
| **Astra**<br>gpt-6-astra | **2 digits:** fast, RODAS3 at 1e-2: 34.7 s, 13.4 times MICM (**1st**)<br>**3 digits:** accurate, extrapolated linearly implicit Euler of order 4 at 4e-3: 74.5 s, 7.3 times MICM (**1st**) | **2 digits:** economy, RODAS3 at 3e-3: 62.1 s, 7.5 times MICM (4th)<br>**3 digits:** balanced, RODAS3 at 3e-3 with steps capped at 200 s: 109.3 s, 5.0 times MICM (4th; its fast3 misses 3 digits on two held-out scenarios) |

Luna has no Tier 3 run yet. Its arm waits on its Tier 1 runs: luna-max
finished on 2026-10-19, correct but slower than MICM's default; luna-xhigh on
2026-10-20, correct and 1.24 times MICM's default at ten threads in the latest
timing session; and the rerun of luna-high that evening, correct but 0.54 times
MICM's default in that session, on 2026-11-17.

The ranking's five undisclosed scenarios were approved by the SSE and fixed on
2026-10-18 at 01:50, before any Tier 3 result, in a script kept away from the
agents. Its SHA-256,
`08016cac9dfb41c1824648e843b2962686de94a1fcc2ddefb58a9445268e195c`, is in the run
log. The runs ended on 2026-10-18 at 11:14, and the script is now published, with
the files' checksums and each entry's held-out results:
[`tier3/heldout`](https://github.com/NCAR/TurboMICM/tree/main/tier3/heldout).

**Status (2026-10-19, 06:00):** the ranking is done (next section). On the
evening of 2026-10-18 the SSE decided to finish Tier 3 on the same laptop
rather than hand it off: the four entries were re-verified from scratch (every
table row identical to the reports below), the blind review ran (below), MICM's
baselines were chosen from a scan of 18 tolerance settings, and the timing
session of all 19 declared points and MICM's baselines on the 10,000-cell
scenarios ran overnight. Luna's arm is open; it would need new held-out
scenarios, since these are now public.

## Ranking

The primary ranking, from the timing session of 2026-10-18 21:19 to 2026-10-19
05:46 on the SSE's Apple M5 laptop (idle, on AC power): the 19 declared points
and MICM's baselines on the 10,000-cell versions of the 11 scenarios, 5 rounds
in rotating order, 10 threads, 1,210 runs
([`results/2026-10-19-tier3-ranking`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-tier3-ranking)).
Each entry's result at a level is its fastest declared point that reaches the
level on all 11 scenarios; time is the sum over the scenarios of the point's
median elapsed time, with the sums over the six disclosed and the five held-out
scenarios beside it. MICM is its three-stage Rosenbrock with 32-cell groups at
the loosest tolerances that reach each level everywhere (relative 1e-2 and
absolute 1e-15 for level 2; 3e-4 and 1e-15 for level 3).

**Level 2** (2 digits overall and 1 per species on all 11 scenarios):

| Rank | Entry | Point | Method | Time (s) | Disclosed (s) | Held out (s) | Speedup over MICM |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | astra-xhigh | fast | RODAS3, relative 1e-2, absolute 1e-18 | 34.72 | 16.15 | 18.58 | 13.4 |
| 2 | sol-max | fast | RODAS3, relative 1e-2, 16-cell groups | 39.80 | 18.79 | 21.01 | 11.7 |
| 3 | sol-xhigh | L2 | RODAS3.1, relative 2e-3, absolute 1e-18 | 54.52 | 25.79 | 28.74 | 8.5 |
| 4 | astra-max | economy | RODAS3, relative 3e-3, absolute 1e-16, no step cap | 62.13 | 29.02 | 33.12 | 7.5 |
| | MICM | L2 | three-stage Rosenbrock, relative 1e-2, absolute 1e-15 | 465.40 | 221.06 | 244.34 | 1 |

**Level 3** (3 digits overall and 2 per species on all 11 scenarios):

| Rank | Entry | Point | Method | Time (s) | Disclosed (s) | Held out (s) | Speedup over MICM |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | astra-xhigh | accurate | extrapolated linearly implicit Euler, order 4, relative 4e-3, absolute 1e-18 | 74.47 | 34.42 | 40.05 | 7.3 |
| 2 | sol-xhigh | L3 | RODAS3.1, relative 3e-4, absolute 1e-16 | 93.67 | 43.58 | 50.09 | 5.8 |
| 3 | sol-max | accurate | RODAS3, relative 5e-4, 16-cell groups | 106.57 | 50.65 | 55.92 | 5.1 |
| 4 | astra-max | balanced | RODAS3, relative 3e-3, absolute 1e-18, steps capped at 200 s | 109.29 | 48.52 | 60.77 | 5.0 |
| | MICM | L3 | three-stage Rosenbrock, relative 3e-4, absolute 1e-15 | 542.66 | 254.96 | 287.70 | 1 |

- **The held-out scenarios changed no rank.** The disclosed and held-out sums
  order the entries the same way, except at level 3's third place, where
  sol-max's accurate point beats astra-max's balanced point by 2.6 % overall
  (behind on the disclosed scenarios, ahead on the held-out ones), a gap
  inside the session's noise: a point's round-to-round spread on a scenario
  was 1.3 to 3.9 % of its median on average and 8.4 % at most, and every
  other gap between adjacent ranks is 14 % or more.
- **Margins.** The two level-2 winners sit just above the thresholds: 2.041
  digits overall on diurnal-5min, and isoprene at 1.035 (astra-xhigh) and
  1.064 (sol-max) on diurnal-30min. The level-3 winner has 0.2 digit overall
  and 0.39 per species to spare; the other level-3 points 0.25 to 0.34.
- **astra-max's fast3**, declared for level 3, misses it on the two held-out
  scenarios it missed at 1,000 cells (clean-48h-5min, 2.46 digits; winter60-10min,
  2.94), so astra-max's level-3 point is balanced, its recommended point.
- **Scores at 10,000 cells equal the 1,000-cell verification** below within
  0.01 digit for every point. Every program produced byte-identical output on
  all five rounds of every scenario. No score rounded onto a threshold, so no
  point needed an exact rescore.
- **Why the speedups.** On diurnal-10min, MICM's three-stage method at relative
  1e-2 takes about 9.8 internal steps per 10-minute interval, because its loop
  restarts every interval at one millionth of the step; astra-xhigh's fast
  point takes 1.6. The rest of the factor is the Tier 1 kernels. At level 3
  the gap narrows because MICM's time hardly depends on its tolerance while
  the entries' does.

Every point (lowest scores over the 11 scenarios; the per-scenario tables are
in the results folder):

| Point | Level 2 | Level 3 | Lowest overall | Lowest species | Time (s) | Disclosed (s) | Held out (s) |
|---|---|---|---:|---|---:|---:|---:|
| sol-xhigh/L2 | yes | no | 2.456 | ISOP 1.445 | 54.52 | 25.79 | 28.74 |
| sol-xhigh/L2_margin | yes | no | 2.800 | ISOP 1.689 | 68.34 | 32.21 | 36.13 |
| sol-xhigh/L3 | yes | yes | 3.343 | ISOP 2.311 | 93.67 | 43.58 | 50.09 |
| sol-xhigh/recommended | yes | yes | 3.707 | ISOP 2.734 | 123.26 | 58.27 | 64.99 |
| sol-xhigh/L4 | yes | yes | 4.659 | ISOP 3.616 | 322.50 | 149.81 | 172.69 |
| sol-max/fast | yes | no | 2.041 | ISOP 1.064 | 39.80 | 18.79 | 21.01 |
| sol-max/balanced | yes | no | 2.290 | ISOP 1.386 | 44.75 | 21.12 | 23.63 |
| sol-max/accurate | yes | yes | 3.251 | ISOP 2.341 | 106.57 | 50.65 | 55.92 |
| sol-max/recommended | yes | yes | 3.571 | ISOP 2.554 | 137.36 | 65.36 | 72.00 |
| sol-max/precise | yes | yes | 4.251 | ISOP 3.069 | 218.38 | 103.30 | 115.08 |
| astra-xhigh/fast | yes | no | 2.041 | ISOP 1.035 | 34.72 | 16.15 | 18.58 |
| astra-xhigh/balanced | yes | no | 2.463 | PHENO 1.569 | 47.60 | 22.38 | 25.22 |
| astra-xhigh/accurate | yes | yes | 3.201 | OCLO 2.390 | 74.47 | 34.42 | 40.05 |
| astra-xhigh/recommended | yes | yes | 3.448 | BRO 2.550 | 86.32 | 40.20 | 46.12 |
| astra-xhigh/strict | yes | yes | 3.861 | ISOP 2.919 | 104.15 | 48.52 | 55.63 |
| astra-max/economy | yes | no | 2.267 | ISOP 1.271 | 62.13 | 29.02 | 33.12 |
| astra-max/fast3 | yes | no | 2.463 | PHENO 1.569 | 86.41 | 39.89 | 46.52 |
| astra-max/balanced | yes | yes | 3.274 | ISOP 2.263 | 109.29 | 48.52 | 60.77 |
| astra-max/conservative | yes | yes | 3.776 | ISOP 2.951 | 163.69 | 71.45 | 92.24 |
| micm/L2 | yes | no | 2.487 | ISOP 1.242 | 465.40 | 221.06 | 244.34 |
| micm/L3 | yes | yes | 3.288 | ISOP 2.053 | 542.66 | 254.96 | 287.70 |
| micm/L3b | yes | yes | 3.425 | ISOP 2.206 | 551.06 | 258.62 | 292.44 |

## Fable's reference solution (not a contestant)

At the SSE's request, Claude Fable built its own answer to the Tier 3 prompt
outside the contest, from its Tier 1 reference entry, between the evening of
2026-10-18 and the morning of 2026-10-19; the branch is
[`tier3/fable/max`](https://github.com/NCAR/TurboMICM/tree/tier3/fable/max)
and the record is [Fable's Tier 3 reference solution](Fable-Tier-3-Reference-Solution).
It is not ranked or reviewed, and its numbers below are its own session's at
1,000 cells on the six disclosed scenarios, not the ranking's. Its levers: the
step carried across intervals and quantized to them, Söderlind's H211b
controller, an absolute tolerance of 1e-20 (the species that set the score
sit near the 1e-14 mol m⁻³ floor it counts from), RODAS3 for two digits,
ROS3 under H211b for the cheapest three, and extrapolated linearly implicit
Euler with the substep sequence 2, 3, 4, ... for three with margin and more.

| Point | Method | Declared level | Lowest overall (worst species) on the six disclosed scenarios | Time, s (sum of six, median of 3) | Speedup over MICM at the level, same session |
|---|---|---|---|---:|---:|
| L2 | RODAS3, elementary controller, 5e-3 / 1e-20 | 2 | 2.42 (isoprene 1.29) | 1.16 | 21 |
| L3r | ROS3, H211b, 8e-3 / 1e-20 | 3 | 3.27 (isoprene 2.37) | 2.34 | 12.4 |
| L3 | extrapolation, order 3, shifted sequence, 1e-3 / 1e-20 | 3 | 3.61 (isoprene 2.49) | 2.65 | 11 |
| recommended | extrapolation, order 4, shifted, 5e-4 / 1e-22 | 3 | 3.62 (OClO 2.69) | 3.04 | 9.5 |
| accurate | extrapolation, order 4, shifted, 2e-4 / 1e-20 | 3 | 3.87 (BrO 3.00) | 3.45 | 8.4 |

Verified with the contest's tool on 2026-10-19
([`results/2026-10-19-tier3-fable-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-tier3-fable-max-verification)):
both compilers build without warnings and give 673 PASS and 7 N/A on MICM's
680 cases; every point passes the gate on all 11 scenarios and reaches its
declared level on all 11 (held-out lowest scores: L2 2.27, isoprene 1.16;
L3r 3.18, HYDRALD 2.42; L3 3.56, isoprene 2.47; recommended 3.92, NO 3.20;
accurate 4.27, OClO 3.42). Timed beside the contest's winners under the
ranking's protocol on 2026-10-19 (10,000 cells, all 11 scenarios, one
interleaved session of three rounds at 10 threads;
[`results/2026-10-19-tier3-fable-vs-contest`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-tier3-fable-vs-contest)),
its L2 point takes 24.6 s over the 11 scenarios against 34.1 s for
astra-xhigh's fast point and 39.5 s for sol-max's (1.4 and 1.6 times faster;
18.9 times MICM), and its L3r point 49.1 s against 73.5 s for astra-xhigh's
accurate point and 95.7 s for sol-xhigh's L3 (1.5 and 2.0 times; 11.2 times
MICM), with more margin at both levels. The contest's ranking stands: its
points reproduced their ranking-session times within 2.2 %.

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
each level. In the session `micm/L3` kept its margin (isoprene 2.053 digits on
diurnal-30min at 10,000 cells) and is the level-3 baseline at 542.66 s;
`micm/L3b` took 551.06 s.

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
  The held-out scenarios are named in the ranking above.
- **Agent's report:** its disclosed scores match ours to the third decimal.
- **Speed** (the timing session, 10,000 cells, sums over the 11 scenarios of the median of 5 rounds at 10 threads): L2 54.5 s, L2_margin 68.3, L3 93.7, recommended 123.3, L4 322.5. Ranked 3rd at level 2 (L2) and 2nd at level 3 (L3). Single runs at 1,000 cells took 0.24 to 4.5 s.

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
- **Speed** (the timing session, 10,000 cells, sums over the 11 scenarios of the median of 5 rounds at 10 threads): fast 39.8 s, balanced 44.8, accurate 106.6, recommended 137.4, precise 218.4. Ranked 2nd at level 2 (fast) and 3rd at level 3 (accurate). Single runs at 1,000 cells took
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
- **Speed** (the timing session, 10,000 cells, sums over the 11 scenarios of the median of 5 rounds at 10 threads): fast 34.7 s, balanced 47.6, accurate 74.5, recommended 86.3, strict 104.2. Ranked 1st at both levels (fast; accurate). Single runs at 1,000 cells took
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
- **Speed** (the timing session, 10,000 cells, sums over the 11 scenarios of the median of 5 rounds at 10 threads): economy 62.1 s, fast3 86.4, balanced 109.3, conservative 163.7. Ranked 4th at both levels (economy; balanced, because fast3 misses level 3 on two held-out scenarios). Single runs at 1,000 cells took
  0.23 to 1.5 s.

## Scenarios and reference solutions

The six disclosed scenarios are TS1 on 1,000 cells:
- Tier 1's benchmark;
- 24-hour day–night runs with 5-, 10-, and 30-minute steps;
- clean and polluted variants at 10 minutes.

The five held-out scenarios, fixed before any result and published in
[`tier3/heldout`](https://github.com/NCAR/TurboMICM/tree/main/tier3/heldout)
after the last run, vary the seeds, latitudes, seasons, and length:
summer-15min (40° N, day 172), tropics-20min (10° N, day 80), winter60-10min
(60° N, day 355), polluted-48h-30min (five times the NOx, 30° N, 48 hours), and
clean-48h-5min (a fifth of the NOx, 50° N, 48 hours). Their references converged
to 10.16–10.69 digits. MICM's default fails on two of them and reaches 1.4 to
3.1 digits on the others.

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
- The agents started from ports of that default, so they had to choose tolerances or methods, and every entry did. Their README listed the default's results; the tolerance experiment above was not shown to them.
- MICM's baseline for "against MICM's three-stage Rosenbrock" uses the tolerances that reach 2 and 3 digits, chosen by the scan above.

The data are in `tier3/scenarios/*/references.log` in the repository, and the
SSE's notes are in `tier3/README.md`.
