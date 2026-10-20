[[← Leaderboard|Slide-07-Leaderboard]] · [[8 of 20|Overview]] · [[What we have learned →|Slide-09-What-We-Have-Learned]]

---

## Lesson: compare against the best baseline

```mermaid
flowchart TB
  all["24 MICM configurations"]:::ref --> layout["6 matrix layouts<br/>vector8, 32-cell groups:<br/>2.8×"]:::result
  all --> store["In-place or separate LU<br/>in-place 2–14 % faster"]:::ref
  all --> algo["Mozart or Doolittle<br/>median difference 0.9 %"]:::ref
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="33%" valign="top">



# 24
### CPU configurations in MICM
6 matrix layouts × in-place or separate LU × Mozart or Doolittle.

</td>
<td width="33%" valign="top">



# 2.8×
### Layout dominates
Interleaving 8 cells (vector8) with 32-cell groups makes MICM 2.8 times
faster than its default.

</td>
<td width="33%" valign="top">



# 0.9 %
### The LU algorithm barely matters
That is the median difference. In-place storage is 2–14 % faster than
separate.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="3" valign="top">

## Against MICM's best, the entries' advantage falls from 3.0–3.9× to 1.07–1.37×

And to 1.03–1.35× on one thread.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="3" valign="top">

### A useful by-product for the MICM team

This is the full comparison that MICM issue [#1067](https://github.com/NCAR/micm/issues/1067) asks for.

</td>
</tr></tbody>
</table>

Details: [[MICM configurations|MICM-Configurations]].

---

[[← Leaderboard|Slide-07-Leaderboard]] · [[8 of 20|Overview]] · [[What we have learned →|Slide-09-What-We-Have-Learned]]
