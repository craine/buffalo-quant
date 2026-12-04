# Bills at Patriots: Buffalo 64% against the only team that has beaten it

**New England is the only team to beat the Bills this season: 29-26 in Orchard Park in Week 4, on a 23-yard Drake Maye touchdown pass with 1:55 left.
Both teams have changed since. Maye's passing has taken off, and so has Buffalo's pass defense. Sunday in Foxborough, that matchup is the one to watch.
Our model gives the Bills a 64% chance to win, and makes two more calls: the Bills' passing game helps more than it hurts (66%), and so does the
Patriots' (59%).**

*Bills (10-1) at Patriots (6-5), Sunday, Dec. 6, 4:25 p.m. ET. Numbers through Week 12.*

![Since Week 4, Maye's passing took off. So did the Bills' pass defense](bills-ne-wk13-preview.png)

## What changed since Week 4

We measure each play by how much it changed a team's expected points, based on down, distance and field position. Average it over a team's dropbacks (passes,
sacks and scrambles) and you get points gained per dropback. Above zero means the passing game added points; this season's league average is +0.04.

- **Maye and the Patriots' passing game:** -0.02 a dropback in Weeks 1-4, +0.16 since (7th in the NFL over Weeks 5-12).
  In the Week 4 win, New England gained +0.28 a dropback. Maye is now 9th of 28 quarterbacks with 200+ dropbacks, one spot behind Josh Allen (8th).
- **The Bills' pass defense:** +0.15 allowed a dropback in Weeks 1-4, -0.14 since (2nd).
- **The Patriots' pass defense** went the wrong way for New England: -0.04 allowed in Weeks 1-4, +0.15 since (29th).
- **The Bills' passing game** cooled: +0.23 in Weeks 1-4, +0.10 since (11th), but still above average.

Each of those splits covers 136 to 277 dropbacks, enough to see a change but not to be sure it lasts. So the calls below use full-season numbers.

## Our calls

These are our models' numbers. They count once they're logged on the [Ledger](../ledger.html) before kickoff; every logged call is graded after the game, hit or miss.

**1. Bills win, 64%.** Our scoring model projects points from each offense's points per drive and each defense's points allowed per drive,
blended with last season's, plus home field. It has Buffalo 27.6, New England 23.5. To turn that into a win chance, we replay how far real games have
landed from its projections. Tested on seasons it never saw (2024, 2025 and 2026 so far), it missed a team's score by 7.5 points on average, against
7.9 for guessing the league average, and the team it favored won 64% of 673 games.

**2. The Bills' passing game helps more than it hurts, 66%.** That means Buffalo's average points per dropback on Sunday is above zero. It has been in
9 of the Bills' 11 games, and New England's defense has allowed it in 9 of 11.
The call comes from a model that weighs the offense's season so far (+0.15 a dropback) against the defense's (+0.08 allowed).

**3. The Patriots' passing game helps more than it hurts, 59%.** The same model, with New England's offense (+0.09) against Buffalo's defense (-0.03 allowed).
It's lower than the Bills' call because Buffalo's pass defense is better than New England's.

**How good is the passing model?** We built it on 2018-2024 games and tested it on 710 games from 2025 and 2026 that it never saw. Its calls scored
0.232 on our scorecard (0 is perfect), against 0.245 for always guessing the training-years rate of 57%. When it said 60-70%,
the passing game helped more than it hurt 69% of the time (242 games). It's a modest edge, and we're treating it that way.

## The rest of the matchup

| | Bills | Patriots | League average |
|---|---|---|---|
| Passing offense, points a dropback | +0.15 (7th) | +0.09 (10th) | +0.04 |
| Pass defense, allowed a dropback | -0.03 (9th) | +0.08 (23rd) | +0.04 |
| Running game, points a designed run | +0.07 (2nd) | -0.06 (19th) | -0.03 |
| Run defense, allowed a designed run | -0.03 (18th) | -0.05 (9th) | -0.03 |

Full season through Week 12, ranks out of 32. QB scrambles count as dropbacks, not runs. Buffalo's running game (2nd) meets a Patriots run
defense that ranks 9th; New England's running game (19th) has been below average.

## The weather

Sunday's National Weather Service forecast for Foxborough during the game: 42-43 degrees, wind 5 mph or less with gusts up to 9 mph,
and a 3% chance of rain at most. It shouldn't matter.

## For the stat-heads

- Units: EPA/play, 2026 weeks 1-12, regular season. Dropbacks = `pass == 1` (attempts, sacks, scrambles); designed runs = `rush == 1` and not a scramble.
  Spikes, kneels, two-point tries, no-plays out. Not opponent-adjusted. League EPA/play +0.009, per dropback +0.038.
- Garbage time out (WP 10-90%): BUF pass off +0.159 (6), pass def -0.024 (9), run off +0.038 (9),
  run def -0.010 (23); NE pass off +0.112 (10), pass def +0.103 (26),
  run off -0.069 (19), run def -0.074 (6).
- Splits (dropbacks): NE pass off 148 / 241; BUF pass def 166 / 277;
  NE pass def 139 / 254; BUF pass off 136 / 234. Maye alone: -0.019 then +0.246.
- Win: points-win-v0.1, ratings through week 12, home = NE; projections 27.58 / 23.55; out-of-sample MAE 7.48 vs 7.93.
- Pass calls: pass-game-v0.1, logistic on season-to-date offense EPA/dropback and defense EPA/dropback allowed (through the prior week), trained 2018-2024 from week 4;
  test n 710, Brier 0.2324 vs 0.2447 (base rate 0.569); 60-70% bucket: mean p 0.646, observed 0.686.
- Weather: NWS gridpoint BOX/67,88, updated 2026-12-04T09:13:48+00:00; saved in reports/weather/.
