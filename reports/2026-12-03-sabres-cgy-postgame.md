# Sabres 4, Flames 0: Luukkonen saved more goals vs. an average goalie than any NHL goalie has in a game this season

**By our count, Ukko-Pekka Luukkonen saved more goals in Calgary on Thursday than any NHL goalie has in a game this season. The Flames' 55 shots that weren't blocked were
worth about 5.2 goals; an average goalie would have allowed about five. Luukkonen allowed none, on 35 shots on goal. No goalie has done better in any of the 870 times one
played a full game this season, and no Sabres goalie has done better since 2023-24, when our data starts. Mattias Samuelsson scored twice, and Buffalo won 4-0.
We gave the Sabres a 52% chance to win, so the call was right.**

![Calgary's chances added up to 5.2 goals. Luukkonen let none in](sabres-cgy-dec3-postgame.png)

## The game

Calgary had 56% of the chances and more of them than Buffalo in every period. Buffalo's chances were worth about 4.1 goals, and it scored 4: Samuelsson in the
second, Zach Benson later in the second, then Samuelsson again from 51 feet and Ryan McLeod in the third. Shots on goal were 35-23 for Calgary.

## How good was it?

We looked at every time since 2023-24 that a goalie played a full game and faced all of his team's shots: 8,292 in all. For each one, we added up what the shots he faced were worth
and subtracted the goals he allowed. That's goals saved compared with an average goalie.

- **This season:** Luukkonen's 5.2 goals saved is first of 870. Next is Nikita Tolopilo at 4.1.
- **Sabres goalies since 2023-24:** first of 257. Next is Alex Lyon at 3.8.
- **Every NHL goalie since 2023-24:** essentially tied for first of 8,292 with Ilya Sorokin's shutout for the Islanders in January 2026. Sorokin's game rates 5.18, Luukkonen's 5.17: too close to call.
- **Shutouts:** of 443 shutouts since 2023-24, only one other, Sorokin's, came against chances worth this much.

## What it means

One night changed Luukkonen's season. Before Thursday, he had allowed about 2.8 more goals this season than an average goalie would have. Now he's at about
2.3 fewer: better than average.

Buffalo is 12-11-5 with 29 points in 28 games, a little better than a point a game, and has won 3 of its last 5. It was the Sabres' second shutout this season.

Don't count on a repeat: across the NHL since 2023-24, only one other game by a goalie comes close. The worry is the chances. Calgary scores fewer goals a game
than any other team in the NHL, and it still got 5.2 goals' worth against Buffalo.

## How we measure chances

Every shot that isn't blocked gets a value: the share of similar shots that go in, based on distance, angle, shot type, whether it's a rebound or rush, and whether a team is on a
power play. Calgary's best chance of the night, Adam Klapka's shot from 6 feet in the 2nd period, was the kind that goes in about 51% of the time.
Add them all up and you get what a team's chances were worth. Calgary's 55 shots that weren't blocked added up to about 5.2 goals. They scored none. The values are adjusted each season so that, across
the league, chances add up to the goals actually scored.

**How we checked it.** We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. The score and shots on goal
(23 for Buffalo, 35 for Calgary) come straight from the NHL's play-by-play. We also ranked the game a second way, counting every goalie appearance, including games a goalie
was pulled from; the ranks didn't change.

## Receipts

- **The Ledger** gave the Sabres a 52% chance to win, so the call was right. On our scorecard, where 0 is perfect and a coin flip scores 0.25, it scored 0.23.
  Our record is 17 right out of 27.

## For the stat-heads

- xG model: unblocked non-empty-net shots, rescaled per season so league xG equals league goals through 2026-12-03 (2026-27 factor 0.996).
- Game: xGF 4.08, xGA 5.17 (BUF xGF% 0.441). SOG 23-35.
- GSAx single games, goalies who faced every unblocked shot: Luukkonen 5.17 (xGA 5.17, GA 0). 2026-27 rank 1/870; BUF since 2023-24 1/257; all 2/8292.
  Shutouts since 2023-24 (official scores) with xGA >= 5.17, other than this one: 1 of 443.
- Luukkonen 2026-27 GSAx, all 17 appearances: -2.8 before, +2.3 after. All-time #1 single game: Sorokin 5.179 vs. 5.165 (gap within daily rescale drift).
  Shutouts use official scores (443; 0-0 shootout losses excluded).
- Ledger P0029: p = 0.52, outcome 1, Brier 0.2304. "Right" = the side above 50% won.
