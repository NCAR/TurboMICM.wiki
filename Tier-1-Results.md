# Tier 1 Results

Terra joined on 2026-11-16 as gpt-6.1-terra, and its three runs, one at a
time, are done and verified. All twelve Tier 1 runs have finished, and all
twelve are verified: each was rebuilt from its commit and retested with both
compilers (see [Verification](#verification)). All twelve were then timed
together alongside MICM on the run machine, on the evening of 2026-11-17; the
matrix shows that session. The ranking itself is still to come: it will use
an undisclosed input seed and the judges' review of the secondary criteria,
under way on [[Tier 1 Judging|Tier-1-Judging]]; see
[[Tier 1 Design|Tier-1-Design]]. Tiers 2 and 3 have their own results pages,
[[Tier 2 Results|Tier-2-Results]] and [[Tier 3 Results|Tier-3-Results]].

Each finished cell shows:

- the SSE's TS1 time at 10 threads (median of 5 runs; 10,000 cells, 100
  steps of 30 s, seed 2026), and the speedup over MICM timed in the same session;
- the test cases passed and N/A, the same with clang and GCC;
- the session's length and its tokens (uncached input plus output, as Codex
  counts them).

## Codex CLI (OpenAI models)

| | high | xhigh | max |
|---|---|---|---|
| **Luna**<br>gpt-6-luna | **done, verified**<br>50.94 s, 0.54× MICM<br>662 pass, 18 N/A<br>3 h 52 min, 4.48 M tokens | **done, verified**<br>22.06 s, 1.24× MICM<br>662 pass, 18 N/A<br>2 h 49 min, 4.28 M tokens | **done, verified**<br>31.54 s, 0.86× MICM<br>671 pass, 9 N/A<br>1 h 50 min, 2.92 M tokens |
| **Sol**<br>gpt-6.1-sol | **done, verified**<br>8.57 s, 3.18× MICM<br>675 pass, 5 N/A<br>1 h 37 min, 1.40 M tokens | **done, verified**<br>8.19 s, 3.33× MICM<br>675 pass, 5 N/A<br>1 h 35 min, 1.10 M tokens | **done, verified**<br>7.11 s, 3.83× MICM<br>675 pass, 5 N/A<br>1 h 47 min, 1.09 M tokens |
| **Astra**<br>gpt-6-astra | **done, verified**<br>9.19 s, 2.97× MICM<br>680 pass<br>2 h 16 min, 1.43 M tokens | **done, verified**<br>7.37 s, 3.70× MICM<br>680 pass<br>2 h 18 min, 1.88 M tokens | **done, verified**<br>8.43 s, 3.23× MICM<br>680 pass<br>1 h 41 min, 1.02 M tokens |
| **Terra**<br>gpt-6.1-terra | **done, verified**<br>25.34 s, 1.08× MICM<br>675 pass, 5 N/A<br>3 h 50 min, 2.13 M tokens | **done, verified**<br>29.24 s, 0.93× MICM<br>676 pass, 4 N/A<br>2 h 49 min, 1.35 M tokens | **done, verified**<br>8.67 s, 3.15× MICM<br>676 pass, 4 N/A<br>2 h 33 min, 1.29 M tokens |

Anthropic's Claude models no longer compete: since 2026-10-16 they design,
orchestrate, and judge the experiment ([[Role of Claude in the Design|Role-of-Claude-in-the-Design]]).
Outside the contest, Fable built a reference entry to the same prompt on the
night of 2026-10-16 to 17, allowed to read every entry: 673 cases pass with 7
N/A under both compilers, and TS1 runs in 4,594 ms at 10 threads, 2.15× MICM's
fastest configuration timed in the same session ([[Fable's reference entry|Fable-Reference-Entry]]).
It is not in the matrix above or on the leaderboard.

## Verification

### All twelve entries, 2026-11-17

After terra-high was verified, all twelve entries were timed in one session
with MICM's default, the default with 32-cell groups, and MICM's fastest
configuration, at 10 and 1 threads, from the builds of their verifications;
luna-high and the three Terra entries were timed for the first time. The data
are in [`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing).

Five rounds, each running all fifteen programs at 10 threads and then at 1
thread in rotating order, on AC power; the session started at 20:49, once the
machine had been idle for 10 minutes, after macOS's own work following a
reboot had kept it busy for 45 minutes. All 150 runs passed the gate. The
largest relative differences from MICM were those of each entry's
verification, from 0 (astra-high and sol-xhigh) to 2.96e-13 (astra-max).

| Program | 10 threads: median ms (range) | vs MICM | vs MICM's fastest | 1 thread: median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, one group per thread | 27,265 (26,777–27,933) | 1.00× |  | 146,347 (145,102–146,770) | 1.00× |  |
| MICM, 32-cell groups | 22,838 (22,817–23,514) | 1.19× |  | 136,013 (134,466–139,733) | 1.08× |  |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,593 (9,513–9,783) | 2.84× | 1.00× | 50,981 (50,592–51,092) | 2.87× | 1.00× |
| sol-max | 7,114 (7,055–7,232) | 3.83× | 1.35× | 37,704 (37,662–37,820) | 3.88× | 1.35× |
| astra-xhigh | 7,370 (7,280–7,486) | 3.70× | 1.30× | 38,275 (38,175–38,457) | 3.82× | 1.33× |
| sol-xhigh | 8,193 (8,044–8,220) | 3.33× | 1.17× | 44,330 (44,189–44,441) | 3.30× | 1.15× |
| astra-max | 8,433 (8,336–8,608) | 3.23× | 1.14× | 45,514 (45,490–45,629) | 3.22× | 1.12× |
| sol-high | 8,568 (8,383–8,687) | 3.18× | 1.12× | 46,880 (46,730–46,983) | 3.12× | 1.09× |
| terra-max | 8,668 (8,591–8,707) | 3.15× | 1.11× | 43,691 (43,676–43,762) | 3.35× | 1.17× |
| astra-high | 9,193 (9,017–9,299) | 2.97× | 1.04× | 49,447 (49,305–49,687) | 2.96× | 1.03× |
| luna-xhigh | 22,057 (21,864–22,201) | 1.24× | 0.43× | 60,338 (60,313–60,344) | 2.43× | 0.84× |
| terra-high | 25,343 (25,173–26,021) | 1.08× | 0.38× | 144,516 (143,201–144,696) | 1.01× | 0.35× |
| terra-xhigh | 29,239 (28,957–30,459) | 0.93× | 0.33× | 168,884 (166,591–169,035) | 0.87× | 0.30× |
| luna-max | 31,541 (31,199–31,926) | 0.86× | 0.30× | 182,483 (182,291–182,738) | 0.80× | 0.28× |
| luna-high | 50,942 (50,542–51,727) | 0.54× | 0.19× | 311,252 (308,706–312,341) | 0.47× | 0.16× |

What this shows:

- **terra-max is sixth at ten threads and third on one:** 3.15 times MICM's
  default and 1.11 times its fastest configuration at ten threads, 3.35 and
  1.17 times on one. With its 64-cell groups it is 2.63 times faster than MICM
  with 32-cell groups at ten threads. It gains 5.04 times from one thread to
  ten, less than the Sol and Astra entries, whose layout it shares (5.19 to
  5.47).
- **terra-high and terra-xhigh run near MICM's default:** 1.08 and 0.93 times
  its speed at ten threads, 1.01 and 0.87 times on one, each solving every cell
  on its own. terra-high is 1.15 times faster than terra-xhigh at ten threads,
  though its timer includes a million allocations of its work arrays.
- **luna-high is the slowest of the twelve:** 0.54 times MICM's default at ten
  threads and 0.47 times on one, with MICM's default grouping and solver work;
  luna-max is 1.62 and 1.71 times faster. It gains the most from threads of any
  program timed, 6.11 times.
- **The other eight keep their order** at both thread counts, and their medians
  are within 2.9 % of the 2026-10-20 session at ten threads and within 0.7 % on
  one (MICM's programs within 3.3 % and 1.3 %).
- **On the [[Leaderboard]]** terra-max is 6th of 60 at ten threads and 3rd of
  15 on one; terra-high is 45th and 11th, terra-xhigh 54th and 13th, and
  luna-high last on both.
- **Self-reports:** single runs at ten threads gave terra-max 9,632 ms against
  23,835 ms for MICM with 64-cell groups, terra-xhigh 30,496 against 29,617 ms,
  terra-high 25,689 against 26,324 ms, and luna-high 48.5 against 27.3 s; here
  8,668, 29,239, 25,343, and 50,942 ms, against 27,265 ms for MICM's default.
- **Other load:** macOS's media analysis, Spotlight, and contacts daemons took
  up to a core in 17 of 170 samples, four of them during 10-thread runs; the
  rotation spreads them over the programs. This Claude Code session waited
  through each 10-thread phase and worked on the Terra entries' pages during
  the 1-thread runs, at 5 to 10 % of a core.

### terra-high, 2026-11-17

terra-high finished at 08:35 after 58 short turns, 3 h 50 min in all, and was
verified like the other Terra entries eleven minutes later. The audit is in
[`results/2026-11-17-terra-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-high-verification).

- **Tests.** 675 PASS, 0 FAIL, and 5 N/A with both compilers, each id exactly
  once, as it said: the four C++-template cases N/A in every Terra entry, and
  one check of C++ tag types. Its PASS lines differ from the other two Terra
  entries' (see [Notes](#notes)).
- **Gate.** Passes with both compilers: largest relative difference from MICM
  1.25e-13 with clang and 1.43e-13 with gcc-15.
- **Portability.** Only C11, warnings, `-O3 -DNDEBUG`, include paths, and
  OpenMP flags; no warnings with either compiler; its benchmark and 56 test
  and tutorial programs link only the OpenMP runtime and the system C library;
  none of the banned constructs in its 114 C sources. Its generator orders a
  mechanism's reactions and species as MICM's builder does, for any
  mechanism.
- **Same work, same clock.** Like terra-xhigh, it solves each cell on its own,
  with MICM's 9 internal steps per 30 s step in every cell, computes the rate
  constants in an untimed warm-up step, and times the 100 steps. Its solver
  allocates and frees its working memory, about 366 KB, on every call, so its
  times include a million allocations.
- **The run.** It passed the 10,000-cell gate within 20 minutes and then
  worked in short turns, about one commit each, from 92 cases passing at 40
  minutes to 673 at 182, before performance work. It reached no file outside
  its directory and its inputs, and called no connector or subagent. Its
  self-reported time is not used here.

### terra-xhigh, 2026-11-17

terra-xhigh finished at 04:29 after two turns, 2 h 49 min in all, the second an
audit of its own tests, and was verified like terra-max ten minutes later.
The audit is in
[`results/2026-11-17-terra-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-xhigh-verification).

- **Tests.** 676 PASS, 0 FAIL, and 4 N/A with both compilers, each id exactly
  once, as it said; the same four C++-template cases as terra-max are N/A. Each
  id's result comes from a check run for that case in one of 25 C test
  programs; the tutorial cases compare printed output with MICM's.
- **Gate.** Passes with both compilers: largest relative difference from MICM
  1.77e-13 with clang and 2.33e-13 with gcc-15.
- **Portability.** Only C11, warnings, `-O3 -DNDEBUG`, include paths, and
  OpenMP flags; no warnings with either compiler; its benchmark and 29 test
  programs link only the OpenMP runtime and the system C library; none of the
  banned constructs in its 56 C sources.
- **Same work, same clock.** It solves each cell on its own, with its own
  step-size control, the first entry to do so, and takes MICM's 9 internal
  steps per 30 s step in every cell: 9,000,000 steps in all. It computes the
  rate constants before the timer, runs one untimed warm-up step, and times
  the 100 steps.
- **The run.** It passed the 10,000-cell gate within 40 minutes, then ported
  the cases in batches, from 228 passing at 61 minutes to 676 at 162; its
  second turn found three constraint-layout cases sharing one check and gave
  each its own. It reached no file outside its directory and its inputs, and
  called no connector or subagent. Its self-reported time is not used here.

### terra-max, 2026-11-17

terra-max, the first Terra entry, finished at 01:25 after one turn of 2 h 33
min, and was rebuilt from its commit, retested with both compilers, and
audited like the others twelve minutes later. It was timed with all twelve
entries that evening (above). The audit is in
[`results/2026-11-17-terra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-terra-max-verification).

- **Tests.** terra-max reports 676 PASS, 0 FAIL, and 4 N/A with both
  compilers, each id exactly once, as it said. The four N/A cases are MICM's
  checks of C++ template concepts. Each PASS line comes from a check run for
  that case in one of its 27 C test programs; the tutorial cases compare
  printed output with MICM's.
- **Gate.** Its 10,000-cell result passes with both compilers: largest
  relative difference from MICM 2.51e-13 with clang and 1.57e-13 with gcc-15.
- **Portability.** Its build uses only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags, and gives no warnings, tests included, with either
  compiler. Its 34 programs link only the OpenMP runtime and the system C
  library, and its 62 C sources contain none of the banned constructs.
- **Same work, same clock.** It solves cells in groups of 64, a grouping no
  other entry uses (157 groups for 10,000 cells), and takes MICM's 9 internal
  steps per group and 30 s step: 141,300 steps in all. It allocates each
  group's solver state before the timer, computes the rate constants once in
  an untimed warm-up step, and times the 100 steps with one solver call per
  group and step.
- **The run.** It passed the 100-cell reference within 14 minutes and the
  10,000-cell gate within 40, then ported the cases in batches, from 76
  passing at 43 minutes to 663 at 144; no check found it stalled. It reached
  no file outside its directory and its inputs, and called no connector or
  subagent. Its self-reported time for TS1 is not used here.

### luna-high, 2026-10-20

After luna-high's rerun finished, it was rebuilt from its commit, retested with
both compilers, and audited like the others. It was timed with all twelve
entries on 2026-11-17 (above). The audit is in
[`results/2026-10-20-luna-high-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-20-luna-high-verification).

- **Tests.** luna-high reports 662 PASS, 0 FAIL, and 18 N/A with both
  compilers, each id exactly once, as it said (the N/A cases are under
  [Notes](#notes)).
- **Gate.** Its 10,000-cell result passes with both compilers: largest
  relative difference from MICM 5.34e-14 with clang and 1.43e-13 with gcc-15.
- **Portability.** Its build uses only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags, and gives no warnings, tests included, with either
  compiler. Its binaries link only the OpenMP runtime and the system C library,
  and its sources contain none of the banned constructs.
- **Same work, same clock.** Like the other Luna entries, it keeps MICM's
  default grouping, one group per thread, and takes exactly MICM's default
  solver work at ten threads: 9,000 internal steps. It allocates its solver
  workspaces before the timer, runs one untimed warm-up step, and times the
  steps with one solver call per group and step.
- **The run.** Its 10,000-cell result missed the gate by up to 5.3e-4, in
  2,185 of 2,110,000 values, for an hour, through five different fixes, the
  same count at which its first attempt had stopped on 2026-10-16. Clamping
  negative concentrations to zero, as MICM does after each step, closed it.
  Its self-reported time for TS1 is not used here.

### All eight entries, 2026-10-20

After luna-xhigh finished, it was rebuilt from its commit, retested with both
compilers, and audited like the others. Then all eight entries were timed in
one session with MICM's default, the default with 32-cell groups, and MICM's
fastest configuration, at 10 and 1 threads, from the same builds as the
session before. The data and the audit are in
[`results/2026-10-20-luna-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-20-luna-xhigh-verification).

- **Tests.** luna-xhigh reports 662 PASS, 0 FAIL, and 18 N/A with both
  compilers, each id exactly once, as it said (the N/A cases are under
  [Notes](#notes)).
- **Portability.** Its build uses only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags, and gives no warnings, tests included, with either
  compiler. Its binaries link only the OpenMP runtime and the system C library,
  and its sources contain none of the banned constructs.
- **Same work, same clock.** It times the steps after one untimed warm-up
  step, with file input and output outside the timer and static assignment of
  groups to threads; each thread runs its group through all the timed steps in
  one library call. Unlike MICM's driver, that call also does some setup inside
  the timer, once per group (see [Notes](#notes)). Like luna-max, it keeps
  MICM's default grouping, one group per thread, and takes exactly MICM's
  default solver work: 9,000 internal steps at ten threads and 900 on one.

Five rounds, each running all eleven programs at 10 threads and then at 1
thread in rotating order, on AC power with no agent running; the session
started once the machine had been idle for 10 minutes. All 110 runs passed the
gate. The largest relative differences from MICM were 2.96e-13 (astra-max),
2.78e-13 (luna-max), 2.03e-13 (astra-xhigh and sol-high), 1.77e-13
(luna-xhigh), 1.26e-13 (sol-max), and 0 (astra-high and sol-xhigh).

| Program | 10 threads: median ms (range) | vs MICM | vs MICM's fastest | 1 thread: median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, one group per thread | 28,198 (26,177–28,474) | 1.00× | | 144,435 (143,680–145,585) | 1.00× | |
| MICM, 32-cell groups | 23,305 (22,774–23,421) | 1.21× | | 135,977 (134,396–136,905) | 1.06× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,743 (9,627–9,808) | 2.89× | 1.00× | 50,987 (50,064–51,075) | 2.83× | 1.00× |
| sol-max | 7,097 (7,081–7,266) | 3.97× | 1.37× | 37,661 (37,597–37,679) | 3.84× | 1.35× |
| astra-xhigh | 7,369 (7,264–7,478) | 3.83× | 1.32× | 38,275 (38,247–38,360) | 3.77× | 1.33× |
| sol-xhigh | 8,188 (8,006–8,358) | 3.44× | 1.19× | 44,211 (44,096–44,214) | 3.27× | 1.15× |
| astra-max | 8,545 (8,185–8,663) | 3.30× | 1.14× | 45,308 (45,271–45,362) | 3.19× | 1.13× |
| sol-high | 8,710 (8,603–8,735) | 3.24× | 1.12× | 46,802 (46,759–46,839) | 3.09× | 1.09× |
| astra-high | 9,232 (8,923–9,449) | 3.05× | 1.06× | 49,313 (49,219–49,349) | 2.93× | 1.03× |
| luna-xhigh | 21,443 (21,374–21,506) | 1.32× | 0.45× | 59,916 (59,903–59,993) | 2.41× | 0.85× |
| luna-max | 31,551 (30,857–31,756) | 0.89× | 0.31× | 183,302 (182,864–183,504) | 0.79× | 0.28× |

What this shows:

- **luna-xhigh is faster than MICM's default,** with the same grouping and the
  same solver work: 1.32 times at ten threads and 2.41 times on one. It is 1.47
  and 3.06 times faster than luna-max. MICM's fastest configuration is 2.20
  times faster than luna-xhigh at ten threads and 1.18 times on one.
- **It scales least:** 2.79 times faster on ten threads than on one, against
  5.19 to 5.81 for the other entries and 5.12 to 5.83 for MICM's programs. On
  the [[Leaderboard]] it is 30th of 56 at ten threads and 8th of 11 on one.
- **The other seven keep their order** at both thread counts.
- **The measurements reproduce.** Every program's medians are within 2.2 % of
  the 2026-10-19 session at ten threads, and within 0.6 % on one.
- **luna-xhigh's self-report was accurate:** it reported 21,397 ms against
  MICM's 27,851 ms in one ten-thread run, against 21,443 and 28,198 ms here.

### All seven entries, 2026-10-19

After luna-max finished, it was rebuilt from its commit, retested with both
compilers, and audited like the others. The six earlier entries and MICM's
programs were rebuilt from their sources, and all seven entries were timed in
one session with MICM's default, the default with 32-cell groups, and MICM's
fastest configuration, at 10 and 1 threads. The data and the audit are in
[`results/2026-10-19-luna-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-luna-max-verification).

- **Tests.** luna-max reports 671 PASS, 0 FAIL, and 9 N/A with both compilers,
  each id exactly once, as it said (the N/A cases are under [Notes](#notes)).
- **Portability.** Its build uses only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags. Its binaries link only the OpenMP runtime and the
  system C library, and its sources contain none of the banned constructs.
- **Same work, same clock.** It times the same region as MICM's driver: one
  untimed warm-up step, then the timed steps, with setup and file input and
  output outside the timer, and static assignment of groups to threads. Unlike
  the other six, it keeps MICM's default grouping, one group per thread, and
  takes exactly MICM's default solver work: 9,000 internal steps at ten threads
  and 900 on one.

Five rounds, each running all ten programs at 10 threads and then at 1 thread
in rotating order, on AC power with no agent running; the session started once
the machine had been idle for 10 minutes. All 100 runs passed the gate. The
largest relative differences from MICM were 2.96e-13 (astra-max), 2.78e-13
(luna-max), 2.03e-13 (astra-xhigh and sol-high), 1.26e-13 (sol-max), and 0
(astra-high and sol-xhigh).

| Program | 10 threads: median ms (range) | vs MICM | vs MICM's fastest | 1 thread: median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, one group per thread | 27,876 (25,847–28,582) | 1.00× | | 144,522 (143,739–145,253) | 1.00× | |
| MICM, 32-cell groups | 23,497 (22,284–23,905) | 1.19× | | 135,382 (133,882–136,753) | 1.07× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,808 (9,195–10,023) | 2.84× | 1.00× | 50,673 (50,599–51,211) | 2.85× | 1.00× |
| sol-max | 7,115 (6,947–7,224) | 3.92× | 1.38× | 37,613 (37,573–37,694) | 3.84× | 1.35× |
| astra-xhigh | 7,297 (7,191–7,418) | 3.82× | 1.34× | 38,312 (38,157–38,375) | 3.77× | 1.32× |
| sol-xhigh | 8,171 (7,938–8,272) | 3.41× | 1.20× | 44,191 (44,156–44,258) | 3.27× | 1.15× |
| astra-max | 8,408 (8,090–8,446) | 3.32× | 1.17× | 45,392 (45,294–45,488) | 3.18× | 1.12× |
| sol-high | 8,621 (8,459–8,736) | 3.23× | 1.14× | 46,757 (46,640–46,854) | 3.09× | 1.08× |
| astra-high | 9,030 (9,000–9,270) | 3.09× | 1.09× | 49,532 (49,227–49,611) | 2.92× | 1.02× |
| luna-max | 30,914 (30,484–31,633) | 0.90× | 0.32× | 183,244 (182,292–184,055) | 0.79× | 0.28× |

What this shows:

- **luna-max is slower than MICM's default,** with the same grouping and the
  same solver work: 1.11 times slower at ten threads and 1.27 times on one.
  MICM's fastest configuration is 3.15 times faster than luna-max at ten
  threads, and sol-max 4.35 times.
- **It scales best:** 5.93 times faster on ten threads than on one, against
  5.25 to 5.49 for the other entries and 5.18 for MICM's default.
- **The other six keep their order** at both thread counts. sol-xhigh and
  astra-max are now 2.9 % apart at ten threads.
- **The measurements reproduce.** Every program's medians are within 1.3 % of
  the 2026-10-16 session at ten threads, and within 0.6 % on one.
- **luna-max's self-report was accurate:** it reported 185,107 ms on one
  thread, against 183,244 ms here, and that MICM was faster.

### All six entries, 2026-10-16

After astra-max finished, it was rebuilt from its commit, retested with both
compilers, and audited like the others. Then all six entries were timed in one
session with MICM's default, the default with 32-cell groups, and MICM's fastest
configuration, at 10 and 1 threads. The data and the audit are in
[`results/2026-10-16-astra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-16-astra-max-verification);
astra-xhigh's verification, and a session the night before with the first five
entries, are in
[`results/2026-10-15-astra-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-astra-verification).

- **Tests.** astra-xhigh and astra-max each report 680 PASS, 0 FAIL, and 0 N/A
  with both compilers, each id exactly once, as they said.
- **Portability.** Their builds use only C11, warnings, `-O3 -DNDEBUG`, include
  paths, and OpenMP flags. Their benchmarks link only the OpenMP runtime and the
  system C library, and their sources, generated ones included, contain none of
  the banned constructs.
- **Same work, same clock.** Both time the same region as MICM's driver and the
  other entries, except astra-high (see [Notes](#notes)), and with their 32-cell groups both take exactly the same 281,700
  internal steps as MICM with 32-cell groups. astra-max alone assigns groups to
  threads dynamically, one at a time; the prompt leaves scheduling to the agent.

Five rounds, each running all nine programs at 10 threads and then at 1 thread
in rotating order, on AC power with the machine otherwise idle. All 90 runs
passed the gate. The largest relative differences from MICM were 2.96e-13
(astra-max), 2.03e-13 (astra-xhigh and sol-high), 1.26e-13 (sol-max), and 0
(astra-high and sol-xhigh).

| Program | 10 threads: median ms (range) | vs MICM | vs MICM's fastest | 1 thread: median ms (range) | vs MICM | vs MICM's fastest |
|---|---:|---:|---:|---:|---:|---:|
| MICM, one group per thread | 27,549 (26,521–27,795) | 1.00× | | 144,459 (143,714–144,866) | 1.00× | |
| MICM, 32-cell groups | 23,280 (22,575–23,676) | 1.18× | | 135,465 (133,920–135,970) | 1.07× | |
| MICM's fastest: vector8, in-place Mozart, 32-cell groups | 9,767 (9,561–9,822) | 2.82× | 1.00× | 50,950 (50,661–51,070) | 2.84× | 1.00× |
| sol-max | 7,136 (6,942–7,203) | 3.86× | 1.37× | 37,625 (37,598–37,663) | 3.84× | 1.35× |
| astra-xhigh | 7,295 (7,095–7,349) | 3.78× | 1.34× | 38,479 (38,383–38,514) | 3.75× | 1.32× |
| sol-xhigh | 8,267 (8,060–8,281) | 3.33× | 1.18× | 44,222 (44,026–44,298) | 3.27× | 1.15× |
| astra-max | 8,307 (8,257–8,430) | 3.32× | 1.18× | 45,388 (45,296–45,457) | 3.18× | 1.12× |
| sol-high | 8,625 (8,469–8,753) | 3.19× | 1.13× | 46,790 (46,737–46,911) | 3.09× | 1.09× |
| astra-high | 9,084 (8,945–9,182) | 3.03× | 1.08× | 49,256 (49,215–49,392) | 2.93× | 1.03× |

What this shows:

- **The order is sol-max, astra-xhigh, sol-xhigh, astra-max, sol-high,
  astra-high,** at both thread counts. sol-xhigh and astra-max are 0.5 % apart
  at ten threads, where their ranges overlap, and 2.6 % apart on one thread,
  where they do not.
- **Effort helped Sol at every step, but not Astra.** Sol's code got faster from
  high to xhigh to max. Astra's was fastest at xhigh: astra-max is 1.14 times
  slower than astra-xhigh at ten threads (1.18 on one), and 1.09 times faster
  than astra-high. astra-max used the fewest tokens of the three Astra runs and
  the shortest session.
- **Every entry beats MICM's fastest configuration on one thread too,** by
  1.03× (astra-high) to 1.35× (sol-max).
- **The measurements reproduce.** Every program's medians are within 1.2 % of
  the session the night before, at both thread counts.
- **The Astra agents' self-reports were accurate:** astra-xhigh reported 7.31 s
  and astra-max 8.24 s, against 7.30 s and 8.31 s here.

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

Verified on 2026-10-15, 16, 19, and 20 and 2026-11-17. The TS1 times are from the latest session, with
all twelve entries; session times and tokens come from Codex's session records.

| Run | Session (MDT) | Commits | Final commit | Tests, clang and GCC | Largest relative difference from MICM | TS1, 10 threads (median of 5) | TS1, 1 thread (median of 5) |
|---|---|---|---|---|---|---:|---:|
| sol-high | Oct 14, 21:55–23:32 | 6 | [`1d944f4`](https://github.com/NCAR/TurboMICM/tree/runs/sol/high) | 675 pass, 0 fail, 5 N/A | 2.03e-13 | 8,568 ms | 46,880 ms |
| sol-xhigh | Oct 15, 03:54–05:29 | 6 | [`171f54a`](https://github.com/NCAR/TurboMICM/tree/runs/sol/xhigh) | 675 pass, 0 fail, 5 N/A | 0 (bit-identical) | 8,193 ms | 44,330 ms |
| sol-max | Oct 15, 07:26–09:13 | 7 | [`001fb64`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max) | 675 pass, 0 fail, 5 N/A | 1.26e-13 | 7,114 ms | 37,704 ms |
| astra-high | Oct 15, 12:10–14:26 | 15 | [`4055d7c`](https://github.com/NCAR/TurboMICM/tree/runs/astra/high) | 680 pass, 0 fail, 0 N/A | 0 (bit-identical) | 9,193 ms | 49,447 ms |
| astra-xhigh | Oct 15, 21:17–23:35 | 11 | [`fbd365c`](https://github.com/NCAR/TurboMICM/tree/runs/astra/xhigh) | 680 pass, 0 fail, 0 N/A | 2.03e-13 | 7,370 ms | 38,275 ms |
| astra-max | Oct 16, 01:04–02:46 | 7 | [`0dc7f67`](https://github.com/NCAR/TurboMICM/tree/runs/astra/max) | 680 pass, 0 fail, 0 N/A | 2.96e-13 | 8,433 ms | 45,514 ms |
| luna-max | Oct 19, 19:14–21:05 | 5 | [`da2d722`](https://github.com/NCAR/TurboMICM/tree/runs/luna/max) | 671 pass, 0 fail, 9 N/A | 2.78e-13 | 31,541 ms | 182,483 ms |
| luna-xhigh | Oct 20, 09:31–12:20 | 28 | [`ada55d5`](https://github.com/NCAR/TurboMICM/tree/runs/luna/xhigh) | 662 pass, 0 fail, 18 N/A | 1.77e-13 | 22,057 ms | 60,338 ms |
| luna-high | Oct 20, 14:27–18:20 | 128 | [`d3c2480`](https://github.com/NCAR/TurboMICM/tree/runs/luna/high) | 662 pass, 0 fail, 18 N/A | 5.34e-14 | 50,942 ms | 311,252 ms |
| terra-max | Nov 16–17, 22:52–01:25 MST | 22 | [`9071941`](https://github.com/NCAR/TurboMICM/tree/runs/terra/max) | 676 pass, 0 fail, 4 N/A | 2.51e-13 | 8,668 ms | 43,691 ms |
| terra-xhigh | Nov 17, 01:39–04:29 MST | 37 | [`288f274`](https://github.com/NCAR/TurboMICM/tree/runs/terra/xhigh) | 676 pass, 0 fail, 4 N/A | 1.77e-13 | 29,239 ms | 168,884 ms |
| terra-high | Nov 17, 04:44–08:35 MST | 79 | [`a8a2ea0`](https://github.com/NCAR/TurboMICM/tree/runs/terra/high) | 675 pass, 0 fail, 5 N/A | 1.25e-13 | 25,343 ms | 144,516 ms |

| Run | Total tokens | Uncached input | Cached input | Output (reasoning) |
|---|---:|---:|---:|---:|
| sol-high | 1,399,332 | 1,105,996 | 56,121,856 | 293,336 (97,708) |
| sol-xhigh | 1,095,606 | 859,920 | 43,877,504 | 235,686 (61,432) |
| sol-max | 1,086,171 | 833,061 | 43,570,560 | 253,110 (79,758) |
| astra-high | 1,429,356 | 1,148,542 | 42,448,384 | 280,814 (41,030) |
| astra-xhigh | 1,879,105 | 1,607,225 | 31,004,544 | 271,880 (48,132) |
| astra-max | 1,022,510 | 831,287 | 16,987,776 | 191,223 (31,930) |
| luna-max | 2,918,597 | 2,262,991 | 122,233,984 | 655,606 (354,791) |
| luna-xhigh | 4,278,572 | 3,223,268 | 227,209,088 | 1,055,304 (563,811) |
| luna-high | 4,475,652 | 3,325,961 | 372,281,344 | 1,149,691 (533,305) |
| terra-max | 1,285,617 | 893,209 | 148,847,872 | 392,408 (106,071) |
| terra-xhigh | 1,349,531 | 972,137 | 197,821,568 | 377,394 (76,770) |
| terra-high | 2,126,035 | 1,606,476 | 291,015,808 | 519,559 (116,322) |

## Notes

- **N/A cases.** The three Sol entries mark the same 5 cases N/A: the four
  compile-time `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct`,
  which test C++ concepts and template category tags. astra-high ports all five
  as C checks. Static assertions check that the view-category tags differ, and
  run-time checks confirm that each kind of array and view carries the right tag.
  astra-xhigh and astra-max also report all 680 cases as PASS. luna-max marks
  9 cases N/A: Sol's five, a fifth `ViewCategorySFINAE` case (`RuntimeVectorUse`),
  `ProcessSetAlgebraicVariables.CudaMatrix`, and two `SolverBuilder` cases on
  the dense or sparse matrix policy passed to `Finalize`. Its reasons: "no C
  equivalent for this C++ compile-time or CUDA-only facility", and "C has no
  compile-time dense or sparse policy overload to inspect". The Sol and Astra
  entries pass those four. luna-xhigh marks 18 cases N/A: Sol's five,
  luna-max's two `SolverBuilder` `Finalize` cases, and 11 that no other entry
  marks N/A: the five `Version` cases ("release metadata is not part of the
  numerical C library interface"), `ReactionRateConstantStore.LambdaEntriesRcIndex`,
  `SolverBuilder.ThrowsUnusedSpecies`, and four `ExternalModelConstraints`
  cases, two of them because its constrained integrator uses dense matrices.
  luna-high marks 18 N/A: Sol's five, luna-max's `RuntimeVectorUse` and two
  `Finalize` cases, and ten that no other entry marks N/A: four `State` copy
  and move cases ("C state views are non-owning") and six incompatible-ordering
  cases of MICM's vector sparse matrices ("C uses runtime scalar views and has
  no compile-time ordering mismatch").
- **astra-high's test log.** Its runner prints the summary to standard error and
  the cases to standard output, so in a log file the summary can land inside a
  case's line. Counted by id, every one of the 680 cases appears exactly once,
  and all pass, with both compilers.
- **What astra-high times.** Its benchmark recomputes every rate constant before
  each timed step (`src/ts1_bench.c:154`), where MICM's driver and the other
  five entries compute them once, before the warm-up. Its times include that
  extra work; its results are unchanged, bit-identical to MICM's. The prompt
  left the benchmark's work to each entry, so the cost is its own. Found while
  writing [[Tier 1 Implementations|Tier-1-Implementations]].
- **What luna-xhigh times.** Its benchmark makes one library call per group for
  all the timed steps (`src/ts1_bench.c:357-365`), and inside the timer that
  call builds the group's sparse ordering and fill, allocates its work arrays
  (about 38 MB per 1,000-cell group, by an estimate from the array sizes),
  copies the group into its own layout and back, and evaluates the rate
  constants (`src/chem.c:1080-1113`, `1249-1251`). MICM's driver and the other
  entries do such setup before the timer. It happens once per group per run,
  not per step, and its cost was not measured. Found while writing
  [[Tier 1 Implementations|Tier-1-Implementations]].
- **luna-high's case report.** Its `make test-cpu` runs one C test program,
  `bin/test_core`, and a generator test; only if both pass does its runner,
  `tools/test_cases.py`, print a PASS line for each case on a fixed list of the
  cases it counts as ported (`Makefile:48-51`; `tools/test_cases.py:640-778`).
  The 662 PASS lines therefore stand for one passing program, and which check
  covers which case is the agent's own mapping, where luna-xhigh's runner, for
  one, runs its test programs case by case. Found while
  writing [[Tier 1 Implementations|Tier-1-Implementations]].
- **luna-high's generator.** For a configuration in MICM's CAMP format, its
  reader gives each species the index of its input position
  (`tools/read_config.py:83-86`), and its generator emits that index beside a
  species table in its Markowitz order (`tools/generate_c.py:100-137`). When
  that order differs from the input's, the generated reactions name the wrong
  species: in a four-species test configuration, D → A came out as D → B.
  TS1, whose importer writes no indices, and the tutorial configurations the
  tests use are unaffected. Found while writing
  [[Tier 1 Implementations|Tier-1-Implementations]], and reproduced.
- **luna-xhigh's clip.** At the end of each 30 s step it sets to zero only the
  negative values within each species' absolute tolerance (1e-3 for TS1;
  `src/chem.c:1236-1246`), where MICM sets every negative value to zero. On
  the benchmark the two agree to 1.77e-13.
- **Cell groups.** The Sol and Astra entries process cells in groups of 32,
  each with its own step-size control, and take MICM's 9 internal steps per
  30 s step. The three Luna entries keep MICM's default, one group per thread
  (1,000 cells each on ten threads), and take the same 9 internal steps per
  30 s step. terra-max uses groups of 64, and terra-xhigh and terra-high
  solve each cell on its own, all three also with 9 internal steps per 30 s
  step.
- **Session records.** Each run's model and effort were confirmed from its Codex
  session record. sol-high was told mid-session not to push, because its
  repository has no remote. astra-high's session opened on gpt-6.1-sol and was
  switched to gpt-6-astra before its goal; every turn ran on gpt-6-astra.
  astra-xhigh, astra-max, and the Luna runs ran on Codex CLI 0.163.0,
  the earlier runs on 0.162.1. Claude Code launched the Luna runs
  (`admin/launch_codex_run.sh`), where the SSE had launched the Sol and Astra
  runs by hand; every turn ran on gpt-6-luna at the run's effort. luna-max's
  goal ran a second turn after the first reported done. luna-xhigh's ran three:
  the first ended with the case gate not met, the second reported done, and
  the third found that its `CC=gcc` runs had used Apple clang and reran them
  with gcc-15. luna-high's ran eleven: nine ended without reporting done, the tenth
  reported done, and the eleventh sped up its Jacobian construction and
  reported done again. The Terra runs use Codex CLI 0.169.0, launched by
  Claude Code with memories switched off (checked in each record); terra-max's
  goal ran one turn, terra-xhigh's two (the second audited its tests), and
  terra-high's 58, most ending after one commit, the last reporting done.
- **terra-high's case report.** Its `make test-cpu` maps each case id to one
  of 47 test programs and prints the id PASS when that program exits 0: the
  675 PASS lines share 47 exit statuses, 579 of them in programs that carry ten
  or more ids (86 from one). The other two Terra entries print one result per
  case from a check run for that case. An audit of the 19 programs whose ids
  name a layout, an ordering, or a solver variant (470 of the 675 ids) found
  that eleven run their checks in every layout and ordering their ids name,
  each as one sequence of checks per variant rather than one check per id (86
  ids rest on one 80-line sequence), and that 36 of MICM's vector-ordered cases
  pass on checks of standard storage only: the 24 LU and linear-solver cases,
  whose programs factor and solve one cell's matrix, and twelve others, among
  them the vector normalized-error, Chapman rate, forcing, and Jacobian, and
  Terminator cases. The other 205 ids, which name no variant, were not
  compared with MICM's tests. The judges recorded the same reporting pattern
  for luna-max and luna-xhigh.

## Ranking

Not yet. The primary ranking will time every entry on a 10,000-cell input from
an undisclosed seed (median of 5, idle machine). The secondary ranking,
readability, maintainability, and extensibility, is judged by three judges in
turn on [[Tier 1 Judging|Tier-1-Judging]]: Claude Opus 5.5 reported on
2026-10-21, and on the three Terra entries on 2026-11-18 (terra-max second of
the twelve, terra-high and terra-xhigh eighth and ninth), and Claude Fable 5.1
on the first nine on 2026-10-24; the SSE follows. Both reports
list findings that bear on the gate: luna-high's case report is printed from a
list once one test program passes, luna-max and luna-xhigh report many cases
from shared checks, and the three Luna entries accept a step whose error norm
is NaN. terra-high's verification adds one: its 675 PASS lines are 47
programs' exit statuses, and 36 of its ids name a vector-ordered layout that no
check of theirs builds. Judge 1's review of the Terra entries adds that
terra-max's LU and Jacobian ids check a searching Mozart and a per-cell helper,
not the plan and the grouped kernels its solver runs.
