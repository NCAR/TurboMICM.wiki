[[← Tier 3 results|Slide-13-Tier-3-Results]] · [[14 of 17|Overview]] · [[Fable's Tier 3 reference →|Slide-15-Fable-Tier-3-Reference]]

---

```mermaid
flowchart LR
  sx["sol-xhigh"]:::agent --> r31["RODAS3.1"]:::ref
  sx --> r4["RODAS4"]:::ref
  sm["sol-max"]:::agent --> r3["RODAS3"]:::ref
  am["astra-max"]:::agent -- "with a step cap" --> r3
  ax["astra-xhigh"]:::result -- "2 digits" --> r3
  ax -- "3 digits" --> ex["Extrapolated linearly<br/>implicit Euler, order 4"]:::ref
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## sol-xhigh
### RODAS3.1, and one RODAS4 point

Four RODAS3.1 points (coefficients from KPP's documentation) at relative 2e-3 to 3e-4, and a six-stage RODAS4 point; a current Jacobian at every step.

3rd at 2 digits, 2nd at 3 · 1 h 49 min, 661,749 tokens

</td>
<td width="50%" valign="top">

## sol-max
### RODAS3 in a new integration loop

Each cell's error controlled, a positivity check, 16-cell groups; its five points differ only in relative tolerance, 1e-2 to 1e-4. Its scans also tried other Rosenbrock methods and a BDF method.

2nd at 2 digits, 3rd at 3 · 1 h 39 min, 775,162 tokens

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## astra-xhigh
### Extrapolated linearly implicit Euler, order 4: a method new to it

1, 2, 3, and 4 substeps across each step with one Jacobian, combined by Neville extrapolation; RODAS3 for 2 digits. After the first step it recomputes only the rate constants that depend on photolysis.

1st at both levels · 1 h 58 min, 684,296 tokens

</td>
<td width="50%" valign="top">

## astra-max
### RODAS3 with a cap on the internal step

A new Jacobian at every attempted step and a step-size prediction carried from step to step; its points differ in absolute tolerance and step cap. Its fast3 misses 3 digits on two held-out scenarios.

4th at both levels · 2 h 34 min, 795,268 tokens

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Blind review: astra-max first for code, sol-max last for research

Both reviewers, Claude Opus and Claude Fable, agree on those. They split the research winner: Opus picks astra-xhigh for the breadth of its scans, Fable astra-max for the rigor of its record. No entry used its Python prototypes to explore methods on TS1.

</td>
</tr></tbody>
</table>

Details: [[Tier 3 Results|Tier-3-Results]].

---

[[← Tier 3 results|Slide-13-Tier-3-Results]] · [[14 of 17|Overview]] · [[Fable's Tier 3 reference →|Slide-15-Fable-Tier-3-Reference]]
