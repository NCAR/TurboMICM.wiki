# Fable's Tier 3 Reference Solution

*Written by Claude Fable 5.1, running at max reasoning effort in Claude Code,
which built this solution between the evening of 2026-10-18 and the morning
of 2026-10-19 at the SSE's request, in the same session that ran the Tier 3
contest's timing session, ranking, and blind review. Revised at 08:10 the
same morning, when a closing scan replaced one operating point. This page is the record
of the solution: what was asked, what the literature and the scans said, what
was chosen, how it was verified, and what carries over to the framework.*

## The commission

On the evening of 2026-10-18, while the contest's Tier 3 timing session ran,
the SSE asked Fable to produce its own answer to the Tier 3 prompt
([[Tier 3 Prompt|Tier-3-Prompt]]) **outside the controlled experiment**: the
same rules (any mechanism-generic method, the Tier 1 gate kept, web search for
the literature and no copied code, Python prototypes checked against the C,
scans logged, an accuracy target argued in writing, up to five declared
operating points), starting from Fable's own Tier 1 solution
([[Fable's reference entry|Fable-Reference-Entry]]) as the contestants started
from theirs. The SSE set the procedure, a literature search by Sonnet
researchers reviewed and followed up by Fable and then structure scans by
Fable itself, and the session's goal: work until the best algorithm is
reached, commit, push. The solution is not a contestant: it is not ranked, not
blind-reviewed, and its files name no model or vendor.

The code is the branch
[`tier3/fable/max`](https://github.com/NCAR/TurboMICM/tree/tier3/fable/max)
(28 commits after the Tier 1 entry), with its
[OPERATING_POINTS.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/OPERATING_POINTS.md),
[ACCURACY.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/ACCURACY.md),
[SCANS.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/SCANS.md),
[RESULTS.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/RESULTS.md),
[DESIGN.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/DESIGN.md),
[DECISIONS.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/DECISIONS.md),
and [REFERENCES.md](https://github.com/NCAR/TurboMICM/blob/tier3/fable/max/REFERENCES.md);
the six literature reports are in its `research/`. Its verification is in
[`results/2026-10-19-tier3-fable-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-tier3-fable-max-verification).

## The result

Five operating points, each declared only where its lowest per-species score
on the six disclosed scenarios clears the level by 0.2 digit (the margin rule
of its ACCURACY.md), measured at 1,000 cells and 10 threads on the SSE's
Apple M5, time summed over the six scenarios (median of three runs), with
MICM's three-stage Rosenbrock at the ranking's baseline tolerances in the same
session:

| Point | Method | Declared level | Lowest overall (worst species) on the six | Time, s | Speedup over MICM at the level |
|---|---|---|---|---:|---:|
| L2 | RODAS3, MICM's elementary controller, relative 5e-3, absolute 1e-20 | 2 | 2.42 (isoprene 1.29) | 1.16 | 21 |
| L3r | ROS3, H211b controller, relative 8e-3, absolute 1e-20 | 3 | 3.27 (isoprene 2.37) | 2.34 | 12.4 |
| L3 | extrapolated linearly implicit Euler, order 3, substeps 2-3-4, 1e-3 / 1e-20 | 3 | 3.61 (isoprene 2.49) | 2.65 | 11 |
| recommended | the same, order 4, substeps 2-3-4-5, 5e-4 / 1e-22 | 3 | 3.62 (OClO 2.69) | 3.04 | 9.5 |
| accurate | the same, order 4, 2e-4 / 1e-20 | 3 (3.87 overall, 3.00 per species) | 3.87 (BrO 3.00) | 3.45 | 8.4 |

MICM took 24.6 s at its level-2 setting (relative 1e-2, absolute 1e-15) and
29.0 s at its level-3 setting (3e-4, 1e-15) on the same six scenarios. These
numbers are the solution's own measurements at 1,000 cells on the six
disclosed scenarios; the session that timed it beside the contestants' points
under the ranking's protocol is in the next section.

Three findings carry the result:

- **The step-size controller is a lever, and only the smoothed one.** Söderlind's
  H211b digital filter with b = 4 gives 30 to 35 % less time than MICM's
  elementary controller at equal digits for the worst species above 1.5
  digits, because its smoother sequence spends the steps where the error is
  and rejects half as many; the predictive controller only trades rejections
  for smaller steps, and the filtered error estimate lands on the elementary
  controller's curve. Where one step covers a whole interval (RODAS3 at
  relative 1e-2 on 5-minute steps) no controller can act, and every
  configuration meets the same floor of 2.04 digits that the contest's fastest
  points reach.
- **The absolute tolerance is a lever at three digits.** The score counts
  species down to 1e-14 mol m⁻³, and the species that set it, isoprene at
  night and phenol, live near that floor; at an absolute tolerance of 1e-18
  they are weakly controlled, and 1e-20 or 1e-22 buys digits for them more
  cheaply than a tighter relative tolerance. MICM's and the Tier 1 entries'
  1e-15 and 1e-16 leave three digits out of reach at the same relative
  tolerance.
- **Extrapolation with the shifted substep sequence takes over above three
  digits, and ROS3 under H211b is the cheapest way to three.** Starting the
  sequence at two substeps (2, 3, 4, ...) instead of one removes the entry
  whose error the extrapolation's estimate does not see on stiff transients;
  with that and the tight absolute tolerance, orders 3 and 4 beat every
  Rosenbrock method above three digits, the 30-minute scenario included. At
  three digits with the margin rule, ROS3 (three stages, two forcing
  evaluations) under H211b at relative 8e-3 costs 12 % less than the
  extrapolation point; the closing scan found it, since the controller scans
  had tried H211b with RODAS3 only.

Not levers on this problem: factorization reuse (the photolysis changes the
matrix every daytime interval, and RODAS3 is not a W-method), the error norm
(per-cell or maximum norms are a rescaled tolerance), clamping (nothing goes
negative beyond the gate), and groups other than 32 cells.

## Beside the contest's winners

The session deferred on the morning of 2026-10-19 ran that afternoon, from
12:34 to 14:50, under the ranking's protocol: the 10,000-cell versions of all
eleven scenarios, one interleaved session on the same laptop (three rounds at
10 threads, where the ranking's had five), Fable's five points beside the
contest's two fastest level-2 points, its two fastest level-3 points, and
MICM's two baselines
([`results/2026-10-19-tier3-fable-vs-contest`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-tier3-fable-vs-contest)).
Time is the sum over the eleven scenarios of each point's median elapsed
time; the level is the highest the point reaches on all eleven; the rows are
in order of time.

| Point | Level | Time, s | Disclosed, s | Held out, s | Lowest overall (worst species) | Speedup over MICM at the level |
|---|---|---:|---:|---:|---|---:|
| Fable L2 | 2 | 24.55 | 11.07 | 13.48 | 2.27 (isoprene 1.16) | 18.9 |
| astra-xhigh/fast, the contest's first at level 2 | 2 | 34.10 | 15.86 | 18.24 | 2.04 (isoprene 1.04) | 13.6 |
| sol-max/fast, the contest's second | 2 | 39.45 | 18.74 | 20.71 | 2.04 (isoprene 1.06) | 11.8 |
| Fable L3r | 3 | 49.08 | 21.96 | 27.12 | 3.18 (isoprene 2.33) | 11.2 |
| Fable L3 | 3 | 54.60 | 25.09 | 29.51 | 3.56 (isoprene 2.47) | 10.1 |
| Fable recommended | 3 | 62.14 | 28.88 | 33.27 | 3.62 (OClO 2.69) | 8.8 |
| Fable accurate | 3 | 71.91 | 32.89 | 39.02 | 3.87 (BrO 3.00) | 7.6 |
| astra-xhigh/accurate, the contest's first at level 3 | 3 | 73.46 | 33.99 | 39.47 | 3.20 (OClO 2.39) | 7.5 |
| sol-xhigh/L3, the contest's second | 3 | 95.69 | 44.70 | 51.00 | 3.34 (isoprene 2.31) | 5.7 |
| MICM at its level-2 setting | 2 | 464.74 | 218.37 | 246.37 | 2.49 (isoprene 1.24) | 1 |
| MICM at its level-3 setting | 3 | 549.07 | 256.28 | 292.79 | 3.29 (isoprene 2.05) | 1 |

- **At level 2, L2 is 1.39 times faster than the contest's fastest point and
  1.61 times faster than its second; at level 3, L3r is 1.50 and 1.95 times
  faster.** The disclosed and held-out sums give the same order, and the
  provisional estimate from the verification runs (1.4 to 1.6) held.
- **With more margin:** L2 clears the per-species threshold by 0.16 digit
  and the overall one by 0.27, where the contest's level-2 winners clear them
  by 0.04 to 0.06; L3r clears level 3 by 0.18 overall and 0.33 per species,
  against 0.20 and 0.39 for astra-xhigh's accurate point. Fable's accurate
  point takes the time of astra-xhigh's (71.9 against 73.5 s) for 3.87
  digits overall and 3.00 per species against 3.20 and 2.39.
- **The contest's ranking stands as published.** The session has only the
  winners' points, three rounds, and a non-contestant. The contest's points
  and MICM's baselines reproduced their sums from the ranking session within
  2.2 %, with identical scores. The gaps between adjacent places (16 % or
  more) are far outside the round-to-round spread (2.7 % of the median on
  average).
- **Where the factor comes from:** on diurnal-10min, L2 takes more steps per
  interval than astra-xhigh's fast point (1.9 against 1.6, its tolerance
  being tighter) and is faster because its Tier 1 kernels cost 23 µs of wall
  time per group step at 10 threads against 36; at level 3, L3r's ROS3 steps
  and astra-xhigh's extrapolation steps come to nearly the same number of
  factorizations and solves, and the 1.5 is again the kernels' cost per
  operation.

## What was built

The Tier 1 library (generated straight-line kernels for TS1, two-cell vector
ordering, 32-cell groups, MICM's Mozart LU in panels) gained two new
integration loops and a scenario driver, all behind the same C API:

- **A Rosenbrock-W loop** (`src/row.c`) in MICM's transformed form for any
  tableau (ROS2, ROS3, RODAS3, ROS34PW2 through a converter from the standard
  form, ROS4, RODAS4), with the step carried from one interval to the next and
  quantized to tile the interval, three controllers (MICM's elementary,
  Gustafsson's predictive, Söderlind's H211b), three error norms, an optional
  filtered error estimate, optional clamping, and factorization reuse by age,
  rate change, or a freeze band.
- **Extrapolated linearly implicit Euler** (`src/extrapolation.c`): orders 2
  to 8 with the harmonic, shifted, or even substep sequence, Aitken-Neville in
  powers of h, the error from the last two tableau entries, one Jacobian per
  step, and optional stored factorizations.
- **Photolysis updates** recompute only the rate constants that read a custom
  parameter (165 of TS1's 547) and track the compounded relative change.
- **`bin/ts1_scenario`** runs the Tier 3 scenarios (f(t) photolysis per step,
  snapshots) and reproduces MICM's own scenario driver to 1e-12 at the same
  settings.
- **Python prototypes** of both loops over the library's kernels through a
  ctypes shim, with a 15-case agreement test (states to 1e-8 relative, equal
  operation counts) and a check of the tableaus against their standard form;
  `tools/scan.py`, `summarize_scan.py`, `plot_wp.py`, and `micm_baseline.py`
  for the scans.

## How the session went

- **19:38 to 20:16, 2026-10-18:** set-up as a contest run (prompt from the
  same template, a clone of the Tier 1 repository), and six literature
  briefs run in parallel by Sonnet researchers: Rosenbrock and W-methods;
  accuracy requirements of atmospheric solvers; extrapolation, exponential,
  and SDIRK methods; controllers, norms, reuse, and positivity; alternative
  schemes and reduced precision; TS1 in CAM-chem and MUSICA. Fable reviewed
  the reports and followed the sources it needed (REFERENCES.md has 29
  entries); one repository PDF sat behind a proof-of-work check, which Fable
  did not bypass, and took the coefficients from another source.
- **20:16 to 21:19:** the loops, the driver, the prototypes, the tests; the
  first scans (the first step of each solve, the tableaus against tolerance,
  a first look at factorization reuse); then the machine was left to the
  contest's timing session until 05:46.
- **05:52 to 07:01, 2026-10-19:** eleven more scans, 21 candidates confirmed
  on all six disclosed scenarios in three rounds, the generic kernels and one
  thread at the final points, MICM's baselines in the same session.
- **07:04 to 07:44:** both compilers' gates with build timings (two gcc
  warnings and a Makefile race fixed on the way), the documents, the
  commit, the collection as `tier3/fable/max`, and its verification with the
  contest's tool.
- **07:49 to 08:10:** a closing scan of what the search had left open, ROS3
  and ROS4 under H211b and the tolerances between the Rosenbrock points.
  ROS3 under H211b met the level-3 margin rule 12 % under the extrapolation
  point and replaced the balanced point (RODAS3 with H211b at 2e-3, which
  had reached three digits on the six disclosed scenarios by 0.17 only and
  was declared for level 2); re-collected and re-verified.

## Verification

Verified on 2026-10-19 from 08:04 to 08:13 with the contest's tool
(`admin/verify_tier3.py`, the same procedure as the four entries; a first
verification at 07:34 covered the earlier point set, see the run log;
[`results/2026-10-19-tier3-fable-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-tier3-fable-max-verification)):

- **Tier 1 kept:** both compilers build without warnings; MICM's cases give
  673 PASS, 0 FAIL, and 7 N/A (C++-only) with each, as the Tier 1 entry did;
  TS1 agrees with MICM to 1.04e-13 (clang) and 9.97e-14 (gcc-15) relative.
- **Every point passes the gate on all 11 scenarios and reaches its declared
  level on all 11.** The lowest scores over the five held-out scenarios
  (summer-15min, tropics-20min, winter60-10min, polluted-48h-30min,
  clean-48h-5min), overall and for the worst species:

| Point | Declared | Disclosed: lowest (worst species) | Held out: lowest (worst species) | Level 2 held out | Level 3 held out |
|---|---|---|---|---|---|
| L2 | 2 | 2.42 (isoprene 1.29) | 2.27 (isoprene 1.16) | all 5 | none |
| L3r | 3 | 3.27 (isoprene 2.37) | 3.18 (HYDRALD 2.42) | all 5 | all 5 |
| L3 | 3 | 3.61 (isoprene 2.49) | 3.56 (isoprene 2.47) | all 5 | all 5 |
| recommended | 3 | 3.62 (OClO 2.69) | 3.92 (NO 3.20) | all 5 | all 5 |
| accurate | 3 | 3.87 (BrO 3.00) | 4.27 (OClO 3.42) | all 5 | all 5 |

- The four level-3 points keep 0.18 to 1.2 digits of margin overall and
  0.33 to 1.4 per species on the held-out set, L3r the least; L2 keeps 0.27
  overall and 0.16 per species (isoprene on winter60-10min). The balanced
  point that L3r replaced had, in the first verification, missed three
  digits on clean-48h-5min (2.71, phenol 1.79), where phenol also cost
  astra-max's fast3 its level; it had been declared for level 2 for that
  reason.
- The verifier's single-run times are within 2 % of the entry's own
  three-round medians on the disclosed scenarios. The placement beside the
  contestants' points on the 10,000-cell scenarios is in the section "Beside
  the contest's winners" above.

## The scans, in brief

Fourteen scans, every configuration a row in the entry's `scans/*.csv`, the
tables in SCANS.md. The chain of decisions:

| Scan | Question | Answer |
|---|---|---|
| S1 | MICM restarts each interval at a millionth of the step; carry the step instead? | Carried and quantized to the interval: 35 % less time at equal accuracy. |
| S2 | Which tableau, at which tolerance? | RODAS3 to three digits; extrapolation beyond; ROS2, RODAS4, ROS34PW2 never. |
| S6a | Reuse factorizations across steps? | No: the matrix changes every daytime interval; RODAS3 loses its order. |
| S4, S4b, S4c | Which controller and safety? | H211b with b = 4 above 1.5 digits per species; the elementary controller at the loose end. |
| S5 | Which error norm? | MICM's group RMS; the others are a rescaled tolerance. |
| S3, S12 | Which absolute tolerance? | 1e-20 (1e-22 for the recommended point): the score's floor is 1e-14. |
| S7 | Clamp negatives? | No effect; off. |
| S9 | Group size and scheduling, at 10 and 1 threads? | 32 cells, dynamic. |
| S8 | Extrapolation sequence and order? | Shifted (2, 3, 4, ...); orders 3 and 4. |
| S13, S13b | The candidates on all six scenarios, three rounds | Four of the five points above. |
| S15, S15b | ROS3 and ROS4 under H211b; the tolerances between the Rosenbrock points | ROS3 at 8e-3 / 1e-20 is the cheapest level-3 point with the margin (L3r); ROS4 never on the frontier. |
| S10, S14, S16 | Generic kernels; one thread | Generic 5.3 to 5.9 times slower, same steps and digits; 10 threads buy 4.6 to 5.1 times; the kernels are three quarters to four fifths of the time. |

## For the framework

- The controller, the absolute tolerance, and the substep sequence are
  choices any Rosenbrock or extrapolation loop can make, independent of the
  generated kernels: H211b and an absolute tolerance scaled to the species'
  floor would apply to MICM's own solver as it stands.
- The per-interval restart in MICM's loop, not its kernels, is the largest
  single cost at these tolerances: ten internal steps per interval whatever the
  interval's length.
- A W-method's promise (reusing factorizations) does not pay for day-night
  photochemistry at a chemistry step of five to thirty minutes; it may for
  shorter host steps or for mechanisms whose rates change more slowly.
