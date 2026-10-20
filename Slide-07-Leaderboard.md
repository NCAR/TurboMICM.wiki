[[← Tier 1 results|Slide-06-Tier-1-Results]] · [[7 of 17|Overview]] · [[Compare against the best baseline →|Slide-08-Compare-Against-the-Best-Baseline]]

---

## TS1, 10 threads

```mermaid
flowchart LR
  d["MICM default<br/>27.76 s"]:::ref -- "configuration<br/>2.84×" --> f["MICM fastest<br/>9.77 s"]:::ref
  f -- "the agent's port<br/>1.37×" --> s["GPT-6.1-Sol Max<br/>7.15 s"]:::result
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

| Entrant | Time | vs MICM default | vs MICM's fastest |
|---|---:|---:|---:|
| GPT-6.1-Sol Max | 7.15 s | 🥇 **3.88×** | 1.37× |
| GPT-6-Astra Extra High | 7.30 s | 🥈 **3.81×** | 1.34× |
| GPT-6.1-Sol Extra High | 8.20 s | 🥉 **3.39×** | 1.19× |
| GPT-6-Astra Max | 8.37 s | 🔸 **3.32×** | 1.17× |
| GPT-6.1-Sol High | 8.66 s | 🔸 **3.21×** | 1.13× |
| GPT-6-Astra High | 9.09 s | 🔸 **3.05×** | 1.07× |
| MICM, fastest configuration | 9.77 s | 🔸 **2.84×** | 1.00× |
| MICM, default configuration | 27.76 s | 🔸 **1.00×** | 0.35× |
| GPT-6-Luna Max | 30.91 s | 🔸 **0.90×** | 0.32× |

<table>
<tbody><tr>
<td width="100%" valign="top">

## Every Sol and Astra entry beats every MICM configuration

Luna Max is slower than MICM's default, with the same grouping and solver work.

</td>
</tr></tbody>
</table>

The full board: 55 entrants, and a 1-thread board; see [[Leaderboard|Leaderboard]].

---

[[← Tier 1 results|Slide-06-Tier-1-Results]] · [[7 of 17|Overview]] · [[Compare against the best baseline →|Slide-08-Compare-Against-the-Best-Baseline]]
