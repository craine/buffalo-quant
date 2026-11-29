# Quant review: 2026-11-29-allen-exkc (commit a109e854)

**Verdict: don't publish as is (publish after fixes Q1-Q4).** Every number reproduces; the problem is the word "smaller/shrinks" for the dip, plus a clipped chart.

## Independent re-derivation (own pandas/SQLite script, not the generator)
Filter: REG, epa not null, pass=1 or qb_scramble=1, two_point_attempt != 1, play_type != no_play, QB = COALESCE(passer, rusher), games with 15+ dropbacks, numbered within season; 2018-2025 + 2026 wk<=12. No duplicate (game_id, play_id). 2026 fingerprint 28843 plays / -180.1391 EPA matches.

| Number | Mine | Story |
|---|---|---|
| Allen first 6 | +0.2746 | +0.27 |
| Games 7-11 (wk 8-12; wk 7 bye) | -0.0212 on 169 | -0.02, 169 |
| KC (2026_12_KC_BUF), game 11 | -0.3777 on 26; worst of all 11 games | -0.38, "worst game of the year" |
| Without KC | +0.0436 on 143 | +0.04, 143 |
| Worst other games 7-11 (MIA wk 11) | -0.0321 | -0.03 |
| Full-stretch fit (196 seasons) | mid = 0.041 + 0.415 x first; expect +0.155 | +0.15 (matches published story) |
| With KC: residual / bigger than | -0.176 / 91.3% | -0.18 / 91% |
| Only Allen drops KC: residual / bigger | -0.111 / 78.6% | -0.11 / 79% |
| Fair (every season drops worst game 7-11 by per-game rate): fit | mid = 0.121 + 0.432 x first; expect +0.239 | +0.24 |
| Fair: residual / bigger than | -0.196 / 89.8% (no ties), n 196 | -0.20 / 90% / 196 |
| 86% (published forecast) | not re-fit here; matches published story and its logger assert | 86% |

Consistency: drop-worst is applied by per-game EPA/dropback to every 2018-2025 season with 12+ games, including Allen 2020-25 (his blue dots: 2020 .175, 2021 .295, 2022 .150, 2023 .147, 2024 .285, 2025 .291 match the chart). The same rule applied to Allen 2026 removes KC, so the "without KC" dot is the fair point. KC weather: `weather` = "Rain Temp: 33° F, Humidity: 97%, Wind: NE 19 mph"; `temp` and `wind` NULL; roof outdoors. Claim and stat-heads disclosure correct.

## Issues
**Q1 (blocking). "Dip is smaller / shrinks" contradicts the story's own measure.** The dip (shortfall vs. what usually happens) is -0.18 with KC and -0.20 in the fair version: it is slightly bigger, not smaller. It only shrinks (-0.11) in the comparison the story itself calls unfair. Headline, site dek and hero note all say it shrank.
- Generator md title: `# Take out the Kansas City rain game and Allen's dip is smaller, but still bigger than 9 in 10 seasons` -> `# Take out the Kansas City rain game and Allen's numbers rise, but his dip is still bigger than 9 in 10 seasons`
- build.py dek: `Take out the Kansas City rain game and Allen's dip shrinks. Take out every quarterback's worst midseason game, to be fair, and it's still bigger than 90% of seasons.` -> `Take out the Kansas City rain game and Allen's games 7-11 look better. Take out every quarterback's worst midseason game, to be fair, and his dip is still bigger than 90% of seasons.`
- Hero note: `Taking out the rain game shrinks Allen's dip, but taking out everyone's worst game keeps it bigger than {fair['bigger']:.0%} of seasons.` -> `Taking out the rain game lifts Allen's numbers, but take out everyone's worst game too and his dip is still bigger than {fair['bigger']:.0%} of quarterback seasons.`

**Q2 (blocking, chart). 5 of the 196 gray seasons are clipped off the top** (games 7-11 without worst game of 0.50 to 0.85; one sits half-cut on the top edge) while the footer says 196. Fix in generator: `ax.set_ylim(-0.4, 0.5)` -> `ax.set_ylim(-0.4, 0.9)` (re-check label placement after).

**Q3. "our 86% call" implies a Ledger entry that doesn't exist yet** (src/ledger/log_allen_rest_2026.py not run; predictions.csv has no such row). `our {with_kc['p']:.0%} call` -> `our {with_kc['p']:.0%} forecast` (or keep "call" only once it is logged before the Dec. 6 kickoff).

**Q4 (soft overclaim, recommended).** "Every quarterback has a bad game in a five-game stretch" isn't computed. A real number supports it: dropping each season's worst game lifts the average QB-season games 7-11 from +0.08 to +0.16 (0.0765 -> 0.1576, my query; matches the published story's +0.076). Suggested: `Every quarterback has a bad game in a five-game stretch: weather, injuries, a great defense.` -> `Almost every quarterback has a bad game in a five-game stretch: weather, injuries, a great defense. Drop each season's worst one and the typical quarterback's games 7-11 jump from +0.08 to +0.16.` (writer must add both numbers to the generator).

## Also verified
Table rows (169/-0.02/91%, 143/+0.04/79%, 143/+0.04/90%), stat-heads lines (expectations +0.15/+0.24, residuals -0.18/-0.11/-0.20, definition "less negative than Allen's" = strict >), 196 seasons, "since 2018", 9 in 10 (89.8%). No betting language. Small sample: 143/169 plays over 4-5 games; the published story already flags five games as small. New PNG not yet in published_images.json (freeze on publish).
