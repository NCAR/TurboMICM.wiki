[[← Fable Tier 1: the session|Slide-18-Fable-Tier-1-Session]] · [[19 of 24|Overview]] · [[Fable Tier 1 on Derecho →|Slide-20-Fable-Tier-1-on-Derecho]]

---

## What Fable kept, and what it measured and rejected

```mermaid
flowchart TB
  subgraph kept["Adopted"]
    direction LR
    lu["Panel LU<br/>31,900 to 24,500<br/>LU instructions per block"]:::result ~~~ grp["32-cell groups<br/>24 % less time<br/>on one thread"]:::result ~~~ mf["Minimum fill<br/>3.3 % less time<br/>at ten threads"]:::result
  end
  subgraph cut["Rejected: leaner, slower"]
    direction LR
    fill["Fill positions unwritten<br/>570 fewer instructions<br/>per block, 25 % slower"]:::warn ~~~ piv["Reciprocals in the diagonal<br/>140 fewer per block,<br/>5 % slower"]:::warn ~~~ off["Offsets the compiler<br/>cannot analyze<br/>2.8 % fewer, 3 % slower"]:::warn
  end
  kept ~~~ cut
  style kept fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style cut fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Gather, not scatter
### Each species and LU element sums its own terms

From rates and partials computed first. Scattering the terms into memory, as MICM does, builds store chains on the dense species and measured slower.

</td>
<td width="50%" valign="top">

## Panel LU
### 64-pivot panels, each element finished target by target

Each element is loaded and stored once per panel: LU from 31,900 to 24,500 instructions per block, half the stores, 9 % less time on one thread, byte-identical results.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Groups of 32 cells
### 24 % less time on one thread than groups of 8

The kernels' code is fetched once per group instead of once per four blocks. 3.6 % at ten threads; 64-cell groups are slower again.

</td>
<td width="50%" valign="top">

## Minimum-fill ordering
### 2,293 LU elements instead of MICM's 2,381

3.8 % fewer instructions, 2.7 % less time on one thread and 3.3 % at ten. In fast mode only: the gate moves from 3.8e-14 to 4.5e-14.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Fewer instructions did not reliably mean less time

Among the other rejects: a left-looking LU, 2 times slower; W = 4, 3.3 % more instructions; arrays skewed against 4 KB aliasing, 3 % slower; larger kernel chunks, 1.3 % fewer instructions and 2 to 3 % slower at ten threads.

</td>
</tr></tbody>
</table>

Details: [[Fable's reference entry|Fable-Reference-Entry]].

---

[[← Fable Tier 1: the session|Slide-18-Fable-Tier-1-Session]] · [[19 of 24|Overview]] · [[Fable Tier 1 on Derecho →|Slide-20-Fable-Tier-1-on-Derecho]]
