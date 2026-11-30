# The Sabres are exactly where they were a year ago. Getting back to the playoffs likely takes hot goaltending and fewer chances against

**After 26 games the Sabres are 11-11-4 with 26 points, the same record they had after 26 games last season. Last year they went
39-12-5 the rest of the way and finished with 109 points. That run came mostly from their goalies, not from creating more or
allowing less. This year's team is giving up more scoring chances (the 6th-most in the league) and far more goals while shorthanded. Our model
gives them a 19% chance at the playoffs, up from 16% on Nov. 15. Getting in usually takes about 92 points: 66 more in the last
58 games, a pace of 1.14 points a game. They're at 1.00. Last year's run was 1.48.**

![Same start as last year: 11-11-4 after 26 games. Last year they took off from here](sabres-same-record-nov30-race.png)

## Same record, different team

| Per game | 2026-27, first 26 | 2025-26, first 26 | 2025-26, games 27-82 (the run) |
|---|---|---|---|
| Record | 11-11-4 | 11-11-4 | 39-12-5 |
| Goals for | 3.12 | 3.12 | 3.70 |
| Goals against | 3.46 | 3.35 | 2.75 |
| Scoring chances created (goals' worth) | 2.97 | 2.83 | 2.92 |
| Scoring chances allowed (goals' worth) | 3.18 | 2.76 | 2.97 |
| Share of 5-on-5 chances | 50% | 52% | 50% |
| Goals scored vs. what the chances were worth | +0.03 | +0.10 | +0.29 |
| Goals saved vs. an average goalie | -0.17 | -0.24 | +0.42 |
| Chances allowed while shorthanded | 0.76 | 0.63 | 0.59 |
| Goals allowed while shorthanded | 0.88 | 0.31 | 0.61 |

**Where "scoring chances" come from.** Every unblocked shot is worth a share of a goal, based on where it came from and how: this season, shots from
within 10 feet go in 13.4% of the time, shots from 40 feet or more 2.2%. Add those up and you get how many goals a team's chances were worth.
Buffalo's chances this season were worth 2.97 goals a game (14th-most of 32); the chances it allowed were worth 3.18, against a league average of 2.95.

**What last year's run was made of.** In games 27-82 last season the Sabres created about as many chances as they allowed (2.92 and 2.97 a game),
the same balance as their slow start. What changed was the finishing, in their own net and the other team's: their goalies saved 0.42 goals a game more than an average goalie would
have (after -0.24 in the first 26), and their shooters scored 0.29 a game more than their chances were worth. That's how a team with even chances went 39-12-5.

**What's different now.** This team allows more: 3.18 goals' worth of chances a game, against 2.76 at this point last year. The penalty kill is the
biggest change: 0.88 goals allowed a game while shorthanded (6th-most in the league), against 0.31 a year ago. That's 23 goals against 8, a small sample, and the chances allowed shorthanded rose much less (0.76 a game, from 0.63). The goaltending has been below average
(-0.17 a game, 8th-worst), about where it was this time last year before it turned.

## What it takes

In our 20,000 simulations of the rest of the season, the last Eastern playoff spot usually goes to a team with about 92 points (in most simulated seasons, somewhere
from 89 to 96). From 26, that's 66 more in 58 games, 1.14 a game. A record like 29-20-9 would get them to 93, which was enough 61% of the time in our simulations. At their current pace
of 1.00 a game, they'd finish around 84. Last year's run, at 1.48 a game, would get them to about 112.

Over the last three seasons, 10 of the 35 teams with 24 to 28 points after 26 games made the playoffs (the Sabres have 26; last year's Sabres are one of the 10).

![Last year's goaltending makes it a coin flip. Add fewer chances against: 71%](sabres-same-record-nov30-whatif.png)

- **As things stand: 19%.** The model expects average goaltending from here and keeps Buffalo's chances for and against near what they've been.
- **If the goaltending stays at this season's level: 10%.** Their goalies have allowed 0.17 goals a game more than an average goalie would have so far; keep that up and the chance drops.
- **Goaltending like last year's run: 54%.** If their goalies save 0.42 goals a game more than average again, the chance nearly triples.
- **Chances allowed cut to league average: 31%.** If they allowed an average team's chances (2.95 goals' worth a game instead of 3.18), their playoff chance rises to 31%.
- **Goaltending like last year's run and fewer chances allowed: 71%.**

Each of these holds the change for all 58 remaining games.

## The Ledger

Our logged call from Nov. 15 (P0017) gave the Sabres a 16% chance to make the playoffs. It stands as logged and will be graded after the season.
Today's 19% is an update, not a new call.

## How we checked it

- Both seasons' records are rebuilt from the NHL's game results and match the standings totals.
- The projection reuses the model and simulation from our Nov. 15 story, rerun with games through 2026-11-28, and every number is pinned in code.
- Every what-if replays the same 20,000 simulated seasons, so the only difference between them is the change we made.
- To test "goaltending like last year's," we lowered the goals Buffalo's opponents are expected to score by 0.42 a game, the same number of goals last year's goalies saved.

## For the stat-heads

- xG: our model (`src/metrics/nhl_xg.py`), unblocked non-empty-net shots, rescaled per season so league xG = league goals (20262027 factor 1.000,
  20252026 0.971). Per game: xGF, xGA, 5v5 xGF%, finishing = GF - xGF, GSAx = xGA - GA (all situations), shorthanded = opponent at 5v4, 5v3, 4v3, 6v4 or 6v3.
- Ranks among 32 teams, 20262027 through 2026-11-28: xGA 6th-highest, shorthanded GA 6th-highest, xGF 14th-highest, GSAx 8th-lowest.
- Projection: nhl-game-v0.1 ratings through 2026-11-28, 20,000 simulations, seed 7, top 3 per division plus 2 wild cards; cut = fewest points among the
  8 Eastern qualifiers per simulation (median 92, 10th-90th percentile 89-96).
- What-ifs: this season's goaltending = -0.168 goals a game (+0.154 in the rating); last year's run = +0.420 goals a game, converted to the xGA rating as -GSAx / (model slope x goals-per-xG ratio) = -0.384; league-average
  defense = league minus BUF xGA rating (-0.162).
- Base rate: team-seasons 2023-24 to 2025-26 with points percentage within 0.04 of Buffalo's (0.500) after 26 games: 10 of 35 qualified.
- Season lengths differ: 84 games in 20262027, 82 in 20252026.
