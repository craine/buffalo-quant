# Sabres at Oilers: Edmonton is scoring on chances it usually doesn't

**The Oilers are 18-7-4 with 40 points, 4th in the NHL by points per game. They don't get many scoring chances: theirs have been worth
2.71 goals a game, 27th of 32. But they've scored 3.45 a game, 4th-most, about 21 more goals than their chances were worth. No team has
finished better: Edmonton is 0.74 goals a game beyond its chances, and the next-best team is 0.64. It isn't who they've been: in each of the last three seasons, Edmonton scored about what
its chances were worth or less. The best-finishing teams in the first half of a season have mostly come back to average in the second half.
Our model, which counts chances, not finishing, still gives Edmonton the edge at home: Sabres 43%.**

*Sabres at Oilers, Tuesday, Dec. 1, 8 p.m. ET (6 p.m. in Edmonton). Sabres 11-11-4 (26 points), Oilers 18-7-4 (40 points), through Nov. 28.*

![No NHL team outscores its scoring chances like Edmonton](sabres-edm-dec1-finishing.png)

## How Edmonton's scoring got so far ahead of its chances

Every shot has a chance of going in, based on where it was taken, what kind of shot it was, and things like rebounds and power plays. This season, a shot
from within 10 feet has gone in about 13.4% of the time; one from 40 feet or more, about 2.2%. Add those up and you get what a team's chances were worth.
The shots come from the NHL's public play-by-play. We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it, and each
season we scale the values so the league's chances add up to the league's goals. Edmonton's chances have been worth about 79 goals in 29 games. The Oilers have scored 100, not counting empty nets.

**Leon Draisaitl** leads the NHL with 25 goals. On his own shots, 22 goals (empty nets left out) on chances worth about 14, from 157 shots.
**Connor McDavid** has 16.

## Will it last?

In the [Tampa Bay recap](sabres-lightning-postgame-nov-22.html), we split every NHL team's season from the last three years (96 team-seasons) into its first 41 games and its last 41.

- **Teams in the top quarter for finishing** in the first half scored about 14 goals more than their chances were worth. In the second half, about 1 fewer: right back to average.
- **The five best first halves** were all about +18 to +26 goals. Only one (Columbus, 2024-25) kept more than half of it going in the second half.
- **Edmonton's own history:** over full seasons, the Oilers scored 17 fewer goals than their chances were worth in 2023-24, 21 fewer in 2024-25, and about 3 more in 2025-26.

None of that says it stops Tuesday. It says Edmonton's record is ahead of how it has played, and the gap tends to close.

## The matchup

- **Buffalo gives up chances; Edmonton doesn't usually make many.** The Sabres allow the 6th-most in the NHL (3.18 goals' worth a game). Edmonton creates the 6th-fewest (2.71).
- **Goaltending:** Buffalo's goalies have allowed about 4 more goals than an average goalie would have (25th of 32). Edmonton's are about average (15th).
- **The Sabres' Tage Thompson** has 17 goals, 6th in the NHL.
- **Devon Levi**, in Edmonton's net for 15 games this season, dressed for 63 Sabres games over 2023-24 and 2024-25.
- **Rest:** the Sabres last played Friday, three days off. The Oilers played Saturday in Seattle, two days off.
- **Home and road:** the Sabres are 6-4-4 away from Buffalo; the Oilers are 7-5-2 at home.
- **Last season** the Sabres won both games against Edmonton.

## In goal

Goals saved compared with an average goalie facing the same shots. Positive is good. Goalies with three or more games.

| Team | Goalie | Games | Save % | Goals saved vs. average |
|---|---|---|---|---|
| Sabres | [Ukko-Pekka Luukkonen](../cards/ukko-pekka-luukkonen.html) | 16 | 87.8% | -2.7 (55th of 79) |
| Sabres | [Colten Ellis](../cards/colten-ellis.html) | 8 | 87.3% | -0.3 (37th of 79) |
| Sabres | [Alex Lyon](../cards/alex-lyon.html) | 5 | 89.7% | -1.4 (50th of 79) |
| Oilers | [Devon Levi](../cards/devon-levi.html) | 15 | 89.1% | -0.5 (42nd of 79) |
| Oilers | [Tristan Jarry](../cards/tristan-jarry.html) | 12 | 90.4% | +1.4 (27th of 79) |

Ranks are among all 79 goalies this season. Starters weren't confirmed when we published.

## Our prediction: Sabres 43%, Oilers 57%

**This is our model's number.** It counts once it's logged on the [Ledger](../ledger.html) before puck drop; every logged call is graded after the game, hit or miss.

Our model expects about **3.3 goals for Edmonton and 2.9 for Buffalo**, with about a 16% chance the game is tied after 60 minutes. It works from each team's
chances this season, blended with last season's, plus home ice. It doesn't count finishing or goaltending, so it already treats the Oilers as average finishers: the
come-back-to-average the history above points to. Even then, Edmonton has the edge, mostly because Buffalo allows so many chances and the game is in Edmonton.

## For the stat-heads

- xG: our model on unblocked, non-empty-net shots, rescaled per season (2026-27 factor 1.000). Data through 2026-11-28 (427 games).
- EDM: xGF/gp 2.711 (27), GF/gp (non-EN) 3.448 (4), G - xG +21.4 (+0.737/gp, 1st; 2nd +0.641), xGA - GA +0.8 (15), xG share 0.490 (19).
  BUF: xGA/gp 3.178 (6-highest), G - xG +0.7 (14), xGA - GA -4.4 (25).
- Split-half (games 1-41 vs 42-82), 2023-24 to 2025-26, 96 team-seasons: top-quartile first-half finishing +13.8 -> -0.5 (n 24).
  EDM full-season G - xG: -17.4, -20.7, +2.8.
- Draisaitl: individual unblocked non-EN goals 22 vs xG 13.7 on 157 unblocked shots. Official goals include empty nets (3).
- Levi: games dressed (roster listings) for BUF, 2023-24 and 2024-25. Goalie games are appearances, including relief.
- Win chance: NHL game model nhl-game-v0.1, ratings from games through 2026-11-28. Goals = -0.254 + 1.032 x expected + 0.272 x home; independent Poisson;
  regulation ties to home at 0.545. No goalie, finishing or rest term.
