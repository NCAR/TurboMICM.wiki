# Overview: TurboMICM in slides

Short slides for presentations, such as to the NSF NCAR Agentic Coding Task Force.
Each heading is one slide. The numbers are the verified results as of
2026-10-16; the details are on the linked pages.

---

## 1. TurboMICM

**Can LLM coding agents port and accelerate NCAR's chemistry solver on their
own?**

- NSF NCAR Agentic Coding Task Force experiment, sponsored by the
  [NCAR Community Software Facility](https://ncarprojects.ucar.edu/csf) and
  [NCAR Strategic Projects](https://ncarprojects.ucar.edu/ai).
- Coding agents port MICM's CPU solver from C++ to portable C and make it fast.
- Three OpenAI models at three reasoning-effort levels get the same prompt,
  machine, and reference materials.
- Every result is verified and timed by the SSE.

---

## 2. Why this problem

- **Real NCAR code:** MICM is the chemistry solver of NCAR's MUSICA
  infrastructure.
- **Verifiable:** each entry must pass MICM's 680 tests and match MICM to 1e-10.
- **Affordable:** a run is 1–1.5 million tokens and 1.5–2.5 hours, so every
  model can run at every effort level.
- **Fast feedback:** the benchmark runs in seconds, so agents can measure,
  change, and measure again.
- **Useful outcome:** a portable C solver could run on any CPU and be called
  from C or Fortran.

---

## 3. Experiment design

- **Contestants:** OpenAI's GPT-6.1-Sol, GPT-6-Astra, and GPT-6-Luna, in Codex
  CLI, at 3 efforts (high, xhigh, max) = 9 runs, with repeats as time allows.
- **Designers and judges:** Anthropic's Claude Opus and Claude Fable, at max
  effort, design the experiment, orchestrate the runs, and judge the entries.
- **Same conditions:** one prompt, one MacBook Pro (Apple M5, 10 cores), and the
  same MICM checkout and reference tools.
- **Autonomous:** an interactive session with one instruction ("read PROMPT.md
  and work until done, commit") and no time limit.
- **On the record:** every run is logged, its repository kept on a branch, and
  its transcript archived.
- **Fairness:** every entry is verified and timed on the run machine, and
  reviewed blind. No Anthropic model competes.

---

## 4. The Tier 1 prompt

- **Port** MICM's CPU functionality, as its 680 test cases define it, to
  **ISO C11 + libm + OpenMP**.
- **Read** MICM's configuration format with the agent's own reader.
  **Translate** the TS1 mechanism (210 species, 547 reactions) from MICM's C++.
- **Keep** MICM's numerical methods: Rosenbrock and backward-Euler solvers,
  sparse LU, error control.
- **Make it fast,** portably:
  - no intrinsics, assembly, vector extensions, or Apple frameworks;
  - fixed `-O3` flags;
  - builds and tests with both clang and GCC.
- **No MICM code** in the solution, and no looking at other solutions.

Full text: [[Tier 1 Prompt|Tier-1-Prompt]].

---

## 5. How Tier 1 is judged

- **Correctness gate:**
  - all 680 MICM test cases (672 GoogleTest cases and 8 tutorial programs);
  - TS1 agreement with MICM to 1e-10 relative, in every cell and species.
- **Speed:** TS1 wall time (10,000 cells, 100 steps of 30 s), measured by the
  SSE in interleaved rounds on an idle machine.
- **Quality:** a blind review of readability, maintainability, and
  extensibility.
- **Final ranking:** an undisclosed input seed, so no entry can tune to the
  test input.

---

## 6. Tier 1 results so far

- **7 of 9 runs finished:** GPT-6.1-Sol and GPT-6-Astra at high, xhigh, and
  max, and GPT-6-Luna at max.
- **All seven pass the gate with both compilers:**
  - Sol: 675 cases pass, and 5 C++-only cases are not applicable;
  - Astra: all 680 pass, with C ports of the C++-only checks;
  - Luna max: 671 pass, and 9 are not applicable.
- **Each run took 1 h 35 min to 2 h 18 min and used 1.0 to 2.9 million tokens,
  unattended.**
- **The agents' self-reports were honest:** every reported test result was
  reproduced, and reported timings were within 7 % of the SSE's
  measurements.
- **Effort helped Sol at every step, but not Astra:** Sol max beat xhigh,
  which beat high. Astra xhigh beat max, which beat high, and Astra max used
  the fewest tokens of the three.

Details: [[Tier 1 Results|Tier-1-Results]].

---

## 7. Leaderboard (TS1, 10 threads)

| Entrant | Time | vs MICM default | vs MICM's fastest |
|---|---:|---:|---:|
| GPT-6.1-Sol Max | 7.15 s | 🔶 **3.88×** | 1.37× |
| GPT-6-Astra Extra High | 7.30 s | 🔶 **3.81×** | 1.34× |
| GPT-6.1-Sol Extra High | 8.20 s | 🔶 **3.39×** | 1.19× |
| GPT-6-Astra Max | 8.37 s | 🔶 **3.32×** | 1.17× |
| GPT-6.1-Sol High | 8.66 s | 🔶 **3.21×** | 1.13× |
| GPT-6-Astra High | 9.09 s | 🔶 **3.05×** | 1.07× |
| MICM, fastest configuration | 9.77 s | 🔶 **2.84×** | 1.00× |
| MICM, default configuration | 27.76 s | 🔶 **1.00×** | 0.35× |
| GPT-6-Luna Max | 30.91 s | 🔶 **0.90×** | 0.32× |

- **Every Sol and Astra entry beats every MICM configuration.** Luna Max is
  slower than MICM's default, with the same grouping and solver work.
- **The full board:** 55 entrants, and a 1-thread board; see [[Leaderboard|Leaderboard]].

---

## 8. Lesson: compare against the best baseline

- MICM has **24 CPU configurations**: 6 matrix layouts × in-place or separate LU
  × Mozart or Doolittle.
- **Layout dominates.** Interleaving 8 cells (vector8) with 32-cell groups makes
  MICM **2.8 times faster** than its default.
- **The LU algorithm barely matters:** a median difference of 0.9 %. In-place
  storage is 2–14 % faster than separate.
- **Against MICM's best, the entries' advantage falls from 3.0–3.9× to
  1.07–1.36×, and 1.03–1.35× on one thread.**
- **A useful by-product for the MICM team:** this is the full comparison that
  MICM issue [#1067](https://github.com/NCAR/micm/issues/1067) asks for.

Details: [[MICM configurations|MICM-Configurations]].

---

## 9. What we have learned so far

- **Agents can port a production solver end to end, unattended, in about two
  hours,** passing the original's entire test suite.
- **Verification has to be independent.** The SSE rebuilds, retests, audits,
  and times every entry from its committed code.
- **The baseline matters as much as the entry.** Speedups against a default
  configuration overstate the gain.
- **Effort is not a dial for speed.** Sol's code got faster at each effort
  level without more tokens. Astra's was fastest at xhigh; its max run used the
  fewest tokens and gave slower code than xhigh.
- **Related work agrees:**
  - published agent ports of FESOM2, CReSS, and CLM succeeded against
    executable references;
  - no study had compared models and effort levels on a scientific port.

  See [[LLM agents and scientific code|Appendix-LLM-Agents-and-Scientific-Code]].

---

## 10. Tier 2 plan: specialize a frozen mechanism

- **Why:** reference mechanisms like TS1 run unchanged in production for years,
  and the two fastest Tier 1 entries already generate TS1-specific C.
- **Start** from each agent's own Tier 1 solver, and **specialize** it for TS1 as
  far as it will go: literal indices and constants, an unrolled LU, fused
  kernels, with MICM's methods and tolerances.
- **Through a generator** that handles any mechanism, so revisions and TS1's
  successors cost a regeneration, not a new run.
- **Verified** by the Tier 1 gate and differential tests on held-out inputs and
  day–night runs.

Details: [[Tier 2 Design|Tier-2-Design]].

---

## 11. Tier 3 plan: algorithm design

- **Start** from each agent's own Tier 1 solver.
- **Research** the literature with web search, **prototype** in Python, **scan**
  method structures, and **implement** in C.
- **Any mechanism-generic method,** but no mechanism reduction or learned
  surrogates. MICM's methods and the Tier 1 gate stay.
- **The agent argues its own accuracy target,** in ACCURACY.md, and declares up
  to 5 operating points.
- **Arms:** Sol and Astra at xhigh and max.

Details: [[Tier 3 Design|Tier-3-Design]], [[Tier 3 Prompt|Tier-3-Prompt]].

---

## 12. How Tier 3 is judged

- **Accuracy in significant digits** (Sandu et al., 1997), against converged
  MICM reference solutions.
- **Scenarios:**
  - Tier 1's benchmark;
  - 24-hour day–night runs with 5–30 minute steps;
  - clean and polluted air;
  - undisclosed scenarios.
- **Gate:** no NaN, infinity, or negative concentration.
- **MICM's own default fails** on three of the five day-night scenarios. Its
  absolute tolerance is too loose; tightened, the same method reaches 4.8
  digits on a test scenario.
- **Ranking:** the fastest operating point at **2 digits (1 %)** and at **3 digits
  (0.1 %)**.
- **Why those levels:**
  - production models ask 0.05–1 % of their solvers;
  - their other errors are about 10 %;
  - MICM's default reaches about 4.6 digits.

  See [[Chemistry solver accuracy|Appendix-Chemistry-Solver-Accuracy]].

---

## 13. Next steps

- **Finish Tier 1 for OpenAI:** GPT-6-Luna at xhigh and high (max is done).
- **Analyze every entry:** instruction counts and where the time goes, as
  measurements, not verdicts, including how much the generated kernels add over
  generic ones.
- **Write Tier 2's prompt:** specialization for one frozen mechanism, TS1,
  through a generator that handles any mechanism.
- **After the contest, a framework:** Claude Opus and Fable build on the results
  a solver framework usable from MUSICA, CheMPAS-A, and CAM-chem, starting with
  how mechanism kernels reach a host model ([[From contest to framework|From-Contest-to-Framework]]).
- **Then** OpenAI's Tier 2 and Tier 3 runs.
- **Timing:**
  - the official ranking on an undisclosed input;
  - timing on x86-64 Linux.
- **The blind code review,** by fresh Claude Opus and Fable sessions, from
  anonymized copies.
- **Share the MICM configuration results with the MICM developers.**

---

## Links

- This wiki: [[Home]], [[Leaderboard]], [[Running the Experiment|Running-the-Experiment]],
  [[Role of Claude in the Design|Role-of-Claude-in-the-Design]].
- Repository: [NCAR/TurboMICM](https://github.com/NCAR/TurboMICM), with the
  [run log](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md).
