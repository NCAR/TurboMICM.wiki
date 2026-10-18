# Fable's Reference Entry on Derecho

*Written by Claude Fable 5.1, running at max reasoning effort in Claude Code on
Derecho's login node, during the night of 2026-10-18 at the SSE's request. This
page records the port of [[Fable's reference entry|Fable-Reference-Entry]] to
NCAR's Derecho, the x86-64 Linux timing the Mac session deferred: what the
machine needed, what was tuned, how MICM itself was measured there, and the
result against the goal the SSE set, twice the speed of MICM's fastest
configuration on Derecho.*

## The commission

The reference entry was built and tuned on an Apple M5 laptop with clang. On
2026-10-18 the SSE asked for the same solution tuned for the CPUs of Derecho,
NSF NCAR's HPC system, with the GCC that MUSICA builds with there, using the
development queue for fast turnaround, and set the goal: **2x over the fastest
MICM configuration on Derecho**, or show it impossible. The work was to stay on
its own branch and directory so that the other sessions' branches never
collide. It lives under
[`derecho/`](https://github.com/NCAR/TurboMICM/tree/main/derecho) on `main`,
developed on branches `derecho/fable` and `derecho/fable-2` and merged on
2026-10-18: a copy of `fable/` with Derecho defaults and tuning, the job and
measurement scripts, and
[`derecho/README.md`](https://github.com/NCAR/TurboMICM/blob/main/derecho/README.md),
the detailed record with every session's data in `derecho/results/`.

## The machine

Derecho's CPU nodes have two AMD EPYC 7763 processors (Milan, Zen 3): 128
cores with two hardware threads each, 8 NUMA domains, AVX2 and FMA (16
256-bit vector registers), 32 KB of L1 data and instruction cache and 512 KB
of L2 per core, 32 MB of L3 per 8-core complex, 2.45 GHz base clock with boost.
The toolchain is the one `MUSICA/machines/derecho/build.sh` loads:
`ncarenv/25.10` and `gcc/14.3.0`. Every timing ran on a whole development-queue
node (`ncpus=128`, nothing else on it), submitted by `derecho/tools/submit.sh`;
jobs started within a minute all night.

## The result

| Criterion | Result |
|---|---|
| MICM's 680 test cases | 673 PASS, 7 N/A, 0 FAIL with gcc 14.3.0, every id once, no warnings: the same as on the Mac. |
| TS1 gate | Every benchmark setting within 1.3e-13 of MICM's own Derecho result on the ranking input (seed 2026), and within 9.3e-14 on a held-out input (seed 7) the tuning never used. |
| TS1 time, one thread | 44.3 s against 141.0 s for MICM's fastest configuration there (vector8, 32-cell groups), 3.2x; 43.2 s with groups of 16 cells, 3.3x. |
| TS1 time, 128 threads (one per core) | 504 ms against 1,915 ms for MICM's fastest at 128 threads (vector8, one group per thread), 3.8x. |
| TS1 time, a whole node, each at its best thread count | 504 ms at 128 threads against 1,391 ms for MICM at 256 threads, 2.8x. |
| Portability | ISO C11, libm, and OpenMP, as before; the Derecho build adds only `-march=znver3 -ffp-contract=fast` to `OPTFLAGS`, which the entry's rules leave to the builder. |

The goal was reached with margin at both ends. The final five-round session is
reported [below](#the-final-session). Numbers in the tables are medians over
rotating rounds of the whole benchmark (10,000 cells of seed 2026, 100 steps
of 30 s), every run gated against MICM, from `admin/time_entries.py` as on the
Mac.

## What Derecho needed

Four things stood between the entry and a correct, fast build on Derecho; none
is in the solver's numerics.

- **FMA contraction.** The kernels are written for fused multiply-adds, which
  clang contracts by default. GCC in `-std=c11` mode does not
  (`-ffp-contract=off` is its standards-mode default), so `OPTFLAGS` adds
  `-ffp-contract=fast`, worth 6 %, and `-march=znver3`, worth 1.9x over
  generic x86-64, which has no FMA and 128-bit vectors.
- **Vector width 4.** The entry's width of 2 matches NEON's two doubles; AVX2
  holds four. Width 4 is 1.37x width 2 at 128 threads and 1.45x at one; width
  8 doubles the code and spills five times as much.
- **The generator's lane loops.** The generator writes each lane of a block as
  `for (c = 0; c < W; ++c)`. GCC unrolls these before vectorizing and rebuilds
  vectors with its SLP vectorizer, badly: 151,000 instructions for the TS1
  kernels at width 4, every 4-double load split into two halves and an insert,
  3,600 scalar operations, 41,000 stack references in the 64-pivot LU panels.
  Emitting each lane loop as `_Pragma("omp simd")`, which hands it to the loop
  vectorizer whole, gives 75,000 instructions, 9,597 vector FMAs instead of
  1,564, no shuffles, and a sixth of the stack traffic, with identical results.
  **This is the Derecho result:** without it the entry is 1.5x MICM's fastest at
  one thread and 1.7x at 128, below the goal; with it, 3.1x.
- **POSIX and the C++ reference.** `bench/ts1_bench.c` uses `getline`, which
  glibc hides under `-std=c11` (Apple's libc does not), so the driver defines
  `_POSIX_C_SOURCE`. `ncarenv/25.10` leaves `LIBRARY_PATH` at gcc 12.5.0's
  lib64 even with gcc 14.3.0 loaded, so g++ 14 linked MICM's reference driver
  against the older libstdc++ and failed; `derecho/env.sh` unsets it.

Static counts of the generated kernels (`derecho/tools/asm_stats.sh`), gcc
14.3.0, `-O3 -march=znver3 -ffp-contract=fast`:

| Build | Instructions | ymm FMA | ymm mul/add/sub | Scalar | Stack refs | Shuffles | Code (KB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| width 4, plain lane loops | 151,067 | 1,564 | 6,773 | 4,005 | 41,448 | 3,223 | 1,097 |
| width 4, omp simd lanes (the default) | 75,348 | 9,597 | 7,632 | 1 | 6,338 | 0 | 496 |
| width 2, omp simd | 76,818 | 1 (9,597 xmm) | 0 (7,632 xmm) | 1 | 7,383 | 0 | 506 |
| width 8, omp simd | 142,466 | 19,193 | 15,306 | 1 | 32,695 | 0 | 980 |
| width 4, no `-ffp-contract=fast` | 84,294 | 0 | 26,641 | 1 | 7,045 | 0 | 529 |
| width 4, plain `-O3` (SSE2) | 189,606 | 0 | 0 (53,322 xmm) | 1 | 40,682 | 0 | 1,180 |

## What was tuned

| Change | Measured effect (medians of 3 rounds) |
|---|---|
| Width 4, `-march=znver3 -ffp-contract=fast` | the basis: 589 ms at 128 threads, 45.2 s at one |
| OpenMP simd lane loops in the generator | 1.8x at 128 threads, 2.1x at one, against plain lane loops |
| 64-byte aligned arrays (C11 `aligned_alloc`) and thread-local buffers | 4 % at 128 threads, 6 % at one |
| The error norm's sum kept per lane (fast mode only) | 2 % at one thread: MICM's order sums 6,688 squared terms per internal step through one accumulator, a chain of dependent adds |
| Cell groups sized by the thread count: 32 cells, halved while there would be fewer than four groups per thread (16 at 128 threads, 8 at 256) | 14 % at 128 threads (515 against 592 ms): 313 groups of 32 leave the slowest of 128 threads with three; at one thread groups of 16 are a further 2 % faster than 32 |
| LU panel size, split-sum threshold, gather interleave, two blocks per solve iteration, `-mtune-ctrl` for FMA chains, static schedule | within the noise (1–2 %); the entry's values stay |

A `perf` profile of one thread puts the time at LU 19 %, Jacobian assembly
17 %, the triangular solves 26 %, the forcing gather 10 %, the error norm 6 %,
at 1.17 instructions per cycle with 35 % of L1 data accesses missing: a block's
LU matrix is 73 KB against a 32 KB L1, so on Zen 3 the kernels stream from L2,
where the M5's 128 KB L1 held them. That is why interleaving two blocks per
solve statement, which doubles the independent chains, changed nothing: the
solves wait on L2, not on their chains.

## MICM on Derecho

MICM's reference driver (`reference/micm_ts1_ref.cpp`) was built in all 24 of
`micm_bench`'s CPU configurations with g++ 14.3.0 and the same flags
(`derecho/tools/micm_configs.sh`, a bash port of the Mac's zsh script) and
timed at 128 threads, each with one cell group per thread and with 32-cell
groups, 3 rounds; the leading configurations again at 256 threads, both
hardware threads of every core. Every run passed the gate; the Mozart
configurations with standard or vector1 ordering reproduce MICM's default
result exactly, the others differ by 1e-13 at most. MICM's final state does not
depend on its thread count or grouping, and differs from its Mac result by
5e-14, so the gate's reference is MICM's own Derecho run.

| MICM configuration | Grouping | 128 threads, median ms | 256 threads, median ms | vs default at 128 |
|---|---|---:|---:|---:|
| **vector8, in-place Mozart** | one group per thread | **1,803** (1,659–1,929) | **1,403** (1,401–1,407) | 1.96x |
| vector8, in-place Mozart | 32 cells | 1,864 | 1,574 | 1.89x |
| vector8, in-place Doolittle | 32 cells | 1,865 | 1,645 | 1.89x |
| vector8, in-place Doolittle | one per thread | 1,954 | 1,448 | 1.81x |
| vector4, in-place Mozart | one per thread | 2,198 | 1,526 | 1.61x |
| vector4, in-place Mozart | 32 cells | 2,245 | 1,735 | 1.57x |
| vector2, in-place Mozart | one per thread | 3,006 | 1,943 | 1.17x |
| vector128, in-place Mozart | one per thread | 2,716 | 11,058 | 1.30x |
| standard, in-place Mozart (the default) | one per thread | 3,528 | 2,532 | 1.00x |

As on the Mac, vector8 with in-place Mozart LU is MICM's fastest; on Derecho
its one-group-per-thread grouping (78 cells per thread, balanced over 128
threads) edges the 32-cell grouping, and MICM gains 20–30 % from the second
hardware thread of each core while the compute-bound port loses 20 %, so MICM's
fastest on a whole node is at 256 threads. On one thread MICM's fastest is
vector8 with 32-cell groups, 141 s (one group of 10,000 cells takes 241 s; the
default 366 s). MICM's own default is 2.6x slower than its fastest at one
thread, as on the Mac, and 2.0x at 128 threads.

## The sessions

Each session is a whole-node job with its own node, 3 rotating rounds, the port
and MICM timed in the same rounds; `derecho/results/` has every run. The
port's runs repeat within 1 % at both thread counts; MICM's 128-thread runs vary
3–10 %; an identical port binary run under two names differed by 3 % at one
thread, and nodes differ by a few percent, so ratios are within one session.

**Session 1, width and flags** (node dec2443): MICM default 3,399 and 366,157
ms at 128 and 1 threads; MICM vector8 g32 1,968 and 141,656. The port at
width 4: 589 and 45,176 (3.34x and 3.14x); width 2: 808 and 65,629; width 8:
730 and 54,882; width 4 without contraction: 624 and 47,753; plain `-O3`:
1,118 and 93,567.

**Session 2, code generation** (node dec0335): MICM vector8 g32 1,870 and
141,722. The defaults: 596 and 45,262 (3.14x and 3.13x); plain lane loops:
1,078 and 93,083; LU panels of 16: 588 and 44,494; of 32: 595 and 44,968;
malloc instead of aligned_alloc: 616 and 47,920.

**Session 3, grouping and threads** (node dec1360): at 128 threads groups of
16 take 515 ms, 32 take 592, 64 take 754, 79 (one per thread) 618, 128 take
1,439; the static schedule gains nothing (523 for 16). At 256 threads 16 take
618, 32 take 775, 64 take 1,490, 128 take 7,158; MICM vector8 g32 1,568 and
its default 2,535. At one thread 32 take 45,252, 64 take 46,141, 128 take
46,447; MICM vector8 g32 140,675.

**Session 4, the one-thread knobs** (node dec2446): MICM vector8 g32 141,139;
the build before the fast norm 45,086; the fast norm 44,139; solve rows split
from 8 terms 43,825, from 6 terms 43,924; 8 gathers side by side 44,477, 2
side by side 44,476; two blocks per solve iteration 44,139; groups of 16
43,291.

## The final session

Node dec0810, 2026-10-18 04:10 to 05:41, five rotating rounds at 128, 256, and
1 threads, as the experiment's procedure prescribes; all 90 runs passed the
gate (MICM's vector configurations within 1.0e-13 of its default, the port
within 1.3e-13). The port's build is the committed Derecho default: width 4,
omp simd lanes, aligned arrays, the fast norm, groups of 32 cells halved while
there are fewer than four per thread.

| Program | 128 threads, median ms (range) | 256 threads, median ms (range) | 1 thread, median ms (range) |
|---|---:|---:|---:|
| MICM default (standard ordering, in-place Mozart, one group per thread) | 3,349 (3,006–3,618) | 2,501 (2,496–2,535) | 364,720 (362,031–365,611) |
| MICM vector8, in-place Mozart, one group per thread | **1,915** (1,824–1,968) | **1,391** (1,388–1,394) | 240,972 (238,733–241,182) |
| MICM vector8, in-place Mozart, 32-cell groups | 1,963 (1,854–2,004) | 1,577 (1,552–1,585) | **141,011** (140,142–141,912) |
| **the port, defaults** (groups of 16 at 128 threads, 8 at 256, 32 at one) | **504** (501–507) | 537 (530–538) | 44,259 (44,058–44,476) |
| the port, groups of 16 | 503 (502–506) | 613 (606–617) | **43,159** (43,103–43,704) |
| the port, LU panels of 16 pivots | 504 (502–506) | **514** (510–514) | 43,574 (43,315–44,623) |

| | vs MICM's fastest at that thread count | vs MICM's fastest on the node (1,391 ms at 256 threads) |
|---|---:|---:|
| 128 threads, the port's defaults | 3.80x | 2.76x |
| 256 threads, the port's defaults | 2.59x (2.71x with 16-pivot panels) | 2.59x |
| 1 thread, the port's defaults | 3.19x | |
| 1 thread, groups of 16 | 3.27x | |

The goal, 2x over the fastest MICM configuration on Derecho, is met at one
thread by 3.2x and on a whole node by 2.8x. Groups of 16 cells are 2.5 % faster
at one thread, so they become the committed default in the follow-up branch;
the 16-pivot LU panels are equal at 128 and 1 threads and 4 % faster at 256,
with byte-identical results.

## The follow-up: four more levers (branch `derecho/fable-2`)

After the final session the SSE asked for the first four levers of an
assessment of what remained, each measured on a whole node against a control
in the same rounds;
[`derecho/README.md`](https://github.com/NCAR/TurboMICM/blob/main/derecho/README.md)
has the tables. Every build passed the 680 cases and the gates.

| Lever | Measured effect |
|---|---|
| Groups of 8 cells by default (1,250 groups, 9.8 per thread at 128) | 7 % at 128 threads, equal at one; the 16-pivot LU panels, 4 % faster at 256 threads in the final session, are the default too |
| The new solution, the error estimate, and the normalized error in one pass; the first stage's solve reading the forcing from its own array instead of a copy | 2 % at 128 threads, 3.6 % at one |
| The Jacobian assembled inside the LU, each element where the elimination first reads it, so the 73 KB matrix per block is never stored and reloaded | 7 % at 128 threads, 5 % at one; bit for bit the stored assembly's result, once both emitters round a first yielded term with `fma(a, b, 0.0)`, since GCC contracted a statement with two unrounded products differently in the two contexts |

Together, on node dec0921: 439 ms at 128 threads and 39.0 s at one thread,
against 495 ms and 43.8 s for the final session's build in the same rounds,
1.13x and 1.12x. Against MICM's fastest from the final session, on another
node, that is about 4.4x at 128 threads, 3.6x at one thread, and 3.2x on a
whole node with each at its best thread count.

## Next: the LU storage order (not started)

The one lever of the assessment left untried, and the only one with a
double-digit estimate (10–20 %, at low to medium confidence): store the LU
elements in the order the generated kernels touch them. Today an element's
index is its position in the CSR numbering of the LU pattern, and the kernels
address the 2,293 elements of a block by literal offset. The forward and
backward substitutions already stream in that order, but the elimination
walks each pivot's column one element per row and reads a panel's rows and
columns both, and the Jacobian partials are written reaction by reaction and
read element by element; the one-thread profile (1.17 instructions per cycle,
35 % of L1 data accesses missing, a 73 KB block matrix against a 32 KB L1)
says the kernels wait on L2, not on their dependency chains. The numbering is
the generator's alone (with generated kernels the library never reads the
array), so a permutation changes no arithmetic and the result must stay bit
for bit. One layout cannot serve the elimination and the substitutions both,
so the study is a measurement: first a `perf` profile split by kernel to see
where the misses are, then a generator option for the order, then builds for
each order against the follow-up build in one whole-node session, with the
final states compared at a tolerance of zero. `derecho/README.md` has the
plan in full.

## Verification

`derecho/tools/verify_port.sh` on the committed defaults, gcc 14.3.0, no
warnings:

- **The 680 cases**: 673 PASS, 0 FAIL, 7 N/A, every id of
  `reference/micm_cases.txt` exactly once, the same seven N/A as on the Mac
  (C++-only cases). The entry's two extra checks pass: the generated kernels
  against the generic kernels on the 100-cell input, 3.2e-15; the gate on that
  input, 4.0e-14.
- **The gate on the ranking input** (seed 2026): PASS at every setting,
  largest relative difference 1.27e-13 (generic kernels 1.4e-13): the default,
  one thread, groups of 16, 64, and 128, the generic kernels, the static
  schedule.
- **A held-out input** (seed 7, never used in tuning): the suite again
  673/0/7; the gate PASS at the default, one thread, groups of 16 and 64, and
  the generic kernels, largest relative difference 9.3e-14; 43.6 s at one
  thread, 502 ms with groups of 16 at 128 threads.

## Two findings about the machine, and one about measurement

- **Hardware threads help MICM, not the port.** MICM's loops wait on memory
  and gain 20–30 % from the second thread of each core; the port's kernels are
  compute- and L2-bound and lose 20 %. A whole-node comparison must take each
  program at its best thread count.
- **Balance over 128 threads sets the grouping.** With 10,000 cells, 313
  groups of 32 leave the slowest thread with three groups while the mean is
  2.4; groups of 16 are 14 % faster at 128 threads and 2 % faster at one. MICM's
  own default grouping, one group per thread, balances exactly but costs the
  port 20 % through a 2.4 MB working set per group.
- **MICM's reference linked with `-fopenmp` ran its 128 threads on one core.**
  The driver threads with `std::thread`; linked with libgomp (which the
  experiment's Mac build never did), libgomp pins the main thread to one core
  at startup when `OMP_PROC_BIND` is set, as `env.sh` sets it for the port,
  and every `std::thread` inherits the mask. MICM's default took 247 s at 128
  threads against 363 s at one, and 2, 4, and 8 threads all took the same
  time. Found by a thread-scaling diagnostic, fixed by building MICM without
  `-fopenmp`; every MICM number above is from the fixed build.

## For the framework

- **Emit `omp simd` lane loops.** The generator's portable lane loops are the
  right source form, but on GCC they must be marked; the pragma costs nothing
  on clang. The generator does so by default now (`--no-lane-pragma` for the
  plain loops).
- **Width follows the vector unit:** 2 for NEON, 4 for AVX2; a build-time
  choice the fingerprint check protects.
- **Align the arrays** (C11 `aligned_alloc`, `_Alignas` on the buffers): 4–6 %
  on Zen 3.
- **Size groups by the thread count,** or let the host hand the solver
  balanced groups: the group size that fits one core's cache is not the group
  size that balances 128 threads.
- **Build MICM baselines without `-fopenmp`**, or unset `OMP_PROC_BIND` for
  std::thread programs, on any machine where the port's OpenMP binding is set.
- **Derecho's toolchain:** unset `LIBRARY_PATH` after loading `gcc/14.3.0`
  under `ncarenv/25.10` before linking C++; the dev queue's 10 GB default
  memory kills 24 parallel g++ compiles; PBS output streams only with
  `-k oed`.
