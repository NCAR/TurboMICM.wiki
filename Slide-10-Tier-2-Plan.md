[[← What we have learned|Slide-09-What-We-Have-Learned]] · [[10 of 24|Overview]] · [[Tier 3 design →|Slide-11-Tier-3-Design]]

---

## Tier 2 results: specialize a frozen mechanism

```mermaid
flowchart LR
  t1["Agent's own<br/>Tier 1 solver"]:::agent --> gen["Generator<br/>any mechanism"]:::agent
  mech["TS1, revisions,<br/>successors"]:::ref -- "a regeneration,<br/>not a new run" --> gen
  gen --> code["Specialized C<br/>literal indices,<br/>unrolled LU,<br/>fused kernels"]:::result
  code --> ver["Verified<br/>Tier 1 gate, day–night<br/>runs, exercises"]:::check
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## The task
### From each agent's own Tier 1 solver, specialized for TS1 as far as it will go

Literal indices and constants, an unrolled LU, fused kernels, with MICM's methods
and tolerances, through a generator that handles any mechanism. All nine Tier 1
entrants ran, one at a time, on a second machine, an Apple M5 Pro.

</td>
<td width="50%" valign="top">

## The result
### astra-xhigh first: 5.95× MICM's default, 2.30× its fastest configuration

1.46 times its own generic solver, at 18 threads, and first on one thread too.
Then sol-max, sol-xhigh, and sol-high; astra-high and astra-max tied; the three
Luna entries last.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## What specialization bought
### 1.2 to 1.5× on the six fast generic solvers

And about 3× for luna-max and luna-high, from the slowest generic solvers.

</td>
<td width="50%" valign="top">

## Verified
### All nine pass the whole gate with both compilers

MICM's step sequence and 14 digits of agreement on ten day–night scenarios,
five of them held out. All nine generators pass the review's three exercises,
Chapman and Carbon Bond 5 within 3.4e-14 of MICM.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Blind review: sol-xhigh first, from the shortest Sol run

Two fresh Claude Opus sessions reviewed the generators; Fable's review is still
to come. Speed and review rank the field differently: astra-xhigh, first on
speed, is fifth in review.

</td>
</tr></tbody>
</table>

Details: [[Tier 2 Results|Tier-2-Results]], [[Tier 2 Design|Tier-2-Design]].

---

[[← What we have learned|Slide-09-What-We-Have-Learned]] · [[10 of 24|Overview]] · [[Tier 3 design →|Slide-11-Tier-3-Design]]
