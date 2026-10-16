# Appendix: TS1, T4S, and the MOZART mechanisms

TurboMICM's benchmark mechanism is MOZART-TS1, the chemistry of CESM2's CAM-chem.
This appendix collects background on that mechanism: what its name means, how it
relates to its successors TS2 and T4S, how large each is, and which versions MICM
and MUSICA ship. The sources are listed at the end.

## What the names mean

MOZART (Model for Ozone and Related chemical Tracers) is the family of chemistry
mechanisms used in CESM's CAM-chem and WACCM. NCAR ACOM's naming convention is
"T = Troposphere; S = Stratosphere; MLT = Mesosphere and Lower Thermosphere; MA =
Middle Atmosphere".
- **Number:** the tropospheric chemistry variant:
  - T1, a comprehensive troposphere;
  - T2, T1 plus detailed terpene oxidation;
  - T3, T1 plus speciated higher alkanes;
  - T4, simpler tropospheric VOCs.
- **Decimal:** an update. T1.1 added NOx-dependent secondary organic aerosol
  (VBS), and T1.2 moved to the JPL19 rate recommendations, in CAM from tag
  `cam6_3_095` on.
- **Older and newer names:** older names put the domain first (TS1, TS2,
  TSMLT1); newer names put the tropospheric variant first (T1S, T4S, T1MA). So
  TS1 is T1S, TSMLT is T1MA, and the mechanism MUSICA calls TS4 is T4S.

## The mechanisms

| Mechanism | Also called | What it is | Used in |
|---|---|---|---|
| T1S | TS1 | T1 with comprehensive stratospheric chemistry and full sulfur chemistry (Emmons et al., 2020) | CESM2.0 and 2.1, default CAM-chem mechanism |
| T1.1 | TS1.1 | adds NOx-dependent VBS secondary organic aerosol (Jo et al., 2020) | default in CESM2, per ACOM |
| T1.2 | TS1.2 | TS1 with JPL19 reaction rates | CAM `cam6_3_095` on; MICM's and MUSICA's TS1 |
| TS2 | T2 in the troposphere | TS1 with expanded isoprene and terpene oxidation: five terpene surrogates (APIN, BPIN, LIMON, MYRC, BCARY) instead of two (Schwantes et al., 2020) | CESM2.2 |
| TS3 | T3 | speciated higher alkanes: the surrogate BIGALK split into NBUTANE, ISOBUTANE, NPENTANE, IPENTANE, and C6ALKANES | under development, per ACOM (2020) and the UCAR wiki |
| T4S | TS4 in MUSICA | T4 with comprehensive stratospheric chemistry, no odd fluorine, and hydrocarbons above C3 simplified; "full chemistry for climate simulations" | CESM3 |
| T1MA | TSMLT, TSMLT1 | T1 with the middle atmosphere: stratosphere, mesosphere, and lower thermosphere | WACCM (CMIP6) |
| SO | | specified oxidants, with greenhouse gases | listed with the CESM3 mechanisms |

TS2 "greatly reduces" CAM-chem's high bias in surface ozone over the eastern
United States (ACOM, 2019 and 2020). In 2020, ACOM was also developing "a simpler
mechanism, similar to MOZART-2, which will be suitable for climate simulations".
T4S fits that description: the UCAR wiki calls it "full chemistry for climate
simulations, with simpler tropospheric VOCs than T1".

## Sizes

Counts differ by source. Versions differ, and some sources count gas-phase
species, others every transported tracer (aerosols included), and others MICM
species and reactions.

| Mechanism | ACOM page: species | CESM3 beta slides: tracers, reactions | MUSICA configuration: species, reactions |
|---|---:|---:|---:|
| T1 | 179 | | |
| T1S (TS1) | 216 | 231, 528 | 210, 547 (TS1.2) |
| T2 | 265 | | |
| T3 | 216 | | |
| T4 | 100 | | |
| T4S | 134 | 141, 364 | 126, 379 |
| T1MA (TSMLT) | 225 | 234, 583 | |
| SO | | 31, 12 | |

ACOM's 2019 report gives TS1 as 151 gas-phase species.

## T4S against T1S in CESM3

At the AMWG winter meeting, Shawn Honomichl, Simone Tilmes, and Rebecca Buchholz
compared the two mechanisms in CESM3 beta runs. The title slide is dated 5
February 2024; the file's name and folder are dated 2025.
- **Expectation:** T4S would bring lower cost, faster-running simulations, and
  similar chemistry, budgets, and biases. It may be the better choice if that
  holds and the excluded species are not needed.
- **Setup:** `cesm3_0_beta02`, free running, ne30pg3, 93 levels with an 80 km
  top, CAM7 physics, MAM5 aerosols, 1980–2015. A third run, T4Sr2, used
  `cesm3_0_beta04`, with updated dust tuning and a moving-mountain gravity-wave
  scheme.
- **Cost:**
  - T1S ran 2.7 simulated years per day on 26 nodes (31,876 PE-hours per
    simulated year at its default 28 nodes);
  - T4S ran 3.9 simulated years per day on 24 nodes (18,569 PE-hours per
    simulated year at its default 26 nodes).

  "T4S ~ 1.4 times faster than T1S"; "T4S is approximately 40% cheaper and
  faster than T1S". These are whole-model figures, not the chemistry alone.
- **Results:** species compare well and the two share the same biases. The
  largest differences are Southern Hemisphere upper-troposphere and
  lower-stratosphere ozone (10 %) and the secondary organic aerosol burden
  (26 %).
- **Stability:** the T4S run needed its time step (`se_nsplit`) adjusted a
  couple of times.

An earlier CESM Chemistry–Climate Working Group talk
([June 2024 slides](https://cesm.ucar.edu/sites/default/files/2024-06/2024cesmccwgtilmes.pdf))
gives TS1 231 tracers and TS4 141, and calls TS4 "30 % cheaper than TS1":
- TS1 costs 25K per simulated year and runs 2 years a day;
- TS4 costs 19K per simulated year and runs 4 years a day.

## In MICM and MUSICA

- **MICM:** its benchmark TS1 is
  [`test/benchmark/ts1_mechanism.hpp`](https://github.com/NCAR/micm/blob/e15898ce/test/benchmark/ts1_mechanism.hpp).
  [`import_ts1.py`](https://github.com/NCAR/micm/blob/e15898ce/test/benchmark/import_ts1.py)
  generates it from MUSICA's TS1 configuration, named
  `MZ327_TS1.2_20230307`: TS1 at the T1.2 update.
  - It has 210 species and 547 reactions: 361 Arrhenius, 123 photolysis, 31
    Troe, 19 user-defined, and 13 surface.
  - This is the TS1 of all three of TurboMICM's tiers.
- **MUSICA:** [`configs/v1`](https://github.com/NCAR/musica/tree/main/configs/v1)
  holds `ts1/ts1.json`, the same TS1.2. Since 2026-10-15
  ([NCAR/musica#1085](https://github.com/NCAR/musica/pull/1085)) it also holds
  [`ts4/ts4.json`](https://github.com/NCAR/musica/tree/main/configs/v1/ts4),
  named `MZ386_TS4_20260121`: T4S.
  - It has 126 species and 379 reactions: 248 Arrhenius, 84 photolysis, 24 Troe,
    14 surface, 8 user-defined, and 1 ternary chemical activation, a reaction
    type TS1 does not use.
  - It shares 117 species with TS1, drops 93, and adds 9: ISOPO2, NDEP, O2_1D,
    O2_1S, SOAE, SOAG, TERP, soa_a1, and soa_a2.
- **Formats:** MUSICA's files use the v1 mechanism-configuration format. MICM's
  tutorial configurations, which the Tier 1 agents' readers parse, use the
  older CAMP format (`camp-files` and `camp-data`, in JSON or YAML), and the
  agents translated TS1 from MICM's C++ header.
  MICM has no T4S header. Running the entries on T4S, for example to test that
  they are mechanism-generic, would need a v1-format reader or a generated T4S
  header.

## Earlier MOZART versions

| Version | Species (ACOM page) | Reference |
|---|---:|---|
| MOZART-1 | 46 | Brasseur, Hauglustaine, et al., JGR, 1998 |
| MOZART-2 | 59 | Horowitz et al., JGR, 2003 |
| MOZART-3 | 108 | Kinnison et al., JGR, 2007 |
| MOZART-4 | 83 | Emmons et al., 2010 |

ACOM's 2019 report instead gives 63 species for MOZART-2 and 85 gas-phase
species for MOZART-4. It also explains that MOZART-3's stratosphere was combined
with MOZART-4 and coupled to CAM to create CAM-chem.

## Sources

- NCAR ACOM, [MOZART](https://www2.acom.ucar.edu/facility/mozart): the naming
  convention, the mechanism list, and species counts.
- NCAR ACOM annual reports:
  [2019, MOZART chemistry mechanisms development](https://www2.acom.ucar.edu/lab-annual-report/2019/mozart-chemistry-mechanisms-development)
  and
  [2020, MOZART chemical mechanism development](https://www2.acom.ucar.edu/lab-annual-report/2020/mozart-chemical-mechanism-development).
- UCAR wiki, CAM-chem,
  [gas-phase chemistry and the default mechanism in CESM 2.0 and 2.1](https://wiki.ucar.edu/x/oQ_IFQ):
  TS1 to T4S, T1.2 and `cam6_3_095`, the TS2 terpene surrogates, and the T3
  alkanes.
- CESM Chemistry–Climate Working Group,
  [June 2024 slides](https://cesm.ucar.edu/sites/default/files/2024-06/2024cesmccwgtilmes.pdf):
  TS1 and TS4 tracer counts and cost.
- S. Honomichl, S. Tilmes, and R. Buchholz,
  [A Comparison Between the MOZART-T1S and MOZART-T4S Chemical Mechanisms](https://cesm.ucar.edu/sites/default/files/2025-02/2025-cesm-ccwgwawg-shonomichl.pdf),
  CESM AMWG winter meeting.
- Papers:
  - Emmons et al. (2020), The chemistry mechanism in the Community Earth System
    Model version 2 (CESM2), JAMES,
    [doi:10.1029/2019MS001882](https://doi.org/10.1029/2019MS001882): TS1 and
    TSMLT1.
  - Schwantes et al. (2020), ACP 20, 3739–3776,
    [doi:10.5194/acp-20-3739-2020](https://doi.org/10.5194/acp-20-3739-2020):
    TS2's isoprene and terpene chemistry.
  - Schwantes et al. (2022), Evaluating the impact of chemical complexity and
    horizontal resolution on tropospheric ozone over the conterminous US with a
    global variable resolution chemistry model, JAMES 14, e2021MS002889,
    [doi:10.1029/2021MS002889](https://doi.org/10.1029/2021MS002889).
  - Jo et al. (2020), Future changes in isoprene-epoxydiol-derived secondary
    organic aerosol (IEPOX-SOA) under the shared socioeconomic pathways, ACP
    Discussions,
    [doi:10.5194/acp-2020-543](https://doi.org/10.5194/acp-2020-543). ACOM and
    the UCAR wiki cite it for TS1.1's NOx-dependent VBS secondary organic
    aerosol.
  - Also cited by the UCAR wiki:
    - Tilmes et al. (2019), on organic aerosols and VBS-SOA in CESM2,
      [doi:10.1029/2019MS001827](https://doi.org/10.1029/2019MS001827);
    - Gettelman et al. (2019), the WACCM6 description,
      [doi:10.1029/2019JD030943](https://doi.org/10.1029/2019JD030943);
    - Wennberg et al. (2018), Gas-phase reactions of isoprene and its major
      oxidation products, Chemical Reviews,
      [doi:10.1021/acs.chemrev.7b00439](https://doi.org/10.1021/acs.chemrev.7b00439).
- Data: [CESM/CAM-chem data for the evaluation of MOZART-TS2](https://ckanprod.data-commons.k8s.ucar.edu/dataset/852353a0-78e4-4212-b05f-13206f5f7ffa)
  (UCAR data commons).
- Code: MICM's
  [`ts1_mechanism.hpp`](https://github.com/NCAR/micm/blob/e15898ce/test/benchmark/ts1_mechanism.hpp)
  and [`import_ts1.py`](https://github.com/NCAR/micm/blob/e15898ce/test/benchmark/import_ts1.py);
  MUSICA's [`configs/v1`](https://github.com/NCAR/musica/tree/main/configs/v1)
  and [NCAR/musica#1085](https://github.com/NCAR/musica/pull/1085), "Add TS4".
