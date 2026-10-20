[[1 of 20|Overview]] · [[Why this problem →|Slide-02-Why-This-Problem]]

---

# Can LLM coding agents port and accelerate NCAR's chemistry solver on their own?

```mermaid
flowchart LR
  micm["MICM<br/>C++ solver"]:::ref --> agent["Coding agent<br/>OpenAI model"]:::agent
  agent --> port["Portable C<br/>solver"]:::agent --> sse["SSE<br/>verifies, times"]:::check
  sse --> board["Leaderboard"]:::result
  classDef agent fill:#ddf4ff,stroke:#54aeff,color:#0a3069
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef ref fill:#eaeef2,stroke:#8c959f,color:#1f2328
```

<table>
<tbody><tr>
<td width="33%" valign="top">

## The task
### Coding agents port MICM's CPU solver from C++ to portable C

And make it fast.

</td>
<td width="33%" valign="top">

## The contestants
### Three OpenAI models at three reasoning-effort levels

The same prompt, machine, and reference materials.

</td>
<td width="33%" valign="top">

## The check
### Every result is verified and timed by the SSE

The SSE is the scientific software engineer who runs the experiment.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="3" valign="top">

### An NSF NCAR Agentic Coding Task Force experiment

Sponsored by the [NCAR Community Software Facility](https://ncarprojects.ucar.edu/csf)
and [NCAR Strategic Projects](https://ncarprojects.ucar.edu/ai).

</td>
</tr></tbody>
</table>

---

[[1 of 20|Overview]] · [[Why this problem →|Slide-02-Why-This-Problem]]
