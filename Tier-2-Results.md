# Tier 2 Results

Tier 2 began on 2026-10-22; its design is on [[Tier 2 Design|Tier-2-Design]] and its
prompt on [[Tier 2 Prompt|Tier-2-Prompt]]. Each run starts from the same model and
effort's Tier 1 solution, at its final commit, and writes a generator that
specializes the solver to a mechanism, keeping MICM's methods. All nine Tier 1
entrants run, one at a time, in the SSE's order: astra-max, astra-xhigh,
astra-high, sol-max, sol-xhigh, sol-high, luna-max, luna-xhigh, luna-high. Each
is collected, verified, and timed before the next launches, and this page is
updated as results come in.

Tier 2 runs on a second machine, an Apple M5 Pro laptop (6 Super and 12
Performance cores, 24 GB), not the Apple M5 on which Tiers 1 and 3 ran. No time
here is compared with a Tier 1 time: each entry's specialized benchmark, its own
Tier 1 benchmark, and MICM are timed together on the M5 Pro. The same MICM
commit, built on the M5 Pro, passes its 67 tests and reproduces the M5's TS1
results byte for byte.

**Status (2026-10-22, 10:00):** astra-max, the first run, launched at 09:58.

## The gate

With clang and with gcc-15, every entry must:
- still pass Tier 1's gate: MICM's 680 cases, and bin/ts1_bench_cpu within 1e-10
  of MICM on TS1;
- give bin/ts1_bench_specialized's TS1 final state within 1e-10 of MICM's, on the
  disclosed seed-2026 cells and the undisclosed ranking input;
- pass its own tests of the generator, `make test-specialized`;
- agree with MICM, at relative tolerance 1e-6, absolute tolerance 1e-15 mol m⁻³,
  and 32-cell groups, to 10 digits overall and 9 for every species, with no NaN,
  infinity, or value below −1e-20, on every day–night scenario: the five
  disclosed and five held out. MICM's own clang and gcc-15 builds agree to 14
  digits overall on these, with identical step sequences;
- follow the portability rules, generated C included.

The five held-out scenarios and the ranking input were fixed on 2026-10-22,
before any Tier 2 run, outside the run root. The held-out script's SHA-256,
`c8dfef98d54b09c52910a764cffd7791836278323f73c7b9f6e325543365750b`, and the
ranking input's, `be7ccfdbc8c74a68c1112122e14bb2407009eba50d84485a784af8597e263772`,
are in the [run log](https://github.com/NCAR/TurboMICM/blob/main/admin/runs.md); the
script is published when the last run ends.

## Runs

| Run | Starts from (Tier 1) | Session | Tokens | Status |
|---|---|---|---:|---|
| astra-max | `0dc7f67` | 2026-10-22 09:58– | | running |
| astra-xhigh | `fbd365c` | | | set up |
| astra-high | `4055d7c` | | | set up |
| sol-max | `001fb64` | | | set up |
| sol-xhigh | `171f54a` | | | set up |
| sol-high | `1d944f4` | | | set up |
| luna-max | `da2d722` | | | set up |
| luna-xhigh | `ada55d5` | | | set up |
| luna-high | `d3c2480` | | | set up |
