# Sabres at Flames: Buffalo 52% against the NHL's lowest-scoring team

**Calgary scores fewer goals a game than any team in the NHL: 73 in 29 games, a hair below Columbus (63 in 25). Two things are behind it. The Flames don't make many chances: theirs have been worth
2.47 goals a game, 30th of 32. And they've scored about 6 fewer goals than those chances were worth, 24th in the league.
The catch for Buffalo: the Sabres allow the 5th-most chances in the NHL. Two nights after losing in a shootout in Edmonton,
the Sabres are 11-11-5. Our model, which counts chances, not finishing, gives Buffalo a 52% chance to win.**

*Sabres at Flames, Thursday, Dec. 3, 8 p.m. ET (6 p.m. in Calgary). Sabres 11-11-5 (27 points), Flames 12-15-2 (26 points), through Dec. 2.*

![Calgary makes few chances. Buffalo gives up a lot of them](sabres-cgy-dec3-chances.png)

## Our prediction: Sabres 52%, Flames 48%

**This is our model's number.** It counts once it's logged on the [Ledger](../ledger.html) before puck drop; every logged call is graded after the game, hit or miss.

Our model expects about **3.2 goals for Buffalo and 3.0 for Calgary**, with about a 16% chance the game goes to overtime. It works from each team's
chances this season, blended with last season's, plus home ice. It doesn't count finishing or goaltending, so it treats Calgary as an average finisher. On neutral ice it would favor Buffalo, which makes more chances;
Calgary's home ice narrows that to close to even.

## The matchup

- **Chances:** Buffalo gets 48% of the chances in its games (21st in the NHL); Calgary gets 44% (30th).
- **Buffalo's defense** allows 3.18 goals' worth of chances a game, 5th-most. Calgary allows 3.16 (7th-most).
- **Goaltending:** Buffalo's goalies have allowed about 3 more goals than an average goalie would have (23rd of 32). Calgary's have saved about 2 more (14th).
- **Rest:** both teams played Tuesday, so both have one day off. Calgary comes home from a five-game road trip in the East.
- **Home and road:** the Sabres are 6-4-5 away from Buffalo; the Flames are 6-6-1 at home.
- **Last season** Calgary won both games against Buffalo.

## In goal

The last column is goals saved compared with an average goalie facing the same shots: above zero is better than average. Goalies with three or more games.

| Team | Goalie | Games | Save % | Goals saved vs. average |
|---|---|---|---|---|
| Sabres | [Ukko-Pekka Luukkonen](../cards/ukko-pekka-luukkonen.html) | 16 | 87.8% | -2.8 (56th of 79) |
| Sabres | [Colten Ellis](../cards/colten-ellis.html) | 9 | 87.7% | +1.0 (31st of 79) |
| Sabres | [Alex Lyon](../cards/alex-lyon.html) | 5 | 89.7% | -1.4 (48th of 79) |
| Flames | [Dustin Wolf](../cards/dustin-wolf.html) | 16 | 88.4% | -3.7 (60th of 79) |
| Flames | [Devin Cooley](../cards/devin-cooley.html) | 13 | 91.1% | +6.3 (11th of 79) |

Ranks are among all 79 goalies this season. Starters weren't confirmed when we published.

## How Calgary got to the bottom

Every shot has a chance of going in, based on where it was taken, what kind of shot it was, and things like rebounds and power plays. This season, a shot
from within 10 feet has gone in about 13.3% of the time; one from 40 feet or more, about 2.1%. Add those up and you get what a team's chances were worth.
The shots come from the NHL's public play-by-play. We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. Each
season we adjust the values so the whole league's chances add up to the league's actual goals.

Calgary's chances have been worth about 72 goals in 29 games. An average team's chances over that many games would be worth about 85, so Calgary is
about 14 goals short on chances. The Flames have scored 66, not counting empty nets, about 6 short of their chances. So most of the problem is
the chances; the finishing makes it worse. Their leading goal scorer is Joel Farabee with 9. Buffalo's Tage Thompson has 17, tied for 6th in the NHL.

## Will Calgary's poor finishing last?

We split every NHL team's season from the last three years (96 team-seasons) into its first 41 games and its last 41.

- **Teams in the bottom quarter for finishing** in the first half scored about 12 goals fewer than their chances were worth. In the second half, about 2 fewer: most of the gap closed.
- **Chances last longer.** Teams in the bottom quarter for creating chances in the first half were about 12 goals' worth behind the league average. In the second half
  they were still about 11 behind.
- **Calgary's own history:** over full seasons, the Flames scored 5 fewer goals than their chances were worth in 2023-24,
  7 fewer in 2024-25 and 15 fewer in 2025-26.

So across the league, bad finishing mostly hasn't lasted, but a shortage of chances has. Calgary has finished below its chances three seasons running, which could mean
something about its shooters, or could be luck; three seasons isn't enough to tell. Either way, the chances are the bigger part of Calgary's problem.

## For the stat-heads

- xG: our model on unblocked, non-empty-net shots, rescaled per season (2026-27 factor 0.998). Data through 2026-12-02 (447 games).
- CGY: GF/gp (official) 2.517 (32); xGF/gp 2.470 (30), G - xG -5.6 (-0.194/gp, per-game rank 25), xGA - GA +1.6 (per-game rank 14), xG share 0.439 (30).
  BUF: xGA/gp 3.178 (5-highest), xG share 0.483 (21), xGA - GA -3.2 (per-game rank 24).
- Split-half (games 1-41 vs 42-82), 2023-24 to 2025-26, 96 team-seasons: bottom-quartile first-half finishing -11.9 -> -1.7 (n 24).
  CGY full-season G - xG: -5.0, -7.0, -15.5. Bottom-quartile first-half xGF (vs. season mean): -11.8 -> -10.6 (n 24).
- Ranks on season totals: CGY G - xG 24, GSAx BUF 23, CGY 14. League xGF/gp 2.945.
- Win chance: NHL game model nhl-game-v0.1, ratings from games through 2026-12-02. Goals = -0.254 + 1.032 x expected + 0.272 x home; independent Poisson;
  regulation ties to home at 0.545. No goalie, finishing or rest term.
