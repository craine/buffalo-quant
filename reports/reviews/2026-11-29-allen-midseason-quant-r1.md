# Quant review: 2026-11-29-allen-midseason (commit ea1c2cad)

**Verdict: FAIL (don't publish as is; publish after fixes).** The story's shape survives every check, but the
measure breaks a CLAUDE.md rule (two-point tries are counted as pass plays), and fixing it changes about a dozen published
numbers. Several smaller overclaims and one false method statement also need fixing.

All numbers below come from my own script (`/tmp/qrev/*.py`, reading `raw_pbp` directly, not the writer's functions).

## Issues, ranked

### 1. Two-point tries and no-plays are counted as pass plays (blocker)
CLAUDE.md: "Exclude kneels, spikes, two-point tries, and no-plays." The query filters `pass = 1 OR qb_scramble = 1` with
non-null EPA only. That keeps 810 two-point dropbacks league-wide (EPA sum -49.9; 24 of them Allen's) and 11 `no_play` rows.

Re-run with `two_point_attempt != 1 AND play_type != 'no_play'` added (everything else unchanged):

| Number | Published | Corrected |
|---|---|---|
| QB seasons in fit (12+ games) | 197 | 196 |
| Games 7-11 worse than first 6, all seasons | 50% | 51% (0.505) |
| Hot starts (+0.20 or better) | 46 | 48 |
| Share of hot starts that dropped | 83% | 85% (0.854) |
| Average drop | 0.13 | 0.13 |
| Allen seasons with a drop, 2020-25 | 5 of 6 | **6 of 6** (2021: 0.204 then 0.200) |
| Allen vs fit, mean | -0.01 (-0.008) | -0.01 (-0.012) |
| Allen 2026 first 6 | +0.27 | +0.28 (0.275) |
| Allen 2026 games 7-11 | -0.03 on 170 | -0.02 (-0.021) on 169 |
| Expected games 7-11 for 2026 | +0.15 | +0.15 (0.15500) |
| Bigger shortfall than | 91% | 91% (0.913) |
| Rest-of-season forecast | +0.13 | +0.14 (0.136) |
| P(better rest of way) | 87% (0.866) | 86% (0.862) |
| Similar seasons / share better | 24 / 83% | 27 / 85% (0.852) |
| 2026 interceptions first 6 | 4 on 203 (2.0%) | 4 on 200 (2.0%) |
| 2026 interceptions games 7-11 | 7 on 170 (4.1%) | 7 on 169 (4.1%) |
| Fit (stat-heads) | 0.040 + 0.417x | 0.041 + 0.415x |
| Forecast (stat-heads) | 0.030 + 0.410 + 0.214, SD 0.144 | 0.030 + 0.405 + 0.214, SD 0.145 |

Unchanged: Allen first-6 range +0.20 to +0.34; Allen 2020-25 interceptions 1.5% / 2.9%; opponents +0.05 / +0.04;
Allen games 12 on +0.22 vs games 7-11 +0.14; cold counts.

Fix: add the two filters to the query in `src/reports/allen_midseason_nov29.py` (line 52), update every pin (lines 102-109),
the logger's asserts (`-0.027` -> `-0.021`, `0.87` -> `0.86`), and the text "Games 7-11 came in lower in 5 of 6 seasons
(2021 was about even)" -> "Games 7-11 came in lower in all 6 seasons (in 2021 only barely)". "5 of 6" also appears in the lede.

### 2. "domes count as known" is false; the cold count needs a different denominator (high)
Indoor games have no temperature in `raw_pbp.temp`: all 14 of Allen's 2020-25 dome/closed-roof games are null. The 23
missing temperatures are 14 indoor games plus 9 outdoor games. Games 7-11 (30 games): 23 known, 2 under 40, 6 indoor,
1 outdoor with no temperature (2022_08_GB_BUF). Games 12 on (32 games): 28 known, 20 under 40, 4 indoor, 0 outdoor missing.

"2 of 23" understates nothing in Allen's favor (indoor games can't be cold), but the stat-heads line is wrong and
"with a recorded temperature" hides that most of the gaps are domes.
- Old: "Of his games 7-11 with a recorded temperature, 2 of 23 were under 40 degrees. The cold comes later
  (20 of 28 games 12 on)"
- New: "Only 2 of his 30 games 7-11 were outdoors under 40 degrees (6 were indoors, and 1 has no temperature on record).
  The cold comes later: 20 of his 32 games 12 on."
- Stat-heads old: "missing for some outdoor games (23 of Allen's 98 games 2020-2025); domes count as known."
- Stat-heads new: "not recorded for indoor games (14 of Allen's 98 games 2020-2025) or for 9 outdoor games."
The writer computes these counts in code.

### 3. "If anything, midseason was the easier stretch" overclaims (medium)
Opponents allowed +0.051 (games 7-11, 30 games, SE 0.017) vs +0.041 (first 6, 36 games, SE 0.018). The difference, 0.01,
is about 0.4 standard errors and a tenth of the spread between defenses (SD 0.098). It's no difference.
- Old: "If anything, midseason was the easier stretch."
- New: "About the same. Midseason wasn't a tougher stretch."
(Worth adding: his games 12 on came against tougher defenses, +0.00, and he was still better.)

### 4. "zero is roughly average" is wrong (medium)
League-wide, a dropback averages +0.04 (2018-25); the average starter season in the fit sample has games 7-11 at +0.08.
Zero is below average for a starter. Old: "About +0.20 is excellent; zero is roughly average."
New: "About +0.20 is excellent; zero means the pass plays broke even, and a typical starter is around +0.08" (writer computes
the typical-starter number in code; +0.08 is my value for the 196 seasons' games 7-11 after the fix-1 filter).

### 5. The forecast sample keeps only quarterbacks who kept playing (medium, disclose)
The forecast fits seasons with 15+ qualifying games. Of the 38 seasons with a shortfall like Allen's in the 12+ sample,
11 ended before game 15 (benched or hurt); those improved only 55% of the time (6 of 11, short windows). Another 5
seasons with a similar dip stopped at exactly 11 games. Benched slumpers drop out, so the 86-87% is a chance *given he keeps
playing*. That fits Allen (no benching risk), but say it:
- Add after "Our model puts it at 87%.": "That assumes he keeps playing: quarterbacks who were benched or hurt before
  game 15 aren't in the comparison."
- Logger notes should also say what happens if Allen plays no 15+ dropback game after Week 12 (void, per Charlie's call).

### 6. "almost every quarterback" for 83% (low)
Lede and site dek. 83% (85% after fix) is "most", or "more than 4 in 5".
- Lede old: "But almost every quarterback who starts that hot cools off" -> new: "But more than 4 in 5 quarterbacks who start that hot cool off"
- Dek old: "but so does almost every quarterback who starts that hot" -> new: "but so do most quarterbacks who start that hot"

### 7. "Allen's dips have landed right where his starts predicted" (low)
True on average (-0.01), not season by season: 2022 came in 0.105 below (bottom 22% of seasons), 2021 0.074 above.
- Old: "and Allen's dips have landed right where his starts predicted." -> New: "and on average Allen's dips have landed right where his starts predicted."

### 8. "the first 6 a bit more" (low)
Coefficients 0.405 vs 0.214: the first 6 count about twice as much. Old: "Both stretches matter; the first 6 a bit more."
New: "Both stretches matter; the first 6 games count about twice as much."

### 9. "a defense that hasn't seen you yet" is not luck (low)
It's a causal guess with no code behind it, offered as an example of luck. Old: "(a tipped pass that falls incomplete
instead of intercepted, a defense that hasn't seen you yet)" -> New: "(a tipped pass that falls incomplete instead of intercepted)".

### 10. "September level" (low)
His first 6 games ran Weeks 1-6 (Sept. 13 - Oct. 18). Old: "That's not his September level" -> New: "That's not his early-season level".

## Method checks (pass unless noted)

- **Windows.** First 6 / 7-11 / 12 on are numbered by qualifying game and match 2026 exactly (11 qualifying games,
  Weeks 1-12 with the Week 7 bye). Sensible and not tuned.
- **15-dropback filter.** Allen has one game under 15 since 2018 (2019 Week 17, 5 dropbacks, rested); none in 2020-26. No
  injury exits distort his windows. League-wide, results hardly move at 10+ or 20+ (p 0.862 / 0.873; hot drop 85% / 84%;
  91% / 90%). Not biased in a way that matters.
- **Sacks and scrambles.** Included and attributed correctly (`COALESCE(passer, rusher)`); consistent with the
  "pass plays" definition. Fine.
- **12+ games for the main fit.** 11+ would be enough for complete 7-11 windows; with 11+ (210 seasons) the numbers
  barely move (hot drop 86%, 90.5%, Allen vs fit -0.007). Fine.
- **Regression to the mean.** Correct explanation: all-seasons drop rate is a coin flip (51%), the hot group drops 85%, the
  fit slope is 0.41, and rest-of-season vs games 7-11 for all 15+ seasons is also a coin flip (51%), so the rebound
  isn't a league-wide late-season effect. The "within 0.05 or worse" rule is a reasonable neighborhood (27 seasons);
  it's a check, not the headline.
- **Normal approximation.** Residuals: skew -0.10, excess kurtosis 0.41. Using the 139 actual residuals instead of a
  bell curve gives 87.1% (published data), so the 87% / 86% is not an artifact. It ignores coefficient uncertainty
  (small) and survivorship (issue 5).
- **Allen gsis lookup.** `raw_rosters_weekly` pfr `AlleJo02` -> `00-0034857`, unique; matches `raw_players`
  (Josh Allen, last_season 2026) and the BUF passer id in 2026 pbp. Correct.
- **Interception denominator.** Same dropbacks (sacks and scrambles included) in numerator and denominator, both
  windows. Correct. (Games 12 on: 1.5%, back to the early level, which would be a nice line.)
- **Every number in code.** Yes; every digit in the md comes from the generator except "15", "0.20", "6", "7-11", "12",
  "2018", "2020", "40", "3rd-and-8", which are definitions. 2026 games 7-11 sample (170 plays) is above 100; similar-seasons
  n is stated. Pins guard against silent data changes. No `AS_OF` date as such, but `WK = 12` plus the play-by-play
  fingerprint does the same job.
- **No betting language.** None.

## Logger (`src/ledger/log_allen_rest_2026.py`)
- Same computation: calls the story's `main()`; threshold = games 7-11 value; probability = story's p. Consistent.
- Kickoff check: `2026_13_BUF_NE`, schedule says 2026-12-06 16:25 ET, the next Bills game. Correct. Finale id
  `2026_18_NYJ_BUF`, 2027-01-10. Correct.
- `resolves_at_utc` will be set to the Dec. 6 kickoff (add_prediction uses the referenced game), not the finale; the
  notes say so. Same convention as P0017, so acceptable, but the Ledger page will show the Dec. 6 date.
- After fix 1, asserts must change to -0.021 and 0.86; claim text "-0.03" becomes "-0.02".
- Claim wording doesn't read alone in CLAUDE.md's style: games 7-11 were negative, so "help Buffalo more" misleads.
  Old: "Josh Allen's pass plays help Buffalo more per play over the rest of the 2026 regular season than in his games 7-11
  (expected points added per dropback, scrambles included; games 7-11: -0.03)"
  New: "Josh Allen's passing game is better for Buffalo over the rest of the 2026 regular season (his games 12 on) than in
  his games 7-11, when it hurt more than it helped (expected points added per dropback, sacks and scrambles included,
  two-point tries excluded, games with 15+ dropbacks; games 7-11: -0.02)"
- Logger was not run. Nothing written to the Ledger.

## Verified
Every body, hero, chart and dek number re-derived independently; all match the generator on its own (flawed) filter.
Chart scatter points, fit line and Allen markers match my table. Hero and dek numbers match the body.
