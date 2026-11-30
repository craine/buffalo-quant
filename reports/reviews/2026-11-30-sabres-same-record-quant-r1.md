# Quant review: 2026-11-30-sabres-same-record (stage 2)

Commit d70e4870, data through 2026-11-28. Every number re-derived with independent queries on raw_nhl_games and
clean_nhl_shots_xg (own per-season xG rescale, own record builder, own playoff-qualifier logic for the base rate). The
simulation was re-run through P.simulate, with the cut line and conditional checks computed separately.

**Verdict: publish with fixes (recorded as fail).** The numbers reproduce. The problems are four claims that go
further than the numbers support, plus one definition gap.

## Issues, ranked

1. **"A hot goalie" (singular) is wrong. Last year's run was two goalies.** In games 27-82 of 2025-26, Luukkonen saved
   +10.5 goals above expected and Lyon +10.8 (Ellis +2.3). Fixes:
   - Hero note: `Last year a hot goalie carried them from here.` → `Last year hot goaltending carried them from here.`
     (Note: the share image shows this line too, so regenerate it.)
   - Site dek (build.py): `Last year a hot goalie carried them to 109 points.` → `Last year hot goaltending carried them to 109 points.`
   - Headline: `Getting back to the playoffs takes a hot goalie and fewer chances against` → `Getting back to the playoffs likely takes hot goaltending and fewer chances against`
     (adding "likely" also handles issue 4).
2. **"A record like 29-20-9 would do it" overclaims.** 29-20-9 gives 93 points. In the simulations, Buffalo made it
   65% of the time when it finished on exactly 93, 51% on exactly 92, and 78% on 92 or more.
   `A record like 29-20-9 would do it.` → `A record like 29-20-9 would get them to 93, which was enough about two times in three in our simulations.`
   (The generator has to compute that number: P(made | BUF final pts == 93) = 0.649.)
3. **The penalty-kill goal numbers need a small-sample label and some context.** "Goals allowed while shorthanded" is 23
   goals this year against 8 a year ago. Shorthanded chances barely moved (0.76 vs 0.62 a game), and total goals against
   rose only 0.12 a game (3.46 vs 3.35). So this is mostly goals per chance on the penalty kill, which is a small sample.
   - `The penalty kill is the biggest change: 0.88 goals allowed a game while shorthanded (5th-most in the league), against 0.31 a year ago.`
     → `The penalty kill is the biggest change: 0.88 goals allowed a game while shorthanded (5th-most in the league), against 0.31 a year ago. That's 23 goals against 8, a small sample, and the chances allowed shorthanded rose much less (0.76 a game, from 0.62).`
4. **Headline "takes".** At 19% as things stand, neither change is required. See fix 1c.
5. **The shorthanded definition leaves out 6v4.** That is an opponent power play with its goalie pulled, and Buffalo is
   still shorthanded. Change `PP = ("5v4", "5v3", "4v3")` → `PP = ("5v4", "5v3", "4v3", "6v4", "6v3")`. Effect: the
   2025-26 run goes from 0.55 to 0.61 shorthanded goals a game (31 to 34 goals) and from 0.54 to 0.58 in chances. This
   season becomes 0.766 in chances (still shown as 0.77; it was 0.76) and 0.88 in goals (unchanged). The first 26 of 2025-26 becomes 0.627 in chances
   (shown as 0.63; it was 0.62). The rank stays 5th. Update the pins and the stat-heads line `shorthanded = opponent at 5v4, 5v3 or 4v3`
   → `shorthanded = opponent at 5v4, 5v3, 4v3, 6v4 or 6v3`.
6. **Base-rate wording is vague (minor).** A margin of 0.04 in points percentage means 24 to 28 points after 26 games.
   `10 of the 35 teams within a few points of the Sabres' pace after 26 games made the playoffs.` →
   `10 of the 35 teams with 24 to 28 points after 26 games made the playoffs (the Sabres have 26; last year's Sabres are one of the 10).`
7. **Optional, for fairness of the what-ifs.** "As things stand" assumes average goaltending, which is already better
   than this season's (-0.16 a game). If the goaltending stays at this season's level, the chance is 11% (my run:
   0.108, about 82 points). The story discloses the assumption. Adding the 11% would show readers that 19% already
   counts on some improvement in goal. Writer's call.

## Verified (all match)

- Records: 2026-27 is 11-11-4, 26 points (20 REG, 5 OT, 1 SO). 2025-26 first 26: 11-11-4. Games 27-82: 39-12-5, 83 points. Final: 50-23-9, 109. The season is 84 games, with 58 left.
- Rescale factors: 1.0031 (2026-27) and 0.9713 (2025-26).
- Per game, this year / first 26 last year / the run:
  - Goals for: 3.115 / 3.115 / 3.696
  - Goals against: 3.462 / 3.346 / 2.750
  - Chances created: 2.983 / 2.828 / 2.922
  - Chances allowed: 3.188 / 2.763 / 2.974
  - 5v5 share: 50.0 / 52.1 / 50.3%
  - Finishing: +0.017 / +0.095 / +0.292
  - Goals saved: -0.158 / -0.237 / +0.420
  - Shorthanded chances (current definition): 0.761 / 0.624 / 0.545
  - Shorthanded goals: 0.885 / 0.308 / 0.554
- Ranks, with directions correct: chances allowed 4th-most (3.188, league 2.874); shorthanded goals 5th-most; chances
  created 10th-most; goals saved 8th-worst (8th-lowest, ascending).
- Shot examples: 13.5% (within 10 feet) and 2.2% (40 feet or more).
- Simulation (20,000 runs, seed 7): Buffalo 18.52%, median 85 points.
  - East cut: median 92, 10th-90th percentile 89-96. The median first team out has 90.
  - Points needed: 66, or 1.138 a game.
  - 29-20-9 is 58 games and 67 points. It assumes 9 OT losses: 4/26 × 58 = 8.9.
  - Pace: 1.00 a game leads to 84 points; 1.482 a game leads to 112.
- What-if conversion: coef[1] = 1.0316 and ratio = 1.0648, so the rating shift is -0.42 / 1.098 = -0.382. That moves
  the opponent's expected goals by exactly -0.42 a game. Sound. The 0.42 is measured on non-empty-net shots, while the
  model's goals include empty-net goals, which is fine for a goals-saved shift. The ratings contain no goaltending term,
  so "as things stand" really does mean average goaltending.
- What-if results: league-average defense shift -0.227 (shrunk rating, consistent). Results 54.4% / 38.1% / 77.0%,
  with medians 93 / 90 / 97. "Nearly triples" (2.9x) is fine.
- Base rate: 10 of 35. Qualifiers rebuilt independently; the 2023-24 and 2024-25 sets match the real playoff fields. By
  points: 24 → 0/4, 25 → 0/8, 26 → 3/5, 27 → 4/10, 28 → 3/8.
- Ledger P0017: 0.16 (unrounded 0.1619), logged 2026-11-15, nhl-game-v0.1+playoff-sim, graded after the season. The story describes it correctly.
- No betting language. Both charts and the share image were viewed: the footers carry the source, date and simulation count, and the labels don't overlap.
