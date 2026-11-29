# Take out the Kansas City rain game and Allen's numbers rise, but his dip is still bigger than 9 in 10 seasons

**Update to [Josh Allen's midseason dip](josh-allen-midseason-dip.html) (Nov. 29, 2026).** Fans asked: what if you throw out the
Kansas City game, played in rain, 33 degrees and a 19 mph wind? It was his worst game of the year, at -0.38 per pass play.
Without it, his games 7-11 come in at +0.04 instead of -0.02. But to be fair, you have to throw out every quarterback's
worst midseason game, not just Allen's. Do that, and his dip is still bigger than 90% of quarterback seasons since 2018,
almost exactly where it was (91%) with the rain game in.

![Drop every quarterback's worst midseason game and Allen's 2026 is still far below normal](allen-exkc-nov29-cooloff.png)

## The numbers

| Allen's games 7-11 | Pass plays | Points added per pass play | Dip bigger than |
|---|---|---|---|
| All 5 games, Kansas City included | 169 | -0.02 | 91% of seasons |
| Without KC, vs. other QBs' full 5 games (not fair) | 143 | +0.04 | 79% of seasons |
| Without KC, vs. other QBs without their worst game (fair) | 143 | +0.04 | 90% of seasons |

## Why the fair version matters

Almost every quarterback has a bad game in a five-game stretch: weather, injuries, a great defense. Drop each season's worst one
and the typical quarterback's games 7-11 jump from +0.08 to +0.16. Allen's worst outside Kansas City
was -0.03. If you drop only his worst game, you're comparing his best four against everyone else's full five, which makes
anyone look better. When every quarterback loses his worst midseason game, the bar rises too: after a start like Allen's
(+0.27), the other four games usually land around +0.24. His four are at +0.04, 0.20 below that: a touch further below normal than with all five games
(0.18 below).

## How we checked it

Same data and rules as the original story: every pass play (throws, sacks and scrambles), games with 15 or more, 196
quarterback seasons from 2018 to 2025 with at least 12 such games. We dropped each season's single worst game in games 7-11
(by points added per pass play) and redrew the line for what usually happens. Kansas City was Allen's worst game of the five, so
the same rule removes it.

What doesn't change: the original story's forecast and our 86% forecast compare the rest of his season with all five games,
including Kansas City.

## For the stat-heads

- Unit: nflverse `epa` on `pass` = 1 or `qb_scramble` = 1, two-point tries and no-plays excluded; quarterback =
  `COALESCE(passer_player_id, rusher_player_id)`; games with 15+ dropbacks. 2026 through Week 12.
- "Dip bigger than": share of QB-seasons whose games 7-11 residual (vs. OLS on the first 6) is less negative than Allen's.
  Full stretch: expectation +0.15, Allen residual -0.18 (with KC) and -0.11 (without).
  Worst-game-removed: expectation +0.24, Allen residual -0.20.
- KC weather: nflverse play-by-play `weather` text for 2026_12_KC_BUF; the numeric `temp` field is blank for that game.
