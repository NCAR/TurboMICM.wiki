# Appendix: chemistry solver performance

Published results on how fast atmospheric-chemistry solvers run, and what makes
them fast. It is context for TurboMICM's speedups, and for
[[MICM's configurations|MICM-Configurations]]. A web-research agent gathered it
on 2026-10-15. The SSE's assistant then checked every link, arXiv identifier, and
DOI, and checked the numbers below against the papers. Claims that could not be
confirmed were left out.

## Summary

- **No MICM performance paper was found.** MICM's own CI charts, its
  `docs/performance.md`, and the 2023 SIParCS poster are on
  [[MICM configurations|MICM-Configurations]]. The January 2024 MUSICA newsletter
  reports only that MICM "now fully supports the TS1 gas-phase chemical
  mechanism", and compares it with CAM-chem's box model. The differences come
  from floating-point roundoff and the solvers: Rosenbrock in MICM, a single
  backward-Euler step in CAM-chem. The newsletter gives no timings.
- **Data layout has a large effect, and the best block is small.** For
  CAM4-Chem's Rosenbrock solver on CPUs, a block-interleaved layout (blocks of
  cells the width of the SIMD unit) was fastest with three compilers. The
  strided and fully interleaved layouts took 1.4 to 7.7 times as long. This is
  consistent with TurboMICM's finding that MICM runs fastest with vector8
  ordering.
- **Algorithmic levers in production models give tens of percent each:**
  - reusing the Jacobian and LU, about 2 times;
  - adaptive mechanism reduction, 30–40 %;
  - better step-size control, about 11 % of a whole run.
- **GPUs:** speedups are large against one CPU core, but modest against a full
  CPU node once data transfers count (1.3 to 1.75 times in the studies below).
- **Single precision:** cut GPU kernel time by 42–45 % in one EMAC study.

## Data layout and SIMD on CPUs

- **CAM4-Chem's Rosenbrock solver** (Sun, Fu, Drake, et al., *JAMES*, 2018,
  [doi:10.1029/2018MS001276](https://doi.org/10.1029/2018MS001276);
  [PDF](https://www.netlib.org/utk/people/JackDongarra/PAPERS/Sun-JAMES-2018.pdf)).
  - **Layouts:** relative to the block-interleaved layout, the strided layout,
    which corresponds to MICM's standard ordering, and the fully interleaved one
    took:
    - 1.42 and 2.89 times as long with GNU;
    - 1.75 and 6.95 times with Intel;
    - 1.54 and 7.68 times with PGI.
  - **Compiler and layout together:** the combinations differed by about 11
    times.
  - **Cost breakdown:** forming the Jacobian and the LU factorization and
    solve take roughly 70 % of the computation.
  - **GPU:**
    - a K20X ran 11.7 times faster than one CPU core for computation alone, and
      3.82 times with data transfers;
    - against 16 CPU cores it was at most 1.33 times faster.
  - **Solver choice:** in the companion dissertation
    ([TRACE, University of Tennessee](https://trace.tennessee.edu/utk_graddiss/4898)),
    ROS-2 runs about 2 times faster than CAM4-Chem's first-order implicit
    solver, "mainly due to the reuse of the Jacobian matrix and LU" within its
    two stages.
- **CBM-Z vectorized across grid points** (Wang et al., *GMD*, 2019,
  [doi:10.5194/gmd-12-749-2019](https://doi.org/10.5194/gmd-12-749-2019)).
  - **Design:** a gas-phase mechanism built for SIMD across grid boxes,
    targeting AVX-512.
  - **Module results:**
    - 1.75 and 6.62 times faster on a Broadwell CPU, depending on the
      compiler flags;
    - with `-fp-model fast=1`, the relative bias reached 0.025 % after 10 hours.
  - **In the chemistry-transport model:**
    - on Intel Xeon E5-2680, chemistry ran 3.32 times faster and the whole
      model 1.96 times;
    - on Xeon Gold 6132, 4.90 and 2.22 times.
- **Combustion chemistry**, same ideas:
  - *Rosenbrock solvers:* vectorizing across reactors made Rosenbrock and
    Runge–Kutta solvers 2.5–2.7 times faster on a Xeon CPU, and 4.7–4.9 times on
    a Xeon Phi (Stone, Alferman, and Niemeyer, *Comput. Phys. Commun.* 226,
    2018, [doi:10.1016/j.cpc.2018.01.015](https://doi.org/10.1016/j.cpc.2018.01.015),
    [arXiv:1608.05794](https://arxiv.org/abs/1608.05794)).
  - *Vectorized Jacobians:* on an AVX2 CPU, compared with OpenMP, vectorized
    sparse Jacobians were 6.63–9.44 times faster, and dense ones 3.03–4.23 times
    (Curtis, Niemeyer, and Sung, *Combust. Flame* 198, 2018,
    [doi:10.1016/j.combustflame.2018.09.008](https://doi.org/10.1016/j.combustflame.2018.09.008),
    [arXiv:1809.01029](https://arxiv.org/abs/1809.01029)).
- **Multicore KPP kernels for WRF-Chem and CMAQ** (Linford, Michalakes,
  Vachharajani, and Sandu).
  - *SC '09* ([doi:10.1145/1654059.1654067](https://doi.org/10.1145/1654059.1654067)):
    5.5 times faster in single precision and 2.7 times in double, against eight
    Xeon cores.
  - *IEEE TPDS* 23, 2011
    ([doi:10.1109/TPDS.2010.106](https://doi.org/10.1109/TPDS.2010.106)): over
    25 times faster than serial code, regularly, with a maximum of 41.1 times in
    single precision.

## Algorithmic levers in production models

- **Adaptive mechanism reduction** in GEOS-Chem (Shen et al., *GMD*, 2020,
  [doi:10.5194/gmd-13-2475-2020](https://doi.org/10.5194/gmd-13-2475-2020)).
  - **Setup:** KPP's Rosenbrock solver, 228 species and 724 reactions.
  - **Result:** chemical integration was 30–40 % cheaper, with accuracy better
    than 1 % and no error growth.
  - **Follow-up:** the KPP implementation is Lin et al., *JAMES*, 2023
    ([doi:10.1029/2022MS003293](https://doi.org/10.1029/2022MS003293)).
- **Step-size control** in EMAC's KPP Rosenbrock solvers (Dreger et al., *GMD*,
  2025, [doi:10.5194/gmd-18-4273-2025](https://doi.org/10.5194/gmd-18-4273-2025)).
  - **Function evaluations:** a second-order controller cut them by 43 % for
    gas-phase chemistry, 27 % for cloud chemistry, and 13 % for aerosol
    chemistry, and by up to 31 % in box-model tests.
  - **Whole run:** a one-year simulation needed 11.4 % (over 4,000 core-hours)
    less.

## GPUs

- **EMAC** (Alvanos and Christoudias, *GMD*, 2017,
  [doi:10.5194/gmd-10-3679-2017](https://doi.org/10.5194/gmd-10-3679-2017)).
  - **Setup:** KPP's three-stage Rosenbrock solver in CUDA; 155 species and 310
    reactions over 737,280 grid points. Chemistry is 70 % of the run time.
  - **Kernel:** 4.5 times faster on a Fermi GPU and 20.4 times on a Pascal GPU.
  - **Node to node:** the production comparison shows 1.75 times.
- **CAMP's linear solver** (Guzman Ruiz, Acosta, and Jorba, *Comput. Phys.
  Commun.* 302, 2024,
  [doi:10.1016/j.cpc.2024.109240](https://doi.org/10.1016/j.cpc.2024.109240),
  [arXiv:2405.17363](https://arxiv.org/abs/2405.17363)). A "Block-cells" layout
  on an NVIDIA GPU ran 35 times faster than one CPU thread, and 50 % faster
  than all 40 cores of the node. CAMP itself is described in Dawson et al.,
  *GMD*, 2022
  ([doi:10.5194/gmd-15-3663-2022](https://doi.org/10.5194/gmd-15-3663-2022)).
- **MESSy DWARF** (Kerkweg et al., *GMD*, 2025,
  [doi:10.5194/gmd-18-1265-2025](https://doi.org/10.5194/gmd-18-1265-2025)).
  Moving the kinetic solver for 108,360 grid boxes onto a node's four A100 GPUs
  cut the whole run time by factors of 2.36 and 4.21, for the smaller (MIM) and
  larger (MOM) mechanisms. The comparison is with the same node's two AMD EPYC
  CPUs.
- **TChem-atm** (Díaz-Ibarra et al., *GMD*, 2026,
  [doi:10.5194/gmd-19-1281-2026](https://doi.org/10.5194/gmd-19-1281-2026)):
  coupled gas and aerosol chemistry on CPUs and on NVIDIA and AMD GPUs, through
  Kokkos.

## Precision

- **Single precision on GPU** in EMAC (Sophocleous, Kirfel, Taraborrelli, and
  Christoudias, EGUsphere 2026, preprint under review,
  [doi:10.5194/egusphere-2026-2389](https://doi.org/10.5194/egusphere-2026-2389)).
  - **Kernels:** single-precision kernels ran 42–45 % faster, depending on the
    solver; the three-stage Rosenbrock went from 2.61 s to 1.83 s.
  - **Memory:** traffic between the L2 cache and DRAM fell by more than 63 %.
  - **Production runs:** chemical kinetics took about 30 % less time.
- **Earlier study:** Sophocleous and Christoudias, *Atmosphere* 13, 1418, 2022,
  "Reduced-precision chemical kinetics in atmospheric models"
  ([doi:10.3390/atmos13091418](https://doi.org/10.3390/atmos13091418)).

## The cost of the mechanism itself

CESM's Chemistry–Climate Working Group compared TS1 with the smaller TS4 (T4S)
in CAM-chem
([2024 slides](https://cesm.ucar.edu/sites/default/files/2024-06/2024cesmccwgtilmes.pdf)).
TS1 has 231 tracers and TS4 141, and TS4 is "30 % cheaper than TS1":
- TS1 costs 25K per simulated year and runs 2 years a day;
- TS4 costs 19K per simulated year and runs 4 years a day.

See [[Appendix: TS1 and T4S|Appendix-TS1-and-T4S]].

## Not found

- A MICM performance paper.
- Any reuse of the Jacobian across time steps, or Rosenbrock-W methods, in
  atmospheric chemistry.
- Any CPU study of block-diagonal sparse LU across cells.
