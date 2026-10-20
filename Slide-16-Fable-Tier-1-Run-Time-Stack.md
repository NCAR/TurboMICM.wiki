[[← Fable's Tier 1 reference|Slide-15-Fable-Tier-1-Reference]] · [[16 of 24|Overview]] · [[Fable Tier 1: CPU cool-downs →|Slide-17-Fable-Tier-1-CPU-Cool-Downs]]

---

## The modified run-time stack: compiled kernels plugged into the solver

```mermaid
flowchart TB
  subgraph build["Build time"]
    direction LR
    gen["generate.py<br/>TS1 to straight-line C"]:::claude --> cc["The compiler<br/>clang or GCC, -O3"]:::claude --> obj["Object code<br/>ts1.o, 486 KB"]:::result
  end
  subgraph run["Run time"]
    direction LR
    builder["The builder<br/>allocates the solver"]:::claude --> att{"Kernels<br/>attached?"}:::check
    att -- "no" --> g["Generic kernels<br/>MICM-exact"]:::claude
    att -- "yes" --> fp{"Width and<br/>fingerprint<br/>match?"}:::check
    fp -- "yes" --> k["The solver calls the<br/>object code through<br/>function pointers"]:::result
    fp -- "no" --> err["The build stops<br/>with an error"]:::warn
  end
  build -- "linked into the program" --> run
  style build fill:none,stroke:#8c959f,stroke-dasharray:4 3
  style run fill:none,stroke:#8c959f,stroke-dasharray:4 3
  classDef claude fill:#fff1e5,stroke:#fb8f44,color:#762c00
  classDef check fill:#dafbe1,stroke:#4ac26b,color:#0f5323
  classDef result fill:#fff8c5,stroke:#d4a72c,color:#4d2d00
  classDef warn fill:#ffebe9,stroke:#ff8182,color:#82071e
```

<table>
<tbody><tr>
<td width="50%" valign="top">

## Generated kernels
### Straight-line C with literal indices

For TS1 (209 variables, 547 reactions, 1,950 Jacobian non-zeros): 44,000 lines of C and 486 KB of machine code, called through a table of function pointers.

</td>
<td width="50%" valign="top">

## The check
### Width and fingerprint must match the solver just built

An FNV-1a hash of the species order, the reactions and yields, and the LU pattern, for kinetic mechanisms only. A mismatch stops the build with an error; with no kernels attached, the generic kernels run.

</td>
</tr></tbody>
<tbody><tr>
<td width="50%" valign="top">

## Layout
### Two cells per vector block, 32 cells in lock step

W = 2 fills one NEON instruction. Each loop body of straight-line code is fetched once per group and reused for every block.

</td>
<td width="50%" valign="top">

## Linear algebra, switchable
### Minimum-fill ordering, pivot reciprocals, split sums

2,293 LU elements instead of MICM's 2,381; roundoff-only changes. `make KERNEL_MODE=exact` turns them off and reproduces MICM bit for bit.

</td>
</tr></tbody>
<tbody><tr>
<td colspan="2" valign="top">

## The floor: 45,900 instructions per cell and internal step, at 3.75 per cycle

Each kernel runs at one to two instructions per multiply-add, with MICM's own operation counts. A sampling profile at one thread:

</td>
</tr></tbody>
</table>

```mermaid
pie showData
  title Where the time goes, one thread (%)
  "LU" : 27
  "The three solves" : 30
  "Jacobian" : 18
  "The two forcings" : 14
  "Vector passes, step control" : 12
```

Details: [[Fable's reference entry|Fable-Reference-Entry]].

---

[[← Fable's Tier 1 reference|Slide-15-Fable-Tier-1-Reference]] · [[16 of 24|Overview]] · [[Fable Tier 1: CPU cool-downs →|Slide-17-Fable-Tier-1-CPU-Cool-Downs]]
