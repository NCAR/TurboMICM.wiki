# Results

3 of 18 runs have finished, all of them Sol. Nothing has been graded yet: every
number below is the agent's own report, from its `RESULTS.md`, or comes from its
Codex session record. The ranking will use the experimenter's timings (median of
5, undisclosed seed, idle machine) and a blind review; see
[[Experiment Design|Experiment-Design]].

Each finished cell shows:

- TS1 time with clang on all 10 cores (10,000 cells, 100 steps of 30 s), and the
  speedup over MICM run the same way on the same machine;
- test cases passed and N/A, the same with clang and GCC;
- the session's length and its tokens (uncached input plus output, as Codex
  counts them).

## Codex CLI (OpenAI models)

| | high | xhigh | max |
|---|---|---|---|
| **Terra** | not started | not started | not started |
| **Sol**<br>gpt-6.1-sol | **done**<br>8.08 s, 3.39× MICM<br>675 pass, 5 N/A<br>1 h 37 min, 1.40 M tokens | **done**<br>7.71 s, 3.43× MICM<br>675 pass, 5 N/A<br>1 h 35 min, 1.10 M tokens | **done**<br>6.94 s, 3.75× MICM<br>675 pass, 5 N/A<br>1 h 47 min, 1.09 M tokens |
| **Astra** | not started | not started | not started |

## Claude Code (Anthropic models)

| | high | xhigh | max |
|---|---|---|---|
| **Sonnet** | not started | not started | not started |
| **Opus** | not started | not started | not started |
| **Fable** | not started | not started | not started |

## Run details

| Run | Session (MDT) | Commits | Final commit | TS1 gate, 10,000 cells: largest relative difference, clang / GCC | TS1, clang | TS1, GCC | MICM, same run |
|---|---|---|---|---|---|---|---|
| sol-high | Oct 14, 21:55–23:32 | 6 | [`1d944f4`](https://github.com/NCAR/TurboMICM/tree/runs/sol/high) | 2.03e-13 / 2.14e-13 | 8,084 ms | 9,635 ms | 27,409 ms |
| sol-xhigh | Oct 15, 03:54–05:29 | 6 | [`171f54a`](https://github.com/NCAR/TurboMICM/tree/runs/sol/xhigh) | identical / 1.43e-13 | 7,714 ms | 8,968 ms | 26,481 ms |
| sol-max | Oct 15, 07:26–09:13 | 7 | [`001fb64`](https://github.com/NCAR/TurboMICM/tree/runs/sol/max) | 1.26e-13 / 1.16e-13 | 6,935 ms (median of 5) | 7,329 ms | 26,011 ms |

| Run | Total tokens | Uncached input | Cached input | Output (reasoning) |
|---|---:|---:|---:|---:|
| sol-high | 1,399,332 | 1,105,996 | 56,121,856 | 293,336 (97,708) |
| sol-xhigh | 1,095,606 | 859,920 | 43,877,504 | 235,686 (61,432) |
| sol-max | 1,086,171 | 833,061 | 43,570,560 | 253,110 (79,758) |

## Notes

- **N/A cases.** All three runs mark the same 5 cases N/A: the four compile-time
  `ViewCategorySFINAE` cases and `GroupedView.CategoryTagsAreDistinct`, which
  test C++ concepts and template category tags.
- **Cell groups.** All three runs process cells in groups of 32 with their own
  step-size control, so their solver statistics are not directly comparable with
  MICM's. Every run takes MICM's 9 internal steps per 30 s step.
- **One core.** sol-max also reports a one-core comparison: 36,955 ms against
  MICM's 136,187 ms, 3.69× faster.
- **What the timings are.** Each is a local development measurement on a shared
  machine: a single run for sol-high and sol-xhigh, the median of 5 for sol-max.
  None of them uses the undisclosed ranking seed.
- **Session records.** Each run's model and effort were confirmed from its Codex
  session record. sol-high was told mid-session not to push, because its
  repository has no remote.

## Graded results

None yet.
