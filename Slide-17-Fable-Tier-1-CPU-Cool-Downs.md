[[← Fable Tier 1: run-time stack|Slide-16-Fable-Tier-1-Run-Time-Stack]] · [[17 of 24|Overview]] · [[Fable Tier 1: the session →|Slide-18-Fable-Tier-1-Session]]

---

## Heat changes the entry's speed, not MICM's

```mermaid
flowchart TB
  subgraph heat["What heat does"]
    direction LR
    load["Hours of<br/>agent load"]:::pending --> hot["Generated kernels<br/>30–50 % slower,<br/>same clock"]:::warn
    hot --> idle["Idle<br/>cool-down"]:::check --> ok["Speed<br/>restored"]:::result
  end
  subgraph timing["How every timing runs"]
    direction LR
    cool["Cool-down,<br/>AC power, idle"]:::check --> rounds["5 rounds,<br/>rotating order"]:::check
    rounds --> gate["Every run checked<br/>against MICM"]:::check --> med["Medians,<br/>back to back"]:::result
  end
  heat ~~~ timing
  style heat fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style timing fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
  classDef pending fill:#f6f8fa,stroke:#8c959f,color:#59636e,stroke-dasharray:4 3
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## The finding
### After hours of agent load, the generated kernels ran 30 to 50 % slower

At the same clock: 3.4 to 2.6 instructions per cycle. MICM's loops and the entry's generic kernels, at 5.7 per cycle, were unaffected. Idling restored it.

</td>
<td width="50%" valign="top">

## Why it matters
### The thermal state moves the one-thread ratio by about 2 %

More than the 0.4 % by which the entry falls short of 2× on one thread.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Steer by what heat can't move
### Instructions per cell and internal step

From `/usr/bin/time -l` at one thread, differenced between 20- and 40-step runs so setup cancels: stable to five digits. Plus static counts per kernel from `clang -S`.

</td>
<td width="50%" valign="top">

## Time only back to back
### On an idle machine, after a cool-down

On AC power, five rounds in rotating order, every run checked against MICM's final state.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Instruction fetch sets the group size

486 KB of kernels against a 192 KB instruction cache (128 KB on the efficiency cores). Groups of 4 cells run at 2.4 instructions per cycle, 8 at 2.8, 32 at 3.7.

</td>
</tr></tbody>
</table>

Details: [[Fable's reference entry|Fable-Reference-Entry]].

---

[[← Fable Tier 1: run-time stack|Slide-16-Fable-Tier-1-Run-Time-Stack]] · [[17 of 24|Overview]] · [[Fable Tier 1: the session →|Slide-18-Fable-Tier-1-Session]]
