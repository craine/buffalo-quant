# Oilers 3, Sabres 2: Buffalo outshot Edmonton 7-0 in overtime and lost the shootout

**Buffalo had all of overtime in Edmonton on Tuesday: 7 shots on goal to 0. Former Sabre Devon Levi stopped every one, Buffalo went 0 for 2 in the shootout,
and the Oilers won 3-2. Don't read much into the shootout. Since 2023-24, the team with more overtime shots on goal has won it 45% of the time, about a coin flip.
The Sabres still took a point after Edmonton had the better chances in regulation, worth about 3.3 goals to Buffalo's 1.9.
We gave Buffalo a 43% chance to win, so Edmonton's win counts as a correct call.**

![Edmonton had the better chances in regulation. Buffalo had overtime, 7 shots on goal to 0](sabres-edm-dec1-postgame.png)

## The game

Josh Doan and Josh Norris scored for Buffalo, and the Sabres led 2-0 late in the second period. Then Edmonton's stars tied it: Leon Draisaitl late in the second and
Connor McDavid early in the third, 102 seconds of game time apart. Through three periods Edmonton had 63% of the chances.

In overtime, 6 of Buffalo's 7 shots on goal came with an extra skater, on a power play or a delayed penalty. Edmonton didn't get a shot on goal, even when it had
the extra skater late in overtime. Buffalo's last shot on goal came while the Sabres were a man short.

**In goal:** Colten Ellis allowed 2 goals on 22 shots on goal. Edmonton's chances against him were worth about 3.4 goals, so he gave up
about 1.4 fewer than an average goalie would have. Levi, who played for Buffalo in 2023-24 and 2024-25, allowed 2 on 31 shots on goal.
Buffalo's chances against him were worth about 2.9 goals.

**The shootout:** Connor McDavid and Ryan Nugent-Hopkins scored for Edmonton. Buffalo went 0 for 2. The Sabres are 0-2 in shootouts this season.

## How rare that overtime was

We counted shots on goal in overtime for both teams in every NHL game since 2023-24 that went to a shootout: 314 games. A team outshot its opponent by
7 or more in only 4 of them, Buffalo's included, and only one, Tampa Bay, won the shootout. Four games is far too few to prove anything on its own.
The bigger sample says the same thing. In the 260 games where one team had more overtime shots on goal, that team won the shootout 116 times (45%), about a coin flip.
Outshooting the other team in overtime told you nothing about who would win the shootout.

## What it means

The point matters more than the shootout. It keeps Buffalo at 11-11-5, with 27 points in 27 games: a point a game.

Edmonton came into the game as the NHL's best finisher, scoring 0.74 goals a game more than its chances were worth. On Tuesday it scored 2 on chances worth
3.4, including overtime. That drops the Oilers to 0.67 goals a game more than their chances were worth, still the best in the league. Edmonton has now scored fewer goals than its
chances were worth in 8 of its 30 games.

## How we measure "chances"

Every shot that isn't blocked gets a value: the share of similar shots that go in, based on distance, angle, shot type and whether it's a rebound or rush.
Whether a team is on a power play counts too. Add them up and you get what a team's chances were worth. Draisaitl's goal from 11 feet was the kind of shot that goes in about 20% of the time; Norris's from 35 feet,
about 4%. Add up all 40 of Edmonton's unblocked shots that way and you get about 3.4 goals. They scored 2. The values are adjusted each season
so that, across the league, chances add up to the goals actually scored. Shootout attempts aren't counted.

**How we checked it.** We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. The score and shootout come straight from the NHL's play-by-play. We counted shots on goal ourselves, shot by shot: 31 for Buffalo and 22
for Edmonton. The NHL's play-by-play keeps its own running count of shots that were stopped: 29 and 20 by the end of overtime.
Add each team's two goals and you get the same totals.

## Receipts

- **Our preview** said Edmonton's finishing would probably come back toward average over the season, not necessarily in one game. On Tuesday Edmonton scored 2 on chances
  worth 3.4, but one game can't confirm a season-long call. We'll keep tracking it.
- **The Ledger** gave the Sabres a 43% chance to win, so Edmonton's win counts as a correct call. On our scorecard, where 0 is perfect and a coin flip scores 0.25, it scored 0.18.
  Our record is 16 right out of 26.

## For the stat-heads

- xG model: unblocked non-empty-net shots, rescaled per season so league xG equals league goals through 2026-12-01 (2026-27 factor 0.998).
- Game, all situations incl. OT: xGF 2.85, xGA 3.36. Regulation: 1.92 to 3.32 (BUF xGF% 0.366). OT: 0.93 to 0.04; SOG 7-0.
- GSAx: Ellis +1.36, Levi +0.85.
- Shootout games 2023-24 on: 314; teams with an OT SOG edge of 7+: 4 (incl. BUF), won SO 1 (TBL). Team with any OT SOG edge won the SO 116 of 260 (0.446); 54 games tied on OT SOG excluded.
- EDM finishing (G - xG per game): +0.743 before, +0.673 after (1st); games with G < xG: 8 of 30.
- Ledger P0027: p = 0.43, outcome 0, Brier 0.1849. "Right" = the side above 50% won.
