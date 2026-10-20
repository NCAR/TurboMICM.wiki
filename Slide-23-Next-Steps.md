[[← Fable's Tier 3 reference|Slide-22-Fable-Tier-3-Reference]] · [[23 of 24|Overview]] · [[Links →|Slide-24-Links]]

---

```mermaid
flowchart LR
  t1["<b>Tier 1</b><br/>GPT-6-Luna high<br/>analysis of every entry<br/>official ranking,<br/>x86-64 timing<br/>blind code review"]:::pending
  t1 --> prompt2["Tier 2's<br/>prompt"]:::pending --> runs["OpenAI's<br/>Tier 2 runs"]:::pending
  runs --> fw["After the contest<br/>a solver framework"]:::pending
  share["For the MICM team<br/>configuration results"]:::pending
  classDef pending fill:#f6f8fa,stroke:#8c959f,color:#59636e,stroke-dasharray:4 3
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Finish Tier 1 for OpenAI
### GPT-6-Luna at high, a rerun

Max and xhigh are done.

</td>
<td width="50%" valign="top">

## Analyze every entry
### Instruction counts and where the time goes

As measurements, not verdicts, including how much the generated kernels add over generic ones.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Write Tier 2's prompt
### Specialization for one frozen mechanism, TS1

Through a generator that handles any mechanism.

</td>
<td width="50%" valign="top">

## After the contest, a framework
### Claude Opus and Fable build a solver framework on the results

Usable from MUSICA, CheMPAS-A, and CAM-chem, starting with how mechanism kernels reach a host model ([[From contest to framework|From-Contest-to-Framework]]).

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Then
### OpenAI's Tier 2 runs

Tier 3 is done for Sol and Astra. Luna's arm would need new held-out scenarios, since these are now public.

</td>
<td width="50%" valign="top">

## Timing
### The official ranking on an undisclosed input

And timing on x86-64 Linux.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Tier 1's blind code review
### By fresh Claude Opus and Fable sessions

From anonymized copies.

</td>
<td width="50%" valign="top">

## Share
### The MICM configuration results with the MICM developers

</td>
</tr></tbody>
</table>

---

[[← Fable's Tier 3 reference|Slide-22-Fable-Tier-3-Reference]] · [[23 of 24|Overview]] · [[Links →|Slide-24-Links]]
