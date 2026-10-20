[[← Fable Tier 1: optimizations|Slide-19-Fable-Tier-1-Optimizations]] · [[20 of 24|Overview]] · [[Fable Tier 1: Derecho findings →|Slide-21-Fable-Tier-1-Derecho-Findings]]

---

## On NCAR's Derecho: 3.2× MICM's fastest on one thread, 2.8× on a whole node

```mermaid
flowchart LR
  gen["The generator's<br/>loop over<br/>a block's lanes"]:::claude -- "plain" --> slp["GCC unrolls it,<br/>then rebuilds vectors:<br/>151,067 instructions"]:::warn
  slp --> low["1.5× MICM's fastest<br/>on one thread,<br/>below the goal"]:::warn
  gen -- "omp simd" --> vec["GCC's loop vectorizer:<br/>75,348 instructions,<br/>no shuffles"]:::claude
  vec --> high["3.1×,<br/>the goal met"]:::result
  classDef claude fill:#fff1e5,stroke:#fb8f44,color:#762c00
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## The commission
### The same entry, tuned for Derecho's CPUs

The night of 2026-10-18, with the GCC that MUSICA builds with there. The goal: 2× MICM's fastest configuration on Derecho, or show it impossible.

</td>
<td width="50%" valign="top">

## The machine
### Two AMD EPYC 7763 (Zen 3) per node, 128 cores

AVX2 and FMA, 32 KB of L1 per core, GCC 14.3.0. Every timing ran on a whole development-queue node.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## What Derecho needed
### Build flags and code generation, not numerics

- `-ffp-contract=fast`, since GCC does not fuse multiply-adds in C11 mode: 6 %
- `-march=znver3`: 1.9× over generic x86-64
- Width 4, for AVX2's four doubles: 1.37× width 2 at 128 threads
- `omp simd` on the generator's lane loops: 1.8× at 128 threads, 2.1× on one

</td>
<td width="50%" valign="top">

## Correct
### 673 PASS and 7 N/A with GCC 14.3.0

Within 1.3e-13 of MICM's own Derecho result, and within 9.3e-14 on a held-out input that the tuning never used.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## A follow-up gained 1.13× more: about 4.4× MICM's fastest at 128 threads

And 3.6× on one thread. Groups of 8 cells, one pass for the new solution and its error, and the Jacobian assembled inside the LU, so a block's 73 KB matrix is never stored and reloaded.

</td>
</tr></tbody>
</table>

Details: [[Fable on Derecho|Fable-on-Derecho]].

---

[[← Fable Tier 1: optimizations|Slide-19-Fable-Tier-1-Optimizations]] · [[20 of 24|Overview]] · [[Fable Tier 1: Derecho findings →|Slide-21-Fable-Tier-1-Derecho-Findings]]
