# Quant review, round 2: 2026-11-29-allen-midseason (commit 5e8d6fa1)

**Verdict: FAIL, one line.** Every number in the body, stat-heads, chart, hero and dek now matches my independent
re-derivation. One round-1 overclaim was fixed in the lede but survives in the hero note.

## Required fix

**Hero note (`reports/2026-11-29-allen-midseason.hero.json`, generator line building `"note"`).** Same overclaim as
round-1 issue 7: Allen's seasons ran from 0.105 below the line (2022) to 0.074 above (2021); only the average is on the line.
- Old: "Allen's past dips landed where his hot starts predicted. 2026's dip is bigger than 91% of quarterback seasons since 2018, and dips like it usually bounce back."
- New: "On average, Allen's past dips landed where his hot starts predicted. 2026's dip is bigger than 91% of quarterback seasons since 2018, and dips like it usually bounce back."

## Re-derived (my queries on `raw_pbp`, two-point tries and no-plays excluded)

| Story | Mine |
|---|---|
| 196 seasons, 51% dropped | 196, 0.505 |
| 48 hot starts, 85%, by 0.13 | 48, 0.854, 0.130 |
| Allen all 6 seasons; 2021 barely (0.204 -> 0.200) | same |
| Allen first-6 range +0.20 to +0.34 | 0.204 to 0.340 |
| 0.01 below the line on average | -0.012 |
| Opponents +0.05 vs +0.04 | 0.0515 vs 0.0416 |
| Cold: 2 of 30 (6 indoor, 1 no temp); 20 of 32 | same |
| Games 12 on +0.22, games 7-11 +0.14 | 0.222, 0.143 |
| Interceptions 1.5% / 2.9%; 2026 4 on 200 (2.0%), 7 on 169 (4.1%) | same |
| 2026 first 6 +0.27 | 0.2746 (+0.27; my round-1 table's "+0.28" was my rounding error from 0.275) |
| Expected games 7-11 +0.15; actual -0.02 on 169; 91% | 0.15500, -0.021, 169, 0.913 |
| 139 seasons, forecast +0.14, 86% | 139, 0.136, 0.862 |
| Second way 86% (0.856) | 0.856 |
| 27 similar, 85% | 27, 0.852 |
| 38 dips like his, 11 ended before game 15 | 38, 11 |
| Typical games 7-11 +0.08 (0.076); league average +0.044 | 0.0765, 0.0439 |
| Fit 0.041 + 0.415x; forecast 0.030 + 0.405 + 0.214, SD 0.145 | same |
| Week 8 interception vs BAL, 1st-and-10, Q1, -4.4 | 2026_08_BAL_BUF, Q1 4:17, 1st-and-10 at own 16, picked at BUF 17, EPA -4.384 |

## Checks
- Filter now in both the main query and the example-play query. Pins updated and match.
- The example play is the costliest interception in games 7-11 (picked by code, `ORDER BY epa LIMIT 1`). Fine as an
  illustration; the text says "one real example", not "typical".
- "About the same" for opponents, and the new assert (`abs(diff) < 0.02`), are honest.
- Chart: values and footer match; labels no longer collide.
- Site dek ("so do most quarterbacks") matches 85%.
- Logger: asserts -0.021 / 0.86 match; claim text is the agreed wording and matches the story (-0.02, 15+ dropbacks,
  two-point tries excluded); kickoff check `2026_13_BUF_NE` (2026-12-06 16:25 ET) is the next Bills game. Not run.
  Open item (Charlie's call): what happens if Allen plays no 15+ dropback game after Week 12.
- No betting language. Every number comes from the generator.
