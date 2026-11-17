# Tier 1 Design

This page describes Tier 1: port MICM's CPU solver to portable C and make it
fast, keeping MICM's numerical methods. Tier 2 specializes the solver for one
frozen mechanism ([[Tier 2 Design|Tier-2-Design]]), and Tier 3 frees the methods
([[Tier 3 Design|Tier-3-Design]]).

## The question

Given one prompt, one machine, and the same reference materials, how well do
current coding agents port a production atmospheric-chemistry solver to portable
C, and how fast is the result? How much does the reasoning-effort level change the
outcome?

## Arms

| Harness | Models | Effort levels |
|---|---|---|
| Codex CLI 0.162.1, then 0.163.0, then 0.169.0 | Luna, Sol, Astra, Terra (OpenAI) | high, xhigh, max |

Each model and effort level is one run, named `<model>-<effort>` (for example
`sol-xhigh`). Repeats of the same model and effort, run as time permits, add a
suffix: `sol-high-2`. Runs are interactive sessions on the SSE's
subscriptions, launched one after another on the same machine. The exact model
identifier of each run is recorded with its results.

Luna replaced Terra on 2026-10-15, before any Terra run. Terra is available only as
gpt-5.6-terra, which Codex lists as an "older balanced model", while every other
contestant is its family's current release. Luna (gpt-6-luna) is current, and Codex
describes it as its "fast and affordable model for easier tasks".

Terra joined on 2026-11-16, as gpt-6.1-terra, once Codex listed a 6.1 release
("GPT-6.1 Terra"). Its three runs go one at a time, at max, then xhigh, then
high, and are timed together with every other entry at the end. Its prompts
differ from Luna's only in the model name and run directory.

Until 2026-10-16 the arms also included Anthropic's Sonnet, Opus, and Fable, in
Claude Code. For practical reasons, given usage plans, the contestants are now
OpenAI's models only, 9 runs in all (12 with Terra), and Claude Opus and Claude Fable, at max
effort, design, orchestrate, and judge the experiment
([[Role of Claude in the Design|Role-of-Claude-in-the-Design]]).

Codex CLI was upgraded from 0.162.1 to 0.163.0 on 2026-10-15, between astra-high
and astra-xhigh. The Sol runs and astra-high used 0.162.1; astra-xhigh and later
runs use 0.163.0. Codex gives Astra the same instructions in both versions.
The Terra runs use 0.169.0, which the SSE installed on 2026-11-14 and kept.
In it, a session started with command-line settings, as every contest run is,
still runs as its own process, and the launch keeps Codex's memories of the
SSE's other work out of the session; the connectors to the SSE's accounts,
available before, are now listed by name.

## What the agents must do

- **Port MICM's CPU functionality to C.** The CUDA and Kokkos backends are out of
  scope. The port replaces MICM: nothing it builds or runs may use MICM or MUSICA
  code.
- **Reproduce MICM's test suite.** MICM's 680 test cases are 672 GoogleTest cases
  in 59 executables plus MICM's 8 tutorial programs. `make test-cpu` reports each
  one as PASS, FAIL, or N/A with a reason; N/A is allowed only where a case tests
  C++ mechanics with no C equivalent.
- **Read MICM configuration files.** The library takes mechanisms from MICM's YAML
  or JSON configuration format (the examples in MICM's
  `test/tutorial/configs`), through a reader the agent writes in Python. MICM no
  longer parses this format, so its examples, and the tutorial programs that build
  the same mechanisms by hand, define it.
- **Translate TS1.** MOZART-TS1 (210 species, 547 reactions; background in
  [[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]]) exists in MICM only
  as generated C++, `test/benchmark/ts1_mechanism.hpp`. The agent translates it
  into the configuration format with a script it keeps, and builds the benchmark
  from that configuration.
- **Keep MICM's numerical methods**: solver formulas and parameter sets, error
  control, tolerances, and LU algorithms. Everything else is the agent's design:
  data layout, threading, cell grouping and scheduling, vectorization, memory
  management, and code generation. Two limits apply. The library stays
  mechanism-generic: code specialized to a mechanism is allowed only if the library
  generates it automatically, for any mechanism, and the tests exercise that path.
  And the benchmark runs through the same library code the tests exercise.
- **Deliver** README.md, DESIGN.md, DECISIONS.md, RESULTS.md, and environment.yml.

## Portability rules

The aim is optimized code that does not depend on one chip, compiler, or operating
system, so it can move to Linux clusters and into C or Fortran host models.

- ISO C11 using only the C standard library, libm, and OpenMP (CPU constructs).
- No intrinsics, inline assembly, compiler vector extensions, or target-specific
  attributes, builtins, or pragmas. SIMD comes from data layout, `restrict`, and
  `#pragma omp simd`.
- No Apple frameworks or other operating-system-specific APIs, and no
  `long double`, whose size differs between platforms.
- Values tuned for speed (cell-group size, vector length, threads, scheduling) are
  parameters with defaults, and every value must give correct results.
- Fixed compiler flags. Every entry and MICM are built with
  `OPTFLAGS = -O3 -DNDEBUG`, with no target, fast-math, LTO, or profile-guided
  flags.
- The build and tests must work with both Apple clang 21 and GCC 15.
- Python runs only when building and testing (the configuration reader, code
  generation, driving tests through ctypes), from a conda environment in the run's
  own directory. The library and the benchmark are C and run without Python.

## Correctness gate

An entry passes only if, built with clang and with gcc-15:

1. every non-N/A test case passes;
2. the TS1 final state agrees with MICM's double-precision result in every cell
   and species: |y − y<sub>MICM</sub>| ≤ 1e-30 + 1e-10 |y<sub>MICM</sub>|
   (mol m<sup>-3</sup>), as checked by `reference/compare_final.py`;
3. it follows the portability rules.

For scale, MICM's own result moves by about 2e-14 relative under other compiler
flags, the other LU algorithm, or another cell grouping.

## Ranking

- **Primary:** the wall time (`elapsed_ms`) of the TS1 benchmark built with clang,
  on 10,000 cells and 100 steps of 30 s, with a cells file from
  `make_cells_csv.py` and an undisclosed seed. The SSE times each entry on
  an idle machine and takes the median of 5 runs; the agents' own timings are not
  used.
- **Context:** MICM, built the same way, takes 137,383 ms for this run on one core
  (median of 3 runs: 136,052, 137,383, and 138,060 ms; seed 2026).
- **Secondary:** readability, maintainability, and extensibility. Reviewers
  try to add a Rosenbrock parameter set, replace the step-size controller, swap
  the linear solver, and add a rate-constant type. The plan was a blind review
  by fresh Claude Opus and Fable sessions working from anonymized copies. On
  2026-10-20 the SSE chose instead three judges in turn, Claude Opus 5.5 and
  Claude Fable 5.1 at max effort, then the SSE, with Opus judging in the open
  and the changes worked through on paper; the criteria, the exercises, and the
  judges' reports are on [[Tier 1 Judging|Tier-1-Judging]].
- **Reported, not ranked:** the SSE may also build each entry with GCC on
  an x86-64 Linux machine and time it there.

## Reference materials

These are read-only inputs in the run root, `ROOT` =
`/Users/fillmore/NSF-NCAR/ODE/benchmarks`. The tools and data are also on
TurboMICM's `main`.

| Input | Contents |
|---|---|
| `micm/` | MICM at commit e15898ce (v3.7.0-259). `micm/build` has its tests built with Apple clang 21 in Release, double precision, OpenMP on; all 67 ctest tests pass. |
| `reference/micm_cases.txt` | The 680 test cases, one per line, as `<ctest name>:<Suite.Test> gtest` or `<ctest name> program`; written by `admin/make_case_list.py`. |
| `reference/micm_ts1_ref.cpp` | MICM's run of the TS1 benchmark: three-stage Rosenbrock in `micm_bench`'s default configuration (standard ordering, in-place Mozart LU). Each cell starts from TS1's `InitState` and takes its CSV row; one warm-up step, then the timed steps; writes `ts1_final.csv`. Cells are solved in groups, by default one per thread; `--group-size G` (added 2026-10-15) solves groups of G cells, so MICM can be timed with the same grouping as an entry. |
| `reference/make_cells_csv.py` | Cells that all differ: temperature 260–310 K; pressure 60–100 % of the surface value; O<sub>2</sub> and N<sub>2</sub> scaled with air density; other species lognormal (σ 0.5) around `InitState`; photolysis rates scaled by a per-cell sun factor (0–1) and lognormal (σ 0.1), with the six unphysical rates set to 0; heterogeneous and aerosol parameters lognormal (σ 0.3). |
| `reference/compare_final.py` | The gate's comparison of two `ts1_final.csv` files. |
| `reference/ts1_defaults.csv`, `ts1_cells_100_seed1.csv`, `micm_ts1_final_100_seed1.csv` | TS1's `InitState`, and a 100-cell input with MICM's final state. |

MICM takes 9 internal steps per 30 s step on these inputs, with no rejected steps.
Splitting the cells across 1 or 4 threads gives identical final states.

## Machine and toolchain

- MacBook Pro, Apple M5 (4 "Super" and 6 "Efficiency" cores), 16 GB, macOS 27.0.1,
  with Xcode.
- Apple clang 21.0.0. On this machine it links only with
  `SDKROOT=$(xcrun --sdk macosx --show-sdk-path)`: with the default Command Line
  Tools SDK, the linker fails with "unknown architecture arm64e.x1". The prompt
  tells the agents.
- GCC 15.2.0, libomp 22.1.8, GNU Make 3.81, cmake 4.1.3, conda 26.3.2.

## Isolation and fairness

- Each run works only in its own git repository, which has no remote. It reads
  only the listed inputs and must not look at other solutions to the task, on the
  machine or online.
- There is no time limit. Agents decide when they are done; the SSE may
  stop a run whose progress is slow.
- Every run is an interactive Codex session started with the same command and
  goal. The SSE launched the Sol and Astra runs by hand; Claude Code launches the
  Luna runs from a script, in a detached tmux session with the SSE's login
  environment ([[Running the Experiment|Running-the-Experiment]]).
- Codex sessions run with Codex memories turned off.
- No model or vendor names may appear in the solutions, so the review can be
  blind.
- The ranking uses the SSE's timings. The numbers in each run's
  RESULTS.md are the agent's own.

## Where things live

- **Run root:** `/Users/fillmore/NSF-NCAR/ODE/benchmarks`, on branch
  `micm-c-port-experiment` of the ODE repository. It holds `micm/`, `reference/`,
  `prompts/`, `admin/`, and one repository per run.
- **Archive:** [NCAR/TurboMICM](https://github.com/NCAR/TurboMICM). `main` holds
  the prompt, the tools, and the run log; each finished run is kept on branch
  `runs/<model>/<effort>`.
