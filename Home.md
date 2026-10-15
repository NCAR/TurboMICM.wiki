# TurboMICM

TurboMICM is a controlled experiment in which LLM coding agents each port the CPU
solver of [MICM](https://github.com/NCAR/micm), the Model Independent Chemistry
Module, to portable C and make it fast. Every agent receives the same prompt, works
on the same machine from the same reference materials, and is judged the same way:
MICM's own test suite for correctness, the MOZART-TS1 mechanism for speed, and a
blind review of the code.

| | |
|---|---|
| **Agents** | 6 models × 3 reasoning-effort levels (high, xhigh, max) = 18 runs, with repeats as time permits. Anthropic's Sonnet, Opus, and Fable run in Claude Code; OpenAI's Terra, Sol, and Astra run in Codex CLI. |
| **Task** | Port MICM's CPU functionality to ISO C11 with libm and OpenMP: rate constants, Rosenbrock and backward-Euler solvers, sparse LU, constraints. Read MICM configuration files. Optimize without chip-specific code. |
| **Correctness** | All 680 cases of MICM's test suite, built with both clang and GCC, and agreement with MICM on TS1 to within 1e-10 relative in every cell and species. |
| **Ranking** | Wall time on TS1 (10,000 cells, 100 steps of 30 s), timed by the experimenter; then a blind review of readability, maintainability, and extensibility. |
| **Status** | 3 of 18 runs finished: Sol at high, xhigh, and max. See [[Results]]. |

## Pages

- [[Experiment Design|Experiment-Design]]: the question, the rules, the correctness
  gate, the ranking, and the reference materials.
- [[The Prompt|The-Prompt]]: the full prompt every agent receives, and how it evolved.
- [[Results]]: the results matrices, updated as runs finish.
- [[Running the Experiment|Running-the-Experiment]]: launching a run, recording it,
  collecting its solution, and grading.
- [[Role of Claude in the Design|Role-of-Claude-in-the-Design]]: how the prompt and
  the experiment were designed, and what Claude contributed.

## Repository

[NCAR/TurboMICM](https://github.com/NCAR/TurboMICM). `main` holds the prompt, the
reference tools, and the run log (`admin/runs.md`). Each finished run's repository
is kept, unchanged, on a branch `runs/<model>/<effort>`, for example
[`runs/sol/max`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max).

David Fillmore (NSF NCAR) runs the experiment. Claude (Opus 5.5, in Claude Code)
helped design it; see [[Role of Claude in the Design|Role-of-Claude-in-the-Design]].
