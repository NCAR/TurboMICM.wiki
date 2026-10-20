[[← Fable Tier 1 on Derecho|Slide-20-Fable-Tier-1-on-Derecho]] · [[21 of 24|Overview]] · [[Fable's Tier 3 reference →|Slide-22-Fable-Tier-3-Reference]]

---

## What Derecho taught

```mermaid
flowchart TB
  subgraph bug["A bug in MICM's baseline"]
    direction LR
    pin["MICM linked with libgomp,<br/>OMP_PROC_BIND set:<br/>the main thread pinned,<br/>every std::thread too"]:::warn --> slow["MICM's default:<br/>247 s at 128 threads,<br/>363 s on one"]:::warn
    slow --> fix["Found by a<br/>thread-scaling check;<br/>MICM rebuilt<br/>without -fopenmp"]:::check
  end
  style bug fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Hardware threads
### The second thread of each core helps MICM, not the port

MICM's loops wait on memory and gain 20–30 %; the port's kernels are compute- and L2-bound and lose 20 %. Compare each at its best thread count.

</td>
<td width="50%" valign="top">

## Balance
### Size the groups by the thread count

313 groups of 32 cells leave the slowest of 128 threads with three, against a mean of 2.4. Groups of 16 are 14 % faster at 128 threads.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Caches
### On Zen 3 the kernels stream from L2

A block's LU matrix is 73 KB, against a 32 KB L1; the M5's 128 KB L1 held it. One thread runs at 1.17 instructions per cycle, with 35 % of L1 data accesses missing.

</td>
<td width="50%" valign="top">

## Next, not started
### Store the LU elements in the order the kernels touch them

The one lever left, estimated at 10–20 % with low to medium confidence. A permutation changes no arithmetic, so the results must stay bit for bit.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Width follows the vector unit: 2 for NEON, 4 for AVX2

A build-time choice that the fingerprint check protects. The generator now emits `omp simd` lane loops by default; the pragma costs nothing on clang.

</td>
</tr></tbody>
</table>

Details: [[Fable on Derecho|Fable-on-Derecho]].

---

[[← Fable Tier 1 on Derecho|Slide-20-Fable-Tier-1-on-Derecho]] · [[21 of 24|Overview]] · [[Fable's Tier 3 reference →|Slide-22-Fable-Tier-3-Reference]]
