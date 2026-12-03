# Quant review (stage 2): 2026-12-03-sabres-cgy-pregame

**Verdict: publish with fixes.** Every number re-derives from the raw tables, and the model call (52.1%) matches the logger. Fixes 1-3 are needed: a "fewest" claim that is a 0.003 tie at the precision we print, a tied rank shown as outright, and a dropped "how we checked it" line. Fixes 4-6 are smaller.

## Ranked issues

1. **"Fewest in the NHL" is a near-tie that reads as a tie at two decimals.**
   Text: lede "Calgary scores fewer goals than any team in the NHL, 2.52 a game"; hero "2.52 / Calgary's goals a game, the fewest in the NHL"; headline "the NHL's lowest-scoring team".
   Evidence: official goals per game through Dec. 2 are CGY 73/29 = 2.517 and CBJ 63/25 = 2.520. Both print as 2.52. Detroit is 2.593. The claim is technically true, but Columbus would show the same 2.52 on any other page. Calgary also has the second-fewest goals in total over more games.
   Fix: "the fewest goals a game in the NHL, 2.52, just behind Columbus (also 2.52 when rounded)". Or print three decimals in the hero. One Calgary goal against Buffalo could flip it, so don't build the hero on it alone.

2. **Thompson is tied for 6th, not 6th.**
   Text: "Buffalo's Tage Thompson has 17, 6th in the NHL."
   Evidence: goal leaders (shot table, checked against `raw_nhl_plays` goal events, 2,795 both ways, shootouts excluded): Draisaitl 26, Gauthier 24, Connor 22, Kaprizov 20, Lehkonen 18, **McDavid 17, Thompson 17**, Stutzle 16. The generator ranks with `method="min"`, which hides ties. (On Dec. 1 he was outright 6th, so the earlier story was right.)
   Fix: "tied for 6th in the NHL". Have the generator say "tied for" when more than one player shares the rank.

3. **The "how we checked it" sentence from the Dec. 1 story was dropped.**
   Text: the method paragraph ends "...each season we scale the values so the league's chances add up to the league's goals."
   Evidence: the EDM story (required by its Quant review) says "We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it". The CLAUDE.md standing rule requires "how we checked it" in every story.
   Fix: restore that sentence, word for word, as in the Dec. 1 story.

4. **"So most of the problem is the chances" doesn't follow from the numbers shown.**
   Text: "Calgary's chances have been worth about 72 goals in 29 games. The Flames have scored 66, not counting empty nets. So most of the problem is the chances; the finishing makes it worse."
   Evidence: the claim is true. League-average chances are 2.945 a game, about 85 goals over 29 games. Calgary is about 14 short on chances and about 6 short on finishing. But the story never gives the 85, so the reader sees 72 vs. 66 and is told the chances are the bigger part.
   Fix: add the baseline. For example: "An average team's chances would have been worth about 85 goals in 29 games, so Calgary is about 14 short on chances and about 6 short on finishing." Compute it in the generator and pin it.

5. **"Those tend to carry over" and "some of it may be the roster" have no code behind them in this story.**
   Text: "Calgary has finished below its chances three seasons running, so some of it may be the roster. Either way, the chances are the bigger part of Calgary's problem, and those tend to carry over."
   Evidence, from my own split (same 96 team-seasons, games 1-41 vs 42-82):
   - The carry-over claim is true. First-half to second-half match: chances created 0.74, chances allowed 0.64, share of chances 0.77, finishing only 0.10. Bottom-quarter teams for chances created were 0.31 goals a game below average in the first half and still 0.23 below in the second (about three-quarters kept).
   - The Calgary history is weaker than it reads:
     - Its 2023-24 figure (-5.0) ranked 16th of 32, about league median.
     - In two of the three seasons Calgary's second half was back to average or better: 2023-24 -4.5 then -0.5; 2024-25 -9.8 then +2.7. That fits the league pattern more than a roster effect.
     - Only 2025-26 (-6.2 then -9.3) persisted.
     - 6 of 32 teams finished below their chances all three seasons.
   Fix:
   - Put the carry-over number in the generator and say it plainly, e.g. "teams in the bottom quarter for chances in the first half were still about three-quarters as far below average in the second half".
   - Soften the roster line, e.g. "Calgary has finished below its chances three seasons running, though only last season by much, and in two of those seasons its finishing came back in the second half."

6. **The finishing and goaltending ranks are per game, but they're paired with season totals.**
   Text: "scored about 6 fewer goals than those chances were worth, 25th in the league"; "Buffalo's goalies have allowed about 3 more goals... (24th of 32)".
   Evidence: by per-game rank CGY finishing is 25th and BUF goaltending is 24th. By season total they are 24th and 23rd (teams have played 25-29 games). CGY -0.194 a game vs. PHI -0.193.
   Fix: either rank the totals, or keep the per-game ranks and say "per game" in the stat-heads section, which already shows "/gp" for finishing. Low priority, but the body pairs a total with a per-game rank.

Minor or optional:
- "Buffalo's better chances roughly cancel out Calgary's home ice." On neutral ice the same model gives Buffalo 57.3%; home ice takes it to 52.1%. "Mostly cancel out" or "Calgary's home ice narrows it to close to even" fits better.
- Context, not an error: Calgary comes home from a four-game eastern road trip (PIT Nov. 25, NJD Nov. 27, NYR Nov. 28, DET Dec. 1). "Both have one day off" is true.
- "Their leading scorer is Joel Farabee with 9 goals." In hockey, "leading scorer" usually means points. Say "leading goal scorer". Farabee leads outright (Coronato 7).

## Ledger and logger consistency (`src/ledger/log_sabres_cgy_dec3.py`, not run)
- Wording "Sabres beat the Flames in Calgary (any result: regulation, OT or shootout)" matches the EDM logger's pattern.
- Probability round(0.5214, 2) = 0.52 matches the story's 52%/48% and the hero's 52%.
- The model version is nhl-game-v0.1 in the logger, matching the story. The logger uses `ratings(..., "2026-12-03")`, i.e. games through Dec. 2, the same date the story uses.
- PUCK_DROP 2026-12-04 01:00 UTC equals `raw_nhl_schedule.start_utc`, which is 8 p.m. ET / 6 p.m. MT. Buffalo is correctly the road team (`win_prob(home=CGY, away=BUF)`).
- The notes field gives expected goals BUF 3.18, CGY 3.00 and a 0.164 chance of a tie after 60 minutes. Both match.

## What I verified (independently, read-only DB, scratch in /tmp/qa-cgy)
- **Games:** 447 regular-season 2026-27 games through Dec. 2, all OFF, matching the schedule count. Shots exist for all 447. No shootout rows in the shot table.
- **Records:**
  - BUF 11-11-5 (27 pts) and CGY 12-15-2 (26 pts).
  - BUF on the road 6-4-5; CGY at home 6-6-1.
  - BUF lost at EDM 3-2 in a shootout on Dec. 1. CGY won at DET 3-1 on Dec. 1. Both last played Tuesday.
  - In 2025-26 CGY won both meetings (6-2 at BUF, 7-4 at CGY).
- **2026-27 rescale factor:** 0.9979 (shown as 0.998).
- **Team chances (rescaled, unblocked, non-empty-net):**

  | | Chances created a game | Chances allowed a game | Share of chances | Goals vs. chances | Goals saved vs. average |
  |---|---|---|---|---|---|
  | CGY | 2.470 (30th; CHI 2.426, VAN 2.460 below) | 3.159 (7th-most) | 0.439 (30th) | -5.6 (-0.194 a game, 25th) | +1.6 (14th) |
  | BUF | 2.964 | 3.178 (5th-most) | 0.483 (21st) | n/a | -3.2 (24th per game) |

  - CGY chances were worth 71.6 goals; CGY scored 66 non-empty-net goals.
- **Shot rates this season:** within 10 feet 13.3% (5,394 shots); 40 feet or more 2.1% (12,638 shots).
- **Split-half:** 96 team-seasons, all 82 games. Bottom quarter for finishing went -11.94 to -1.73 (n 24). CGY full seasons -5.0, -7.0, -15.5 (the last is -15.49, so "15" in the body is right).
- **Goalies** (79 with any game this season):

  | Goalie | Games | Save % | Goals saved vs. average | Rank |
  |---|---|---|---|---|
  | Luukkonen | 16 | 87.8% | -2.8 | 56th |
  | Ellis | 9 | 87.7% | +1.0 | 31st |
  | Lyon | 5 | 89.7% | -1.4 | 48th |
  | Wolf | 16 | 88.4% | -3.7 | 60th |
  | Cooley | 13 | 91.1% | +6.3 | 11th |

  - The Calgary goalies in the table sum to +2.6, against a team figure of +1.6. Sergeev's single game (-1.0) explains the gap. Buffalo's goalies sum exactly to its -3.2.
- **Model:**
  - Retrained coefficients: -0.254, 1.032, 0.272; overtime/shootout share to home 0.545.
  - My own rebuild of the ratings gives expected goals BUF 3.183 and CGY 2.999, a tie chance of 0.164 and P(BUF) 0.5214.
  - No betting language. Buffalo isn't called a "favorite".
- **Chart:**
  - Positions match the table: Flames (2.47, 3.16), Sabres (2.96, 3.18). Dashed league averages are at 2.945.
  - The y axis is inverted and labeled. The footer carries the source and the sample (32 teams, 447 games). Title and labels read on their own.
- **Hero JSON:** 52% and 2.52 match. The note's "5th-most" is right. "Fewest" is subject to issue 1.
- **Consistency with Dec. 1 (EDM):** same method, model version and split. BUF chances allowed 3.178 in both (6th-most then, 5th now). The goalie lines moved as expected (Ellis played Dec. 1). The only regression is the "how we checked it" sentence (issue 3).
- **Leakage:** none. Ratings use games before Dec. 3 only. The model trains on 2023-24 and 2024-25. The split-half uses completed seasons only.
