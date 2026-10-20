[[← Tier 3 plan|Slide-11-Tier-3-Plan]] · [[12 of 14|Overview]] · [[Next steps →|Slide-13-Next-Steps]]

---

<table>
<tbody><tr>
<td width="50%" valign="top">

## Accuracy
### In significant digits (Sandu et al., 1997)

Against converged MICM reference solutions.

</td>
<td width="50%" valign="top">

## Gate
### No NaN, infinity, or negative concentration

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Scenarios

- Tier 1's benchmark
- 24-hour day–night runs with 5–30 minute steps
- Clean and polluted air
- Undisclosed scenarios

</td>
<td width="50%" valign="top">

## Ranking
### The fastest operating point at 2 digits (1 %) and at 3 digits (0.1 %)

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## Why those levels

- Production models ask 0.05–1 % of their solvers.
- Their other errors are about 10 %.
- MICM's default reaches about 4.6 digits.

See [[Chemistry solver accuracy|Appendix-Chemistry-Solver-Accuracy]].

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## MICM's own default fails on three of the five day–night scenarios

Its absolute tolerance is too loose; tightened, the same method reaches 4.8 digits on a test scenario.

</td>
</tr></tbody>
</table>

---

[[← Tier 3 plan|Slide-11-Tier-3-Plan]] · [[12 of 14|Overview]] · [[Next steps →|Slide-13-Next-Steps]]
