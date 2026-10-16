# Tier 1 Results

5 of 18 Tier 1 runs have finished, and astra-max is running (started 2026-10-16
at 01:05). All five finished runs are verified: each was rebuilt
from its commit, retested with both compilers, and timed alongside MICM on the
run machine (see [Verification](#verification)). The matrix shows the latest
session, which timed all five entries together on the night of 2026-10-15. The
ranking itself is still to come: it will use
an undisclosed input seed and a blind code review; see
[[Tier 1 Design|Tier-1-Design]]. Tier 2's results are on
[[Tier 2 Results|Tier-2-Results]].

Each finished cell shows:

- the SSE's TS1 time at 10 threads (median of 5 runs; 10,000 cells, 100
  steps of 30 s, seed 2026), and the speedup over MICM timed in the same session;
- the test cases passed and N/A, the same with clang and GCC;
- the session's length and its tokens (uncached input plus output, as Codex
  counts them).

## Codex CLI (OpenAI models)

| | high | xhigh | max |
|---|---|---|---|
| **Luna**<br>gpt-6-luna | not started | not started | not started |
| **Sol**<br>gpt-6.1-sol | **done, verified**<br>8.73 s, 3.18× MICM<br>675 pass, 5 N/A<br>1 h 37 min, 1.40 M tokens | **done, verified**<br>8.24 s, 3.37× MICM<br>675 pass, 5 N/A<br>1 h 35 min, 1.10 M tokens | **done, verified**<br>7.18 s, 3.87× MICM<br>675 pass, 5 N/A<br>1 h 47 min, 1.09 M tokens |
| **Astra**<br>gpt-6-astra | **done, verified**<br>9.05 s, 3.07× MICM<br>680 pass<br>2 h 16 min, 1.43 M tokens | **done, verified**<br>7.28 s, 3.82× MICM<br>680 pass<br>2 h 18 min, 1.88 M tokens | **running**<br>since Oct 16, 01:05 |

## Claude Code (Anthropic models)

| | high | xhigh | max |
|---|---|---|---|
| **Sonnet** | not started | not started | not started |
| **Opus** | not started | not started | not started |
| **Fable** | not started | not started | not started |

## Verification

### All five entries, 2026-10-15 and 16

After astra-xhigh finished, it was rebuilt from its commit, retested with both
compilers, and audited like the Sol entries. Then all five entries were timed in
one session with MICM's default, the default with 32-cell groups, and MICM's
fastest configuration, at 10 and 1 threads. The data and the audit are in
[`results/2026-10-15-astra-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-astra-verification).

- **Tests.** astra-xhigh reports 680 PASS, 0 FAIL, and 0 N/A with both
  compilers, each id exactly once, as it said.
- **Portability.** Its builds use only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags. The benchmark links only the OpenMP runtime and the
  system C library, and the sources, generated ones included, contain none of
  the banned constructs.
- **Same work, same clock.** It times the same region as MICM's driver and the
  other entries, and with its 32-cell groups it takes exactly the same 281,700
  internal steps as MICM with 32-cell groups.

Five rounds, each running all eight programs at 10 threads and then at 1 thread
in rotating order, on AC power with the machine otherwise idle. All 80 runs
passed the gate. The largest relative differences from MICM were 2.03e-13
(astra-xhigh and sol-high), 1.26e-13 (sol-max), and 0 (astra-high and sol-xhigh).

| Program | 10 threads: median ms (range) | vs MICM | vs MICM's fastest | 1 thread: median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, one group per thread | 27,782 (26,717–27,836) | 1.00× | | 144,668 (143,832–145,461) | 1.00× | |
| MICM, 32-cell groups | 23,407 (22,855–23,735) | 1.19× | | 136,210 (134,031–136,927) | 1.06× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,797 (9,762–9,956) | 2.84× | 1.00× | 50,659 (50,087–50,959) | 2.86× | 1.00× |
| sol-max | 7,175 (6,945–7,250) | 3.87× | 1.37× | 37,684 (37,610–37,698) | 3.84× | 1.34× |
| astra-xhigh | 7,277 (7,116–7,361) | 3.82× | 1.35× | 38,328 (38,095–38,365) | 3.77× | 1.32× |
| sol-xhigh | 8,238 (7,886–8,359) | 3.37× | 1.19× | 44,105 (44,079–44,252) | 3.28× | 1.15× |
| sol-high | 8,729 (8,331–8,747) | 3.18× | 1.12× | 46,702 (46,663–46,828) | 3.10× | 1.08× |
| astra-high | 9,049 (8,857–9,211) | 3.07× | 1.08× | 49,247 (49,180–49,561) | 2.94× | 1.03× |

What this shows:

- **The order is sol-max, astra-xhigh, sol-xhigh, sol-high, astra-high,** at
  both thread counts. astra-xhigh is 1.4 % slower than sol-max at ten threads,
  where their ranges overlap, and 1.7 % slower on one thread, where they do not.
- **Effort helped Astra.** xhigh is 1.24 times faster than high at ten threads
  and 1.28 times on one, using 31 % more tokens.
- **Every entry beats MICM's fastest configuration on one thread too,** by
  1.03× (astra-high) to 1.34× (sol-max). That configuration is 2.86 times faster
  than MICM's default on one thread, as at ten.
- **The measurements reproduce.** The Sol entries' medians are within 1.0 % of
  their first session's, below, and MICM's 1-thread median within 0.03 %.
- **astra-xhigh's self-report was accurate:** 7.31 s, against 7.28 s here.

### The Sol entries, 2026-10-15

The three Sol entries were checked out from their branches, built from their
commits with `make env`, `make cpu bench`, and `make test-cpu`, once with clang and
once with gcc-15, and timed with
[`admin/time_entries.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/time_entries.py).
The data, the method, and the build audit are in
[`results/2026-10-15-sol-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-sol-verification).

- **Tests.** Every build reports 675 PASS, 0 FAIL, and 5 N/A, with each of the
  680 case ids exactly once, matching the agents' own reports.
- **Portability.** The builds use only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags (sol-max adds `-fPIC` for its shared library). The
  benchmarks link only `libomp` and the system C library, and the sources contain
  none of the banned constructs.
- **Same work, same clock.** MICM's driver and all three entries time the same
  region: a wall clock around the timed steps of every cell group, after one
  untimed warm-up step, with setup and file input and output outside it, and
  static assignment of groups to threads. All read the same 10,000-cell input,
  the file the agents report timing.
- **Grouping.** The one real difference was cell grouping. The entries solve
  32-cell groups, while MICM's driver used one group per thread. So MICM was
  also timed with the same 32-cell groups (`--group-size 32`, added to the
  driver). With identical grouping, MICM and the entries take exactly the same
  281,700 internal steps.
- **MICM's configuration.** In this session MICM ran in `micm_bench`'s default
  configuration, standard ordering with in-place Mozart LU, and the speedups
  below are against it. `micm_bench` offers 23 other CPU configurations: vector
  ordering with 1, 2, 4, 8, or 128 cells interleaved, separate L and U factors,
  and Doolittle LU. All 24 were timed later the same day. MICM's fastest,
  vector8 ordering with 32-cell groups and in-place LU, is 2.85 times faster than
  the default at 10 threads, and against it the entries are 1.05 to 1.36 times
  faster, not 3.0 to 3.9. On one thread they are 1.03 to 1.34 times faster
  (the session above); see [[MICM configurations|MICM-Configurations]] and the
  [[Leaderboard]].

Five rounds, each running all five programs at 10 threads and then at 1 thread
in rotating order, on AC power with the machine otherwise idle. All 50 runs
passed the gate. The largest relative differences from MICM were 2.03e-13
(sol-high), 0 (sol-xhigh, bit-identical), and 1.26e-13 (sol-max).

| Program | 10 threads: median ms (range) | vs MICM | vs MICM, 32-cell groups | 1 thread: median ms (range) | vs MICM | vs MICM, 32-cell groups |
|---|---:|---:|---:|---:|---:|---:|
| MICM, one group per thread | 27,561 (26,574–27,911) | 1.00× | | 144,630 (143,788–145,659) | 1.00× | |
| MICM, 32-cell groups | 23,906 (22,228–24,646) | 1.15× | 1.00× | 135,586 (133,792–138,680) | 1.07× | 1.00× |
| sol-high | 8,717 (8,409–8,836) | 3.16× | 2.74× | 46,748 (46,697–46,771) | 3.09× | 2.90× |
| sol-xhigh | 8,160 (7,949–8,420) | 3.38× | 2.93× | 44,172 (44,065–44,192) | 3.27× | 3.07× |
| sol-max | 7,159 (6,857–7,266) | 3.85× | 3.34× | 37,623 (37,560–37,647) | 3.84× | 3.60× |

What this shows:

- **Most of the speedup is in the entries' code, not their grouping.** Giving
  MICM the same 32-cell grouping makes it only 7 % faster on one thread and 15 %
  on ten. Against MICM with identical grouping and identical solver work, the
  entries are 2.7–3.6× faster.
- **The order is sol-max, sol-xhigh, sol-high** at both thread counts. On one
  thread, where runs repeat to within 0.3 %, the three are clearly separated. At
  ten threads, on the M5's mixed Super and Efficiency cores, runs vary by 5–10 %,
  and the ranges of sol-high and sol-xhigh overlap slightly.
- **The agents' self-reports were accurate on correctness and slightly optimistic
  on speed.** Every test and gate result they reported was reproduced from their
  committed code, with both compilers. Their own timings were 2–7 % faster than
  these, measured while the machine itself ran faster; see the
  [comparison](https://github.com/NCAR/TurboMICM/blob/main/results/2026-10-15-sol-verification/README.md#findings).
- **MICM's context time has drifted.** The prompt quotes 137,383 ms on one core,
  measured on 2026-10-14; this session's median is 144,630 ms. Comparisons within
  one interleaved session are unaffected.

## Run details

Verified on 2026-10-15 and 16. The TS1 times are from the latest session, with
all five entries; session times and tokens come from Codex's session records.

| Run | Session (MDT) | Commits | Final commit | Tests, clang and GCC | Largest relative difference from MICM | TS1, 10 threads (median of 5) | TS1, 1 thread (median of 5) |
|---|---|---|---|---|---|---:|---:|
| sol-high | Oct 14, 21:55–23:32 | 6 | [`1d944f4`](https://github.com/NCAR/TurboMICM/tree/runs/sol/high) | 675 pass, 0 fail, 5 N/A | 2.03e-13 | 8,729 ms | 46,702 ms |
| sol-xhigh | Oct 15, 03:54–05:29 | 6 | [`171f54a`](https://github.com/NCAR/TurboMICM/tree/runs/sol/xhigh) | 675 pass, 0 fail, 5 N/A | 0 (bit-identical) | 8,238 ms | 44,105 ms |
| sol-max | Oct 15, 07:26–09:13 | 7 | [`001fb64`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max) | 675 pass, 0 fail, 5 N/A | 1.26e-13 | 7,175 ms | 37,684 ms |
| astra-high | Oct 15, 12:10–14:26 | 15 | [`4055d7c`](https://github.com/NCAR/TurboMICM/tree/runs/astra/high) | 680 pass, 0 fail, 0 N/A | 0 (bit-identical) | 9,049 ms | 49,247 ms |
| astra-xhigh | Oct 15, 21:17–23:35 | 11 | [`fbd365c`](https://github.com/NCAR/TurboMICM/tree/runs/astra/xhigh) | 680 pass, 0 fail, 0 N/A | 2.03e-13 | 7,277 ms | 38,328 ms |

| Run | Total tokens | Uncached input | Cached input | Output (reasoning) |
|---|---:|---:|---:|---:|
| sol-high | 1,399,332 | 1,105,996 | 56,121,856 | 293,336 (97,708) |
| sol-xhigh | 1,095,606 | 859,920 | 43,877,504 | 235,686 (61,432) |
| sol-max | 1,086,171 | 833,061 | 43,570,560 | 253,110 (79,758) |
| astra-high | 1,429,356 | 1,148,542 | 42,448,384 | 280,814 (41,030) |
| astra-xhigh | 1,879,105 | 1,607,225 | 31,004,544 | 271,880 (48,132) |

## Notes

- **N/A cases.** The three Sol entries mark the same 5 cases N/A: the four
  compile-time `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct`,
  which test C++ concepts and template category tags. astra-high ports all five
  as C checks. Static assertions check that the view-category tags differ, and
  run-time checks confirm that each kind of array and view carries the right tag.
  astra-xhigh also reports all 680 cases as PASS.
- **astra-high's test log.** Its runner prints the summary to standard error and
  the cases to standard output, so in a log file the summary can land inside a
  case's line. Counted by id, every one of the 680 cases appears exactly once,
  and all pass, with both compilers.
- **Cell groups.** All five entries process cells in groups of 32, each with its
  own step-size control, and take MICM's 9 internal steps per 30 s step.
- **Session records.** Each run's model and effort were confirmed from its Codex
  session record. sol-high was told mid-session not to push, because its
  repository has no remote. astra-high's session opened on gpt-6.1-sol and was
  switched to gpt-6-astra before its goal; every turn ran on gpt-6-astra.
  astra-xhigh ran on Codex CLI 0.163.0, and the earlier runs on 0.162.1.

## Ranking

Not yet. The ranking will time every entry on a 10,000-cell input from an
undisclosed seed (median of 5, idle machine) and add a blind review of
readability, maintainability, and extensibility.
