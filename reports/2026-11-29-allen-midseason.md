# Josh Allen's "midseason slump" is mostly a hot start cooling off. This year's is different

**Fans are right that Josh Allen tends to cool off in the middle of the season: since 2020 he has been better in his first 6 games than in
games 7-11 in 5 of 6 seasons. But almost every quarterback who starts that hot cools off, and Allen's dips have landed right where
his starts predicted. This year is different. His drop is bigger than 91% of quarterback seasons, and seasons like it usually
bounce back: our forecast gives him about 87% to be better over the rest of the year than he was in games 7-11.**

![Hot starts cool off. Allen's usually cool off on schedule. This year's went further.](allen-midseason-nov29-cooloff.png)

## What we measured

Every pass play changes how many points a drive is likely to produce. A completion on 3rd-and-8 raises it; a sack or an interception lowers it.
Add that up over a quarterback's pass plays (throws, sacks and scrambles) and divide by the number of plays, and you get **points added per pass play**.
About +0.20 is excellent; zero is roughly average.

We split each season where 2026 stands now: a quarterback's first 6 games, games 7-11, and the rest. A game counts when he had 15 or more pass plays.

## The pattern is real, but it isn't Allen

From 2020 to 2025, Allen's first 6 games averaged between +0.20 and +0.34 points per pass play. Games 7-11 came in lower in 5 of 6 seasons
(2021 was about even).

Now look at everyone else. Across 197 quarterback seasons since 2018, games 7-11 were worse than the first 6 only about half the time (50%),
a coin flip. But among the 46 seasons that started like Allen's, at +0.20 or better, 83% dropped, by about 0.13 on average.
Hot starts are partly luck (a tipped pass that falls incomplete instead of intercepted, a defense that hasn't seen you yet), and luck doesn't last.

The chart shows how much. Given a quarterback's first 6 games, the line is where games 7-11 usually land. Allen's six seasons sit on or near it:
on average his games 7-11 came in 0.01 below what his start predicted. Essentially no gap.

## What it isn't

- **Tougher opponents.** The defenses Allen faced in games 7-11 had allowed +0.05 points per pass play in their other games, versus
  +0.04 for his first 6 opponents. If anything, midseason was the easier stretch.
- **Buffalo weather.** Of his games 7-11 with a recorded temperature, 2 of 23 were under 40 degrees. The cold comes later
  (20 of 28 games 12 on), and he has been better in games 12 on (+0.22 per pass play) than in games 7-11 (+0.14).

## What does change: interceptions

From 2020 to 2025, 1.5% of Allen's pass plays in his first 6 games ended in an interception. In games 7-11 it was 2.9%,
about double. This year it's the same story: 4 interceptions on 203 pass plays in the first 6 games (2.0%), then 7 on
170 in games 7-11 (4.1%).

## 2026 is a bigger drop

Allen's first 6 games this year: +0.27 per pass play, elite again. From a start like that, games 7-11 usually land around +0.15.
He's at -0.03, on 170 pass plays. That's a bigger shortfall than 91% of quarterback seasons since 2018. Five games is a small sample,
which is exactly why a drop this size tends to reverse.

## What usually happens next

We looked at the 139 quarterback seasons with at least 15 games and asked: given the first 6 games and games 7-11, how did the rest of the season go?
Both stretches matter; the first 6 a bit more. For Allen that points to about **+0.13** per pass play the rest of the way. That's not his September level,
but well above where he's been.

Of the 24 seasons with a midseason drop like his (or bigger, relative to the start), 83% were better over the rest of the year than in games 7-11.
Our model puts it at 87%.

## For the stat-heads

- EPA per dropback: nflverse `epa` on `pass` = 1 or `qb_scramble` = 1 (sacks included), quarterback = `COALESCE(passer_player_id, rusher_player_id)`,
  regular season, games with 15+ dropbacks numbered within each season. 2026 through Week 12.
- Expectation for games 7-11: OLS on 197 QB-seasons (2018-2025, 12+ qualifying games): mid = 0.040 + 0.417 x first-6.
- Rest-of-season forecast: OLS on 139 QB-seasons with 15+ qualifying games: rest = 0.030 + 0.410 x first-6 + 0.214 x games 7-11,
  residual SD 0.144; P(rest > games 7-11) from a normal approximation = 0.866. Similar seasons: shortfall within 0.05 of Allen's or worse (n 24).
- Opponents: each defense's EPA per dropback allowed in its other games that season. Temperatures: nflverse `temp`, missing for some outdoor games
  (23 of Allen's 98 games 2020-2025); domes count as known.
