[[← Tier 3 design|Slide-11-Tier-3-Design]] · [[12 of 20|Overview]] · [[Tier 3 results →|Slide-13-Tier-3-Results]]

---

```mermaid
flowchart LR
  pts["Each operating point,<br/>on every scenario"]:::agent --> gate["Gate<br/>no NaN, infinity,<br/>negatives"]:::check
  gate --> acc["Significant digits<br/>vs converged<br/>MICM reference"]:::check
  acc --> two["Fastest at<br/>2 digits (1 %)"]:::result
  acc --> three["Fastest at<br/>3 digits (0.1 %)"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Accuracy
### In significant digits (Sandu et al., 1997)

Against converged MICM reference solutions.

</td>
<td width="50%" valign="top">

## Gate
### No NaN, infinity, or negative concentration

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Scenarios

- Tier 1's benchmark
- 24-hour day–night runs with 5–30 minute steps
- Clean and polluted air
- Undisclosed scenarios

</td>
<td width="50%" valign="top">

## Ranking
### The fastest operating point at 2 digits (1 %) and at 3 digits (0.1 %)

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Why those levels

- Production models ask 0.05–1 % of their solvers.
- Their other errors are about 10 %.
- MICM's default reaches about 4.6 digits.

See [[Chemistry solver accuracy|Appendix-Chemistry-Solver-Accuracy]].

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## MICM's own default fails on three of the five day–night scenarios

Its absolute tolerance is too loose; tightened, the same method reaches 4.8 digits on a test scenario.

</td>
</tr></tbody>
</table>

---

[[← Tier 3 design|Slide-11-Tier-3-Design]] · [[12 of 20|Overview]] · [[Tier 3 results →|Slide-13-Tier-3-Results]]
