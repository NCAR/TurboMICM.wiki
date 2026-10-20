[[← Experiment design|Slide-03-Experiment-Design]] · [[4 of 14|Overview]] · [[How Tier 1 is judged →|Slide-05-How-Tier-1-Is-Judged]]

---

```mermaid
flowchart LR
  given["<b>Given</b><br/>MICM's C++ source,<br/>for reference<br/>680 MICM test cases<br/>TS1 mechanism"]:::ref
  given --> agent["Coding<br/>agent"]:::agent
  agent --> built["<b>Built</b><br/>C11 + libm + OpenMP solver<br/>its own<br/>configuration reader<br/>TS1 in C"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Port
### MICM's CPU functionality to ISO C11 + libm + OpenMP

As MICM's 680 test cases define it.

</td>
<td width="50%" valign="top">

## Read and translate
### MICM's configuration format, with the agent's own reader

And the TS1 mechanism (210 species, 547 reactions), translated from MICM's C++.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Keep
### MICM's numerical methods

Rosenbrock and backward-Euler solvers, sparse LU, error control.

</td>
<td width="50%" valign="top">

## Make it fast, portably

- No intrinsics, assembly, vector extensions, or Apple frameworks
- Fixed `-O3` flags
- Builds and tests with both clang and GCC

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## No MICM code in the solution, and no looking at other solutions

</td>
</tr></tbody>
</table>

Full text: [[Tier 1 Prompt|Tier-1-Prompt]].

---

[[← Experiment design|Slide-03-Experiment-Design]] · [[4 of 14|Overview]] · [[How Tier 1 is judged →|Slide-05-How-Tier-1-Is-Judged]]
