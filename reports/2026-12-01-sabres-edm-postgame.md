# Oilers 3, Sabres 2: Buffalo outshot Edmonton 7-0 in overtime and lost the shootout

**The Sabres took a point in Edmonton on Tuesday, and nearly two. Edmonton had the better chances in regulation, worth about 3.3 goals to Buffalo's 1.9.
Then Buffalo had all of overtime: 7 shots on goal to 0, chances worth 0.9 goals to Edmonton's 0.04. Former Sabre Devon Levi stopped every one,
Buffalo went 0 for 2 in the shootout, and Edmonton won it 2-0. Counting Buffalo, 4 teams since 2023-24 have outshot their opponent by 7 or more
in an overtime that went to a shootout, and 3 of the 4 lost. It's a tiny sample, but it fits a bigger pattern: how a team plays in overtime says nothing about the shootout. Our call gave Buffalo 43%, so Edmonton's win counts as a hit.**

![Edmonton had the better of regulation. Buffalo had the overtime, 7 shots on goal to 0](sabres-edm-dec1-postgame.png)

## The game

Josh Doan and Josh Norris scored for Buffalo, and the Sabres led 2-0 late in the second period. Then Edmonton's stars tied it: Leon Draisaitl late in the second and
Connor McDavid early in the third, 102 seconds of game time apart. Through three periods Edmonton had 63% of the chances.

In overtime, 6 of Buffalo's 7 shots on goal came with an extra skater, on a power play or a delayed penalty. Edmonton didn't get a shot on goal, even when it had
the extra skater late in overtime; Buffalo's last shot on goal came a man short.

**In goal:** Colten Ellis allowed 2 goals on 22 shots on goal (40 counting misses), chances worth about 3.4: about 1.4
fewer goals than an average goalie would have allowed. Levi, who played for Buffalo in 2023-24 and 2024-25, allowed 2 on 31 shots on goal (38 counting misses), worth about 2.9.

**The shootout:** Connor McDavid and Ryan Nugent-Hopkins scored for Edmonton. Buffalo went 0 for 2. The Sabres are 0-2 in shootouts this season.

## How rare that overtime was

We counted shots on goal in overtime for both teams in every NHL game since 2023-24 that went to a shootout: 314 games. A team outshot its opponent by
7 or more in only 4 of them, Buffalo's included, and only one, Tampa Bay, won the shootout. Four games is far too few to prove anything on its own.
The bigger sample says the same thing. In the 260 games where one team had more overtime shots on goal, that team won the shootout 116 times (45%), about a coin flip.
How a team played in overtime told you nothing about who would win the shootout.

## What it means

The point matters more than the shootout. Buffalo is 11-11-5 with 27 points in 27 games.

Edmonton came into the game as the NHL's best finisher, scoring 0.74 goals a game more than its chances were worth. On Tuesday it scored 2 on chances worth
3.4, including overtime. That puts the Oilers at +0.67 a game, still 1st in the league. Edmonton has now scored fewer goals than its chances were worth
in 8 of its 30 games. One game doesn't settle it either way.

## How we measure "chances"

Every shot that isn't blocked gets a value: the share of similar shots that go in, based on distance, angle, shot type and whether it's a rebound or rush.
Whether a team is on a power play counts too. Add them up and you get what a team's chances were worth. Draisaitl's goal from 11 feet was a chance worth about 20%; Norris's from
35 feet, about 4%. The values are scaled each season so that, across the league, chances add up to goals. Shootout attempts aren't counted.

**How we checked it.** The score and shootout come straight from the NHL's play-by-play. We counted shots on goal ourselves, shot by shot: 31 for Buffalo and 22
for Edmonton. The NHL's play-by-play keeps its own running count of shots that were stopped: 29 and 20 by the end of overtime.
Add each team's two goals and you get the same totals.

## Receipts

- **Our preview** said Edmonton's finishing would probably come back toward average over the season, not necessarily in one game. On Tuesday Edmonton scored 2 on chances
  worth 3.4, but one game can't confirm a season-long call. We'll keep tracking it.
- **The Ledger** gave the Sabres 43%, so Edmonton's win counts as a hit. On our scorecard, where 0 is perfect and a coin flip scores 0.25, it scored 0.18.
  Our record is 16 right out of 26.

## For the stat-heads

- xG model: unblocked non-empty-net shots, rescaled per season so league xG equals league goals through 2026-12-01 (2026-27 factor 0.998).
- Game, all situations incl. OT: xGF 2.85, xGA 3.36. Regulation: 1.92 to 3.32 (BUF xGF% 0.366). OT: 0.93 to 0.04; SOG 7-0.
- GSAx: Ellis +1.36, Levi +0.85.
- Shootout games 2023-24 on: 314; teams with an OT SOG edge of 7+: 4 (incl. BUF), won SO 1 (TBL). Team with any OT SOG edge won the SO 116 of 260 (0.446); 54 games tied on OT SOG excluded.
- EDM finishing (G - xG per game): +0.743 before, +0.673 after (1st); games with G < xG: 8 of 30.
- Ledger P0027: p = 0.43, outcome 0, Brier 0.1849. "Right" = the side above 50% won.
