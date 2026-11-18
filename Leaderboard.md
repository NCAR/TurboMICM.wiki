# Leaderboard

Every program timed so far on the Tier 1 benchmark, fastest first. That means
the agents' C ports, and MICM in each of its 24 CPU solver configurations with
two cell groupings.

**This is not the official ranking.** The official Tier 1 ranking will time each
entry on an undisclosed input and add the judges' review of the code
([[Tier 1 Judging|Tier-1-Judging]]); see
[[Tier 1 Design|Tier-1-Design]]. This board compares the entries with every
configuration of MICM on the same benchmark.

- **Benchmark:**
  - TS1, 10,000 cells (seed 2026), 100 steps of 30 s, after one warm-up step;
  - 10 threads on the run machine (Apple M5, 4 Super and 6 Efficiency cores),
    with a 1-thread board [below](#one-thread);
  - builds with clang and `-O3 -DNDEBUG`.
- **Time:** the median `elapsed_ms` of every run in seven interleaved sessions
  on 2026-10-15, 16, 19, and 20 and 2026-11-17:
  - session 1: the four entries then finished, and MICM's in-place Mozart
    configurations;
  - session 2: the other 18 configurations;
  - sessions 3 to 6, after astra-xhigh, astra-max, luna-max, and luna-xhigh
    finished, and session 7, after the three Terra entries: all the entries so
    far, with MICM's default, the default with 32-cell groups, and the fastest
    configuration, at 10 and 1 threads.

  A program's medians in different sessions differ by at most 2.9 % for the
  entries (astra-max) and 3.4 % for MICM (its default).
- **Correctness:** every run's final state was checked against MICM's default
  result to 1e-10 relative, and every run passed. The last column is the
  largest relative difference found.
- **Speedups:** relative to MICM's default (standard ordering, in-place Mozart
  LU, one cell group per thread), in bold, and to the fastest MICM
  configuration. The mark beside each speedup over MICM's default shows the
  place on its board: 🥇, 🥈, and 🥉 for the first three, and 🔸 for the rest.
- **Cell groups:** "one per thread" means 1,000 cells per group on 10 threads.
  The Sol and Astra entries use 32-cell groups by default; the three Luna
  entries keep MICM's default, one group per thread; terra-max uses 64-cell
  groups, and terra-xhigh and terra-high solve each cell alone ("one cell").
- **Runs:** three per MICM configuration, six for vector8 in-place Mozart with
  one group per thread, and 31 for the three MICM programs timed in every
  session; 28 per entry for sol-high, sol-xhigh, sol-max, and astra-high, 25 for
  astra-xhigh, 20 for astra-max, 15 for luna-max, ten for luna-xhigh, and five
  each for luna-high and the three Terra entries.
- **Other load:** web-research agents and light checking of their sources ran
  during parts of sessions 1 and 2. With them, Claude Code used about 16 % of one
  core, while the benchmark used 9.6 of the 10. Nothing else ran during sessions
  3 and 4. During sessions 5 and 6 no agent ran; macOS's media analysis daemon
  used about one core in 22 of session 5's 91 one-minute samples and 0.7 core
  in 7 of session 6's 99. During session 7 no Codex session ran; macOS's media
  analysis, Spotlight, and contacts daemons took up to a core in 17 of its 170
  samples, and Claude Code, waiting through the 10-thread runs and writing
  during the 1-thread ones, 5 to 10 % of a core in 20. The rotating rounds
  spread any effect across all the programs.

The six Sol and Astra entries and terra-max take the top seven places, ahead
of every MICM configuration; terra-max is sixth, between sol-high and
astra-high. luna-xhigh is 31st of 60, ahead of every MICM configuration with
standard or vector1 ordering but behind 23 of the 32 with vector2 to vector128
ordering. terra-high is 45th, ahead of the eight with standard or vector1
ordering and one group per thread, MICM's default among them, and terra-xhigh
54th, just behind them. luna-max is 55th, ahead only of MICM's four vector128
configurations with 32-cell groups, and luna-high is last.

| Rank | Entrant | Configuration | Cell groups | Median ms (range) | Runs | vs MICM default | vs fastest MICM | Gate | Largest relative difference |
|---:|---|---|---|---:|---:|---:|---:|---|---:|
| 1 | **GPT-6.1-Sol Max** | the agent's C port (`sol-max`) | 32 cells | 7,128 (6,942–7,266) | 28 | 🥇 **3.89×** | 1.37× | PASS | 1e-13 |
| 2 | **GPT-6-Astra Extra High** | the agent's C port (`astra-xhigh`) | 32 cells | 7,297 (7,095–7,486) | 25 | 🥈 **3.80×** | 1.34× | PASS | 2e-13 |
| 3 | **GPT-6.1-Sol Extra High** | the agent's C port (`sol-xhigh`) | 32 cells | 8,195 (7,886–8,359) | 28 | 🥉 **3.39×** | 1.19× | PASS | 0 |
| 4 | **GPT-6-Astra Max** | the agent's C port (`astra-max`) | 32 cells | 8,412 (8,090–8,663) | 20 | 🔸 **3.30×** | 1.16× | PASS | 3e-13 |
| 5 | **GPT-6.1-Sol High** | the agent's C port (`sol-high`) | 32 cells | 8,632 (8,331–8,759) | 28 | 🔸 **3.22×** | 1.13× | PASS | 2e-13 |
| 6 | **GPT-6.1-Terra Max** | the agent's C port (`terra-max`) | 64 cells | 8,668 (8,591–8,707) | 5 | 🔸 **3.20×** | 1.13× | PASS | 3e-13 |
| 7 | **GPT-6-Astra High** | the agent's C port (`astra-high`) | 32 cells | 9,152 (8,857–9,449) | 28 | 🔸 **3.03×** | 1.07× | PASS | 0 |
| 8 | MICM | vector8, in-place Mozart | 32 cells | 9,767 (9,195–10,135) | 31 | 🔸 **2.84×** | 1.00× | PASS | 0 |
| 9 | MICM | vector8, in-place Doolittle | 32 cells | 9,819 (9,713–9,999) | 3 | 🔸 **2.83×** | 0.99× | PASS | 1e-13 |
| 10 | MICM | vector8, separate Mozart | 32 cells | 10,890 (10,823–10,968) | 3 | 🔸 **2.55×** | 0.90× | PASS | 0 |
| 11 | MICM | vector8, separate Doolittle | 32 cells | 10,990 (10,844–11,020) | 3 | 🔸 **2.53×** | 0.89× | PASS | 1e-13 |
| 12 | MICM | vector4, in-place Doolittle | 32 cells | 11,309 (11,112–15,230) | 3 | 🔸 **2.45×** | 0.86× | PASS | 1e-13 |
| 13 | MICM | vector4, in-place Mozart | 32 cells | 11,362 (11,272–11,692) | 3 | 🔸 **2.44×** | 0.86× | PASS | 0 |
| 14 | MICM | vector4, separate Mozart | 32 cells | 12,815 (12,558–15,735) | 3 | 🔸 **2.17×** | 0.76× | PASS | 0 |
| 15 | MICM | vector4, separate Doolittle | 32 cells | 12,873 (12,822–15,256) | 3 | 🔸 **2.16×** | 0.76× | PASS | 1e-13 |
| 16 | MICM | vector2, in-place Mozart | 32 cells | 15,311 (15,144–15,446) | 3 | 🔸 **1.81×** | 0.64× | PASS | 0 |
| 17 | MICM | vector2, in-place Doolittle | 32 cells | 15,361 (15,060–15,529) | 3 | 🔸 **1.81×** | 0.64× | PASS | 1e-13 |
| 18 | MICM | vector2, separate Mozart | 32 cells | 16,640 (16,561–21,171) | 3 | 🔸 **1.67×** | 0.59× | PASS | 0 |
| 19 | MICM | vector2, separate Doolittle | 32 cells | 17,056 (16,843–20,426) | 3 | 🔸 **1.63×** | 0.57× | PASS | 1e-13 |
| 20 | MICM | vector8, in-place Doolittle | one per thread | 18,014 (17,758–18,558) | 3 | 🔸 **1.54×** | 0.54× | PASS | 1e-13 |
| 21 | MICM | vector8, in-place Mozart | one per thread | 18,192 (18,010–18,405) | 6 | 🔸 **1.53×** | 0.54× | PASS | 0 |
| 22 | MICM | vector8, separate Doolittle | one per thread | 19,027 (18,995–19,090) | 3 | 🔸 **1.46×** | 0.51× | PASS | 1e-13 |
| 23 | MICM | vector4, in-place Doolittle | one per thread | 19,076 (19,076–25,873) | 3 | 🔸 **1.46×** | 0.51× | PASS | 1e-13 |
| 24 | MICM | vector8, separate Mozart | one per thread | 19,123 (19,067–19,466) | 3 | 🔸 **1.45×** | 0.51× | PASS | 0 |
| 25 | MICM | vector4, in-place Mozart | one per thread | 19,354 (19,133–19,723) | 3 | 🔸 **1.43×** | 0.50× | PASS | 0 |
| 26 | MICM | vector128, in-place Mozart | one per thread | 19,627 (19,431–19,803) | 3 | 🔸 **1.41×** | 0.50× | PASS | 0 |
| 27 | MICM | vector128, in-place Doolittle | one per thread | 19,672 (19,635–20,508) | 3 | 🔸 **1.41×** | 0.50× | PASS | 1e-13 |
| 28 | MICM | vector4, separate Doolittle | one per thread | 20,241 (20,119–25,346) | 3 | 🔸 **1.37×** | 0.48× | PASS | 1e-13 |
| 29 | MICM | vector4, separate Mozart | one per thread | 20,311 (20,125–27,834) | 3 | 🔸 **1.37×** | 0.48× | PASS | 0 |
| 30 | MICM | vector128, separate Doolittle | one per thread | 20,914 (20,795–20,935) | 3 | 🔸 **1.33×** | 0.47× | PASS | 1e-13 |
| 31 | **GPT-6-Luna Extra High** | the agent's C port (`luna-xhigh`) | one per thread | 21,685 (21,373–22,201) | 10 | 🔸 **1.28×** | 0.45× | PASS | 2e-13 |
| 32 | MICM | vector128, separate Mozart | one per thread | 22,085 (22,015–22,090) | 3 | 🔸 **1.26×** | 0.44× | PASS | 0 |
| 33 | MICM | vector2, in-place Doolittle | one per thread | 22,115 (22,098–23,668) | 3 | 🔸 **1.26×** | 0.44× | PASS | 1e-13 |
| 34 | MICM | vector1, in-place Mozart | 32 cells | 22,242 (22,221–22,894) | 3 | 🔸 **1.25×** | 0.44× | PASS | 0 |
| 35 | MICM | vector2, in-place Mozart | one per thread | 22,380 (22,327–22,543) | 3 | 🔸 **1.24×** | 0.44× | PASS | 0 |
| 36 | MICM | vector1, in-place Doolittle | 32 cells | 22,443 (22,224–23,607) | 3 | 🔸 **1.24×** | 0.44× | PASS | 1e-13 |
| 37 | MICM | standard, in-place Doolittle | 32 cells | 22,759 (22,682–23,522) | 3 | 🔸 **1.22×** | 0.43× | PASS | 1e-13 |
| 38 | MICM | vector2, separate Mozart | one per thread | 22,908 (22,723–28,814) | 3 | 🔸 **1.21×** | 0.43× | PASS | 0 |
| 39 | MICM | standard, in-place Mozart | 32 cells | 23,357 (22,284–24,502) | 31 | 🔸 **1.19×** | 0.42× | PASS | 0 |
| 40 | MICM | vector2, separate Doolittle | one per thread | 23,531 (23,294–30,200) | 3 | 🔸 **1.18×** | 0.42× | PASS | 1e-13 |
| 41 | MICM | vector1, separate Mozart | 32 cells | 24,114 (23,924–24,464) | 3 | 🔸 **1.15×** | 0.41× | PASS | 0 |
| 42 | MICM | vector1, separate Doolittle | 32 cells | 24,145 (23,885–28,070) | 3 | 🔸 **1.15×** | 0.40× | PASS | 1e-13 |
| 43 | MICM | standard, separate Doolittle | 32 cells | 24,231 (23,813–25,295) | 3 | 🔸 **1.15×** | 0.40× | PASS | 1e-13 |
| 44 | MICM | standard, separate Mozart | 32 cells | 24,694 (23,960–24,803) | 3 | 🔸 **1.12×** | 0.40× | PASS | 0 |
| 45 | **GPT-6.1-Terra High** | the agent's C port (`terra-high`) | one cell | 25,343 (25,173–26,021) | 5 | 🔸 **1.10×** | 0.39× | PASS | 1e-13 |
| 46 | MICM | vector1, in-place Mozart | one per thread | 27,357 (26,805–27,649) | 3 | 🔸 **1.01×** | 0.36× | PASS | 0 |
| 47 | MICM | vector1, in-place Doolittle | one per thread | 27,358 (27,023–30,968) | 3 | 🔸 **1.01×** | 0.36× | PASS | 1e-13 |
| 48 | MICM | standard, in-place Mozart | one per thread | 27,759 (25,847–28,582) | 31 | 🔸 **1.00×** | 0.35× | PASS | 0 |
| 49 | MICM | standard, in-place Doolittle | one per thread | 27,880 (26,910–28,158) | 3 | 🔸 **1.00×** | 0.35× | PASS | 1e-13 |
| 50 | MICM | vector1, separate Mozart | one per thread | 27,910 (27,788–29,573) | 3 | 🔸 **0.99×** | 0.35× | PASS | 0 |
| 51 | MICM | vector1, separate Doolittle | one per thread | 28,316 (27,890–28,695) | 3 | 🔸 **0.98×** | 0.34× | PASS | 1e-13 |
| 52 | MICM | standard, separate Mozart | one per thread | 28,361 (28,036–29,072) | 3 | 🔸 **0.98×** | 0.34× | PASS | 0 |
| 53 | MICM | standard, separate Doolittle | one per thread | 28,487 (27,647–29,135) | 3 | 🔸 **0.97×** | 0.34× | PASS | 1e-13 |
| 54 | **GPT-6.1-Terra Extra High** | the agent's C port (`terra-xhigh`) | one cell | 29,239 (28,957–30,459) | 5 | 🔸 **0.95×** | 0.33× | PASS | 2e-13 |
| 55 | **GPT-6-Luna Max** | the agent's C port (`luna-max`) | one per thread | 31,518 (30,484–31,926) | 15 | 🔸 **0.88×** | 0.31× | PASS | 3e-13 |
| 56 | MICM | vector128, in-place Mozart | 32 cells | 36,531 (35,340–37,389) | 3 | 🔸 **0.76×** | 0.27× | PASS | 0 |
| 57 | MICM | vector128, in-place Doolittle | 32 cells | 36,919 (36,657–38,242) | 3 | 🔸 **0.75×** | 0.26× | PASS | 1e-13 |
| 58 | MICM | vector128, separate Doolittle | 32 cells | 47,392 (46,862–47,914) | 3 | 🔸 **0.59×** | 0.21× | PASS | 1e-13 |
| 59 | MICM | vector128, separate Mozart | 32 cells | 49,635 (49,204–50,984) | 3 | 🔸 **0.56×** | 0.20× | PASS | 0 |
| 60 | **GPT-6-Luna High** | the agent's C port (`luna-high`) | one per thread | 50,942 (50,542–51,727) | 5 | 🔸 **0.54×** | 0.19× | PASS | 5e-14 |

## One thread

Sessions 3 to 7 also timed the entries and three MICM programs on one thread,
where an entry's runs, across sessions, span at most 1.5 % and MICM's at most
4.4 %. MICM's fastest configuration keeps its lead over the default (2.84×),
and every Sol and Astra entry and terra-max still beats it, by 1.03× to 1.35×;
terra-max is third, 1.17 times faster than it. luna-xhigh is 2.41 times MICM's
default and 0.85 times its fastest; terra-high is level with MICM's default
(1.00×), and terra-xhigh is 0.86 times it, luna-max 0.79 times, and luna-high
0.46 times. Here "fastest MICM" is the fastest of the
three MICM programs timed on one thread.

| Rank | Entrant | Configuration | Cell groups | Median ms (range) | Runs | vs MICM default | vs fastest MICM | Gate | Largest relative difference |
|---:|---|---|---|---:|---:|---:|---:|---|---:|
| 1 | **GPT-6.1-Sol Max** | the agent's C port (`sol-max`) | 32 cells | 37,661 (37,573–37,820) | 25 | 🥇 **3.84×** | 1.35× | PASS | 1e-13 |
| 2 | **GPT-6-Astra Extra High** | the agent's C port (`astra-xhigh`) | 32 cells | 38,330 (38,095–38,514) | 25 | 🥈 **3.77×** | 1.33× | PASS | 2e-13 |
| 3 | **GPT-6.1-Terra Max** | the agent's C port (`terra-max`) | 64 cells | 43,691 (43,676–43,762) | 5 | 🥉 **3.31×** | 1.17× | PASS | 3e-13 |
| 4 | **GPT-6.1-Sol Extra High** | the agent's C port (`sol-xhigh`) | 32 cells | 44,202 (44,026–44,441) | 25 | 🔸 **3.27×** | 1.15× | PASS | 0 |
| 5 | **GPT-6-Astra Max** | the agent's C port (`astra-max`) | 32 cells | 45,390 (45,271–45,629) | 20 | 🔸 **3.19×** | 1.12× | PASS | 3e-13 |
| 6 | **GPT-6.1-Sol High** | the agent's C port (`sol-high`) | 32 cells | 46,791 (46,640–46,983) | 25 | 🔸 **3.09×** | 1.09× | PASS | 2e-13 |
| 7 | **GPT-6-Astra High** | the agent's C port (`astra-high`) | 32 cells | 49,322 (49,180–49,687) | 25 | 🔸 **2.93×** | 1.03× | PASS | 0 |
| 8 | MICM | vector8, in-place Mozart | 32 cells | 50,950 (50,064–51,211) | 25 | 🔸 **2.84×** | 1.00× | PASS | 0 |
| 9 | **GPT-6-Luna Extra High** | the agent's C port (`luna-xhigh`) | one per thread | 60,153 (59,903–60,344) | 10 | 🔸 **2.41×** | 0.85× | PASS | 2e-13 |
| 10 | MICM | standard, in-place Mozart | 32 cells | 135,790 (133,882–139,733) | 25 | 🔸 **1.07×** | 0.38× | PASS | 0 |
| 11 | **GPT-6.1-Terra High** | the agent's C port (`terra-high`) | one cell | 144,516 (143,201–144,696) | 5 | 🔸 **1.00×** | 0.35× | PASS | 1e-13 |
| 12 | MICM | standard, in-place Mozart | one per thread | 144,668 (143,680–146,770) | 25 | 🔸 **1.00×** | 0.35× | PASS | 0 |
| 13 | **GPT-6.1-Terra Extra High** | the agent's C port (`terra-xhigh`) | one cell | 168,884 (166,591–169,035) | 5 | 🔸 **0.86×** | 0.30× | PASS | 2e-13 |
| 14 | **GPT-6-Luna Max** | the agent's C port (`luna-max`) | one per thread | 182,866 (182,291–184,055) | 15 | 🔸 **0.79×** | 0.28× | PASS | 3e-13 |
| 15 | **GPT-6-Luna High** | the agent's C port (`luna-high`) | one per thread | 311,252 (308,706–312,341) | 5 | 🔸 **0.46×** | 0.16× | PASS | 5e-14 |

The configurations are explained on [[MICM configurations|MICM-Configurations]].
The data are in
[`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations)
and
[`results/2026-10-15-astra-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-astra-verification),
[`results/2026-10-16-astra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-16-astra-max-verification),
[`results/2026-10-19-luna-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-luna-max-verification),
[`results/2026-10-20-luna-xhigh-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-20-luna-xhigh-verification),
and
[`results/2026-11-17-tier1-all-twelve-timing`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-11-17-tier1-all-twelve-timing),
and the boards are generated by
[`admin/leaderboard.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/leaderboard.py).
