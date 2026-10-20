[[← What we have learned|Slide-09-What-We-Have-Learned]] · [[10 of 17|Overview]] · [[Tier 3 design →|Slide-11-Tier-3-Design]]

---

## Tier 2 plan: specialize a frozen mechanism

```mermaid
flowchart LR
  t1["Agent's own<br/>Tier 1 solver"]:::agent --> gen["Generator<br/>any mechanism"]:::agent
  mech["TS1, revisions,<br/>successors"]:::ref -- "a regeneration,<br/>not a new run" --> gen
  gen --> code["Specialized C<br/>literal indices,<br/>unrolled LU,<br/>fused kernels"]:::result
  code --> ver["Verified<br/>Tier 1 gate,<br/>differential tests"]:::check
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Why
### Reference mechanisms like TS1 run unchanged in production for years

And the two fastest Tier 1 entries already generate TS1-specific C.

</td>
<td width="50%" valign="top">

## Start and specialize
### From each agent's own Tier 1 solver, specialized for TS1 as far as it will go

Literal indices and constants, an unrolled LU, fused kernels, with MICM's methods and tolerances.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Through a generator
### One that handles any mechanism

So revisions and TS1's successors cost a regeneration, not a new run.

</td>
<td width="50%" valign="top">

## Verified
### By the Tier 1 gate and differential tests

On held-out inputs and day–night runs.

</td>
</tr></tbody>
</table>

Details: [[Tier 2 Design|Tier-2-Design]].

---

[[← What we have learned|Slide-09-What-We-Have-Learned]] · [[10 of 17|Overview]] · [[Tier 3 design →|Slide-11-Tier-3-Design]]
