# Leaderboard

Every program timed so far on the Tier 1 benchmark, fastest first. That means
the agents' C ports, and MICM in each of its 24 CPU solver configurations with
two cell groupings.

**This is not the official ranking.** The official Tier 1 ranking will time each
entry on an undisclosed input and add a blind code review; see
[[Tier 1 Design|Tier-1-Design]]. This board compares the entries with every
configuration of MICM on the same benchmark.

- **Benchmark:**
  - TS1, 10,000 cells (seed 2026), 100 steps of 30 s, after one warm-up step;
  - 10 threads on the run machine (Apple M5, 4 Super and 6 Efficiency cores),
    with a 1-thread board [below](#one-thread);
  - builds with clang and `-O3 -DNDEBUG`.
- **Time:** the median `elapsed_ms` of every run in five interleaved sessions
  on 2026-10-15, 16, and 19 to 20:
  - session 1: the four entries then finished, and MICM's in-place Mozart
    configurations;
  - session 2: the other 18 configurations;
  - sessions 3, 4, and 5, after astra-xhigh, astra-max, and luna-max
    finished: all the entries so far, with MICM's default, the default with
    32-cell groups, and the fastest configuration, at 10 and 1 threads.

  A program's medians in different sessions differ by at most 2.6 % for the
  entries and 3.1 % for MICM (the default with 32-cell groups, sessions 1
  and 2).
- **Correctness:** every run's final state was checked against MICM's default
  result to 1e-10 relative, and every run passed. The last column is the
  largest relative difference found.
- **Speedups:** relative to MICM's default (standard ordering, in-place Mozart
  LU, one cell group per thread), in bold, and to the fastest MICM
  configuration. The diamond beside each speedup over MICM's default shows the
  place on its board: gold, silver, and bronze for the first three, then grey,
  darker for higher places.
- **Cell groups:** "one per thread" means 1,000 cells per group on 10 threads.
  The Sol and Astra entries use 32-cell groups by default; luna-max keeps
  MICM's default, one group per thread.
- **Runs:** three per MICM configuration, six for vector8 in-place Mozart with
  one group per thread, and 21 for the three MICM programs timed in all five
  sessions; 18 per entry, 15 for astra-xhigh, ten for astra-max, and five for
  luna-max.
- **Other load:** web-research agents and light checking of their sources ran
  during parts of sessions 1 and 2. With them, Claude Code used about 16 % of one
  core, while the benchmark used 9.6 of the 10. Nothing else ran during sessions
  3 and 4. During session 5 no agent ran; macOS's media analysis daemon used
  about one core in 22 of its 91 one-minute samples. The rotating rounds spread
  any effect across all the programs.

The six Sol and Astra entries take the top six places, ahead of every MICM
configuration. luna-max is 51st of 55, ahead only of MICM's four vector128
configurations with 32-cell groups.

| Rank | Entrant | Configuration | Cell groups | Median ms (range) | Runs | vs MICM default | vs fastest MICM | Gate | Largest relative difference |
|---:|---|---|---|---:|---:|---:|---:|---|---:|
| 1 | **GPT-6.1-Sol Max** | the agent's C port (`sol-max`) | 32 cells | 7,148 (6,942–7,250) | 18 | <img src="images/diamond-gold.png" width="16" alt="1st"> **3.88×** | 1.37× | PASS | 1e-13 |
| 2 | **GPT-6-Astra Extra High** | the agent's C port (`astra-xhigh`) | 32 cells | 7,295 (7,095–7,418) | 15 | <img src="images/diamond-silver.png" width="16" alt="2nd"> **3.81×** | 1.34× | PASS | 2e-13 |
| 3 | **GPT-6.1-Sol Extra High** | the agent's C port (`sol-xhigh`) | 32 cells | 8,200 (7,886–8,359) | 18 | <img src="images/diamond-bronze.png" width="16" alt="3rd"> **3.39×** | 1.19× | PASS | 0 |
| 4 | **GPT-6-Astra Max** | the agent's C port (`astra-max`) | 32 cells | 8,372 (8,090–8,446) | 10 | <img src="images/diamond-grey-01.png" width="16" alt="4th"> **3.32×** | 1.17× | PASS | 3e-13 |
| 5 | **GPT-6.1-Sol High** | the agent's C port (`sol-high`) | 32 cells | 8,660 (8,331–8,759) | 18 | <img src="images/diamond-grey-01.png" width="16" alt="5th"> **3.21×** | 1.13× | PASS | 2e-13 |
| 6 | **GPT-6-Astra High** | the agent's C port (`astra-high`) | 32 cells | 9,093 (8,857–9,299) | 18 | <img src="images/diamond-grey-01.png" width="16" alt="6th"> **3.05×** | 1.07× | PASS | 0 |
| 7 | MICM | vector8, in-place Mozart | 32 cells | 9,771 (9,195–10,135) | 21 | <img src="images/diamond-grey-02.png" width="16" alt="7th"> **2.84×** | 1.00× | PASS | 0 |
| 8 | MICM | vector8, in-place Doolittle | 32 cells | 9,819 (9,713–9,999) | 3 | <img src="images/diamond-grey-02.png" width="16" alt="8th"> **2.83×** | 1.00× | PASS | 1e-13 |
| 9 | MICM | vector8, separate Mozart | 32 cells | 10,890 (10,823–10,968) | 3 | <img src="images/diamond-grey-02.png" width="16" alt="9th"> **2.55×** | 0.90× | PASS | 0 |
| 10 | MICM | vector8, separate Doolittle | 32 cells | 10,990 (10,844–11,020) | 3 | <img src="images/diamond-grey-02.png" width="16" alt="10th"> **2.53×** | 0.89× | PASS | 1e-13 |
| 11 | MICM | vector4, in-place Doolittle | 32 cells | 11,309 (11,112–15,230) | 3 | <img src="images/diamond-grey-03.png" width="16" alt="11th"> **2.45×** | 0.86× | PASS | 1e-13 |
| 12 | MICM | vector4, in-place Mozart | 32 cells | 11,362 (11,272–11,692) | 3 | <img src="images/diamond-grey-03.png" width="16" alt="12th"> **2.44×** | 0.86× | PASS | 0 |
| 13 | MICM | vector4, separate Mozart | 32 cells | 12,815 (12,558–15,735) | 3 | <img src="images/diamond-grey-03.png" width="16" alt="13th"> **2.17×** | 0.76× | PASS | 0 |
| 14 | MICM | vector4, separate Doolittle | 32 cells | 12,873 (12,822–15,256) | 3 | <img src="images/diamond-grey-03.png" width="16" alt="14th"> **2.16×** | 0.76× | PASS | 1e-13 |
| 15 | MICM | vector2, in-place Mozart | 32 cells | 15,311 (15,144–15,446) | 3 | <img src="images/diamond-grey-03.png" width="16" alt="15th"> **1.81×** | 0.64× | PASS | 0 |
| 16 | MICM | vector2, in-place Doolittle | 32 cells | 15,361 (15,060–15,529) | 3 | <img src="images/diamond-grey-04.png" width="16" alt="16th"> **1.81×** | 0.64× | PASS | 1e-13 |
| 17 | MICM | vector2, separate Mozart | 32 cells | 16,640 (16,561–21,171) | 3 | <img src="images/diamond-grey-04.png" width="16" alt="17th"> **1.67×** | 0.59× | PASS | 0 |
| 18 | MICM | vector2, separate Doolittle | 32 cells | 17,056 (16,843–20,426) | 3 | <img src="images/diamond-grey-04.png" width="16" alt="18th"> **1.63×** | 0.57× | PASS | 1e-13 |
| 19 | MICM | vector8, in-place Doolittle | one per thread | 18,014 (17,758–18,558) | 3 | <img src="images/diamond-grey-04.png" width="16" alt="19th"> **1.54×** | 0.54× | PASS | 1e-13 |
| 20 | MICM | vector8, in-place Mozart | one per thread | 18,192 (18,010–18,405) | 6 | <img src="images/diamond-grey-04.png" width="16" alt="20th"> **1.53×** | 0.54× | PASS | 0 |
| 21 | MICM | vector8, separate Doolittle | one per thread | 19,027 (18,995–19,090) | 3 | <img src="images/diamond-grey-05.png" width="16" alt="21st"> **1.46×** | 0.51× | PASS | 1e-13 |
| 22 | MICM | vector4, in-place Doolittle | one per thread | 19,076 (19,076–25,873) | 3 | <img src="images/diamond-grey-05.png" width="16" alt="22nd"> **1.46×** | 0.51× | PASS | 1e-13 |
| 23 | MICM | vector8, separate Mozart | one per thread | 19,123 (19,067–19,466) | 3 | <img src="images/diamond-grey-05.png" width="16" alt="23rd"> **1.45×** | 0.51× | PASS | 0 |
| 24 | MICM | vector4, in-place Mozart | one per thread | 19,354 (19,133–19,723) | 3 | <img src="images/diamond-grey-05.png" width="16" alt="24th"> **1.43×** | 0.50× | PASS | 0 |
| 25 | MICM | vector128, in-place Mozart | one per thread | 19,627 (19,431–19,803) | 3 | <img src="images/diamond-grey-06.png" width="16" alt="25th"> **1.41×** | 0.50× | PASS | 0 |
| 26 | MICM | vector128, in-place Doolittle | one per thread | 19,672 (19,635–20,508) | 3 | <img src="images/diamond-grey-06.png" width="16" alt="26th"> **1.41×** | 0.50× | PASS | 1e-13 |
| 27 | MICM | vector4, separate Doolittle | one per thread | 20,241 (20,119–25,346) | 3 | <img src="images/diamond-grey-06.png" width="16" alt="27th"> **1.37×** | 0.48× | PASS | 1e-13 |
| 28 | MICM | vector4, separate Mozart | one per thread | 20,311 (20,125–27,834) | 3 | <img src="images/diamond-grey-06.png" width="16" alt="28th"> **1.37×** | 0.48× | PASS | 0 |
| 29 | MICM | vector128, separate Doolittle | one per thread | 20,914 (20,795–20,935) | 3 | <img src="images/diamond-grey-06.png" width="16" alt="29th"> **1.33×** | 0.47× | PASS | 1e-13 |
| 30 | MICM | vector128, separate Mozart | one per thread | 22,085 (22,015–22,090) | 3 | <img src="images/diamond-grey-07.png" width="16" alt="30th"> **1.26×** | 0.44× | PASS | 0 |
| 31 | MICM | vector2, in-place Doolittle | one per thread | 22,115 (22,098–23,668) | 3 | <img src="images/diamond-grey-07.png" width="16" alt="31st"> **1.26×** | 0.44× | PASS | 1e-13 |
| 32 | MICM | vector1, in-place Mozart | 32 cells | 22,242 (22,221–22,894) | 3 | <img src="images/diamond-grey-07.png" width="16" alt="32nd"> **1.25×** | 0.44× | PASS | 0 |
| 33 | MICM | vector2, in-place Mozart | one per thread | 22,380 (22,327–22,543) | 3 | <img src="images/diamond-grey-07.png" width="16" alt="33rd"> **1.24×** | 0.44× | PASS | 0 |
| 34 | MICM | vector1, in-place Doolittle | 32 cells | 22,443 (22,224–23,607) | 3 | <img src="images/diamond-grey-07.png" width="16" alt="34th"> **1.24×** | 0.44× | PASS | 1e-13 |
| 35 | MICM | standard, in-place Doolittle | 32 cells | 22,759 (22,682–23,522) | 3 | <img src="images/diamond-grey-08.png" width="16" alt="35th"> **1.22×** | 0.43× | PASS | 1e-13 |
| 36 | MICM | vector2, separate Mozart | one per thread | 22,908 (22,723–28,814) | 3 | <img src="images/diamond-grey-08.png" width="16" alt="36th"> **1.21×** | 0.43× | PASS | 0 |
| 37 | MICM | standard, in-place Mozart | 32 cells | 23,479 (22,284–24,502) | 21 | <img src="images/diamond-grey-08.png" width="16" alt="37th"> **1.18×** | 0.42× | PASS | 0 |
| 38 | MICM | vector2, separate Doolittle | one per thread | 23,531 (23,294–30,200) | 3 | <img src="images/diamond-grey-08.png" width="16" alt="38th"> **1.18×** | 0.42× | PASS | 1e-13 |
| 39 | MICM | vector1, separate Mozart | 32 cells | 24,114 (23,924–24,464) | 3 | <img src="images/diamond-grey-09.png" width="16" alt="39th"> **1.15×** | 0.41× | PASS | 0 |
| 40 | MICM | vector1, separate Doolittle | 32 cells | 24,145 (23,885–28,070) | 3 | <img src="images/diamond-grey-09.png" width="16" alt="40th"> **1.15×** | 0.40× | PASS | 1e-13 |
| 41 | MICM | standard, separate Doolittle | 32 cells | 24,231 (23,813–25,295) | 3 | <img src="images/diamond-grey-09.png" width="16" alt="41st"> **1.15×** | 0.40× | PASS | 1e-13 |
| 42 | MICM | standard, separate Mozart | 32 cells | 24,694 (23,960–24,803) | 3 | <img src="images/diamond-grey-09.png" width="16" alt="42nd"> **1.12×** | 0.40× | PASS | 0 |
| 43 | MICM | vector1, in-place Mozart | one per thread | 27,357 (26,805–27,649) | 3 | <img src="images/diamond-grey-09.png" width="16" alt="43rd"> **1.01×** | 0.36× | PASS | 0 |
| 44 | MICM | vector1, in-place Doolittle | one per thread | 27,358 (27,023–30,968) | 3 | <img src="images/diamond-grey-10.png" width="16" alt="44th"> **1.01×** | 0.36× | PASS | 1e-13 |
| 45 | MICM | standard, in-place Mozart | one per thread | 27,759 (25,847–28,582) | 21 | <img src="images/diamond-grey-10.png" width="16" alt="45th"> **1.00×** | 0.35× | PASS | 0 |
| 46 | MICM | standard, in-place Doolittle | one per thread | 27,880 (26,910–28,158) | 3 | <img src="images/diamond-grey-10.png" width="16" alt="46th"> **1.00×** | 0.35× | PASS | 1e-13 |
| 47 | MICM | vector1, separate Mozart | one per thread | 27,910 (27,788–29,573) | 3 | <img src="images/diamond-grey-10.png" width="16" alt="47th"> **0.99×** | 0.35× | PASS | 0 |
| 48 | MICM | vector1, separate Doolittle | one per thread | 28,316 (27,890–28,695) | 3 | <img src="images/diamond-grey-10.png" width="16" alt="48th"> **0.98×** | 0.35× | PASS | 1e-13 |
| 49 | MICM | standard, separate Mozart | one per thread | 28,361 (28,036–29,072) | 3 | <img src="images/diamond-grey-11.png" width="16" alt="49th"> **0.98×** | 0.34× | PASS | 0 |
| 50 | MICM | standard, separate Doolittle | one per thread | 28,487 (27,647–29,135) | 3 | <img src="images/diamond-grey-11.png" width="16" alt="50th"> **0.97×** | 0.34× | PASS | 1e-13 |
| 51 | **GPT-6-Luna Max** | the agent's C port (`luna-max`) | one per thread | 30,914 (30,484–31,633) | 5 | <img src="images/diamond-grey-11.png" width="16" alt="51st"> **0.90×** | 0.32× | PASS | 3e-13 |
| 52 | MICM | vector128, in-place Mozart | 32 cells | 36,531 (35,340–37,389) | 3 | <img src="images/diamond-grey-11.png" width="16" alt="52nd"> **0.76×** | 0.27× | PASS | 0 |
| 53 | MICM | vector128, in-place Doolittle | 32 cells | 36,919 (36,657–38,242) | 3 | <img src="images/diamond-grey-12.png" width="16" alt="53rd"> **0.75×** | 0.26× | PASS | 1e-13 |
| 54 | MICM | vector128, separate Doolittle | 32 cells | 47,392 (46,862–47,914) | 3 | <img src="images/diamond-grey-12.png" width="16" alt="54th"> **0.59×** | 0.21× | PASS | 1e-13 |
| 55 | MICM | vector128, separate Mozart | 32 cells | 49,635 (49,204–50,984) | 3 | <img src="images/diamond-grey-12.png" width="16" alt="55th"> **0.56×** | 0.20× | PASS | 0 |

## One thread

Sessions 3 to 5 also timed the entries and three MICM programs on one thread,
where an entry's runs, across sessions, span at most 1.1 % and MICM's at most
2.3 %. MICM's fastest configuration keeps its lead over the default (2.85×),
and every Sol and Astra entry still beats it, by 1.03× to 1.35×; luna-max is
0.79 times MICM's default. Here "fastest MICM" is the fastest of the
three MICM programs timed on one thread.

| Rank | Entrant | Configuration | Cell groups | Median ms (range) | Runs | vs MICM default | vs fastest MICM | Gate | Largest relative difference |
|---:|---|---|---|---:|---:|---:|---:|---|---:|
| 1 | **GPT-6.1-Sol Max** | the agent's C port (`sol-max`) | 32 cells | 37,629 (37,573–37,698) | 15 | <img src="images/diamond-gold.png" width="16" alt="1st"> **3.84×** | 1.35× | PASS | 1e-13 |
| 2 | **GPT-6-Astra Extra High** | the agent's C port (`astra-xhigh`) | 32 cells | 38,365 (38,095–38,514) | 15 | <img src="images/diamond-silver.png" width="16" alt="2nd"> **3.77×** | 1.32× | PASS | 2e-13 |
| 3 | **GPT-6.1-Sol Extra High** | the agent's C port (`sol-xhigh`) | 32 cells | 44,164 (44,026–44,298) | 15 | <img src="images/diamond-bronze.png" width="16" alt="3rd"> **3.27×** | 1.15× | PASS | 0 |
| 4 | **GPT-6-Astra Max** | the agent's C port (`astra-max`) | 32 cells | 45,390 (45,294–45,488) | 10 | <img src="images/diamond-grey-01.png" width="16" alt="4th"> **3.18×** | 1.12× | PASS | 3e-13 |
| 5 | **GPT-6.1-Sol High** | the agent's C port (`sol-high`) | 32 cells | 46,769 (46,640–46,911) | 15 | <img src="images/diamond-grey-03.png" width="16" alt="5th"> **3.09×** | 1.08× | PASS | 2e-13 |
| 6 | **GPT-6-Astra High** | the agent's C port (`astra-high`) | 32 cells | 49,258 (49,180–49,611) | 15 | <img src="images/diamond-grey-05.png" width="16" alt="6th"> **2.93×** | 1.03× | PASS | 0 |
| 7 | MICM | vector8, in-place Mozart | 32 cells | 50,673 (50,087–51,211) | 15 | <img src="images/diamond-grey-07.png" width="16" alt="7th"> **2.85×** | 1.00× | PASS | 0 |
| 8 | MICM | standard, in-place Mozart | 32 cells | 135,739 (133,882–136,927) | 15 | <img src="images/diamond-grey-08.png" width="16" alt="8th"> **1.06×** | 0.37× | PASS | 0 |
| 9 | MICM | standard, in-place Mozart | one per thread | 144,522 (143,714–145,461) | 15 | <img src="images/diamond-grey-10.png" width="16" alt="9th"> **1.00×** | 0.35× | PASS | 0 |
| 10 | **GPT-6-Luna Max** | the agent's C port (`luna-max`) | one per thread | 183,244 (182,292–184,055) | 5 | <img src="images/diamond-grey-12.png" width="16" alt="10th"> **0.79×** | 0.28× | PASS | 3e-13 |

The configurations are explained on [[MICM configurations|MICM-Configurations]].
The data are in
[`results/2026-10-15-micm-configurations`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-micm-configurations)
and
[`results/2026-10-15-astra-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-15-astra-verification),
[`results/2026-10-16-astra-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-16-astra-max-verification),
and
[`results/2026-10-19-luna-max-verification`](https://github.com/NCAR/TurboMICM/tree/main/results/2026-10-19-luna-max-verification),
and the boards are generated by
[`admin/leaderboard.py`](https://github.com/NCAR/TurboMICM/blob/main/admin/leaderboard.py).
