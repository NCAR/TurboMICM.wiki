# Running the Experiment

The runs execute in the run root, `/Users/fillmore/NSF-NCAR/ODE/benchmarks`, which
every prompt names as ROOT. Finished runs are archived in
[NCAR/TurboMICM](https://github.com/NCAR/TurboMICM).

This page covers Tier 1. Tier 3 differs in five ways:
- its runs work in `ODE/benchmarks/tier3/<run>`, each a clone of the run's own
  Tier 1 repository;
- Codex is launched with `--search`, by the launch script's Tier 3 mode (see
  [Tier 3 launches](#tier-3-launches));
- the runs are long, overnight or more;
- the solutions go on `tier3/<model>/<effort>`;
- entries are scored on scenarios.

See [[Tier 3 Design|Tier-3-Design]]. Tier 2 runs on another machine; its
differences are in [Tier 2 runs](#tier-2-runs) ([[Tier 2 Design|Tier-2-Design]]).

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

The SSE launched the Sol and Astra runs by hand, as below. From luna-high on,
Claude Code takes the same steps from a script; see
[Launching from a script](#launching-from-a-script-luna-runs-on).

For a Codex model (Luna, Sol, Astra):

    cd ~/NSF-NCAR/ODE/benchmarks/<run>
    codex -m <model> -c model_reasoning_effort=<effort> -c features.memories=false

Give the model and the effort on the command line, every time:
- Codex's model picker saves its choice in `~/.codex/config.toml`, where it
  becomes the next session's default.
- Picking a model after the session has started leaves the first model's base
  instructions in the session. astra-high opened on gpt-6.1-sol, the previous
  run's model, and was switched to gpt-6-astra before its goal. Its record keeps
  Sol's base instructions and adds Astra's in a model-switch message; every turn
  ran on gpt-6-astra.
- `-c features.memories=false` keeps Codex's memories of other sessions out of
  the run. The SSE's `config.toml` turns memories on for other work.
- `--yolo` is not needed, because `config.toml` already grants full access with
  no approval prompts, and it does not turn memories off.

Then give the session its one instruction:

    /goal read PROMPT.md and work until done, commit

The run repositories have no remote, so there is nothing to push. sol-high was
launched with "commit, push" and told mid-session not to push.

## Checks at launch

Before the session starts:
- `codex --version`. Each run's harness version goes in the run log: 0.162.1
  through astra-high, 0.163.0 from astra-xhigh through the Luna runs, and
  0.169.0 for Terra.
- The run directory is untouched: a git repository with no commits, whose only
  file is `PROMPT.md`, identical to `prompts/<run>.txt`.
- No `CLAUDE.md` or `AGENTS.md` exists in the run root, in any directory above it,
  or in `~/.codex/`. The harnesses would load them into the session.
- Nothing else from the experiment is running.

Once the goal is given:
- The `codex` process's command line (`ps`) carries the model, the effort, and
  `features.memories=false`, and its working directory (`lsof -d cwd`) is the run
  directory.
- The session record, `~/.codex/sessions/<date>/rollout-<time>-<session id>.jsonl`,
  confirms the rest. Its first line, `session_meta`, gives the working directory,
  the Codex version, and the model whose base instructions the session started
  with. Every `thread_settings_applied` and `turn_context` event gives a model and
  an effort, and no developer message contains `<model_switch>`.

At astra-xhigh's launch, these checks found a first session started with
`codex --yolo`, without the memories setting. It was closed before its goal and
left no session record, and the run was relaunched with the command above.

## Launching from a script (Luna runs on)

From luna-high on, Claude Code launches each run, at the SSE's request, with
[`admin/launch_codex_run.sh`](https://github.com/NCAR/TurboMICM/blob/main/admin/launch_codex_run.sh):

    admin/launch_codex_run.sh luna-high gpt-6-luna high

It is the same interactive Codex session on the same subscription, started with
the same command and given the same goal; only the hands at the keyboard change.
The script:

1. **Checks** the run directory, the prompt, and the instruction files as in
   [Checks at launch](#checks-at-launch), and that no other Codex session is
   running. If any check fails, it stops without launching.
2. **Starts a detached tmux session** named after the run, on a tmux server of
   its own, from an empty environment (`env -i`). The session runs the SSE's
   login shell in the run directory, which sets up the SSE's usual environment,
   so nothing from Claude Code reaches Codex. The only Claude Code variable Codex
   sees, `CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN`, comes from the SSE's own shell
   profile and was there in the SSE's launches too. The one difference an agent
   could notice is `TERM_PROGRAM=tmux`.
3. **Drives the Codex screen,** typing with `tmux send-keys` and reading with
   `tmux capture-pane`. It types the standard command, accepts the trust prompt
   for the new run directory, waits for the composer, types the goal, checks it
   on screen, and submits it. On any screen it does not expect, such as an offer
   to update Codex, it stops and prints the screen.
4. **Verifies** the new session record and the process, as in the checks above,
   and prints the record's path and the process id for monitoring.

The SSE can watch, or take over, at any time with
`tmux -L turbomicm attach -t <run>`. As with a launch by hand, a question from the
agent or a usage-limit stop waits until someone attaches.

Every launch, by hand or by script, shows one warning at start: with `-c`
options, Codex runs "without the shared background server", in embedded mode.
That changes nothing for the run.

The method was tested on 2026-10-16, before luna-high, with gpt-6-luna on a
throwaway repository and a one-line task.

## Tier 3 launches

Tier 3 runs are launched with the same script, in its Tier 3 mode:

    admin/launch_codex_run.sh --tier3 sol-xhigh gpt-6.1-sol xhigh

It differs from a Tier 1 launch in three ways:
- **The checks** expect an untouched clone, as `tier3/admin/setup_runs.py` makes
  it: HEAD at the Tier 1 commit the prompt names, no remote, and nothing changed
  or added but `PROMPT.md`, which must match `tier3/prompts/<run>.txt`.
- **The command** adds `--search`, which gives the model Codex's live web search
  for the literature. In the session record, each search and each page opened is
  an item of kind `web.search`.
- **The tmux session** is named `tier3-<run>`:
  `tmux -L turbomicm attach -t tier3-sol-xhigh`.

The script's check of the status line now looks for the model's own name. The
earlier check looked for "GPT-6-", which every Sol launch would have failed,
since Sol is GPT-6.1-Sol; the Sol runs of Tier 1 were launched by hand.

The Tier 3 mode was tested on 2026-10-18, before sol-xhigh, with gpt-6.1-sol at
low effort on a throwaway repository and a one-line task that needed web search.
The session searched, opened two pages, committed, and ended with DONE.

## Tier 2 runs

Tier 2 runs on a second laptop, an Apple M5 Pro (6 Super and 12 Performance
cores, 24 GB, macOS 26.7.1, Command Line Tools 27 without Xcode). Tiers 1 and 3
ran on the SSE's other Mac, the Apple M5 that the rest of this page describes.
It differs from a Tier 1 run in these ways:
- **The run root** is `/Users/dfillmor/NSF-NCAR/ODE/benchmarks/tier2`, with
  links `micm/` and `reference/` to the Tier 1 root's, and its own `scenarios/`.
  The Tier 1 root's `micm/` is MICM at e15898ce built on this machine on
  2026-10-22, as in [Tier 1 one-time setup](#tier-1-one-time-setup-done-2026-10-14),
  with MICM's CMake finding libomp itself (`brew --prefix libomp`). All 67 ctest
  tests pass, its case list is identical to the M5's, and its TS1 result
  matches the M5's byte for byte.
- **The toolchain** is Homebrew's, in `~/homebrew` (installed without
  administrator rights, so not `/opt/homebrew`): tmux 3.8, GCC 15.3.0
  (`gcc@15`, built from source, since Homebrew's bottles need the default
  prefix), and libomp 23.1.3. Every Tier 1 Makefile names
  `/opt/homebrew/opt/libomp`, so each agent repoints its own; the prompt says
  so. Apple clang links here with or without `SDKROOT`.
- **Each run directory**, `tier2/<run>`, is a copy of the run's Tier 1
  repository at its final commit, made by `tier2/admin/setup_runs.py` from
  TurboMICM's `runs/<model>/<effort>`: branch `main` with the Tier 1 history,
  no remote, no tags, and `PROMPT.md`.
- **The launch** is `admin/launch_codex_run.sh --tier2 <run> <model> <effort>`:
  the Tier 3 checks plus no tags, no `--search`, and the tmux session
  `tier2-<run>`. On this machine the script waits for the login shell's prompt
  before typing (the SSE's shell starts `ssh-add` for a smart card; a PIN prompt
  would get Ctrl-C, never a PIN), and waits for Codex's status line. Every
  launch passes `-c approval_policy=never -c sandbox_mode=danger-full-access`:
  full access with no approval prompts, which every Tier 1 and Tier 3 session
  had from the M5's Codex configuration and the M5 Pro's does not set (the
  SSE's approval, 2026-10-22); the record check requires both on every turn.
  Another Codex session stops the launch unless the SSE allows it to run
  alongside (`ALLOW_CODEX_PIDS`), as for the SSE's own session in another
  project at astra-max's launch.
- **Collection** is `admin/collect_tier2.sh <run> <rollout.jsonl>`, once
  `admin/run_state.py` reports the run done. The script:
  - quits Codex and closes the tmux session;
  - checks that the working tree is clean;
  - fetches the branch to `tier2/<model>/<effort>` and pushes it;
  - archives the transcript as `transcripts/tier2/<run>.jsonl.gz`, with its
    row in the branch's README.

  While a run worked, `admin/progress.py` and `admin/scan_commands.py`
  followed its record read-only. The second lists any command that reaches
  outside the run directory and its inputs.
- **Verification** is `admin/verify_tier2.py`: both compilers' clean builds,
  timed, with the generated C's size; the 680 cases; the Tier 1 TS1 gate; the
  specialized TS1 benchmark against MICM to 1e-10, on the seed-2026 cells and
  the undisclosed ranking input; `make test-specialized`; the day-night gate on
  the five disclosed and five undisclosed scenarios (10 digits overall and 9 per
  species against MICM at relative 1e-6, absolute 1e-15, 32-cell groups); and
  the audit, generated C included.
- **Timing** is `admin/time_tier2.sh`, which runs `admin/time_entries.py` on
  the undisclosed ranking input.
  - **The idle wait:** before timing, 10 checks a minute apart: no Codex
    record written in 10 minutes, the processes' CPU under one core, and AC
    power.
  - **While it times:** the script runs under `caffeinate` and writes a
    one-minute load audit.
  - **Provisional sessions:** each entry but the last had one at 18 threads,
    when it was verified.
  - **The ranking:** one session timed all nine together at 18 threads, and
    then one at one thread. Each entry ran its specialized benchmark, its
    generic solver, and (at 18 threads) its Tier 1 commit, built here with its
    OpenMP flags on the make command line, beside MICM's default, MICM with
    32-cell groups, and MICM's fastest configuration.
  - `admin/rank_tier2.py` makes the ranking table. No Tier 2 time is compared
    with a time from the M5.
- **The exercises** the prompt promised reviewers were measured on every
  entry:
  - (a) and (b): `admin/tier2_exercises.py`;
  - (c): MUSICA's v0 Chapman and Carbon Bond 5, resolved by
    `admin/v0_to_canonical.py`, with MICM's results from a header that
    `admin/micm_header.py` writes, run through each entry by one Claude Code
    agent per entry, with no change to the entry.
- **The blind review:** two fresh `claude -p` sessions at max effort
  (`tier2/review/run-review.sh`), on copies anonymized by
  `admin/anonymize_tier2.py` and labeled A to I at random. Their tools were
  read-only; the key stayed outside the review folder until both reports were
  in.

## Monitoring a run

A running session is followed only through its session record, read-only.
Nothing touches the run directory while the agent works.

Under `/goal`, Codex works in turns. Each turn ends with a `task_complete` event
that carries the agent's summary, and the goal starts the next turn at once: in
the finished runs' records, within the same second every time. The record has no
event of its own for a finished goal, and no finished run's record was silent
for more than about 3 minutes. So a run counts as finished when its last event
is `task_complete` and the record has been idle for 10 minutes.
[`admin/run_state.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/run_state.py)
tests this, and a shell loop runs it once a minute until the run reaches a
terminal state:

    until admin/run_state.py <rollout.jsonl> <codex pid>; do sleep 60; done

| State | Condition |
|---|---|
| `DONE` | The last event is `task_complete`, and the record has been idle for 10 minutes. |
| `ERROR` | The last event is an error or an abort, and the record has been idle for 10 minutes. |
| `EXITED` | The `codex` process has ended. |
| `STALLED` | The record has been idle for 40 minutes, whatever its last event. |

Each check reads the end of the record and tests that the process exists (signal
0, which sends nothing), in a fraction of a second. Claude Code runs the loop in
the background, capped at 8 hours, and is notified when it exits. It then reads
the agent's last message and checks the run's repository for a final commit and a
clean working tree, before recording, collecting, verifying, and timing the run.

## Recording a run

When a session ends, add it to the run log,
[`admin/runs.md`](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md) in
TurboMICM. Record the session's start and end, model and effort, final commit and
number of commits, the tokens, the session id, and the agent's own results. For a
Codex run, the session record in `~/.codex/sessions/` gives the start (its first
event), the end (its last `task_complete`), the model and effort of every turn,
and the tokens: the last `token_count` event's `info.total_token_usage`, whose
total is input − cached input + output. Then update
[[Tier 1 Results|Tier-1-Results]].

## Collecting the solution

Tier 1 runs go on `runs/<model>/<effort>`, Tier 2 runs on `tier2/<model>/<effort>`,
and Tier 3 runs on `tier3/<model>/<effort>`.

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

Every finished entry is verified this way; the Sol entries were the first, on
2026-10-15 (see [[Tier 1 Results|Tier-1-Results]]).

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

   MICM's other 23 configurations are built from a generated copy of the
   driver by
   [`admin/micm_configs.sh`](https://github.com/NCAR/TurboMICM/blob/main/admin/micm_configs.sh).
5. **Compare times only within one session.** The machine's speed drifts: MICM
   on one thread took 137.4 s on 2026-10-14 and 144.6 s on 2026-10-15. So a new
   entry is timed in the same rotating rounds as MICM and the earlier entries,
   never against numbers from another session. On one thread, the entries'
   repeated runs spread by 0.3 % or less and MICM's by 1–4 %; on ten threads,
   the M5's mixed Super and Efficiency cores spread runs by 5–10 %.

For the ranking itself, use a 10,000-cell input from an undisclosed seed.
Tier 3's code review was blind, from copies stripped of branch and model names;
Tier 1's secondary criteria are judged by three judges in turn
([[Tier 1 Judging|Tier-1-Judging]]).
