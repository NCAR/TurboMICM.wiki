[[← The Tier 1 prompt|Slide-04-The-Tier-1-Prompt]] · [[5 of 24|Overview]] · [[Tier 1 results →|Slide-06-Tier-1-Results]]

---

```mermaid
flowchart LR
  entry["Entry<br/>committed code"]:::agent --> gate["Gate<br/>680 tests,<br/>TS1 to 1e-10"]:::check
  gate -- "pass" --> speed["Speed<br/>TS1 wall time"]:::result
  gate -- "pass" --> quality["Quality<br/>code review"]:::result
  speed --> rank["Final ranking<br/>undisclosed seed"]:::result
  quality --> rank
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Correctness gate

### All 680 MICM test cases
672 GoogleTest cases and 8 tutorial programs.

### TS1 agrees with MICM to 1e-10
Relative, in every cell and species.

</td>
<td width="50%" valign="top">

## Speed
### TS1 wall time

10,000 cells, 100 steps of 30 s, measured by the SSE in interleaved rounds on an idle machine.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Quality
### A review of the code

Of readability, maintainability, and extensibility, by three judges in turn: Claude Opus, Claude Fable, and the SSE.

</td>
<td width="50%" valign="top">

## Final ranking
### An undisclosed input seed

So no entry can tune to the test input.

</td>
</tr></tbody>
</table>

---

[[← The Tier 1 prompt|Slide-04-The-Tier-1-Prompt]] · [[5 of 24|Overview]] · [[Tier 1 results →|Slide-06-Tier-1-Results]]
