[[← Compare against the best baseline|Slide-08-Compare-Against-the-Best-Baseline]] · [[9 of 24|Overview]] · [[Tier 2 results →|Slide-10-Tier-2-Plan]]

---

```mermaid
flowchart TB
  claim["Agent's report: tests, timings"]:::agent --> sse
  subgraph sse["The SSE, independently"]
    direction LR
    rebuild["Rebuild from<br/>committed code"]:::check --> retest["Retest,<br/>audit"]:::check
    retest --> time["Time"]:::check --> base["Compare with<br/>MICM's best"]:::check
  end
  sse --> result["Result"]:::result
  style sse fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Agents can port a production solver end to end, unattended, in under three hours

Passing the original's entire test suite.

</td>
<td width="50%" valign="top">

## Verification has to be independent

The SSE rebuilds, retests, audits, and times every entry from its committed code.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## The baseline matters as much as the entry

Speedups against a default configuration overstate the gain.

</td>
<td width="50%" valign="top">

## Effort is not a dial for speed

Sol's code got faster at each effort level without more tokens. Astra's was fastest at xhigh; its max run used the fewest tokens and gave slower code than xhigh.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Related work agrees

- Published agent ports of FESOM2, CReSS, and CLM succeeded against executable references.
- No study had compared models and effort levels on a scientific port.

See [[LLM agents and scientific code|Appendix-LLM-Agents-and-Scientific-Code]].

</td>
</tr></tbody>
</table>

---

[[← Compare against the best baseline|Slide-08-Compare-Against-the-Best-Baseline]] · [[9 of 24|Overview]] · [[Tier 2 results →|Slide-10-Tier-2-Plan]]
