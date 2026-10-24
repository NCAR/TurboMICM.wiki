[[← Why this problem|Slide-02-Why-This-Problem]] · [[3 of 24|Overview]] · [[The Tier 1 prompt →|Slide-04-The-Tier-1-Prompt]]

---

```mermaid
flowchart LR
  claude["Claude Opus,<br/>Claude Fable<br/>design, judge"]:::claude --> same["Same prompt,<br/>machine,<br/>MICM checkout"]:::ref
  same --> runs["Sol, Astra, Luna<br/>× high, xhigh, max<br/>= 9 runs"]:::agent
  runs --> ver["SSE verifies,<br/>times; code<br/>review"]:::check
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef claude fill:#fff1e5,stroke:#fb8f44,color:#762c00
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Contestants
### OpenAI's GPT-6.1-Sol, GPT-6-Astra, and GPT-6-Luna, in Codex CLI

At 3 efforts (high, xhigh, max) = 9 runs, with repeats as time allows.

</td>
<td width="50%" valign="top">

## Designers and judges
### Anthropic's Claude Opus and Claude Fable, at max effort

They design the experiment, orchestrate the runs, and judge the entries.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Same conditions
### One prompt, one MacBook Pro (Apple M5, 10 cores)

And the same MICM checkout and reference tools.

</td>
<td width="50%" valign="top">

## Autonomous
### One instruction and no time limit

An interactive session: "read PROMPT.md and work until done, commit".

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## On the record
### Every run is logged

Its repository is kept on a branch, and its transcript archived.

</td>
<td width="50%" valign="top">

## Fairness
### No Anthropic model competes

Every entry is verified and timed on the run machine, and its code is reviewed: blind in Tiers 2 and 3, by three judges in turn in Tier 1.

</td>
</tr></tbody>
</table>

---

[[← Why this problem|Slide-02-Why-This-Problem]] · [[3 of 24|Overview]] · [[The Tier 1 prompt →|Slide-04-The-Tier-1-Prompt]]
