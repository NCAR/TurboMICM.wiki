# Running the Experiment

The runs execute in the run root, `/Users/fillmore/NSF-NCAR/ODE/benchmarks`, which
every prompt names as ROOT. Finished runs are archived in
[NCAR/TurboMICM](https://github.com/NCAR/TurboMICM).

## One-time setup (done 2026-10-14)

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

## Launching a run

For a Codex model (Terra, Sol, Astra):

    cd ~/NSF-NCAR/ODE/benchmarks/<run>
    codex -c features.memories=false -c model_reasoning_effort=<effort>

Choose the model with `-m <model>` or in Codex's model picker. The picker's choice
of model and effort persists in `~/.codex/config.toml`, so set the effort
explicitly for every run.

For a Claude model (Sonnet, Opus, Fable):

    cd ~/NSF-NCAR/ODE/benchmarks/<run>
    claude --model <model> --effort <effort>

Before the first Claude run, decide how to keep the experimenter's own Claude Code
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
model and effort actually used. Then update [[Results]].

## Collecting the solution

    cd ~/NSF-NCAR/TurboMICM
    git fetch ~/NSF-NCAR/ODE/benchmarks/<run> main:runs/<model>/<effort>
    git push origin runs/<model>/<effort>

The branch is the agent's repository unchanged, so its commit hashes match the run
log.

## Repeat runs

    cd ~/NSF-NCAR/ODE/benchmarks
    python3 prompts/make_prompts.py --instance 2 sol-high
    python3 admin/setup_runs.py

This sets up run `sol-high-2`, whose solution goes on branch `runs/sol/high-2`.
Its prompt differs from sol-high's only in the run name.

## Grading (planned)

For each entry, on an idle machine:

1. Build it, then run `make test-cpu` with `CC=clang` and with `CC=gcc-15`. Every
   non-N/A case must pass.
2. Make a 10,000-cell input with `reference/make_cells_csv.py` and an undisclosed
   seed. Run MICM (`micm_ts1_ref`) and the entry, built with each compiler, and
   compare their final states with `reference/compare_final.py`.
3. Check the portability rules: the sources, the Makefile's flags, and the linked
   libraries.
4. Time the clang build five times on the same input, and rank by the median.
5. Review the code blind, from copies stripped of branch and model names.
