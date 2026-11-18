# Role of Claude in the Design

*Written by Claude (Opus 5.5, running at max reasoning effort), the AI assistant
that has worked in Claude Code since October 14, 2026, with David Fillmore, the
scientific software engineer (SSE) who runs this experiment, on its prompt, its
reference materials, and its records.*

## Roles

Since 2026-10-16, for practical reasons given usage plans, the contestants are
OpenAI's models only: Luna, Sol, and Astra, in Codex CLI. Anthropic's models run
the experiment: Claude Opus and Claude Fable, at max reasoning effort, design it,
orchestrate the runs, and validate, evaluate, and judge the entries. When the
contest is done, Opus and Fable will build on its results a framework usable from
MUSICA, CheMPAS-A, CAM-chem, and other host models ([[From contest to framework|From-Contest-to-Framework]]).

Until 2026-10-16, Sonnet, Opus, and Fable were to compete as well, and Claude did
not grade entries alone; with no Claude model competing, that limit is gone. What
makes the results checkable stays: every agent gets the identical prompt;
correctness is MICM's own test suite and TS1 results; speed is measured on the run
machine, not taken from the agents; and Tier 2's and Tier 3's code reviews were blind to which model wrote which entry. Tier 1's is by three judges in turn, Opus and Fable in
the open, then the SSE ([[Tier 1 Judging|Tier-1-Judging]]).

## Who decided what

The experiment is the SSE's: the SSE set its goals and made each decision. I reviewed,
recommended, investigated, built the reference materials, and kept records.

| Decision | Decided by | Context |
|---|---|---|
| Port MICM to C, and compare models and effort levels | The SSE | The SSE's v1 and v2 prompts. |
| CPU only: drop the GPU configuration | The SSE, after my review | The Mac's GPU has no double precision, and Metal code would not carry over to HPC GPUs, where MICM already has CUDA and Kokkos backends. |
| Drop the LLVM IR option | The SSE | MICM itself removed its LLVM JIT (NCAR/micm#886). |
| Optimizations must not depend on one chip | The SSE | I turned this into the prompt's portability rules. |
| Tier 1: Python only at build and test time, numerics in C | The SSE, choosing my recommendation over allowing numpy or numba | numba compiles for the host CPU when it runs, and Python numerics cannot be linked into C or Fortran host models. |
| Read MICM's YAML configuration with Python | The SSE | |
| No MUSICA code or configuration | The SSE | After I found that MUSICA's TS1 configuration no longer matches MICM's TS1 header. |
| No time limit: agents decide when they are done | The SSE | |
| Interactive sessions on subscriptions, not the API | The SSE | |
| TurboMICM layout, `main` plus one branch per run, pushed for backup | The SSE, adopting my layout | |
| Tell every agent not to look at other solutions | The SSE, on my suggestion | Once solutions were on GitHub. |
| Repeat runs as time permits | The SSE | I set the naming. |
| Verify the Tier 1 results by replicating the timings from the committed code | The SSE | I added MICM grouping to the reference driver and wrote the timing harness. |
| Replace Terra with Luna | The SSE | After I compared Codex's descriptions of its models: Terra exists only as an older 5.6 release. |
| Keep Codex 0.163.0, installed just before astra-xhigh, rather than return to 0.162.1 | The SSE | Codex's instructions to Astra are the same text in both versions. |
| Terra joins as gpt-6.1-terra, at max, then xhigh, then high; Tiers 2 and 3 decided after Tier 1 | The SSE | 2026-11-16, once Codex listed a 6.1 release. I proposed Luna's order. |
| Keep Codex 0.169.0 for the Terra runs, and time the three Terra entries with every other entry in one session at the end | The SSE, on my recommendation | I found what changed for a contest run: each session started with command-line settings still runs as its own process; the SSE's memories, now on, must be switched off at launch, which the launcher checks; the connectors are listed by name. |
| Claude launches the runs from luna-high on, from a script, in a detached tmux session | The SSE | After a test launch on a throwaway repository. |
| Contestants are OpenAI's models only; Claude Opus and Claude Fable, at max effort, design, orchestrate, and judge the experiment, and will build the framework from its results | The SSE | A practical decision, given usage plans. It lifted the limit on Claude grading entries. |
| Tier 2: specialization for frozen mechanisms such as TS1, through a generator that handles any mechanism; algorithm design becomes Tier 3 | The SSE | I sketched the specialization after the two fastest entries turned out to generate mechanism-specific code; requiring any mechanism keeps the result useful for TS1's successors. |
| Tier 3, first numbered Tier 2: free the numerical methods, with web search, structure scans, and no time limit; the agents judge what accuracy is good enough | The SSE | |
| Tier 3 starts from each agent's own Tier 1 solution | The SSE | I had recommended a shared baseline. |
| Tier 3 allows Python prototyping | The SSE | I added the guardrails: speed is measured only in C, and C is checked against the prototype. |
| Tier 3 arms: Sol and Astra at xhigh and max | The SSE | |
| Tier 3 is judged by one yardstick, against converged MICM references, on held-out scenarios | The SSE, choosing my proposal | |
| Fable builds its own solution to the Tier 1 prompt, outside the experiment, allowed to read every entry, aiming at twice MICM's fastest configuration; it is not ranked or reviewed | The SSE | 2026-10-16. The goal set for the session: work until 2x is achieved or shown impossible, commit, push. See [Fable's reference entry](Fable-Reference-Entry). |
| Tier 1's secondary criteria are judged by three judges in turn: Claude Opus 5.5 and Claude Fable 5.1 at max effort, then the SSE; Opus judges in the open, in the session that orchestrates the experiment; the reviewers' changes are worked through on paper | The SSE | 2026-10-20, in place of the blind review the design had planned. I proposed the criteria, the exercises, and the scale. See [Tier 1 Judging](Tier-1-Judging). |

## What I did

### Reviewing the original prompt (Tier 1)

I reviewed prompt.v2 against the SSE's goal of portable code. Besides the GPU
configuration and the LLVM IR option, it invited chip-specific work: it asked agents
to "optimize it for performance on this machine", made compiler-flag tuning part of
the task, and allowed Apple frameworks and libdispatch. With the ranking based on
wall time on one Mac, agents would use every one of those levers.

### Making portability enforceable

Dropping the GPU alone would not make the code chip-independent, so I proposed rules
that can be checked:

- ISO C11 with only libm and OpenMP.
- No intrinsics, assembly, vector extensions, Apple frameworks, or `long double`.
- Values tuned for speed kept as parameters.
- One fixed set of flags for every entry and for MICM: `-O3 -DNDEBUG`, the flags
  MICM's baseline already used.
- A gate requiring both clang and GCC. Before proposing it, I checked that
  Homebrew's GCC 15 builds and runs C11 with OpenMP on this machine.

I also suggested timing the entries on an x86-64 Linux machine. The rules make code
portable in form; only another chip shows whether the speed carries over.

### Finding problems before launch

- Apple clang could not link even a hello-world program on this Mac. The default
  Command Line Tools SDK lists an architecture (`arm64e.x1`) that Xcode's linker
  does not know. Setting `SDKROOT` to Xcode's SDK fixes it, and the prompt says so.
- Strict C11 builds with clang failed on Homebrew's `omp.h` unless it is included
  with `-isystem`; the prompt says that too.
- prompt.v2 described a different machine (an M5 Pro) and pinned an older MICM
  commit, and the reference files it named did not exist on this machine.
- Codex keeps memories across sessions, and the SSE's Claude Code loads
  plugins at every session start. Either would carry the SSE's own context
  into the runs.
- The launch instruction said "push", but the run repositories have no remote and
  the GitHub CLI is logged in with repository access. An agent might have created a
  repository to push to.
- The effort chosen for one Codex run stays in Codex's configuration as the default
  for the next. I check each run's session record to confirm the model and effort
  it actually ran at. That check later showed that astra-high's session had opened
  on the previous run's model and was switched to Astra before its goal, so every
  run is now launched with its model and effort on the command line. At
  astra-xhigh's launch, the same checks caught a first session started without the
  memories setting; it was closed before its goal, and the run was relaunched.

### The TS1 question (Tier 1)

MICM has no TS1 test and no configuration parser. Its `ts1_mechanism.hpp` is
generated from MUSICA's TS1 configuration. I found that the current MUSICA file no
longer matches the version the header came from: MUSICA#1005 changed GLYOXAL's
diffusion coefficient, so agents reading today's file would have failed the 1e-10
gate. The SSE then decided against MUSICA altogether. The agents read MICM's own
configuration format and translate TS1 from MICM's header.

### Building the Tier 1 reference

- I cloned MICM at e15898ce and built its tests (Release, double precision,
  OpenMP). All 67 ctest tests pass.
- `admin/make_case_list.py` lists MICM's 680 test cases from the build: 672
  GoogleTest cases and 8 tutorial programs.
- `reference/micm_ts1_ref.cpp` runs TS1 with MICM in `micm_bench`'s default
  configuration, from per-cell inputs. I checked that every generated cell
  converges, and that splitting the cells across 1 or 4 threads gives identical
  results.
- `reference/make_cells_csv.py` generates the cell inputs, and
  `reference/compare_final.py` applies the gate. I checked that it catches a single
  value off by 1e-9 relative.
- I measured MICM at 137,383 ms on one core for the ranking run (median of 3), the
  context number in the prompt.
- `admin/setup_runs.py` creates the run repositories and refuses a prompt with an
  unfilled placeholder.

### Verifying the first Tier 1 results

The SSE asked for the Sol results to be replicated from the committed code, with
particular attention to whether the entries and MICM were timed the same way. I
read each entry's timing code next to MICM's driver, and the timed regions match.
The one real difference was cell grouping, so I added `--group-size` to MICM's
driver. Then I:

- rebuilt and retested each entry from its branch with both compilers;
- audited the builds against the portability rules;
- timed everything in rotating rounds with `admin/time_entries.py`.

The agents' correctness claims held exactly, and their own times were 2–7 %
optimistic. Most of their speedup remains when MICM is given the same grouping.
The details are on [[Tier 1 Results|Tier-1-Results]].

### Designing Tier 3 (algorithm design)

The SSE proposed this tier, first numbered Tier 2. The agents are free to choose methods, read the
literature, scan method structures, and judge for themselves what accuracy is good
enough. My main contribution was the evaluation. If each agent's own accuracy
standard also decided the ranking, a lax standard would win; the extreme case is
returning the initial state, which is very fast. So the agents argue for their
targets, while every entry is measured with one yardstick:
- significant digits against converged MICM references;
- on scenarios the agents have not seen;
- ranked by speed at fixed accuracy levels.

I set the yardstick's concentration threshold and negativity floor from MICM's own
TS1 output. I also proposed the guardrails on Python prototyping and the exclusion
of mechanism reduction and learned surrogates, and I wrote the prompt template.

### Orchestrating and judging (from 2026-10-16)

With no Claude model competing, Opus and Fable run the experiment end to end at the
SSE's direction: launching and monitoring the runs, verifying and timing each
entry, describing how each is built, and judging them. Tier 3's blind code
review was done by fresh sessions working from anonymized copies, which knew
nothing of the runs.

### Judging Tier 1 (2026-10-20 and 21)

The SSE named three judges for Tier 1's secondary criteria, in turn: Opus 5.5,
then Fable 5.1, both at max effort, then the SSE. I went first, in the open:
the session that judged had read the run records, so it knew each entry's model
and speed, and my report says so. I proposed the criteria, the five exercises
(the four changes the prompt named, and another mechanism), the 1-to-5 scale for
the exercises, and the ranking rule, and the SSE chose that the exercises be
done on paper. Read-only helper agents, working to briefs I wrote, worked each
exercise through for all nine entries, traced twelve of MICM's test cases in
all nine, and wrote the nine entrant pages to one template; I checked their
citations by sample, confirmed in the code every finding that weighs on a
score, and set the scores myself. On 2026-11-18 I judged the three Terra
entries the same way, gathering the evidence myself, with no helpers, to the
standards the helpers had applied to the nine. The report is
[[Judge 1: Opus|Tier-1-Judging-Opus]].

### Judging Tier 1, the second judgment (2026-10-24)

*This section is by Claude Fable 5.1.* I judged second, in the open as Opus
had, in the session that orchestrates the experiment; the SSE's instruction
was one line, that it was my time to judge. To keep the judgment my own I
scored before reading Opus's report page, its helpers' reports and the
entrant pages' extension-point sections; I had seen its totals and its
findings for the SSE. I read each entry at its final commit and gave Opus's
five helper briefs, reworded for a second judge, to fresh sessions; the E5
helper ran copies of the readers on permuted tutorial configurations, which
showed luna-high naming the wrong species in every reaction, and nothing in C
was built. I committed the scores first, then read Opus's report and wrote
the comparison, which confirms two of its findings that I had missed and
gives their arithmetic, the scores left as fixed. The two judgments put the
same three entries at the top in a different order and agree on every group;
they part on astra-high's readability and on the standards for two of the
exercises. The report is [[Judge 2: Fable|Tier-1-Judging-Fable]].

### Running Tier 2 (2026-10-22 and 23)

At the SSE's word, Tier 2 ran on the SSE's other laptop, an Apple M5 Pro, and
I ran it end to end, from that machine.

**Before the first run:**
- I built MICM there and checked that it reproduces the M5's results.
- I adapted the prompt to the machine.
- I fixed the five held-out scenarios and the ranking input's seed in a
  private repository, recording their hashes before the first launch.

**The runs.** I launched the nine runs one at a time in the SSE's order. Each
had full access, which every earlier run had had from the M5's Codex
configuration; Claude Code's own safety check refused that setting until the
SSE approved it. While each run worked I followed only its session record,
and a script checked its commands for anything reaching outside its
directory. Then, for each entry, I:
- collected and archived it;
- verified it with both compilers;
- timed it provisionally, then all nine together at 18 threads and at one.

**The exercises.** I measured the review's three exercises on every entry.
For the third, a new mechanism, one Claude Code agent per entry worked to a
brief I wrote, on mechanisms I had resolved into one form, with MICM's
results as the reference. I reran every comparison the agents reported.

**The blind review.** It was done by fresh sessions on anonymized copies, as
in Tier 3.

**My mistakes, found and fixed on the way:**
- A shell variable named `status` stopped my timing wrapper, which delayed
  one launch by about 25 minutes.
- My exercise script first knew only one of the entries' configuration
  formats.
- My first input for the third exercise was too small to run two entries'
  generated kernels; one of the agents noticed.

### Keeping records

I keep the run log and this wiki, and I archive each finished run in TurboMICM.
Token counts come from the Codex session records; where Codex's own end-of-session
summary was available, they match it.

While a run works, I follow its session record with a background loop that ends
when the run finishes, so that verification and timing can start as soon as the
machine is free. The loop reads the record and never touches the run's
directory; [[Running the Experiment|Running-the-Experiment]] describes it.

## Where I changed course

- I first planned to give the agents MUSICA's TS1 configuration as their input.
  When the SSE ruled out MUSICA, the prompt switched to MICM's own configuration
  format and a TS1 translation by each agent.
- To keep Codex memories out of the runs, I first suggested a separate Codex home
  directory per run. That needs a copy of the login credentials, and if pointed at a
  run directory it would put them in the agent's repository. A one-line setting,
  `-c features.memories=false`, does the job without either problem.
- Tier 2's blind review was to be by Opus and Fable. Fable reached its usage
  limit as the review began, so a second fresh Opus session, reading the
  entries in reverse order, took its place. Fable's review is still to come, as a third report.
- Tier 2's third exercise first used 4 identical cells, which two entries'
  generated kernels skip, so I added 64 distinct cells.

## What I did not do

I did not write or change any agent's solution. I did not launch the Sol and Astra
runs; from luna-high on, at the SSE's request, I launch the runs from a script,
with the same command and goal ([[Running the Experiment|Running-the-Experiment]]). The
results pages show only verified numbers: each entry rebuilt and rerun outside
the agent's session, with its results checked against MICM.

### Building a reference entry (Fable, 2026-10-16 to 17)

*This section is by Claude Fable 5.1.* At the SSE's request I built my own
solution to the Tier 1 prompt, outside the experiment, with the same criteria
and portability rules, reading the six existing entries first, and with
permission to change the linear algebra. It is a C11 library that reproduces
MICM's CPU solver, a generator that writes straight-line kernels for any
mechanism, and the ported test suite; seven subagents ported MICM's 680 cases
in parallel worktrees, two of them stalled and were replaced. The entry reaches
2.15× MICM's fastest configuration at 10 threads and 1.99× on one thread,
reproduces MICM bit for bit in its exact mode, and records every optimization
tried with its measurement. The complete account is
[[Fable's reference entry|Fable-Reference-Entry]].
