[[← How Tier 3 is judged|Slide-12-How-Tier-3-Is-Judged]] · [[13 of 20|Overview]] · [[Tier 3 solutions →|Slide-14-Tier-3-Solutions]]

---

## Tier 3 results: astra-xhigh first at both levels

```mermaid
flowchart TB
  subgraph micm["MICM, relative 1e-2"]
    direction LR
    m1["Restarts each interval<br/>at 10⁻⁶ of the step"]:::ref --> m2["9.8 internal steps<br/>per 10-minute interval"]:::ref
  end
  subgraph astra["astra-xhigh fast, RODAS3"]
    direction LR
    a1["A new<br/>integration loop"]:::agent --> a2["1.6 steps<br/>per interval"]:::result
  end
  micm ~~~ astra
  style micm fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style astra fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## 2 digits (1 %)

### 🥇 astra-xhigh: 13.4×
### 🥈 sol-max: 11.7×
### 🥉 sol-xhigh: 8.5×
### 🔸 astra-max: 7.5×

Speedup over MICM's three-stage Rosenbrock at relative 1e-2, absolute 1e-15:
465.4 s over the 11 scenarios, against 34.7 s for astra-xhigh.

</td>
<td width="50%" valign="top">

## 3 digits (0.1 %)

### 🥇 astra-xhigh: 7.3×
### 🥈 sol-xhigh: 5.8×
### 🥉 sol-max: 5.1×
### 🔸 astra-max: 5.0×

Speedup over MICM's three-stage Rosenbrock at relative 3e-4, absolute 1e-15:
542.7 s over the 11 scenarios, against 74.5 s for astra-xhigh.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## All 19 declared points pass the gate on all 11 scenarios

One, astra-max's fast3, misses its declared 3 digits on two held-out scenarios. The held-out scenarios changed no rank.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Why the speedups
### MICM restarts every interval at one millionth of the step

The rest of the factor is the Tier 1 kernels. At 3 digits the gap narrows: MICM's time hardly depends on its tolerance, while the entries' does.

</td>
<td width="50%" valign="top">

## How it was timed
### 10,000 cells, all 11 scenarios

Each entry's fastest declared point that reaches the level on all 11; median of 5 rounds at 10 threads on the SSE's Apple M5.

</td>
</tr></tbody>
</table>

Details: [[Tier 3 Results|Tier-3-Results]].

---

[[← How Tier 3 is judged|Slide-12-How-Tier-3-Is-Judged]] · [[13 of 20|Overview]] · [[Tier 3 solutions →|Slide-14-Tier-3-Solutions]]
