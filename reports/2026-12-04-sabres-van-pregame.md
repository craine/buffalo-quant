# Sabres at Canucks: Buffalo 56% against the team that allows the most goals in the NHL

**Vancouver is 6-22-2, and 2-10-0 at home. It has allowed 131 goals in 30 games, 4.37 a game, the most in the NHL. Two things are behind that. The Canucks allow the most chances a game in the NHL, a hair
more than San Jose. Over 30 games, that's about 17 goals' worth more than an average team would allow. And their goalies have allowed about 18 more goals than those
chances were worth, 31st of 32. The Sabres come in off a 4-0 win in Calgary, and Vancouver comes home winless from a four-game road trip.
Our model, which counts chances, not goaltending, gives Buffalo a 56% chance to win.**

*Sabres at Canucks, Friday, Dec. 4, 9 p.m. ET (6 p.m. in Vancouver). Sabres 12-11-5 (29 points), Canucks 6-22-2 (14 points), through Dec. 3.*

![Vancouver allows the most chances a game, and its goalies add to it](sabres-van-dec4-allowed.png)

## Our prediction: Sabres 56%, Canucks 44%

**This is our model's number.** It counts once it's logged on the [Ledger](../ledger.html) before puck drop; every logged call is graded after the game, hit or miss.

Our model expects about **3.5 goals for Buffalo and 3.1 for Vancouver**, with about a 16% chance the game goes to overtime. It works from each team's
chances this season, blended with last season's, plus home ice. It doesn't count finishing or goaltending, so it treats Vancouver's goalies as average.
That leaves out one of the Canucks' two biggest weaknesses this season, though as the history below shows, it's also the one least likely to last.
The model also doesn't account for Buffalo playing its second game in two nights.

## The matchup

- **Chances:** Buffalo gets 48% of the chances in its games (23rd in the NHL); Vancouver gets 41% (32nd, last).
- **Vancouver's defense** allows 3.50 goals' worth of chances a game, the most in the NHL; San Jose is next at 3.48. Buffalo allows 3.24 (4th-most).
- **Vancouver's offense** makes chances worth 2.46 goals a game (31st of 32). Buffalo's are worth 3.00 (12th).
- **Goaltending:** Buffalo's goalies have saved about 2 more goals than an average goalie would have (13th of 32). Vancouver's have allowed about 18 more (31st).
- **Rest:** Buffalo played Thursday in Calgary, so this is the second night of back-to-back games. Vancouver has had 2 days off.
- **Home and road:** the Sabres are 7-4-5 away from Buffalo; the Canucks are 2-10-0 at home.
- **Last season** Buffalo won both games against Vancouver.

## In goal

The last column is goals saved compared with an average goalie facing the same shots: above zero is better than average. Goalies who have played in three or more games.

| Team | Goalie | Games | Save % | Goals saved vs. average |
|---|---|---|---|---|
| Sabres | [Ukko-Pekka Luukkonen](../cards/ukko-pekka-luukkonen.html) | 17 | 88.7% | +2.3 (21st of 80) |
| Sabres | [Colten Ellis](../cards/colten-ellis.html) | 9 | 87.7% | +0.9 (31st of 80) |
| Sabres | [Alex Lyon](../cards/alex-lyon.html) | 5 | 89.7% | -1.4 (49th of 80) |
| Canucks | [Leevi Meriläinen](../cards/leevi-meril-inen.html) | 21 | 88.4% | -5.3 (70th of 80) |
| Canucks | [Kevin Lankinen](../cards/kevin-lankinen.html) | 11 | 82.2% | -13.9 (80th of 80) |

Ranks are among all 80 goalies this season. Starters weren't confirmed when we published.

## Where the 18 extra goals come from

Every shot has a chance of going in, based on where it was taken, what kind of shot it was, and things like rebounds and power plays. This season, a shot
from within 10 feet has gone in about 13.3% of the time; one from 40 feet or more, about 2.2%. Add those up and you get what a team's chances were worth.
The shots come from the NHL's public play-by-play. We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. Each
season we adjust the values so the whole league's chances add up to the league's actual goals.

Vancouver's opponents have had chances worth about 105 goals. They've scored 123 of the 131 goals Vancouver has allowed (the other 8 went into empty nets):
about 18 more than the chances were worth.

## Will Vancouver's problems last?

We split every NHL team's season from the last three years (96 team-seasons) into its first 41 games and its last 41.

- **Bad goaltending mostly didn't last.** The quarter of teams whose goalies were worst in the first half allowed about 14 more goals than the chances they faced were worth.
  In the second half, about 2 more: most of the gap closed.
- **Allowing lots of chances mostly did.** The quarter of teams that allowed the most chances in the first half gave up about 13 goals' worth more than the league average.
  In the second half they still gave up about 9 more.

So Vancouver's goaltending is the part most likely to improve. Giving up lots of chances is the part most likely to stay.

## For the stat-heads

- xG: our model on unblocked, non-empty-net shots, rescaled per season (2026-27 factor 0.996). Data through 2026-12-03 (459 games).
- VAN: GA/gp (official, incl. EN) 4.367 (1); xGA/gp 3.497 (1-highest); xGA - GA -18.1 (31); xG share 0.413 (32);
  xGA above league-average pace +16.6 (league xGA/gp 2.944); SJS 2nd at 3.484/gp, +16.7. VAN xGF below average pace 14.7.
  BUF: xG share 0.480 (23), xGF/gp 2.999 (12), xGA/gp 3.244 (4-highest), xGA - GA +1.8 (13).
- Split-half (games 1-41 vs 42-82), 2023-24 to 2025-26, 96 team-seasons: bottom-quartile first-half GSAx -14.0 -> -1.8 (n 24);
  top-quartile first-half xGA vs. season mean +12.9 -> +8.9 (n 24).
- Win chance: NHL game model nhl-game-v0.1, ratings from games through 2026-12-03. Goals = -0.254 + 1.032 x expected + 0.272 x home; independent Poisson;
  regulation ties to home at 0.545. No goalie, finishing or rest term (Buffalo is on the second night of a back-to-back).
