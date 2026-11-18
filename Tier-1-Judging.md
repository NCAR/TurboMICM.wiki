# Tier 1 Judging

Tier 1's secondary ranking: the twelve entrants' **readability, maintainability,
and extensibility**, judged by three judges in turn: Claude Opus 5.5 at max
effort, then Claude Fable 5.1 at max effort, then the SSE. The primary
ranking, TS1 wall time measured by the SSE, is on
[[Tier 1 Results|Tier-1-Results]] and the [[Leaderboard]]; it is not part of
these scores, and neither is the correctness gate, which all twelve pass.

Each entrant has its own page, the same sections in the same order with the
same six diagrams: [sol-max](Entrant-sol-max), [astra-xhigh](Entrant-astra-xhigh),
[sol-xhigh](Entrant-sol-xhigh), [astra-max](Entrant-astra-max),
[sol-high](Entrant-sol-high), [terra-max](Entrant-terra-max),
[astra-high](Entrant-astra-high), [luna-xhigh](Entrant-luna-xhigh),
[terra-high](Entrant-terra-high), [terra-xhigh](Entrant-terra-xhigh),
[luna-max](Entrant-luna-max), and [luna-high](Entrant-luna-high).

## The judges

| Order | Judge | How | Status | Report |
|---:|---|---|---|---|
| 1 | Claude Opus 5.5, max effort | open: knew which model wrote each entry and how fast each is | reported, 2026-10-21; the three Terra entrants, 2026-11-18 | [Judge 1: Opus](Tier-1-Judging-Opus) |
| 2 | Claude Fable 5.1, max effort | open, in the orchestrating session; scored before reading Judge 1's report | reported on the first nine, 2026-10-24; the Terra entrants to come | [Judge 2: Fable](Tier-1-Judging-Fable) |
| 3 | The SSE | | to come | |

Each judge's report is a page of its own, so that a later judge can score
before reading an earlier one. A judge who wants to score independently should
read this page only down to [Results](#results).

**A change from the design.** [[Tier 1 Design|Tier-1-Design]] planned a blind
review by fresh Opus and Fable sessions working from anonymized copies. On
2026-10-20 the SSE chose instead three judges in turn, Opus first, and chose
that Opus judge in the open, in the session that orchestrates the experiment,
which had read the run records; it says so at the top of its report. The SSE
also chose that the extension exercises be done on paper, from the code as it
stands, with nothing built, as in Tier 3's review.

## The criteria

The three criteria are those of [[Tier 1 Design|Tier-1-Design]], defined as in
Tier 3's review ([[Tier 3 Results|Tier-3-Results]]) and adapted to a port:

1. **Readability:** can a scientific software engineer follow the solver and
   match it to MICM? The structure of the path TS1 takes, naming, the size of
   functions, comments where the mathematics or a correspondence with MICM
   needs one, and the documents (README.md, DESIGN.md, DECISIONS.md).
2. **Maintainability:** can the code be changed safely? The tests (are MICM's
   cases ported case by case, and does each case id stand for a check that
   runs?), the build and its warnings with both compilers, the separation of
   library, benchmark, and tooling, logic kept in two places (Python and C,
   or two integration paths), error handling, documents that match the code,
   and dead code.
3. **Extensibility:** how hard it is, as the code stands, to make the four
   changes that the Tier 1 prompt told every entrant the reviewers would try,
   and to use another mechanism. The prompt asked each DESIGN.md to say how to
   make those changes, so the exercises also check that guidance against the
   code.

## The exercises

Done on paper: for each entrant, every edit each change needs, with the files
and lines, the extension point it uses, and its hazards.

| | Exercise | For definiteness |
|---|---|---|
| E1 | Add a Rosenbrock parameter set | a four-stage method, RODAS3 (Sandu et al., 1997), selectable at run time beside MICM's sets |
| E2 | Replace the step-size controller | a PI controller (Gustafsson's, or Söderlind's H211b), which needs the previous step's error and size |
| E3 | Swap the linear solver | another solver for the stage systems, chosen at run time, without editing the integrator |
| E4 | Add a rate-constant type | k = A·exp(C/T)·(T/300)^B·(1 + D·P/101325), from MICM's configuration format through the Python reader and generator to the C rate evaluation, with a test |
| E5 | Use another mechanism | a mechanism in MICM's configuration format, such as a tutorial mechanism or a successor of TS1 |

Each exercise is rated 1 to 5 for ease, for the path the TS1 benchmark takes
as well as the general API:

| Rating | Meaning |
|---:|---|
| 5 | one place, through an existing run-time extension point (a table entry, an enum value, a function pointer), documented or obvious |
| 4 | a few edits in one module, no hidden coupling |
| 3 | several files, or a hidden limit or coupling: a fixed maximum, logic in both Python and C, or in two integration paths |
| 2 | invasive: the path TS1 takes hard-codes the current choice, or generated code must change too |
| 1 | needs restructuring |

## Scoring and ranking

- **Scores:** each entrant gets 1 to 10 on each criterion, with evidence cited
  by file and line: 9–10 exemplary, 7–8 good with minor issues, 5–6 adequate
  with real issues, 3–4 poor, 1–2 unacceptable. Extensibility is twice the
  mean of the five exercise ratings, kept to one decimal, so that the
  exercises' differences are not lost to rounding.
- **Ranking:** the three criteria weigh equally, so the total is out of 30.
  Entrants are ordered by total; a tie goes to the higher extensibility, then
  the higher maintainability; a tie that remains is reported as a tie.
- **The same evidence for every entrant:** line and function counts made with
  one rule (below); one fixed sample of twelve of MICM's test cases traced in
  every entrant; and each exercise worked through for all the entrants by the
  same reviewer, so that one standard applies. The three Terra entrants came
  later: Judge 1 counted, traced and worked the exercises for them itself, to
  the standards its helpers had applied to the nine.
- **Not scored:** speed, the correctness gate, and tokens. The secondary
  ranking is reported beside the primary one, not merged with it; combining
  them is for the SSE, the third judge.

## Evidence common to every entrant

### Code

Counted at each final commit from tracked files, with one rule for every
entrant: the C benchmark driver; C tests (`tests/`, `examples/`, and the ports
of MICM's tutorial programs wherever they live); the C library (the other C in
`src/` and `include/`); Python tests (`tests/`, and `tools/` scripts named
`test_*`, `run_tests*`, `check_*`, or `validate_*`); and the other Python,
the tooling. Function sizes are over the C library and benchmark, measured
from the opening line of a definition to its closing brace; layout differs
(some entrants put one statement per line, others several), so they compare
structure, not density. "Lines with a comment" counts the non-blank lines of
the library and benchmark that carry a comment.

| Entrant | C library and benchmark, lines | C functions | Median function, lines | Functions over 60 / 100 lines | The benchmark's integrator | Lines with a comment | Tests, lines | Python tooling, lines | Generated C for TS1, lines |
|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| sol-max | 2,292 | 113 | 9 | 4 / 3 | `chem_solve`, 79 lines | 1.7 % | 3,609 Python, 308 C | 384 | 21,407 |
| astra-xhigh | 3,312 | 214 | 7 | 5 / 2 | `chem_ros_solve`, 87 lines | 2.1 % | 6,573 C, 66 Python | 464 | 16,341 |
| sol-xhigh | 3,826 | 133 | 12 | 11 / 6 | `ck_solve_raw`, 133 lines | 1.0 % | 7,840 C, 78 Python | 381 | 1,840 |
| astra-max | 2,777 | 182 | 7 | 4 / 2 | `ch_solve`, 86 lines | 2.3 % | 3,666 Python, 386 C | 343 | 1,543 |
| sol-high | 3,034 | 188 | 6 | 6 / 3 | `integrate`, 104 lines | 3.3 % | 5,190 Python, 477 C | 328 | 1,651 |
| terra-max | 3,166 | 169 | 8 | 5 / 2 | `chem_solve`, 104 lines | 2.6 % | 5,755 C, 128 Python | 522 | 772 |
| astra-high | 3,596 | 252 | 7 | 5 / 1 | `chem_solve`, 80 lines | 3.9 % | 5,332 C, 271 Python | 325 | 6,459 |
| luna-xhigh | 5,267 | 190 | 10 | 12 / 7 | `chem_integrate_group_steps_with_parameters`, 207 lines | 2.0 % | 7,050 C, 332 Python | 504 | 3,328 |
| terra-high | 4,057 | 226 | 8 | 7 / 1 | `chem_rosenbrock_solve`, 134 lines | 4.3 % | 5,467 C, 539 Python | 385 | 23 long lines |
| terra-xhigh | 2,865 | 172 | 7 | 6 / 0 | `chem_rosenbrock_solve`, 75 lines | 2.3 % | 4,209 C, 151 Python | 366 | 3,703 |
| luna-max | 4,275 | 148 | 13 | 10 / 3 | `solve_group`, 154 lines | 0.3 % | 4,877 C, 151 Python | 505 | 950 |
| luna-high | 4,667 | 199 | 10 | 10 / 5 | `chem_rosenbrock3_solve_group_with_workspace`, 179 lines | 0.4 % | 5,445 C, 907 Python | 453 | 5,648 |

### The test sample

Twelve of MICM's 680 cases, chosen to cover the solver's numerics and its
supporting code, traced in every entrant: what decides each id's
verdict, and whether that check is MICM's. Grades: **F**, faithful (the same
scenario and assertions); **P**, partial (the same scenario, fewer or weaker
assertions); **S**, surrogate (a different or shared check stands in); **M**,
mapped only (the verdict comes from a list, with no check of its own); N/A.

| | Case |
|---|---|
| 1 | `analytical_rosenbrock_integration:AnalyticalExamples.Robertson` |
| 2 | `rosenbrock:RosenbrockSolver.RejectedStepAlphaMatchesInPlaceSolver` |
| 3 | `lu_decomposition_mozart_in_place:LuDecompositionMozartInPlace.RandomMatrixVectorOrdering` |
| 4 | `linear_solver_in_place:LinearSolverInPlace.DiagonalMarkowitzReorder` |
| 5 | `chapman_ode_solver:ChapmanMechanismHardCodedAndGeneral.factored_alpha_minus_jac` |
| 6 | `regression_test_rosenbrock_dforce_dy:RegressionRosenbrock.VectorJacobian` |
| 7 | `troe_rate_constant:TroeRateConstant.CalculateWithAllArguments` |
| 8 | `reaction_rate_store:ReactionRateConstantStore.SurfaceMissingDiffusionCoefficientThrows` |
| 9 | `state:State.SettingConcentrationsWithInvalidArguementsThrowsException` |
| 10 | `analytical_backward_euler:AnalyticalExamples.Oregonator` |
| 11 | `external_model_constraints:ExternalModelConstraints.DAESolveEnforcesConservation` |
| 12 | `rate_constants_user_defined_example_by_hand` (a tutorial program) |

Judge 1's grades for these cases are in
[its report](Tier-1-Judging-Opus#the-test-sample); a later judge can use the
same sample.

## Results

*A judge who wants to score independently should not read this section, or
the judges' pages, before scoring.*

Totals out of 30, the sum of readability, maintainability, and extensibility,
with each judge's rank in brackets: Judge 1's among the twelve it has scored,
Judge 2's among the nine it scored.

| Entrant | Judge 1: Opus | Judge 2: Fable | Judge 3: the SSE |
|---|---:|---:|---:|
| [astra-xhigh](Entrant-astra-xhigh) | 23.8 (1) | 23.2 (3) | |
| [terra-max](Entrant-terra-max) | 22.8 (2) | to come | |
| [sol-xhigh](Entrant-sol-xhigh) | 22.6 (3) | 23.4 (2) | |
| [astra-high](Entrant-astra-high) | 22.4 (4) | 24.8 (1) | |
| [astra-max](Entrant-astra-max) | 22.4 (5) | 21.4 (5) | |
| [sol-high](Entrant-sol-high) | 20.6 (6) | 23.0 (4) | |
| [sol-max](Entrant-sol-max) | 19.2 (7) | 20.0 (6) | |
| [terra-high](Entrant-terra-high) | 19.2 (8) | to come | |
| [terra-xhigh](Entrant-terra-xhigh) | 18.8 (9) | to come | |
| [luna-xhigh](Entrant-luna-xhigh) | 15.0 (10) | 15.4 (8) | |
| [luna-max](Entrant-luna-max) | 13.8 (11) | 16.2 (7) | |
| [luna-high](Entrant-luna-high) | 9.4 (12) | 9.4 (9) | |

astra-high and astra-max tie in Judge 1's total and extensibility;
astra-high ranks fourth on its higher maintainability. sol-max and terra-high
tie the same way, and sol-max ranks seventh on its higher maintainability.
Judge 1 scored the three Terra entrants on 2026-11-18, to the standard it had
applied to the nine, whose scores stand; Judge 2 has not yet scored them. Judge 1's scores by
criterion and its reasons are on [Judge 1: Opus](Tier-1-Judging-Opus), with
findings for the SSE that bear on the primary gate. Judge 2's are on
[Judge 2: Fable](Tier-1-Judging-Fable), which also compares the two
judgments of the first nine, by their ranks among those nine: the same three
entrants lead in both, in a different order,
sol-high and astra-max exchange ranks 4 and 5, and the two Luna entries at 7
and 8 swap. How the three judges' verdicts combine,
and how the secondary ranking combines with the primary one, is for the SSE to
decide.
