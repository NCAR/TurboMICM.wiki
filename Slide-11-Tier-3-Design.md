[[← Tier 2 results|Slide-10-Tier-2-Plan]] · [[11 of 24|Overview]] · [[How Tier 3 is judged →|Slide-12-How-Tier-3-Is-Judged]]

---

## Tier 3: algorithm design

```mermaid
flowchart LR
  research["Research<br/>literature, web search"]:::agent --> proto["Prototype<br/>Python"]:::agent
  proto --> scan["Scan<br/>method structures"]:::agent --> impl["Implement<br/>in C"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Start
### From each agent's own Tier 1 solver

</td>
<td width="50%" valign="top">

## Arms
### Sol and Astra at xhigh and max

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Methods
### Any mechanism-generic method

But no mechanism reduction or learned surrogates. MICM's methods and the Tier 1 gate stay.

</td>
<td width="50%" valign="top">

## Accuracy
### The agent argues its own accuracy target

In ACCURACY.md, and declares up to 5 operating points.

</td>
</tr></tbody>
</table>

Details: [[Tier 3 Design|Tier-3-Design]], [[Tier 3 Prompt|Tier-3-Prompt]].

---

[[← Tier 2 results|Slide-10-Tier-2-Plan]] · [[11 of 24|Overview]] · [[How Tier 3 is judged →|Slide-12-How-Tier-3-Is-Judged]]
