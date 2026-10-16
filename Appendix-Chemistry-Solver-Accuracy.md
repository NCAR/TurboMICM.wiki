# Appendix: chemistry solver accuracy

How accurate do atmospheric-chemistry solvers need to be? This collects what
production models ask of their solvers, how solver error compares with the
model's other errors, and the benchmarks and metrics behind them. It is context
for Tier 3's accuracy levels of 2 and 3 significant digits; see
[[Tier 3 Design|Tier-3-Design]].

A web-research agent gathered it on 2026-10-15. The SSE's assistant then
checked every link, read the tolerances directly in the models' source code,
confirmed every DOI in Crossref, and checked the numbers against the papers.
Claims that could not be confirmed were left out.

## Summary

- **Production solvers ask for 0.05–1 % relative accuracy per step, most often
  1e-3.** Their absolute tolerances are tiny, so the control is effectively
  relative.
- **1 % is the stated norm.** Dreger et al. (2025) call it "the maximal error
  that is usually accepted (1 %)". Tolerances are large "because other
  uncertainties in Earth system models are considered to be larger".
- **Changing the solver moves results by about a part per billion of ozone.**
  The changes found were about 1 ppb of global-mean surface ozone in E3SM, and
  up to 5 ppb of regional bias in CAM4-Chem. No study was found that varies the
  tolerance alone and reports the change in global ozone or OH.
- **Other errors are larger:**
  - rate constants and photolysis give about 10 % in the ozone burden and 16 %
    in OH;
  - operator splitting gives up to 10 %;
  - ACCMIP's models spread by about ±7 % in the ozone burden.
- **MICM's default absolute tolerance is unusually loose.** It is 1e-3 mol m⁻³
  for every species, about 24 ppm at sea-level pressure, above every trace gas,
  so for trace species MICM's default error control is absolute and loose.
  Production models' absolute tolerances are about 1e-20 to 1e-17 mol m⁻³
  (GEOS-Chem, WRF-Chem) or about 4e-12 (CMAQ's ROS3).

## Tolerances in production models

Read from the models' code or documentation:

| Model | Solver | Relative tolerance | Absolute tolerance | Source |
|---|---|---|---|---|
| GEOS-Chem 14.8 | KPP Rosenbrock; RODAS3.1 the default since 14.8.0 | 0.5e-2 by default, per species | 1e-2 molec cm⁻³ by default, per species | [`fullchem_mod.F90`](https://raw.githubusercontent.com/geoschem/geos-chem/main/GeosCore/fullchem_mod.F90), [CHANGELOG](https://raw.githubusercontent.com/geoschem/geos-chem/main/CHANGELOG.md) |
| CAM-chem, WACCM | backward Euler with Newton iteration | 1e-3; 1e-4 for Ox or O3, NO, NO2, NO3, HNO3, HO2NO2, N2O5, OH, and HO2 | none | [`mo_imp_sol.F90`](https://raw.githubusercontent.com/ESCOMP/CAM/cam_development/src/chemistry/pp_none/mo_imp_sol.F90) |
| WRF-Chem (KPP) | ROS3, for every mechanism | 1e-3 ("1e-2 means two digits") | 1 | [`module_wkppc_constants.F`](https://raw.githubusercontent.com/wrf-model/WRF/master/chem/KPP/module_wkppc_constants.F), [`kpp_ctrl_default.inc`](https://www2.mmm.ucar.edu/wrf/tmp/friendly/WRFV3.12feb.export/chem/KPP/inc/kpp_ctrl_default.inc) |
| WRF-Chem CBM-Z | Rodas3 | 1e-3 | 10 molec cm⁻³ | [`module_cbmz.F`](https://www2.mmm.ucar.edu/wrf/tmp/friendly/WRFV3.12feb.export/chem/module_cbmz.F) |
| CMAQ | SMVGEAR; ROS3 | 1e-3; 1e-3 | 1e-9 ppm; 1e-7 ppm | [CMAQ 4.4 solver notes](https://cmascenter.org/cmaq/documentation/4.4/CHEM_SOLVER_NOTES.txt) |
| CMAQ | EBI (CB6r5), fixed 2.5-minute steps | 5e-4; 1.0 for 10 fast species | none | [`hrinit.F`](https://raw.githubusercontent.com/USEPA/CMAQ/main/CCTM/src/gas/ebi_cb6r5_ae7_aq/hrinit.F), [`hrdata_mod.F`](https://raw.githubusercontent.com/USEPA/CMAQ/main/CCTM/src/gas/ebi_cb6r5_ae7_aq/hrdata_mod.F) |
| EMAC | KPP Ros3 (gas) and Rodas3 (scavenging); Rodas3 (aerosol) | 1e-2; 1e-3 for aerosol | 10 cm⁻³; 1 cm⁻³ for aerosol | Dreger et al. (2025) |
| UKCA | ASAD backward Euler (Newton–Raphson) | convergence threshold 1e-4 | none | Esentürk et al. (2018) |
| MICM (`e15898ce`) | three-stage Rosenbrock (default) | 1e-6 (double); 1e-5 (float) | 1e-3 mol m⁻³ for every species, unless set per species | `state.hpp`, `solver_builder.inl` |

Notes on the table:
- **GEOS-Chem:** per-species tolerances have been read from
  `species_database.yml` since 14.5.0, and dummy species get an absolute
  tolerance of 1e25. In 14.2.0, its relative tolerance was changed "from 0.5e-3
  back to 0.5e-2 to address model slowdown"
  ([PR #1815](https://github.com/geoschem/geos-chem/pull/1815),
  [issue #1814](https://github.com/geoschem/geos-chem/issues/1814)).
- **CAM-chem's test is Newton convergence,** |forcing| ≤ ε·|solution|, with at
  most 11 iterations. It is not a truncation-error estimate.
- **CMAQ's notes** call EBI "somewhat less accurate", with "the largest
  inaccuracies … at low concentrations". They also warn that "tightening the
  tolerances unnecessarily can reduce computational efficiency without
  substantially altering model predictions".
- **MICM** scales each error by atol + rtol·max(|y|, |ynew|) and takes the
  root mean square over every cell and species of a state.
- **KPP** rejects relative tolerances at or below 10 times the machine epsilon
  ([`rosenbrock.f90`](https://raw.githubusercontent.com/KineticPreProcessor/KPP/main/int/rosenbrock.f90)).
  Its integrators are "very efficient in the low to medium accuracy regime
  (relative errors ∼10⁻² … 10⁻⁵)" and preserve the linear invariants, that is,
  mass ([KPP documentation](https://kpp.readthedocs.io/en/3.0.2/tech_info/07_numerical_methods.html)).

## How much the solver changes the results

- **CAM4-Chem** (Sun et al., *JAMES* 9, 2017,
  [doi:10.1002/2016MS000863](https://doi.org/10.1002/2016MS000863)): switching
  from the first-order implicit solver to ROS-2, at the same 1800 s step,
  reduced the positive surface-ozone bias by up to 5.2 ppb in the eastern
  United States in summer.
- **E3SM** (Chien and Fu, EGUsphere 2026, preprint,
  [doi:10.5194/egusphere-2026-1451](https://doi.org/10.5194/egusphere-2026-1451)):
  ROS2 instead of the default implicit solver changed global-mean surface ozone
  by at most 1.03 ppb, with no drift over a year. At a 180 s step it cut the
  cost of chemistry integration by about 33 %.
- **EMAC** (Dreger et al., *GMD* 18, 2025,
  [doi:10.5194/gmd-18-4273-2025](https://doi.org/10.5194/gmd-18-4273-2025)):
  at relative tolerance 1e-2, changing only the step-size controller changed
  ozone by "well below 1 % across the whole globe", less than the tolerance
  itself.
- **GEOS-Chem with a reduced mechanism** (Shen et al., *GMD* 13, 2020,
  [doi:10.5194/gmd-13-2475-2020](https://doi.org/10.5194/gmd-13-2475-2020)):
  - OH, ozone, and sulfate stayed within 0.3 % (relative root mean square);
  - NO₂ was within 1–2 %, reaching 1–10 % at high latitudes, "still well
    within other systematic sources of errors".

## Competing errors

- **Rate constants and photolysis** (Newsome and Evans, *ACP* 17, 2017,
  [doi:10.5194/acp-17-14333-2017](https://doi.org/10.5194/acp-17-14333-2017)).
  Uncertainty in 60 inorganic rate constants and photolysis rates gives:
  - 10 % in the tropospheric ozone burden;
  - 11 % in surface ozone;
  - 16 % in OH;
  - 16 % in the methane lifetime.

  These are "larger than the spread between models in recent model
  intercomparisons".
- **Wider parameter uncertainty** (Wild and Ryan, *ACP* 26, 2026,
  [doi:10.5194/acp-26-2255-2026](https://doi.org/10.5194/acp-26-2255-2026)):
  about 13 % in the ozone burden and 18 % in the methane lifetime (1σ).
- **Model spread:** ACCMIP models put the present-day ozone burden at 337 ± 23
  Tg (Young et al., *ACP* 13, 2013,
  [doi:10.5194/acp-13-2063-2013](https://doi.org/10.5194/acp-13-2063-2013); see
  also Naik et al., 2013, on OH,
  [doi:10.5194/acp-13-5277-2013](https://doi.org/10.5194/acp-13-5277-2013)).
  Within CESM2, GEOS-Chem and CAM-chem chemistry give tropospheric ozone
  "usually within 5 ppb", through different processes (Lin et al., *ACP* 24,
  2024, [doi:10.5194/acp-24-8607-2024](https://doi.org/10.5194/acp-24-8607-2024)).
- **Operator splitting:**
  - Splitting strategies differ by at most 10 % (Santillana, Zhang, and
    Yantosca, *J. Comput. Phys.* 305, 2016,
    [doi:10.1016/j.jcp.2015.10.052](https://doi.org/10.1016/j.jcp.2015.10.052),
    [arXiv:1505.02835](https://arxiv.org/abs/1505.02835)). Evaluating
    chemistry at the end of the step is more accurate, and the splitting error
    is "eclipsed" by the advection scheme's spatial error.
  - Lengthening the operator step from 5 to 60 minutes raises the error in NOx,
    ozone, CO, and inorganic aerosol more than fivefold. Coarsening the grid
    from 2° × 2.5° to 4° × 5° raises it tenfold (Philip, Martin, and Keller,
    *GMD* 9, 2016,
    [doi:10.5194/gmd-9-1683-2016](https://doi.org/10.5194/gmd-9-1683-2016)).

## Benchmarks and metrics

- **Sandu et al. (1997)**, Part I (*Atmos. Environ.* 31, 3151,
  [doi:10.1016/S1352-2310(97)00059-9](https://doi.org/10.1016/S1352-2310%2897%2900059-9),
  [record](https://authors.library.caltech.edu/records/wbx07-tym26)).
  - Sparse implicit solvers are often more efficient than explicit ones,
    "particularly when approximately two or more figures of accuracy are
    required".
  - Sparse RODAS was "most competitive in the 1 % error region".
  - TWOSTEP was the best explicit solver "when less than 1 % accuracy is aimed
    at".
- **Sandu et al. (1997), Part II** (*Atmos. Environ.* 31, 3459,
  [doi:10.1016/S1352-2310(97)83212-8](https://doi.org/10.1016/S1352-2310%2897%2983212-8),
  [record](https://ir.cwi.nl/pub/10743/)): Rosenbrock solvers, including RODAS3
  and ROS3, which were developed for the benchmark. MICM's three-stage
  Rosenbrock comes from this line of work. The test problems are listed in the
  [benchmark README](https://people.cs.vt.edu/~asandu/Software/Benchmark/README.benchmark).
- **Significant digits in GEOS-Chem** (Henze, Hakami, and Seinfeld, *ACP* 7,
  2007, [doi:10.5194/acp-7-2413-2007](https://doi.org/10.5194/acp-7-2413-2007)):
  SDA = −log₁₀(max over species of a relative RMS error). The authors ran the
  Rosenbrock solver "at tolerance levels that yield an SDA of ∼1.0 as the
  standard setting".
- **KPP:** Damian et al., *Comput. Chem. Eng.* 26, 2002
  ([doi:10.1016/S0098-1354(02)00128-X](https://doi.org/10.1016/S0098-1354%2802%2900128-X));
  Sandu and Sander, *ACP* 6, 2006
  ([doi:10.5194/acp-6-187-2006](https://doi.org/10.5194/acp-6-187-2006)).
  Its solvers in GEOS-Chem: Eller et al., *GMD* 2, 2009
  ([doi:10.5194/gmd-2-89-2009](https://doi.org/10.5194/gmd-2-89-2009)).
- **EBI accuracy** (Xu et al., *ACP* 25, 2025,
  [doi:10.5194/acp-25-9431-2025](https://doi.org/10.5194/acp-25-9431-2025)),
  against a Gear solver.
  - *Day 1:* the mean error stayed below 4 % and the largest below 15 %.
  - *Day 3:* it decayed to 0.1–1 %.
  - *Cost:* EBI cut chemistry time by 73–90 %.
- **Other views:**
  - ASIS (Cariolle et al., *GMD* 10, 2017,
    [doi:10.5194/gmd-10-1467-2017](https://doi.org/10.5194/gmd-10-1467-2017))
    targets "the moderate precision required for atmospheric applications".
  - UKCA's quasi-Newton work (Esentürk et al., *GMD* 11, 2018,
    [doi:10.5194/gmd-11-3089-2018](https://doi.org/10.5194/gmd-11-3089-2018))
    uses a solver convergence threshold of 1e-4.
- **Positivity** (Sandu, *J. Comput. Phys.* 170, 2001,
  [doi:10.1006/jcph.2001.6750](https://doi.org/10.1006/jcph.2001.6750)):
  "unconditional positivity restricts the order of a traditional method to
  one". A projection step keeps mass and positivity instead.

## Reduced precision

- **Single precision** (Sophocleous and Christoudias, *Atmosphere* 13, 2022,
  [doi:10.3390/atmos13091418](https://doi.org/10.3390/atmos13091418)), on seven
  mechanisms:
  - 1.5–3 times fewer integration steps;
  - accuracy within 1 %;
  - half the memory;
  - up to 2 times less simulation time.

  The paper notes that Earth-system models can spend up to 85 % of their
  computing on chemical kinetics.
- **Single precision on GPU** in EMAC (Sophocleous et al., EGUsphere 2026,
  preprint, [doi:10.5194/egusphere-2026-2389](https://doi.org/10.5194/egusphere-2026-2389)):
  total species mass within 0.004 % of the double-precision CPU reference, with
  differences only in depleted tracers.
- **Floor:** MICM's default relative tolerance in single precision is 1e-5, and
  KPP refuses relative tolerances near FP32's machine epsilon.

## What this suggests for Tier 3

This is the SSE's assistant's interpretation, not a finding of the sources.
- **Two digits (1 %)** is the accuracy the field calls acceptable.
- **Three digits (0.1 %)** matches the relative tolerance most production
  solvers request per step. It is at least ten times below the competing errors
  above.
- **A requested tolerance is not achieved accuracy.** EMAC at relative tolerance
  1e-2 kept ozone well within 1 %, and MICM's default reaches about 4.6 digits on
  TS1. So Tier 3 measures digits against converged references, not tolerances.
- **The scoring floor:** Tier 3 counts species at or above 1e-14 mol m⁻³, about
  6,000 molecules cm⁻³.

## Not found

- A study that varies only the solver tolerance and reports the change in global
  ozone, OH, or methane lifetime.
- A published argument for 0.1 % accuracy, or for more than three digits.
- The current default tolerances of UKCA and CMAQ's ROS3, located in code.
- A quantified mass error from clipping negative concentrations.
- Single-precision studies in CAM-chem, GEOS-Chem, or CMAQ.
