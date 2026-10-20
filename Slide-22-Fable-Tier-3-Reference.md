[[← Fable Tier 1: Derecho findings|Slide-21-Fable-Tier-1-Derecho-Findings]] · [[22 of 24|Overview]] · [[Next steps →|Slide-23-Next-Steps]]

---

## Outside the contest: Fable's Tier 3 reference solution

```mermaid
flowchart TB
  subgraph two["2 digits"]
    direction LR
    a2["astra-xhigh fast<br/>34.1 s"]:::agent -- "1.4×" --> f2["Fable L2<br/>24.6 s, 18.9× MICM"]:::claude
  end
  subgraph three["3 digits"]
    direction LR
    a3["astra-xhigh accurate<br/>73.5 s"]:::agent -- "1.5×" --> f3["Fable L3r<br/>49.1 s, 11.2× MICM"]:::claude
  end
  two ~~~ three
  style two fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style three fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef claude fill:#fff1e5,stroke:#fb8f44,color:#762c00
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Not a contestant
### Built at the SSE's request, from Fable's Tier 1 reference entry

The same rules as the contestants; not ranked or blind-reviewed.

</td>
<td width="50%" valign="top">

## Verified with the contest's tool
### Every point passes the gate and reaches its declared level on all 11 scenarios

673 PASS and 7 N/A on MICM's 680 cases, with both compilers.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## The levers

- **The step carried across intervals,** and quantized to them
- **Söderlind's H211b step-size controller:** 30 to 35 % less time than MICM's
  elementary controller at equal digits, for worst species above 1.5 digits
- **Absolute tolerance 1e-20:** the species that set the score sit near the
  1e-14 mol m⁻³ floor it counts from
- **RODAS3** for 2 digits, **ROS3** under H211b for the cheapest 3, and
  **extrapolated linearly implicit Euler** for 3 with margin

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Faster than the contest's winners at both levels, with more margin

2 digits: 24.6 s, against 34.1 s for astra-xhigh and 39.5 s for sol-max. 3 digits: 49.1 s, against 73.5 s for astra-xhigh and 95.7 s for sol-xhigh. Timed beside them under the ranking's protocol; the contest's ranking stands.

</td>
</tr></tbody>
</table>

Details: [[Fable's Tier 3 reference solution|Fable-Tier-3-Reference-Solution]].

---

[[← Fable Tier 1: Derecho findings|Slide-21-Fable-Tier-1-Derecho-Findings]] · [[22 of 24|Overview]] · [[Next steps →|Slide-23-Next-Steps]]
