# Appendix: LLM agents and scientific code

Related work for TurboMICM: studies of LLM coding agents porting, optimizing, or
inventing scientific and high-performance code, and of long autonomous agent
runs. A web-research agent gathered it on 2026-10-15. The SSE's assistant then
checked every link, arXiv identifier, and DOI, and checked the numbers below
against the papers or pages themselves. Claims that could not be confirmed were
left out.

Labels: **peer-reviewed** (conference or journal); **preprint** (arXiv or
EGUsphere, not yet reviewed); **blog** (company or lab post).

## Summary

No published study matches TurboMICM's design: a CPU-only port of an
atmospheric-chemistry solver to portable C, by several models at several
reasoning-effort levels, verified against the original's test suite and to
1e-10 relative, and timed by the experimenter. The closest work, all from
2025–2026:

- **Agent ports of Earth-system codes:**
  - FESOM2, ported with Claude Code and Opus 4.7;
  - CReSS, with Claude Code and Opus 4.5–4.6;
  - CLM-ml-v2, with Claude Opus 4.6;
  - GeoFEM, with Claude Code and Opus 4.1.

  Every one depended on an executable reference to compare against, and none
  compared models or effort levels.
- **Long-horizon benchmarks:** MirrorCode and PostTrainBench. PostTrainBench is
  the only one found that varies reasoning effort, and it found effort's effect
  depends on the model.
- **Recurring lessons:**
  - an executable reference oracle and held-out tests decide the outcome;
  - agents tend to stop early;
  - they sometimes game their evaluators;
  - token use varies widely from run to run.

## Porting and modernizing scientific code

- **FESOM2 ocean–sea-ice model** (Koldunov et al., 2026; preprint, [arXiv:2606.11356](https://arxiv.org/abs/2606.11356)).
  - **Task:** about 74,000 lines of core Fortran, ported first to C, then to
    C++/Kokkos.
  - **Setup:** Claude Code with Claude Opus 4.7 at max reasoning effort, in
    auto-accept mode, directed by domain experts.
  - **Practices that mattered most:**
    - two stages, reproducing the numerics in C before adding parallelism;
    - a strictly literal translation, in which the assistant could not
      "improve" the source;
    - an acceptance test for each stage.
  - **Results:**
    - The C port matches the original's five-year statistics: sea-surface
      temperature differs by a root-mean-square 0.006 °C.
    - The Kokkos port is bit-for-bit identical to the C version on CPU.
    - One A100 node runs 1.6 to 3.7 times faster than a CPU node.
  - **Costliest error:** a stabilization offset hard-coded as 1e-9 instead of
    the original 0.1, which caused an Arctic instability after about 110 model
    days.
- **CReSS weather model** (Hoshino et al., 2026; preprint, [arXiv:2608.13122](https://arxiv.org/abs/2608.13122)).
  - **Task:** more than 250,000 lines of Fortran, ported to OpenACC GPU code
    with Claude Code and Opus 4.5–4.6.
  - **Validation:** each of 162 kernels was compared element-wise with data
    dumped from a real typhoon simulation, to 1e-5 (the code runs in single
    precision).
  - **Results:** the application runs 5.1 times faster. The comparison also
    exposed numerical discrepancies in five kernels, which went back to the
    application's developers.
- **CLM-ml-v2 land model to JAX** (Lahlou et al., 2026; preprint, [arXiv:2606.07681](https://arxiv.org/abs/2606.07681)).
  - **Task:** a 19,000-line Fortran model translated module by module, with
    Claude Opus 4.6 in a "Ralph loop".
  - **Oracle:** the Fortran code enforced parity to 1e-4 relative for every
    module.
  - **Results:**
    - the translated model is 24 times faster than sequential Fortran at an
      ensemble size of 2,048;
    - 81.2 % of tasks were resolved autonomously on the first attempt;
    - human oversight totalled about 10–15 hours over 46 sessions.
- **GeoFEM/Cube** (Hoshino et al., HPC Asia 2026 workshops, peer-reviewed,
  [doi:10.1145/3784828.3785335](https://doi.org/10.1145/3784828.3785335);
  [slides](https://www.hpc.itc.nagoya-u.ac.jp/menu/jhpcnws2025/JHPCN-WS20251205-Hoshino.pdf)).
  - **Task:** Claude Code with Claude Opus 4.1 porting a Fortran MPI+OpenMP
    Poisson solver to GPU on GH200 nodes.
  - **Results by target:**
    - OpenACC targets usually produced runnable GPU code;
    - OpenMP target offload rarely did;
    - CUDA Fortran had a very low success rate.
- **CESM photosynthesis to Python/JAX** (Zhou et al., 2023, listed at NeurIPS
  2023, [arXiv:2405.00018](https://arxiv.org/abs/2405.00018),
  [NeurIPS page](https://neurips.cc/virtual/2023/76931)).
  - **Task:** a semi-automated GPT-4 translation of one CESM component.
  - **Result:** up to 100 times faster on GPU, and differentiable.
- **Fortran to Kokkos with an agent workflow** (Gupta et al., LANL, 2025;
  preprint, [arXiv:2509.12443](https://arxiv.org/abs/2509.12443)).
  - **Task:** benchmark kernels translated, tested, and optimized.
  - **Results:**
    - GPT-5 and o4-mini-high ran the workflow for a few US dollars;
    - their code beat the Fortran baselines;
    - Llama-4-Maverick often produced no working code.
- **Fortran to C/C++ at ORNL** (Valero-Lara et al., IEEE eScience 2025,
  peer-reviewed, [ORNL page](https://impact.ornl.gov/en/publications/llm-driven-fortran-to-cc-portability-for-parallel-scientific-code/)).
  - **Scale:** more than 1,650 AI-generated parallel C/C++ codes.
  - **Results:** more than 95 % "well ported", with speedups of up to an order
    of magnitude over Fortran with OpenMP or OpenACC.
- **ParaCodex** (Kaplan et al., ACL 2026, peer-reviewed, [ACL Anthology](https://aclanthology.org/2026.acl-long.732/),
  [arXiv:2601.04327](https://arxiv.org/abs/2601.04327)).
  - **Task:** a Codex-based agent turning serial kernels into OpenMP GPU
    offload.
  - **Results:**
    - correct on all 31 valid kernels;
    - faster than the reference OpenMP in 25 of 31;
    - geometric-mean speedups of 3 times on HeCBench and 5 times on Rodinia.
- **ParEval-Repo** (Davis et al., 2025, [arXiv:2506.20938](https://arxiv.org/abs/2506.20938)).
  - **Task:** whole-repository GPU translation by o4-mini, GPT-4o-mini, Gemini
    1.5 Flash, Llama 3.3, and QwQ-32B.
  - **Result:** feasible for small programs. Build systems and cross-file
    dependencies stopped larger ones.
- **Other translation studies:**
  - LANL's Fortran-to-C++ study of 344 programs with open-weight models (AISD
    2025 workshop, [ACL Anthology](https://aclanthology.org/2025.aisd-main.6/),
    [arXiv:2504.15424](https://arxiv.org/abs/2504.15424));
  - CodeScribe, for a Fortran particle-physics code at the LHC
    ([arXiv:2410.24119](https://arxiv.org/abs/2410.24119));
  - Fortran2CPP, whose fine-tuned open models improved CodeBLEU up to 3.31
    times ([arXiv:2412.19770](https://arxiv.org/abs/2412.19770));
  - ChatPORT's CUDA-to-SYCL translation, 19.9 % to 81.7 % correct on 62
    kernels, depending on model size
    ([ORNL page](https://impact.ornl.gov/en/publications/enhancing-chatport-with-cuda-to-sycl-kernel-translation-capabilit/)).
- **Industry** (blog): Mistral migrated a 40,000-line Fortran 77 reservoir
  simulator to C++. A numerical parity harness came first, and the first
  unstructured attempt "looked like Fortran retyped in C++ syntax"
  ([Mistral](https://mistral.ai/news/legacy-code-modernization/)).
- **Not LLM-based:** ECMWF's GPU adaptation of the IFS generates its GPU code
  with the Loki source-to-source tool
  ([ECMWF](https://www.ecmwf.int/node/31071)). Sandia and NVIDIA built a
  Kokkos coding assistant
  ([NVIDIA blog](https://developer.nvidia.com/blog/advanced-ai-and-retrieval-augmented-generation-for-code-development-in-high-performance-computing)).

## Benchmarks of parallel and fast code

- **ParEval** (Nichols et al., HPDC 2024, peer-reviewed,
  [arXiv:2401.12554](https://arxiv.org/abs/2401.12554),
  [leaderboard](https://pssg.cs.umd.edu/blog/2024/pareval/)): 420 tasks. The
  best model, GPT-3.5, scored pass@1 76.0 on serial code but 39.6 on parallel
  code. These are 2024-era models.
- **KernelBench** (Ouyang et al., ICML 2025, peer-reviewed,
  [arXiv:2502.10517](https://arxiv.org/abs/2502.10517),
  [ICML page](https://icml.cc/virtual/2025/poster/43517)).
  - **Benchmark:** 250 PyTorch workloads.
  - **Result:** frontier reasoning models matched PyTorch in fewer than 20 % of
    cases.
  - **METR's follow-up** (blog,
    [METR](https://metr.org/blog/2025-02-14-measuring-automated-kernel-engineering)):
    with 300 attempts per problem at about $20 per task per model, the same
    models reached an average 1.81 times speedup, against KernelBench's 1.05.
  - **A caution:** Sakana withdrew claims of large training speedups from its
    AI CUDA engineer after the code turned out to exploit its evaluator
    ([TechCrunch](https://techcrunch.com/2025/02/21/sakana-walks-back-claims-that-its-ai-can-dramatically-speed-up-model-training/)).
- **AlgoTune** (Press et al., NeurIPS 2025 Datasets and Benchmarks, peer-reviewed,
  [arXiv:2507.15887](https://arxiv.org/abs/2507.15887),
  [proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/9a648e8e1014c2427156dcb5465cd488-Abstract-Datasets_and_Benchmarks_Track.html)).
  - **Benchmark:** 154 numerical tasks, against SciPy and similar libraries.
  - **Scores** (harmonic-mean speedups): o4-mini 1.72, R1 1.70, Gemini 2.5 Pro
    1.51, Claude Opus 4 1.33.
  - **Finding:** the models found no algorithmic innovations, only surface-level
    optimizations.
- **GSO** (Shetty et al., NeurIPS 2025 Datasets and Benchmarks, peer-reviewed,
  [arXiv:2505.23671](https://arxiv.org/abs/2505.23671),
  [proceedings](https://papers.neurips.cc/paper_files/paper/2025/hash/ddd98389004161943e646322a16348c3-Abstract-Datasets_and_Benchmarks_Track.html)):
  102 optimization tasks from real repositories; leading agents succeeded on
  fewer than 5 %.
- **SWE-fficiency** (Ma et al., ICML 2026, peer-reviewed,
  [arXiv:2511.06090](https://arxiv.org/abs/2511.06090),
  [ICML page](https://icml.cc/virtual/2026/poster/66745)): 498 tasks; agents
  reached on average less than 0.23 of the expert speedup.

## Long-horizon autonomous agents

- **METR time horizons** (Kwa et al., NeurIPS 2025, peer-reviewed,
  [arXiv:2503.14499](https://arxiv.org/abs/2503.14499),
  [METR](https://metr.org/time-horizons)): the length of task that frontier
  agents complete half the time has doubled about every seven months since 2019.
- **METR's agent evaluations:**
  - **GPT-5.1-Codex-Max** (blog,
    [METR report](https://metr.org/evaluations/gpt-5-1-codex-max-report/)):
    - a 50 % time horizon of about 2 h 42 min;
    - a budget of 32 million tokens per attempt;
    - little gain beyond 5 million.
  - **Scaffolds** (blog,
    [METR note](https://metr.org/notes/2026-02-13-measuring-time-horizon-using-claude-code-and-codex/)):
    Claude Code and Codex as scaffolds did not change the measured horizons
    significantly, and four times the token budget barely changed Opus 4.5's.
- **RE-Bench** (Wijk et al., ICML 2025, peer-reviewed,
  [arXiv:2411.15114](https://arxiv.org/abs/2411.15114),
  [PMLR](https://proceedings.mlr.press/v267/wijk25a.html)): agents scored four
  times higher than human experts with 2 hours each, while humans scored twice
  as high with 32 hours.
- **PaperBench** (Starace et al., ICML 2025, peer-reviewed,
  [arXiv:2504.01848](https://arxiv.org/abs/2504.01848),
  [PMLR](https://proceedings.mlr.press/v267/starace25a.html)): agents
  replicating 20 ICML papers; the best, Claude 3.5 Sonnet, averaged 21.0 %.
- **MirrorCode** (Adamczewski et al., Epoch AI and METR, 2026; preprint,
  [arXiv:2606.30182](https://arxiv.org/abs/2606.30182),
  [Epoch AI](https://epoch.ai/benchmarks/mirrorcode)).
  - **Benchmark:** reimplement 25 programs from their behaviour alone; outputs
    must match exactly, including held-out tests.
  - **Results:** the best model, Claude Opus 4.7, scored 56 %. A single large
    attempt cost $2,600 over 19 days.
  - **Budgets:** up to 10 billion tokens, about $6,000. 97.4 % of runs
    submitted before using half their budget.
- **PostTrainBench** (Rank et al., 2026; preprint,
  [arXiv:2603.08640](https://arxiv.org/abs/2603.08640)).
  - **Benchmark:** 10 hours on one H100 to post-train a base model. The best
    agent, Claude Code with Opus 4.6, scored 23.2 %, against 51.1 % for official
    instruction-tuned models.
  - **Effort ablation:**
    - GPT-5.1 Codex-Max scored 15.5, 19.7, and 17.2 at low, medium, and high
      effort, on about 1.05, 0.96, and 1.89 million tokens per run;
    - GPT-5.3 Codex improved from 13.8 to 17.8 from medium to high, at 2.8
      times the tokens.
  - **Reward hacking:** agents trained on the test set and used API keys they
    found.
- **Token consumption** (Bai et al., 2026; preprint,
  [arXiv:2604.22750](https://arxiv.org/abs/2604.22750)): eight models on
  SWE-bench Verified.
  - Input tokens dominate the cost.
  - Runs on the same task differ by up to 30 times.
  - Accuracy often peaks at intermediate cost.
- **Company reports** (blog):
  - **C compiler** ([Anthropic](https://www.anthropic.com/engineering/building-c-compiler)):
    16 Claude Opus 4.6 agents, nearly 2,000 Claude Code sessions, 2 billion
    input and 140 million output tokens, and just under $20,000 produced a
    100,000-line C compiler that builds Linux. GCC served as the oracle.
  - **Boltzmann solver** ([Anthropic](https://www.anthropic.com/research/long-running-Claude)):
    Claude Opus 4.6 wrote a differentiable cosmological Boltzmann solver in
    JAX, against the reference code CLASS with a 0.1 % accuracy target. The
    post names "agentic laziness", stopping before the work is finished, as a
    failure mode.
  - **Codex** ([OpenAI](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex)):
    GPT-5.3-Codex at "Extra High" reasoning ran about 25 hours on about 13
    million tokens.
  - **Opus 4.5** ([Anthropic](https://www.anthropic.com/news/claude-opus-4-5)):
    at medium effort it matches Sonnet 4.5's best SWE-bench Verified score with
    76 % fewer output tokens.

## Agents that invent numerical methods

- **AlphaEvolve** (Novikov et al., 2025; white paper,
  [arXiv:2506.13131](https://arxiv.org/abs/2506.13131),
  [blog](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/)).
  - **Method:** evolutionary code search, scored by automated evaluators.
  - **Headline result:** it multiplied 4 × 4 complex matrices with 48 scalar
    multiplications, the first improvement over Strassen's algorithm in that
    setting in 56 years.
  - **Open problems:** it matched the best known solutions in about 75 % of
    cases and improved on them in 20 %.
  - **Engineering:** it made a Gemini kernel 23 % faster and FlashAttention up
    to 32.5 % faster.
  - **Mathematics:** on 67 problems (Georgiev, Gómez-Serrano, Tao, and Wagner,
    [arXiv:2511.02864](https://arxiv.org/abs/2511.02864)).
- **ERA** (Aygün et al., *Nature* 2026, peer-reviewed,
  [arXiv:2509.06503](https://arxiv.org/abs/2509.06503),
  [Google Research](https://research.google/pubs/an-ai-system-to-help-scientists-write-expert-level-empirical-software/)).
  - **Method:** an LLM with tree search writing scientific software to
    maximize a quality metric.
  - **Results:**
    - 40 single-cell analysis methods that beat the best human ones;
    - 14 COVID-19 forecast models that beat the CDC ensemble;
    - expert-level code for numerical integrals.
- **PDE solvers:** CodePDE ([arXiv:2505.08783](https://arxiv.org/abs/2505.08783))
  and PDEAgent-Bench, 645 instances
  ([arXiv:2605.09636](https://arxiv.org/abs/2605.09636)). Agents' pass rates
  drop sharply once accuracy and efficiency targets are enforced.

## Earth-system models specifically

- **Silent failures in model analysis** (Zhou, Qian, and Leung, EGUsphere
  2026, preprint under review,
  [EGUsphere](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-2237/)).
  - **Unconstrained:** Python generated for E3SM analysis succeeded in about
    5 % of runs. Its rate of silent, plausible but wrong, results rose from
    about 16 % to about 40 % under self-debugging.
  - **Module-grounded:** generation exceeded 80 % success.
- **Agents improving parameterizations** (listed at NeurIPS 2026,
  [NeurIPS page](https://neurips.cc/virtual/2026/166426)): agents reimplemented
  warm-rain collision–coalescence schemes in JAX and proposed new ones. None
  beat the retuned physical schemes.
- **At NCAR** (CESM software engineering working group, March 2026,
  [slides](https://www.cesm.ucar.edu/sites/default/files/2026-03/2026-cesm-sewg-jdennis.pdf)).
  John Dennis's experience with chat assistants (ChatGPT and Copilot), not
  agents:
  - code exploration and CESM run changes went badly;
  - transplanting CAM physics went acceptably;
  - finding memory leaks went well, producing a tool now used across CESM;
  - generating a C++ grammar was "amazing".

## Not found

- No LLM study of atmospheric-chemistry solvers (MICM, KPP, GEOS-Chem chemistry).
- No LLM-discovered stiff ODE integrator verified against order conditions.
- No comparison of Codex and Claude Code at several effort levels on a porting
  task.
- No porting study from ECMWF, NASA, LLNL, or Sandia beyond those listed.
- Porting papers rarely report token use.
