[[← TurboMICM|Slide-01-TurboMICM]] · [[2 of 24|Overview]] · [[Experiment design →|Slide-03-Experiment-Design]]

---

```mermaid
flowchart LR
  change["Change<br/>the code"]:::agent --> test["680 MICM tests,<br/>TS1 to 1e-10"]:::check
  test -- "pass" --> bench["Benchmark<br/>seconds"]:::result
  test -- "fail" --> change
  bench -- "measure again" --> change
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Real NCAR code
### MICM is the chemistry solver of NCAR's MUSICA infrastructure

</td>
<td width="50%" valign="top">

## Verifiable
### Each entry must pass MICM's 680 tests

And match MICM to 1e-10.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Affordable
### Every model can run at every effort level

A Tier 1 run is 1–4.5 million tokens and 1.5–4 hours.

</td>
<td width="50%" valign="top">

## Fast feedback
### The benchmark runs in seconds

So agents can measure, change, and measure again.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Useful outcome
### A portable C solver could run on any CPU and be called from C or Fortran

</td>
</tr></tbody>
</table>

---

[[← TurboMICM|Slide-01-TurboMICM]] · [[2 of 24|Overview]] · [[Experiment design →|Slide-03-Experiment-Design]]
