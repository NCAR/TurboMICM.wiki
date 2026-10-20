[[← Fable Tier 1: CPU cool-downs|Slide-17-Fable-Tier-1-CPU-Cool-Downs]] · [[18 of 24|Overview]] · [[Fable Tier 1: optimizations →|Slide-19-Fable-Tier-1-Optimizations]]

---

## One night, with MICM's tests ported by subagents

```mermaid
flowchart TB
  main["Fable's main session<br/>library, integrators, kernels"]:::claude --> seven["Seven subagents at once<br/>each in its own worktree,<br/>new files only"]:::claude
  seven --> five["Five finished<br/>dense, solver, constraints,<br/>external models, rates"]:::check
  seven --> stall["Two stalled silently<br/>sparse matrices,<br/>integration"]:::warn
  stall --> fresh["Two fresh agents<br/>same briefs,<br/>33 minutes each"]:::claude
  five --> merged["Merged as they finished<br/>673 PASS, 7 N/A"]:::result
  fresh --> merged
  five -. "five library gaps,<br/>reported" .-> main
  classDef claude fill:#fff1e5,stroke:#fb8f44,color:#762c00
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## The night
### 23:14 to 06:55, 42 commits

- **By 00:41:** the library's API and builder, the TS1 translation, and the first straight-line kernels
- **01:03 to 02:28:** the first performance round, 1.97× MICM's fastest
- **02:00 to 03:46:** the test port, by subagents
- **03:49 to 06:55:** the second round; 2.15× in the final timing, from 08:02

</td>
<td width="50%" valign="top">

## The rules
### One git worktree and branch per subagent, new files only

Each was told to report suspected library bugs rather than fix them. Their branches were merged as they finished.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## What they found
### Five library bugs or MICM-fidelity gaps, all fixed

Among them:

- A clamp that turned NaN into zero, where MICM's keeps it visible
- One value broadcast to every cell, where MICM allows that only for one cell
- A fifth parameterized reactant dropped, where MICM throws

</td>
<td width="50%" valign="top">

## Two stalled silently
### After an hour, with nothing written

The sparse-matrix and integration ports: their transcripts stop mid-command. Fresh agents with the same briefs finished in 33 minutes each.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## A method that carries over to the framework

Parallel agents, each in its own worktree, reporting gaps instead of fixing them, with their worktrees checked, since agents can stall silently.

</td>
</tr></tbody>
</table>

Details: [[Fable's reference entry|Fable-Reference-Entry]].

---

[[← Fable Tier 1: CPU cool-downs|Slide-17-Fable-Tier-1-CPU-Cool-Downs]] · [[18 of 24|Overview]] · [[Fable Tier 1: optimizations →|Slide-19-Fable-Tier-1-Optimizations]]
