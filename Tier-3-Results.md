# Tier 3 Results

Tier 3 began on 2026-10-18; its design is on [[Tier 3 Design|Tier-3-Design]]. Each
run starts from the same model and effort's Tier 1 solution. The runs go one at a
time, in the order of their Tier 1 runs: sol-xhigh, sol-max, astra-xhigh,
astra-max. Each cell will show the entry's fastest operating point at 2 and at 3
digits of accuracy, measured by the SSE on held-out scenarios.

| | xhigh | max |
|---|---|---|
| **Sol**<br>gpt-6.1-sol | finished 2026-10-18 03:34; being verified | queued |
| **Astra**<br>gpt-6-astra | queued | queued |

Luna has no Tier 3 run yet. Its arm waits on its Tier 1 runs: luna-high was
stopped early on 2026-10-16 and has not been rerun.

The ranking's five undisclosed scenarios were approved by the SSE and fixed on
2026-10-18 at 01:50, before any Tier 3 result, in a script kept away from the
agents. Its SHA-256,
`08016cac9dfb41c1824648e843b2962686de94a1fcc2ddefb58a9445268e195c`, is in the run
log, and the script will be published once the runs end.

## Runs

Times are local (MDT). The run log,
[`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md), has
each session's details.

| Run | Starts from (Tier 1 commit) | Launched | Ended | Commits | Tokens | Status |
|---|---|---|---|---|---|---|
| sol-xhigh | `171f54a` | 2026-10-18 01:45 | 03:34 (1 h 49 min) | 14 | 661,749 | finished; being verified |
| sol-max | `001fb64` | | | | | queued |
| astra-xhigh | `fbd365c` | | | | | queued |
| astra-max | `0dc7f67` | | | | | queued |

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
