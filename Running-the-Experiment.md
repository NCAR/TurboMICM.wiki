# Running the Experiment

The runs execute in the run root, `/Users/fillmore/NSF-NCAR/ODE/benchmarks`, which
every prompt names as ROOT. Finished runs are archived in
[NCAR/TurboMICM](https://github.com/NCAR/TurboMICM).

This page covers Tier 1. Tier 2 differs in four ways:
- its runs work in `ODE/benchmarks/tier2/<run>`, each a clone of the run's own
  Tier 1 repository;
- Codex is launched with `--search`;
- the runs are long, overnight or more;
- entries are scored on scenarios.

See [[Tier 2 Design|Tier-2-Design]].

## Tier 1 one-time setup (done 2026-10-14)

1. **MICM.** `micm/` is a clone of MICM at e15898ce, configured with cmake: Apple
   clang (with `SDKROOT` set), Release, double precision, OpenMP through Homebrew's
   libomp, and `FETCHCONTENT_TRY_FIND_PACKAGE_MODE=NEVER` so that GoogleTest is
   built from source. All 67 ctest tests pass.
2. **Case list.** `admin/make_case_list.py` writes `reference/micm_cases.txt` from
   the build: 680 cases.
3. **Prompts.** `prompts/make_prompts.py` fills the template `prompt.v3`.
4. **Run directories.** `admin/setup_runs.py` makes each `<run>/` a git repository
   holding `PROMPT.md`. It refuses a prompt with an unfilled placeholder, and it
   leaves alone any run whose repository already has commits.

## Launching a Tier 1 run

For a Codex model (Luna, Sol, Astra):

    cd ~/NSF-NCAR/ODE/benchmarks/<run>
    codex -c features.memories=false -c model_reasoning_effort=<effort>

Choose the model with `-m <model>` or in Codex's model picker. The picker's choice
of model and effort persists in `~/.codex/config.toml`, so set the effort
explicitly for every run.

For a Claude model (Sonnet, Opus, Fable):

    cd ~/NSF-NCAR/ODE/benchmarks/<run>
    claude --model <model> --effort <effort>

Before the first Claude run, decide how to keep the SSE's own Claude Code
setup (plugins, hooks, memory) out of the session, as Codex memories are kept out
of the Codex runs.

Then give the session its one instruction:

    /goal read PROMPT.md and work until done, commit

The run repositories have no remote, so there is nothing to push. sol-high was
launched with "commit, push" and told mid-session not to push.

## Recording a run

When a session ends, add it to the run log,
[`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md) in
TurboMICM. Record the session's start and end, model and effort, final commit and
number of commits, the token usage line, the session id, and the agent's own
results. For a Codex run, the session record in `~/.codex/sessions/` confirms the
model and effort actually used. Then update [[Tier 1 Results|Tier-1-Results]].

## Collecting the solution

Tier 1 runs go on `runs/<model>/<effort>`; Tier 2 runs will go on
`tier2/<model>/<effort>`.

    cd ~/NSF-NCAR/TurboMICM
    git fetch ~/NSF-NCAR/ODE/benchmarks/<run> main:runs/<model>/<effort>
    git push origin runs/<model>/<effort>

The branch is the agent's repository unchanged, so its commit hashes match the run
log.

## Archiving the transcript

Each finished session's transcript is archived on TurboMICM's `transcripts`
branch. Codex keeps it in `~/.codex/sessions/<date>/rollout-*-<session id>.jsonl`.
`admin/archive_transcript.py` redacts the account identifiers in its header and
gzips it, leaving every other line unchanged:

    admin/archive_transcript.py ~/.codex/sessions/.../rollout-...-<id>.jsonl \
        transcripts/<run>.jsonl.gz

Commit the file to the `transcripts` branch (for example from a temporary
worktree of it), add it to that branch's README, and push. The branch stays apart
from `main` and the run branches: a transcript names the model, so it must stay
away from the blind review, and it shows every step, so it must stay away from
agents still running. Codex encrypts the models' reasoning, so the transcripts
have every message, tool call, and output, but not readable reasoning.

## Tier 1 repeat runs

    cd ~/NSF-NCAR/ODE/benchmarks
    python3 prompts/make_prompts.py --instance 2 sol-high
    python3 admin/setup_runs.py

This sets up run `sol-high-2`, whose solution goes on branch `runs/sol/high-2`.
Its prompt differs from sol-high's only in the run name.

## Verifying and timing Tier 1 entries

This is how the Sol entries were verified on 2026-10-15; see [[Tier 1 Results|Tier-1-Results]].

1. **Build from the commit.** Check out the run's branch from TurboMICM into a
   verification directory whose `micm/` and `reference/` link to the run root's,
   so the entry's Makefile finds them. Build it with each compiler, in a separate
   directory per compiler:

       git -C ~/NSF-NCAR/TurboMICM worktree add --detach <dir>/sol-high runs/sol/high
       cd <dir>/sol-high
       make env
       make cpu bench CC=clang OPTFLAGS="-O3 -DNDEBUG"
       make test-cpu CC=clang OPTFLAGS="-O3 -DNDEBUG"

   Count the `<id> PASS|FAIL|N/A` lines against `reference/micm_cases.txt`; every
   id must appear exactly once.
2. **Audit the build.** Check the compile and link commands (`make -n -B`), the
   libraries the benchmark links (`otool -L`), and the sources against the
   portability rules.
3. **Build MICM's driver with the same flags:**

       clang++ -std=c++20 -O3 -DNDEBUG -I micm/include -I micm/test/benchmark \
           reference/micm_ts1_ref.cpp -o micm_ts1_ref

4. **Time everything the same way** with
   [`admin/time_entries.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/time_entries.py),
   on an idle machine on AC power. Every program gets the same arguments and
   input, five rounds run in rotating order at 10 threads and at 1 thread, and
   every run's final state is checked against MICM's:

       admin/time_entries.py --input cells.csv --reference micm_final.csv --out DIR \
           micm=micm_ts1_ref "micm-g32=micm_ts1_ref --group-size 32" \
           sol-high=<dir>/sol-high/bin/ts1_bench_cpu ...

For the ranking itself, use a 10,000-cell input from an undisclosed seed, and
review the code blind, from copies stripped of branch and model names.
