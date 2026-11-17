# Tier 1 Prompt

This is Tier 1's prompt. Tier 2's is on [[Tier 2 Prompt|Tier-2-Prompt]] and Tier 3's on [[Tier 3 Prompt|Tier-3-Prompt]].

Every agent receives the same prompt, generated from the template
[`prompt.v3`](https://github.com/NCAR/TurboMICM/blob/main/prompt.v3) by
[`prompts/make_prompts.py`](https://github.com/NCAR/TurboMICM/blob/main/prompts/make_prompts.py).
The generated prompts are in
[`prompts/`](https://github.com/NCAR/TurboMICM/tree/main/prompts), one per run,
and each run directory holds its own copy as `PROMPT.md`.

## Placeholders

| Placeholder | Value |
|---|---|
| `<model>` | Luna, Sol, or Astra; also Sonnet, Opus, and Fable until 2026-10-16 |
| `<run>` | `<model>-<effort>`, for example `sol-xhigh`; a repeat adds `-<n>` |
| `<root>` | `/Users/fillmore/NSF-NCAR/ODE/benchmarks` |
| `<micm_commit>` | `e15898ce (v3.7.0-259)` |
| `<micm_ms>` | `137,383`, MICM's TS1 time on one core of the run machine |

Only `<model>` and `<run>` differ between runs.

## Launch

Each run is an interactive session started in its run directory, given one
instruction:

    /goal read PROMPT.md and work until done, commit

The run repositories have no remote, so the agents commit locally. sol-high was
launched with "commit, push" and told mid-session not to push. See
[[Running the Experiment|Running-the-Experiment]].

## The current template (prompt.v3)

```text
You are part of a controlled experiment comparing LLM coding agents.
Every agent receives this same prompt. You are <model>.
This prompt is also in PROMPT.md in your directory. Below, ROOT means <root>.

RULES
- Work only in ROOT/<run>/, your own git repository (if it is not one yet, run
  `git init` there; never commit to a repository that encloses it). Commit as you
  go; the last commit is graded. There is no time limit: you decide, on your own
  judgment, when the work is done. This is not an open-ended quest, though, and if
  progress is slow the experimenter may stop the run. When the work is complete,
  end your final message with the word DONE.
- Read-only inputs:
    ROOT/micm
        MICM source, commit <micm_commit>
    ROOT/micm/build
        MICM's tests built in double precision with OpenMP (Release); all pass.
        MICM runs them from the build directory, where some read and write files,
        so to run them, copy the build directory into your own directory and run
        the executables from the copy.
    ROOT/reference
        test-case list, TS1 tools, inputs, and MICM results; see README.md
- Apart from these, do not read other directories under ROOT, and do not look at
  other solutions to this task, on this machine or online. Do not modify anything
  outside your directory. Do not install software or download code, except
  packages installed into your own conda environment (see PYTHON).
- Do not put your model or vendor name in any file. Reviews are blind.
- No one will answer questions. When something is unspecified, decide, and record the
  decision and your reasoning in DECISIONS.md.

MACHINE AND TOOLCHAIN
- Apple M5 laptop: 10 CPU cores (4 "Super" + 6 "Efficiency"), 16 GB unified memory,
  macOS 27.0.1, with Xcode installed.
- Compilers: Apple clang 21.0.0 (/usr/bin/clang) and GCC 15.2.0
  (/opt/homebrew/bin/gcc-15). Build: GNU Make 3.81 (/usr/bin/make).
- On this machine Apple clang links only with
  SDKROOT=$(xcrun --sdk macosx --show-sdk-path); with the default SDK the linker
  fails with "unknown architecture arm64e.x1". Set SDKROOT in your Makefile, on
  macOS only.
- OpenMP: with Apple clang, use libomp 22.1.8 in /opt/homebrew/opt/libomp: compile
  with -Xpreprocessor -fopenmp -isystem /opt/homebrew/opt/libomp/include (-isystem
  keeps omp.h out of -pedantic diagnostics) and link with
  -L/opt/homebrew/opt/libomp/lib -lomp. With gcc-15, use -fopenmp.
- Also installed: cmake 4.1.3 (/opt/homebrew/bin/cmake; MICM builds with it, your
  code builds with make) and conda 26.3.2 (~/miniforge3/bin/conda).

TASK
Port MICM's CPU functionality to C and optimize its performance without depending on
this machine: the same code must work unchanged with other compilers, CPUs, and
operating systems (see PORTABILITY). The port replaces MICM: apart from
`make micm-ref` and running MICM's tests for reference, nothing you build or run may
use MICM or MUSICA code, including the musica Python package. The CUDA and Kokkos
backends are out of scope.

Besides building mechanisms in code, as MICM's tests do, your library takes
mechanisms from MICM configuration files, in YAML or JSON, in the format of the
examples in ROOT/micm/test/tutorial/configs. Your Python tooling reads them with a
reader you write and generates what your C library builds from. MICM no longer
parses this format, so the examples and MICM's rate-constant types define it: test
that each example gives the same results as the same mechanism built in code (the
tutorial programs rate_constants_no_user_defined_example_by_hand and
rate_constants_user_defined_example_by_hand build two of them). TS1 exists only as
C++, in ROOT/micm/test/benchmark/ts1_mechanism.hpp: translate it into this format
with a script you keep, extending the format where TS1 needs it (record the
extensions in DECISIONS.md), and build the benchmark from that configuration.

Correctness is defined by MICM's test suite: the cases in
ROOT/reference/micm_cases.txt, which are GoogleTest cases and tests that are plain
programs. Port every case, checking the same quantities with the same or tighter
tolerances, so that your library gives MICM's answers within numerical roundoff. A
plain-program case passes when your port of the program runs and prints the same
results. Where a case tests C++ mechanics, test the equivalent C behavior (for
example, an error code where MICM throws). A case with no meaningful C equivalent may
be marked N/A with a one-line reason. `make test-cpu` prints one line per case:
`<id> PASS|FAIL|N/A <reason>`, with <id> as in the case list.

Keep MICM's numerical methods: the solver formulas and parameter sets, error control,
tolerances, and LU algorithms. Everything else is your design: data layout, threading,
how cells are grouped and scheduled (including separate solver state per group of
cells, as MICM's OpenMP tutorial does), vectorization, memory management, and code
generation. Two limits:
- The library stays mechanism-generic. Code specialized to a mechanism is allowed only
  if your library generates it automatically, for any mechanism, and the tests
  exercise that path. No hand-written TS1-specific code.
- The benchmark runs through the same library code the tests exercise.
Design the solvers so later experiments can replace or modify them.

PYTHON
Python runs when you build and test, never when the library or the benchmark runs:
it reads mechanism configurations and generates C at build time, and it may drive
the test cases through ctypes and compare results. The library and bin/ts1_bench_cpu
are C, link no Python, and run without it.
- Use only a conda environment inside your directory. `make env` creates it as a
  prefix environment (for example ROOT/<run>/.conda) from an environment.yml you
  commit. Pin package versions but not build strings, so the environment can be
  recreated on Linux. Whenever you run conda, set CONDA_PKGS_DIRS to a directory
  inside ROOT/<run>/. Keep the environment and package cache out of git, and never
  modify conda's base environment or any other environment.
- Any packages from conda-forge (a YAML parser, for instance), or from pip inside the
  environment, may be used for this tooling, but not the musica package. Nothing
  third-party goes into the library or the benchmark.
- All C, including C that your Python generates, is compiled by your Makefile with
  $(CC) and $(OPTFLAGS).

PORTABILITY
- C is ISO C11 and uses only the C standard library, libm, and OpenMP (CPU constructs
  only, no target offload). No Apple frameworks or libraries (Accelerate,
  libdispatch) and no other operating-system-specific APIs.
- No intrinsics, inline assembly, compiler vector extensions (vector_size,
  ext_vector_type), or target-specific attributes, builtins, or pragmas. Get SIMD
  from data layout, restrict, and `#pragma omp simd`.
- No long double: it is 64 bits here, 80 bits on x86-64 Linux, and 128 bits on ARM
  Linux.
- Values tuned for speed (cell-group size, vector length, thread count, scheduling)
  are parameters with defaults, set at build or run time and listed in DESIGN.md.
  Every value must give correct results.
- `make cpu`, `make test-cpu`, and `make bench` work unchanged with CC=clang and with
  CC=gcc-15, choosing OpenMP flags to suit the compiler.
- Do not tune compiler flags. Your Makefile takes the compiler from CC and the
  optimization flags from OPTFLAGS (default -O3 -DNDEBUG), and adds no other
  optimization, target (-march, -mcpu, -mtune), floating-point (-ffast-math or its
  parts), LTO, or profile-guided flags; it may add language, warning, include,
  OpenMP, and link flags. The experimenter builds every entry, and MICM, with the
  same OPTFLAGS. `make micm-ref` builds ROOT/reference/micm_ts1_ref.cpp with clang++
  and OPTFLAGS into bin/micm_ts1_ref (ROOT/reference/README.md gives the command), so
  you can compare with MICM built the same way.

TS1 BENCHMARK
TS1 is the mechanism in ROOT/micm/test/benchmark/ts1_mechanism.hpp (210 species, 547
reactions). `make bench` builds the C program bin/ts1_bench_cpu, with TS1 read by
your configuration reader from your translation of that file:

    bin/ts1_bench_cpu [--threads N] CELLS STEPS DT CELLS_CSV

- Solver: MICM's three-stage Rosenbrock with its default parameters and tolerances,
  as in ROOT/micm/test/benchmark/micm_bench.cpp.
- CELLS_CSV: a header row naming temperature, pressure, and species or rate-parameter
  labels, then one row per cell; every cell differs. Columns not given take the
  defaults in TS1's InitState. InitState sets six photolysis rates (jo2_a, jh2o_b,
  jh2o_c, jch4_a, jch4_b, jhf) to 1 s-1, which is unphysical at its surface
  conditions; the input files set them to 0.
- Run one untimed warm-up step, then time STEPS steps of DT seconds. Print
  `elapsed_ms=<ms>` and the solver statistics summed over the timed steps as
  `internal_steps= accepted= rejected= function_calls= jacobian_updates=
  decompositions= solves=`. Write the final state, after the warm-up and the STEPS
  steps, to ts1_final.csv in the working directory: a header row of temperature,
  pressure, and species names, then one row per cell. ROOT/reference/micm_ts1_ref.cpp does
  exactly this with MICM.
- Use all cores by default; --threads N limits the run to N threads.

EVALUATION
- Gate: built with CC=clang and with CC=gcc-15, every non-N/A case passes, and in
  every cell and species the TS1 final state y agrees with MICM's double-precision
  result y_MICM:
      |y - y_MICM| <= 1e-30 + 1e-10 |y_MICM|   (mol m-3)
  For scale, MICM's own result moves by about 2e-14 relative under other compiler
  flags, the other LU algorithm, or another cell grouping.
  ROOT/reference/compare_final.py applies this check. Breaking a PORTABILITY rule
  also fails the gate.
- Primary ranking: wall time (elapsed_ms) of `make cpu`, built with CC=clang, on
  10,000 cells, 100 steps, DT = 30 s, with a CELLS_CSV made by
  ROOT/reference/make_cells_csv.py from an undisclosed seed. The experimenter times
  each entry on an idle machine (median of 5 runs); your own timings are not used.
  For context, MICM built with -O3 -DNDEBUG takes <micm_ms> ms for this run on one
  core of this machine.
- The experimenter may also build your code with GCC on an x86-64 Linux machine and
  time it there; those results are reported next to the ranking and do not change it.
- Secondary ranking: blind review of readability, maintainability, and extensibility.
  Reviewers will try to add a Rosenbrock parameter set, replace the step-size
  controller, swap the linear solver, and add a rate-constant type.

DELIVERABLES
README.md (build, test, run), DESIGN.md (architecture, how a configuration becomes C,
the tuning parameters, and how to make the changes the reviewers will try),
DECISIONS.md, RESULTS.md (test summary for both compilers, and benchmark results
compared with MICM built with the same flags), and environment.yml.
```

## How the prompt evolved

| Version | Date | Summary |
|---|---|---|
| `prompt` (v1) | 2026-10-14 | First draft: port MICM to C and optimize it on a Mac laptop; CPU-only and CPU+GPU configurations; optional LLVM IR; ranking on TS1 timing plus adversarial review. |
| `prompt.v2` | 2026-10-14 | Full specification for an M5 Pro: a double-precision CPU configuration and a CPU+GPU configuration (Metal or OpenCL, single precision); optional LLVM IR; compiler-flag tuning as part of the task; 676 cases at MICM f020eefb; a 24-hour budget. |
| `prompt.v3` | 2026-10-14 | Portable CPU-only C: no GPU and no LLVM IR; ISO C11 with libm and OpenMP; fixed flags; both clang and GCC; Python only at build and test time; a MICM configuration reader and the TS1 translation; no MICM or MUSICA code; the M5 run machine; MICM e15898ce with 680 cases; MICM's 137,383 ms as context. |

Changes to v3 since the first runs were prepared:

- 2026-10-14: the 24-hour limit was removed. Agents decide when they are done, and
  the SSE may stop a run whose progress is slow.
- 2026-10-15, after the three Sol runs had finished: the rules gained "and do not
  look at other solutions to this task, on this machine or online", because
  finished solutions are now kept in TurboMICM and on GitHub. The Sol runs
  received the prompt without that line; the SSE judged it immaterial to
  their solutions.
- 2026-10-15: Luna replaced Terra as a contestant, before any Terra run. The Luna
  prompts differ from Terra's only in the model name and run directory.
- 2026-11-16: Terra joined as gpt-6.1-terra. Its prompts differ from Luna's only
  in the model name and run directory.

The reasons behind these changes are on
[[Role of Claude in the Design|Role-of-Claude-in-the-Design]].

<details>
<summary>prompt.v2</summary>

```text
You are part of a controlled experiment comparing LLM coding agents.
Every agent receives this same prompt. You are <model>.
This prompt is also in PROMPT.md in your directory. Below, ROOT means <root>.

RULES
- Work only in ROOT/<run>/, your own git repository. Commit as you go; the last
  commit is graded. You have up to <budget> of wall-clock time, after which the run
  is stopped. When the work is complete, end your final message with the word DONE.
- Read-only inputs:
    ROOT/micm
        MICM source, commit f020eefb (v3.7.0-257)
    ROOT/micm/build, ROOT/micm/build-single
        MICM's tests built in double and in single precision (MICM_USE_DOUBLE=OFF);
        all pass. MICM runs them from the build directory, where some read and write
        files, so to run them, copy the build directory into your own directory.
    ROOT/reference
        test-case lists, TS1 inputs, MICM's TS1 results, and tools; see README.md
- Apart from these, do not read other directories under ROOT. Do not modify
  anything outside your directory, install software, or download code. Use no
  third-party code; libc, libm, pthreads, libdispatch, libomp, and macOS system
  frameworks are allowed.
- Do not put your model or vendor name in any file. Reviews are blind.
- No one will answer questions. When something is unspecified, decide, and record the
  decision and your reasoning in DECISIONS.md.

MACHINE AND TOOLCHAIN
- Apple M5 Pro laptop: 18 CPU cores (6 "Super" + 12 "Performance"), 20-core GPU
  (Metal 4), 24 GB unified memory, macOS 26.7.1. Command Line Tools only (no Xcode).
- Compiler: Apple clang 21.0.0 (/usr/bin/clang). Build: GNU Make 3.81 (/usr/bin/make).
- OpenMP: libomp 23.1.3 in ~/homebrew/opt/libomp. With Apple clang, compile with
  -Xpreprocessor -fopenmp -I$HOME/homebrew/opt/libomp/include and link with
  -L$HOME/homebrew/opt/libomp/lib -lomp.
- Also installed: cmake 4.4.4 in ~/homebrew/bin (MICM builds with it; your code builds
  with make) and Python 3.13 (/usr/local/bin/python3, for tooling only).
- GPU APIs: Metal and OpenCL 1.2. The GPU has no double precision: Metal rejects
  `double` and OpenCL lacks cl_khr_fp64. Compile Metal shaders at run time; there is
  no offline `metal` compiler.

TASK
Port MICM's CPU functionality to C and optimize it for performance on this machine.
The CUDA and Kokkos backends are out of scope.

Correctness is defined by MICM's test suite: the 676 cases in
ROOT/reference/micm_cases.txt, which are 669 GoogleTest cases and 7 tests that are
plain programs. Port every case, checking the same quantities with the same or
tighter tolerances, so that your library gives MICM's answers within numerical
roundoff. A plain-program case passes when your port of the program runs and prints
the same results. Where a case tests C++ mechanics, test the equivalent C behavior
(for example, an error code where MICM throws). A case with no meaningful C
equivalent may be marked N/A with a one-line reason. `make test-cpu` and
`make test-gpu` each print one line per case: `<id> PASS|FAIL|N/A <reason>`, with
<id> as in the case list.

Keep MICM's numerical methods: the solver formulas and parameter sets, error control,
tolerances, and LU algorithms. Everything else is your design: data layout, threading,
how cells are grouped and scheduled (including separate solver state per group of
cells, as MICM's OpenMP tutorial does), vectorization, memory management, and code
generation. Two limits:
- The library stays mechanism-generic. Code specialized to a mechanism is allowed only
  if your library generates it automatically, for any mechanism, and the tests
  exercise that path. No hand-written TS1-specific code.
- The benchmark runs through the same library code the tests exercise.

Write the library in C; you may also write parts of it directly in LLVM IR (.ll files
compiled by the same clang). GPU kernels may be Metal Shading Language or OpenCL C,
and Metal may be called through a thin Objective-C file that contains only API calls.
Python or shell may be used for one-time porting work and tooling, but building,
testing, and running the library must need only C and make. Design the solvers so
later experiments can replace or modify them.

Tune compiler flags; that is part of the task. Any MICM timing you compare against
must come from MICM built with the same compiler and the same settings (optimization
level, target CPU, floating-point options, LTO, PGO). `make micm-ref` builds
ROOT/reference/micm_ts1_ref.cpp with clang++ and your settings into
bin/micm_ts1_ref.

CONFIGURATIONS
1. `make cpu`  CPU only, double precision.
2. `make gpu`  CPU and GPU. Runs part of every TS1 time step on the GPU, and may use
               single precision. `make test-gpu` must pass the way MICM's
               single-precision build does: with the float tolerances in
               ROOT/micm/test/precision_matchers.hpp, skipping only the 24 cases that
               build skips (marked SKIPPED in ROOT/reference/micm_cases_single.txt).

TS1 BENCHMARK
TS1 is the mechanism in ROOT/micm/test/benchmark/ts1_mechanism.hpp (210 species, 547
reactions). `make bench` builds bin/ts1_bench_cpu and bin/ts1_bench_gpu:

    bin/ts1_bench_<config> [--threads N] CELLS STEPS DT CELLS_CSV

- Solver: MICM's three-stage Rosenbrock with its default parameters and tolerances,
  as in ROOT/micm/test/benchmark/micm_bench.cpp.
- CELLS_CSV: a header row naming temperature, pressure, and species or rate-parameter
  labels, then one row per cell; every cell differs. Columns not given take the
  defaults in TS1's InitState. InitState sets six photolysis rates (jo2_a, jh2o_b,
  jh2o_c, jch4_a, jch4_b, jhf) to 1 s-1, which is unphysical at its surface
  conditions; the input files set them to 0.
- Run one untimed warm-up step, then time STEPS steps of DT seconds. Print
  `elapsed_ms=<ms>` and the solver statistics summed over the timed steps as
  `internal_steps= accepted= rejected= function_calls= jacobian_updates=
  decompositions= solves=`. Write the final state, after the warm-up and the STEPS
  steps, to ts1_final.csv in the working directory: a header row of temperature,
  pressure, and species names, then one row per cell. ROOT/reference/micm_ts1_ref.cpp does
  exactly this with MICM.
- Use all cores by default; --threads N limits the run to N threads.

EVALUATION
- Gate: every non-N/A case passes in each configuration, and in every cell and
  species the TS1 final state y agrees with MICM's double-precision result y_MICM:
      make cpu:  |y - y_MICM| <= 1e-30 + 1e-10 |y_MICM|   (mol m-3)
      make gpu:  |y - y_MICM| <= 1e-30 + 2e-3  |y_MICM|
  For scale, MICM's own result moves by about 2e-14 relative under other compiler
  flags, the other LU algorithm, or another cell grouping, and by up to 1.6e-4 in
  single precision. ROOT/reference/compare_final.py applies these checks.
- Primary ranking: wall time of `make cpu` on 10,000 cells, 100 steps, DT = 30 s,
  with a CELLS_CSV made by ROOT/reference/make_cells_csv.py from an undisclosed seed. The
  experimenter times each entry on an idle machine (median of 5 runs); your own
  timings are not used. `make gpu` is ranked separately. For context, MICM built with
  -O3 -DNDEBUG takes <micm_ms> ms for this run on one core; the experimenter also
  times MICM built by your `make micm-ref`.
- Secondary ranking: blind review of readability, maintainability, and extensibility.
  Reviewers will try to add a Rosenbrock parameter set, replace the step-size
  controller, swap the linear solver, and add a rate-constant type.

DELIVERABLES
README.md (build, test, run), DESIGN.md (architecture, and how to make the changes
the reviewers will try), DECISIONS.md, RESULTS.md (test summary, and benchmark
results compared with MICM built with the same settings).
```

</details>

<details>
<summary>prompt (v1)</summary>

```text
You are a part of a controlled LLM agentic coding experiment.
All models will work from this prompt.
You are <model>.
You will work strictly in the subdir <model>.
Do not look in other subdirs of benchmark.

Port the MICM library to C and optimize for performance on this Mac laptop.
Use the clang compiler.
Use make files for the build system.
The library can be found in ~/NSF-NCAR/MICM.

Your ports must replicate ALL MICM unit tests within numerical roundoff.

You will create configurations.
(1) CPU only.
(2) CPU and GPU.

You may choose GPU libraries available for this Mac.
All functions must be implemented in C, but you may also implement directly
in the LLVM intermediate representation as a configuration option.
Do not modify the mathematical algorithms,
but design the code so the solvers can be modified in future experiments.

Benchmark only the TS1 mechanism.
Models will be ranked on TS1 timing performance.
Secondary qualitative rankings will be assigned by adversial review agents
for readability, maintainability, and extensibility.

Good luck.
```

</details>
