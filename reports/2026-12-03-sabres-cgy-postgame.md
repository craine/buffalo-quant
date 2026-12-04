# Sabres 4, Flames 0: Luukkonen's shutout was the best game by any NHL goalie this season

**Calgary had more of the chances in Thursday's game, and Ukko-Pekka Luukkonen stopped all of them. The Flames' 55 unblocked shots were worth about 5.2 goals;
an average goalie would have allowed about five. Luukkonen allowed none, on 35 shots on goal. By our count, that's the most goals saved compared with an average goalie
in any NHL game this season, out of 870 goalie games, and the most by a Sabres goalie since 2023-24, when our data starts. Mattias Samuelsson scored twice,
and Buffalo won 4-0. We gave the Sabres a 52% chance to win, so the call was right.**

![Calgary's chances added up to 5.2 goals. Luukkonen stopped all of them](sabres-cgy-dec3-postgame.png)

## The game

Calgary had 56% of the chances and more of them than Buffalo in every period. Buffalo's chances were worth about 4.1 goals, and it scored 4: Samuelsson in the
second, Zach Benson later in the second, then Samuelsson again from 51 feet and Ryan McLeod in the third. Shots on goal were 35-23 for Calgary.

## How good was it?

We measured every game by every goalie since 2023-24 who faced all of his team's shots: 8,292 games. For each one, we added up what the shots he faced were worth
and subtracted the goals he allowed.

- **This season:** Luukkonen's 5.2 is first of 870. Next is Nikita Tolopilo at 4.1.
- **Sabres goalies since 2023-24:** first of 257. Next is Alex Lyon at 3.8.
- **Every NHL goalie since 2023-24:** 2nd of 8,292. Only 1 goalie game saved more.
- **Shutouts:** of 448 shutouts since 2023-24, only 2 came against chances worth this much.

Before Thursday, Luukkonen had allowed about 1.9 fewer goals this season than an average goalie would have. One game moved him to about 7.1 fewer.

## What it means

Buffalo is 12-11-5 with 29 points in 28 games, and has won 3 of its last five. It was the Sabres' 2nd shutout this season.

Don't count on a repeat: only 1 goalie game in the NHL since 2023-24 saved more. The worry is the chances. Calgary scores fewer goals a game
than any other team in the NHL, and it still got 5.2 goals' worth against Buffalo.

## How we measure chances

Every shot that isn't blocked gets a value: the share of similar shots that go in, based on distance, angle, shot type, whether it's a rebound or rush, and whether a team is on a
power play. Add them up and you get what a team's chances were worth. Calgary's 55 unblocked shots added up to about 5.2. The values are adjusted each season so that, across
the league, chances add up to the goals actually scored.

**How we checked it.** We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. The score and shots on goal
come straight from the NHL's play-by-play, and our shot-by-shot count of shots on goal (23 for Buffalo, 35 for Calgary) matches the NHL's own running count.

## Receipts

- **The Ledger** gave the Sabres a 52% chance to win, so the call was right. On our scorecard, where 0 is perfect and a coin flip scores 0.25, it scored 0.23.
  Our record is 17 right out of 27.

## For the stat-heads

- xG model: unblocked non-empty-net shots, rescaled per season so league xG equals league goals through 2026-12-03 (2026-27 factor 0.996).
- Game: xGF 4.08, xGA 5.17 (BUF xGF% 0.441). SOG 23-35.
- GSAx single games, goalies who faced every unblocked shot: Luukkonen 5.17 (xGA 5.17, GA 0). 2026-27 rank 1/870; BUF since 2023-24 1/257; all 2/8292.
  Shutouts since 2023-24 with xGA >= 5.17: 2 of 448.
- Luukkonen 2026-27 GSAx (complete games only): +1.9 before, +7.1 after.
- Ledger P0029: p = 0.52, outcome 1, Brier 0.2304. "Right" = the side above 50% won.
