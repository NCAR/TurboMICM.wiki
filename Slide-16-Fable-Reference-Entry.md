[[← Fable's Tier 3 reference|Slide-15-Fable-Tier-3-Reference]] · [[16 of 20|Overview]] · [[Fable's run-time stack →|Slide-17-Fable-Run-Time-Stack]]

---

## Outside the contest: Fable's Tier 1 reference entry

```mermaid
flowchart TB
  subgraph ten["10 threads"]
    direction LR
    d10["MICM default<br/>26,824 ms"]:::ref -- "2.71×" --> f10["MICM's fastest<br/>9,892 ms"]:::ref
    f10 -- "2.15×" --> e10["Fable's entry<br/>4,594 ms"]:::claude
  end
  subgraph one["1 thread"]
    direction LR
    d1["MICM default<br/>145,280 ms"]:::ref -- "2.85×" --> f1["MICM's fastest<br/>50,900 ms"]:::ref
    f1 -- "1.99×" --> e1["Fable's entry<br/>25,558 ms"]:::claude
  end
  ten ~~~ one
  style ten fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style one fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef claude fill:#fff1e5,stroke:#fb8f44,color:#762c00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## The commission
### Twice the speed of MICM's fastest configuration

The contest's criteria and portability rules, with permission to read every other entry and, later, to change the linear algebra. Not a contestant: not on the leaderboard, not ranked, not blind-reviewed.

</td>
<td width="50%" valign="top">

## The result
### 2.15× at 10 threads, 1.99× on one

4,594 ms against 9,892 ms for MICM's fastest, and 25,558 ms against 50,900 ms: on one thread 0.4 % short of 2×, less than the sessions' own spread.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Correct
### 673 PASS and 7 N/A on MICM's 680 cases

With Apple clang 21 and GCC 15, no warnings; the 7 N/A test C++ types alone. TS1 within 1.0e-13 of MICM, and an exact mode that reproduces MICM bit for bit.

</td>
<td width="50%" valign="top">

## One night
### 42 commits, 2026-10-16 to 17

Nine subagents ported MICM's tests, each in its own git worktree; two stalled silently and were replaced. They reported five library bugs or MICM-fidelity gaps, all fixed.

</td>
</tr></tbody>
</table>

Details: [[Fable's reference entry|Fable-Reference-Entry]].

---

[[← Fable's Tier 3 reference|Slide-15-Fable-Tier-3-Reference]] · [[16 of 20|Overview]] · [[Fable's run-time stack →|Slide-17-Fable-Run-Time-Stack]]
