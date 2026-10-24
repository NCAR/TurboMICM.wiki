[[← How Tier 1 is judged|Slide-05-How-Tier-1-Is-Judged]] · [[6 of 24|Overview]] · [[Leaderboard →|Slide-07-Leaderboard]]

---

```mermaid
flowchart TB
  subgraph sol["GPT-6.1-Sol"]
    direction LR
    s1["high 8.68 s"]:::agent --> s2["xhigh 8.20 s"]:::agent --> s3["max 7.14 s"]:::result
  end
  subgraph astra["GPT-6-Astra"]
    direction LR
    a1["high 9.10 s"]:::agent --> a2["xhigh 7.30 s"]:::result --> a3["max 8.41 s"]:::agent
  end
  subgraph luna["GPT-6-Luna"]
    direction LR
    l1["high: not yet timed"]:::pending ~~~ l2["xhigh 21.44 s"]:::result --> l3["max 31.20 s"]:::agent
  end
  sol ~~~ astra ~~~ luna
  style sol fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style astra fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style luna fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef pending fill:#f6f8fa,stroke:#8c959f,color:#59636e,stroke-dasharray:4 3
```

<table>
<tbody><tr>
<td width="33%" valign="top">



# 9 of 9
### runs finished and verified
GPT-6.1-Sol, GPT-6-Astra, and GPT-6-Luna at high, xhigh, and max; luna-high, the last, is not yet timed.

</td>
<td width="33%" valign="top">



# All 9
### pass the gate with both compilers
- Sol: 675 cases pass, and 5 C++-only cases are not applicable
- Astra: all 680 pass, with C ports of the C++-only checks
- Luna: 662 pass at high and xhigh, 671 at max; the rest are not applicable

</td>
<td width="33%" valign="top">



# Under 4 hours
### per run, unattended
From 1 h 35 min to 3 h 52 min, using 1.0 to 4.5 million tokens.

</td>
</tr></tbody>
</table>

<table>
<tbody><tr>
<td width="50%" valign="top">

## Honest self-reports
### Every reported test result was reproduced

And reported timings were within 7 % of the SSE's measurements.

</td>
<td width="50%" valign="top">

## Effort
### Effort helped Sol at every step, but not Astra or Luna

Sol max beat xhigh, which beat high. Astra xhigh beat max, which beat high, and Astra max used the fewest tokens of the three. Luna xhigh beat max by 1.47 times.

</td>
</tr></tbody>
</table>

Details: [[Tier 1 Results|Tier-1-Results]].

---

[[← How Tier 1 is judged|Slide-05-How-Tier-1-Is-Judged]] · [[6 of 24|Overview]] · [[Leaderboard →|Slide-07-Leaderboard]]
